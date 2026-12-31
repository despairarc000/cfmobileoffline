#!/usr/bin/env python3
"""Read-only, hash-pinned map-node metadata for the owner's original local APK.

No networking, game/device actions, extracted bytes, signing or modified APK.
Normal UnityFS decoding in memory; print only a bounded JSON receipt.
"""
import argparse
import hashlib
import json
import os
import struct
import sys
import zipfile
import zlib
from dataclasses import dataclass

@dataclass(frozen=True)
class Identity:
    apk_sha: str
    apk_size: int
    bundle_sha: str
    bundle_size: int
    zip_crc: int
    actual_crc: int
    blocks: int
    nodes: int

ORIGINAL = Identity(
    "96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209",
    1062994494,
    "3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530",
    958070689, 0xbdcc3e03, 0x57863c9a, 17388, 216,
)
ENTRY = "assets/bin/Data/data.unity3d"
TARGETS = ("level0", "level9", "level28", "level30", "level23")
MIB = 1024 * 1024
MAX_INFO = 16 * MIB
MAX_BLOCK = MIB // 2
MAX_NODE = 256 * MIB
MAX_SCAN = 512 * MIB
CHUNK = MIB

class BadSource(ValueError):
    pass

def require(ok, code):
    if not ok:
        raise BadSource(code)

def fingerprint(stream):
    stream.seek(0)
    digest = hashlib.sha256()
    while True:
        chunk = stream.read(CHUNK)
        if not chunk:
            break
        digest.update(chunk)
    return digest.hexdigest()

def read_at(stream, pos, size, limit):
    require(0 <= pos <= limit and 0 <= size <= limit - pos, "range")
    stream.seek(pos)
    result = stream.read(size)
    require(len(result) == size, "short_read")
    return result

def bundle_origin(stream, identity):
    # Same narrow literal ZIP_STORED-entry policy as the packaging control.
    with zipfile.ZipFile(stream) as z:
        rows = z.infolist()
        require(len({x.filename for x in rows}) == len(rows), "zip_duplicate_name")
        require(not any(x.flag_bits & 1 for x in rows), "zip_encrypted")
        require(ENTRY in z.namelist(), "bundle_missing")
        info = z.getinfo(ENTRY)
        require(info.CRC == identity.zip_crc, "zip_crc_identity")
        require(info.file_size == info.compress_size == identity.bundle_size, "bundle_size")
        require(info.compress_type == zipfile.ZIP_STORED, "bundle_not_stored")
        header = read_at(stream, info.header_offset, 30, z.start_dir)
        require(header[:4] == b"PK\x03\x04", "zip_header")
        flags, method = struct.unpack_from("<HH", header, 6)
        crc, csize, size, nlen, elen = struct.unpack_from("<IIIHH", header, 14)
        require(flags == info.flag_bits and not flags & 9 and method == info.compress_type
                and crc == info.CRC and csize == size == info.file_size, "zip_local_header")
        name = read_at(stream, info.header_offset + 30, nlen, z.start_dir)
        require(name == ENTRY.encode("ascii"), "zip_local_name")
        origin = info.header_offset + 30 + nlen + elen
        require(origin + size <= z.start_dir, "bundle_range")
    # Independently confirm actual bytes despite the exact documented stale CRC
    # on this specific build. Unknown CRC/hash/layout is never accepted.
    digest = hashlib.sha256()
    actual = 0
    stream.seek(origin)
    remaining = identity.bundle_size
    while remaining:
        data = stream.read(min(remaining, CHUNK))
        require(bool(data), "short_bundle")
        digest.update(data)
        actual = zlib.crc32(data, actual)
        remaining -= len(data)
    require(actual == identity.actual_crc and digest.hexdigest() == identity.bundle_sha,
            "bundle_content_identity")
    return origin

def get_decoder():
    try:
        from lz4 import block
    except ImportError:
        block = None
    if block is not None:
        def decode(data, size):
            return block.decompress(data, uncompressed_size=size)
        return "python-lz4", decode
    # Termux may already provide liblz4. Use its ordinary bounded decoder,
    # never a guessed proprietary codec or decoded-block repair.
    import ctypes
    from ctypes.util import find_library
    for name in (find_library("lz4"), "liblz4.so"):
        if not name:
            continue
        try:
            lib = ctypes.CDLL(name)
            function = lib.LZ4_decompress_safe
            function.argtypes = (ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int)
            function.restype = ctypes.c_int
        except (OSError, AttributeError):
            continue
        def decode(data, size):
            dst = ctypes.create_string_buffer(size)
            count = function(data, dst, len(data), size)
            require(count == size, "lz4_failed")
            return dst.raw
        return "liblz4", decode
    raise BadSource("normal_lz4_decoder_not_available")

def decompress(data, size, codec, decode):
    require(1 <= size <= MAX_INFO, "decode_size")
    if codec == 0:
        require(len(data) == size, "plain_length")
        return data
    require(codec in (2, 3), "unknown_codec")
    try:
        raw = decode(data, size)
    except Exception as e:
        raise BadSource("lz4_failed") from e
    require(len(raw) == size, "decode_length")
    return raw

def parse_description(desc, data_start, data_end, identity):
    require(len(desc) >= 20, "short_block_info")
    count = struct.unpack_from(">I", desc, 16)[0]
    require(count == identity.blocks and 0 < count <= 100000, "block_count")
    cursor = 20
    require(cursor + count*10 + 4 <= len(desc), "block_info_length")
    blocks = []
    u = 0
    p = data_start
    for _ in range(count):
        plain, packed, flags = struct.unpack_from(">IIH", desc, cursor)
        cursor += 10
        require(0 < plain <= MAX_BLOCK and 0 < packed <= MAX_BLOCK, "block_length")
        require(p + packed <= data_end, "block_overrun")
        # Compression type is assessed when the block is actually scanned.
        blocks.append((u, u+plain, p, packed, flags & 0x3f))
        u += plain
        p += packed
    require(p == data_end, "block_extent")
    n = struct.unpack_from(">I", desc, cursor)[0]
    cursor += 4
    require(n == identity.nodes and 0 < n <= 10000, "directory_count")
    nodes = []
    names = set()
    for _ in range(n):
        require(cursor + 20 < len(desc), "directory_length")
        off, size, flags = struct.unpack_from(">QQI", desc, cursor)
        cursor += 20
        end = desc.find(b"\0", cursor, min(cursor+1025, len(desc)))
        require(end > cursor, "directory_name")
        try:
            name = desc[cursor:end].decode("utf-8", "strict")
        except UnicodeError as e:
            raise BadSource("directory_name_encoding") from e
        cursor = end + 1
        require(not name.startswith("/") and "\\" not in name and
                not any(x in ("", ".", "..") for x in name.split("/")) and
                all(c.isprintable() for c in name) and name not in names,
                "directory_name_invalid_or_duplicate")
        require(off + size <= u, "directory_range")
        names.add(name)
        nodes.append((name, off, size))
    require(len(desc)-cursor <= 15 and not any(desc[cursor:]), "directory_trailing_bytes")
    return blocks, nodes

def directory(stream, origin, identity, decode):
    limit = origin + identity.bundle_size
    header = read_at(stream, origin, min(4096, identity.bundle_size), limit)
    require(header.startswith(b"UnityFS\0"), "not_unityfs")
    require(len(header) >= 32, "short_unityfs_header")
    version = struct.unpack_from(">I", header, 8)[0]
    require(version == 7, "unityfs_version")
    cursor = 12
    labels = []
    for _ in range(2):
        end = header.find(b"\0", cursor, min(cursor+128, len(header)))
        require(end > cursor, "unityfs_string")
        try:
            labels.append(header[cursor:end].decode("ascii", "strict"))
        except UnicodeError as e:
            raise BadSource("unityfs_string_encoding") from e
        cursor = end+1
    require(cursor+20 <= len(header), "short_unityfs_header")
    total, packed, plain, flags = struct.unpack_from(">QIII", header, cursor)
    cursor += 20
    require(total == identity.bundle_size and 0 < packed <= MAX_INFO and 0 < plain <= MAX_INFO,
            "unityfs_info_size")
    # The exact historic owner layout was format 7, flags 0x43.
    # Earlier parser observed unflagged block-info alignment (cursor 52 -> 64).
    # Treat either candidate as valid only if the whole description validates;
    # ambiguous success is an error, not a guess.
    require(flags == 0x43, "unityfs_layout_flags")
    candidates = sorted({cursor, (cursor+15) & ~15})
    successes = []
    for off in candidates:
        try:
            info = read_at(stream, origin+off, packed, limit)
            desc = decompress(info, plain, flags & 0x3f, decode)
            blocks, nodes = parse_description(desc, origin+off+packed, limit, identity)
            successes.append((blocks, nodes))
        except BadSource:
            continue
    require(len(successes) == 1, "unityfs_no_unique_valid_layout")
    return successes[0][0], successes[0][1], {
        "format": version, "revision": labels[1], "header_flags": hex(flags),
        "total_blocks": identity.blocks, "directory_nodes": identity.nodes,
        "layout": "unique normal block-info decode",
    }

def measure(stream, blocks, node, decode, remaining_budget):
    name, start, size = node
    row = {"file": name, "bytes": size, "sha256": None}
    if not 0 < size <= MAX_NODE:
        return {**row, "status": "node_size_bound"}, 0
    stop = start + size
    selected = [(i, b) for i, b in enumerate(blocks) if b[1] > start and b[0] < stop]
    work = sum(b[1]-b[0] for _, b in selected)
    if work > remaining_budget:
        return {**row, "status": "scan_budget"}, 0
    digest = hashlib.sha256()
    n = 0
    for i, (left, right, pos, packed, codec) in selected:
        try:
            encoded = read_at(stream, pos, packed, pos+packed)
            raw = decompress(encoded, right-left, codec, decode)
        except BadSource as e:
            # No partial hash or recovered data. A failure is local to this node,
            # not a proof the game cannot load the corresponding scene.
            return {**row, "status": "unreadable", "block_index": i,
                    "reason": str(e)}, work
        lo, hi = max(start, left)-left, min(stop, right)-left
        digest.update(raw[lo:hi])
        n += hi-lo
    require(n == size, "node coverage")
    return {**row, "status": "fully_decoded", "sha256": digest.hexdigest()}, work

def choose_nodes(stream, blocks, nodes, targets, decode):
    # Names alone do NOT establish references. Sibling candidates are measured
    # separately, while sharedassets names are presence-only observations.
    remaining = MAX_SCAN
    result = []
    for target in targets:
        row = {"target": target, "serialized_scene": None,
               "named_resource_candidates": [], "named_shared_assets_candidates": [],
               "reference_completeness": "not_assessed",
               "object_layout": "not_decoded"}
        found = [x for x in nodes if x[0].rsplit("/",1)[-1] == target]
        if len(found) != 1:
            row["serialized_scene"] = {"status": "missing" if not found else "ambiguous"}
            result.append(row)
            continue
        entry = found[0]
        summary, spent = measure(stream, blocks, entry, decode, remaining)
        remaining -= spent
        row["serialized_scene"] = summary
        byname = {x[0]: x for x in nodes}
        for suffix in (".resS", ".resource"):
            candidate = byname.get(entry[0]+suffix)
            if candidate is not None:
                measured, spent = measure(stream, blocks, candidate, decode, remaining)
                remaining -= spent
                row["named_resource_candidates"].append(measured)
        sibling_root = entry[0][:-len(target)]
        for suffix in (".assets", ".assets.resS", ".resource"):
            name = sibling_root+"sharedassets"+target[5:]+suffix
            candidate = byname.get(name)
            if candidate is not None:
                row["named_shared_assets_candidates"].append(
                    {"file": name, "bytes": candidate[2], "status": "not_scanned"})
        result.append(row)
    return result, MAX_SCAN-remaining

def inspect(stream, identity, targets, decoder_name, decode):
    stream.seek(0, os.SEEK_END)
    require(stream.tell() == identity.apk_size, "apk_size_identity")
    require(fingerprint(stream) == identity.apk_sha, "apk_sha_identity")
    origin = bundle_origin(stream, identity)
    blocks, nodes, layout = directory(stream, origin, identity, decode)
    results, charged = choose_nodes(stream, blocks, nodes, targets, decode)
    require(fingerprint(stream) == identity.apk_sha, "source_changed")
    require(stream.seek(0, os.SEEK_END) == identity.apk_size, "source_size_changed")
    return {
        "schema": "cf-owner-map-node-evidence-v1",
        "evidence": "local_static_node_metadata",
        "apk_sha256": identity.apk_sha, "apk_bytes": identity.apk_size,
        "bundle_sha256": identity.bundle_sha, "bundle_bytes": identity.bundle_size,
        "zip_recorded_crc32": "%08x" % identity.zip_crc,
        "verified_stored_bytes_crc32": "%08x" % identity.actual_crc,
        "source_sha_rechecked": True, "raw_content_exported": False,
        "decoder": decoder_name, "unityfs": layout, "targets": results,
        "decode_budget_bytes": MAX_SCAN, "decode_budget_charged": charged,
        "limitations": ["Internal node names are not verified menu labels.",
                        "No object, transform, geometry, collision, navigation or PPtr parsing.",
                        "Name-based companions are not proven references or complete dependencies.",
                        "A readable node is not proof of scene load or gameplay.",
                        "Failed decode is an unreadable source range, not proof of corruption cause."],
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_apk", help="exact preserved older local APK")
    parser.add_argument("--scan", nargs="+", required=True, choices=TARGETS,
                        help="explicit opt-in allowlisted internal levels")
    opts = parser.parse_args()
    try:
        require(0 < len(opts.scan) <= len(TARGETS) and len(set(opts.scan))==len(opts.scan),
                "duplicate_or_excessive_targets")
        decoder_name, decode = get_decoder()
        with open(opts.original_apk, "rb") as source:
            before = os.fstat(source.fileno())
            result = inspect(source, ORIGINAL, opts.scan, decoder_name, decode)
            after = os.fstat(source.fileno())
            link = os.stat(opts.original_apk)
            statkey = lambda v: (v.st_dev, v.st_ino, v.st_size, v.st_mtime_ns, v.st_ctime_ns)
            require(statkey(before) == statkey(after) == statkey(link), "source_path_or_stat_changed")
        print(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=True))
    except (BadSource, OSError, zipfile.BadZipFile, ImportError, struct.error) as error:
        # Never emit raw exception data or the owner's path.
        code = str(error) if isinstance(error, BadSource) else type(error).__name__
        print(json.dumps({"status":"collection_refused", "reason":code,
                          "no_metadata_receipt": True}), file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())

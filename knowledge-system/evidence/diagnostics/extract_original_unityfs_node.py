#!/usr/bin/env python3
"""Read-only selective extraction of one intact UnityFS node from a hash-pinned APK.

Never repairs bad compressed blocks, fills missing data, rewrites the APK or assumes
that an extracted Unity asset is rig/animation compatible. Requires python-lz4.
"""
import argparse
import hashlib
import os
import struct
import tempfile
import zipfile
from pathlib import Path

from lz4 import block as lz4_block

ORIGINAL_APK_SHA256 = '96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209'
BUNDLE_ENTRY = 'assets/bin/Data/data.unity3d'
TARGET_NODE = 'sharedassets3.assets'

class BadSource(ValueError):
    pass

def exact_sha(path):
    sha = hashlib.sha256()
    with open(path, 'rb') as stream:
        for buf in iter(lambda: stream.read(2 * 1024 * 1024), b''):
            sha.update(buf)
    return sha.hexdigest()

def pull(f, position, length, limit):
    if position < 0 or length < 0 or position + length > limit:
        raise BadSource('read beyond verified UnityFS ZIP entry')
    f.seek(position)
    buf = f.read(length)
    if len(buf) != length:
        raise BadSource('truncated input')
    return buf

def zip_stored_bounds(f, info):
    f.seek(info.header_offset)
    hdr = f.read(30)
    if len(hdr) != 30 or hdr[:4] != b'PK\x03\x04':
        raise BadSource('missing ZIP local record')
    _, _, flags, method, _, _, _, _, _, name_len, extra_len = struct.unpack('<IHHHHHIIIHH', hdr)
    if method != zipfile.ZIP_STORED or info.compress_type != zipfile.ZIP_STORED or (flags & 1):
        raise BadSource('UnityFS entry must be stored and unencrypted')
    pos = info.header_offset + 30
    name = pull(f, pos, name_len, os.fstat(f.fileno()).st_size)
    if name.decode('utf-8') != info.filename:
        raise BadSource('ZIP central/local entry mismatch')
    return pos + name_len + extra_len, info.file_size

def parse_unityfs(f, origin, size, wanted, max_node=256 * 1024 * 1024):
    if size < 70:
        raise BadSource('short bundle')
    prefix = pull(f, origin, min(4096, size), origin + size)
    p = 0
    def zstring():
        nonlocal p
        end = prefix.find(b'\0', p)
        if end < 0:
            raise BadSource('invalid header string')
        out = prefix[p:end].decode('ascii', 'strict')
        p = end + 1
        return out
    if zstring() != 'UnityFS':
        raise BadSource('not a UnityFS bundle')
    if p + 4 > len(prefix):
        raise BadSource('missing format version')
    version = struct.unpack_from('>I', prefix, p)[0]
    p += 4
    _unity_version, _revision = zstring(), zstring()
    if version < 6 or version > 7:
        raise BadSource('unsupported UnityFS format version')
    if p + 20 > len(prefix):
        raise BadSource('short header')
    bundle_size, compressed_size, plain_size, flags = struct.unpack_from('>QIII', prefix, p)
    p += 20
    if bundle_size != size or compressed_size <= 0 or compressed_size > 16 * 1024 * 1024:
        raise BadSource('wrong UnityFS size or oversized block info')
    if plain_size <= 0 or plain_size > 16 * 1024 * 1024:
        raise BadSource('oversized decompressed block info')
    info_at_end = bool(flags & 0x80)
    needs_padding = bool(flags & 0x200)
    if needs_padding:
        p = (p + 15) & ~15
    # UnityFS files in the wild can carry an aligned blocks-info region even
    # when the legacy padding flag is absent. Try the declared position first;
    # only fall back to the next 16-byte boundary after a decode failure. This
    # preserves strict failure behavior while handling the verified original
    # 2020.3 bundle whose info starts at offset 64 rather than header offset 52.
    info_offset = size - compressed_size if info_at_end else p
    info_offsets = [info_offset]
    if not info_at_end and not needs_padding:
        aligned = (p + 15) & ~15
        if aligned != p:
            info_offsets.append(aligned)
    packing = flags & 0x3f
    if packing == 0:
        decoded = pull(f, origin + info_offsets[0], compressed_size, origin + size)
        info_offset = info_offsets[0]
    elif packing in (2, 3):
        decode_error = None
        for candidate in info_offsets:
            try:
                raw_info = pull(f, origin + candidate, compressed_size, origin + size)
                decoded = lz4_block.decompress(raw_info, uncompressed_size=plain_size)
                info_offset = candidate
                break
            except Exception as e:
                decode_error = e
        else:
            raise BadSource('blocks info cannot be decoded: '+str(decode_error)) from decode_error
    else:
        raise BadSource('unsupported block-info compressor')
    if len(decoded) != plain_size:
        raise BadSource('block-info size mismatch')
    cursor = 16
    if len(decoded) < cursor + 4:
        raise BadSource('short blocks-info header')
    count = struct.unpack_from('>I', decoded, cursor)[0]
    cursor += 4
    if count > 100000 or count == 0 or cursor + count * 10 > len(decoded):
        raise BadSource('corrupt blocks table')
    blocks = []
    stream_at = 0
    data_at = (p if info_at_end else info_offset + compressed_size)
    if not info_at_end and needs_padding:
        data_at = (data_at + 15) & ~15
    for _ in range(count):
        plain_len, packed_len, block_flags = struct.unpack_from('>IIH', decoded, cursor)
        cursor += 10
        if not plain_len or plain_len > 512 * 1024 or not packed_len or packed_len > 512 * 1024:
            raise BadSource('invalid data block length')
        blocks.append((stream_at, plain_len, data_at, packed_len, block_flags & 0x3f))
        stream_at += plain_len
        data_at += packed_len
    if data_at > (size - compressed_size if info_at_end else size):
        raise BadSource('data blocks overlap end of bundle')
    if cursor + 4 > len(decoded):
        raise BadSource('short directory table')
    entries = struct.unpack_from('>I', decoded, cursor)[0]
    cursor += 4
    if entries > 100000:
        raise BadSource('corrupt directory count')
    matches = []
    for _ in range(entries):
        if cursor + 20 > len(decoded):
            raise BadSource('truncated directory entry')
        offset, length, _eflags = struct.unpack_from('>QQI', decoded, cursor)
        cursor += 20
        end = decoded.find(b'\0', cursor)
        if end < 0:
            raise BadSource('unterminated directory entry')
        name = decoded[cursor:end].decode('utf-8')
        cursor = end + 1
        if name.rsplit('/', 1)[-1] == wanted:
            matches.append((offset, length, name))
    if len(matches) != 1:
        raise BadSource('expected exactly one matching original node; got '+str(len(matches)))
    offset, length, name = matches[0]
    if not length or length > max_node or offset + length > stream_at:
        raise BadSource('target node is missing, oversized or beyond UnityFS blocks')
    return {'name': name, 'offset': offset, 'length': length, 'blocks': blocks,
            'block_count': count, 'directory_count': entries}

def extract(apk, out, *, expected_sha=ORIGINAL_APK_SHA256, target=TARGET_NODE,
            max_node=256 * 1024 * 1024):
    apk, out = Path(apk), Path(out)
    if apk.resolve() == out.resolve() or out.exists():
        raise BadSource('output must be new and distinct from input')
    actual = exact_sha(apk)
    if actual != expected_sha:
        raise BadSource('unexpected APK SHA-256 '+actual)
    with zipfile.ZipFile(apk) as z:
        info = z.getinfo(BUNDLE_ENTRY)
        with open(apk, 'rb') as source:
            origin, size = zip_stored_bounds(source, info)
            spec = parse_unityfs(source, origin, size, target, max_node=max_node)
            offset, remaining = spec['offset'], spec['length']
            fd, temp = tempfile.mkstemp(prefix='.unityfs-node-', dir=out.parent)
            try:
                with os.fdopen(fd, 'wb') as dest:
                    for uncompressed_at, length, packed_at, packed_size, codec in spec['blocks']:
                        if uncompressed_at + length <= offset or uncompressed_at >= offset + remaining:
                            continue
                        encoded = pull(source, origin + packed_at, packed_size, origin + size)
                        if codec == 0:
                            block = encoded
                        elif codec in (2, 3):
                            try:
                                block = lz4_block.decompress(encoded, uncompressed_size=length)
                            except Exception as e:
                                raise BadSource('required original block cannot be decoded at '+str(uncompressed_at)) from e
                        else:
                            raise BadSource('required block uses unknown codec')
                        if len(block) != length:
                            raise BadSource('required block length mismatch')
                        left = max(offset, uncompressed_at)
                        right = min(offset + remaining, uncompressed_at + length)
                        dest.write(block[left-uncompressed_at:right-uncompressed_at])
                if os.path.getsize(temp) != spec['length']:
                    raise BadSource('reconstructed node length mismatch')
                if out.exists():
                    raise BadSource('output appeared during extraction')
                os.link(temp, out)
            finally:
                os.unlink(temp)
    return {'apk_sha256': actual, 'asset_node': spec['name'],
            'node_bytes': spec['length'], 'node_sha256': exact_sha(out),
            'unityfs_blocks_total': spec['block_count'],
            'original_apk_unchanged': True,
            'rig_compatibility': 'NOT TESTED: this only extracts original bytes'}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original_apk', type=Path)
    p.add_argument('new_output', type=Path)
    p.add_argument('--max-node-mib',type=int,default=256)
    args=p.parse_args()
    try:
        result=extract(args.original_apk,args.new_output,max_node=args.max_node_mib * 1024 * 1024)
    except (OSError,BadSource,KeyError,zipfile.BadZipFile) as e:
        p.error(str(e))
    for k,v in result.items():
        print(f'{k}: {v}')

if __name__=='__main__':
    main()


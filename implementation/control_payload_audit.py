#!/usr/bin/env python3
"""Read-only payload comparison for a retained ordinary-speed control; not a signer or installer."""
import argparse
import hashlib
import hmac
import json
import os
import re
import stat
import struct
import sys
import zipfile
import zlib
from dataclasses import dataclass

CHUNK = 1024 * 1024
# A checksum identifies exact bytes, not runtime behavior or Android signing identity.
@dataclass(frozen=True)
class Profile:
    original: str
    original_bytes: int
    retained_count: int
    bundle: str
    bundle_bytes: int
    bundle_sha: str
    declared_crc: int
    actual_crc: int

OWNER = Profile(
    "96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209",
    1062994494, 162, "assets/bin/Data/data.unity3d", 958070689,
    "3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530",
    0xbdcc3e03, 0x57863c9a)
SIG = re.compile(r"([A-Z0-9_-]{1,8})\.(SF|RSA|DSA|EC)\Z")

class Unverified(Exception):
    pass

def require(condition, reason):
    if not condition:
        raise Unverified(reason)

def length(f):
    return f.seek(0, 2)

def digest(f):
    h = hashlib.sha256()
    for piece in iter(lambda: f.read(CHUNK), b""):
        h.update(piece)
    return h.hexdigest()

def file_digest(f):
    f.seek(0)
    return digest(f)

def bounded_directory(f, count):
    """Limit classic single-disk central directory allocation before ZipFile parses it."""
    size = length(f)
    require(size >= 22, "not_a_complete_zip")
    start = max(0, size - 65557)
    f.seek(start)
    tail = f.read()
    pos = tail.rfind(b"PK\x05\x06")
    require(0 <= pos <= len(tail)-22, "unsupported_zip_directory")
    _,disk,cdisk,one,total,n,off,comment = struct.unpack_from("<4s4H2IH",tail,pos)
    require(pos+22+comment == len(tail) and disk == cdisk == 0 and
            one == total and 0 < total <= count+24 and 0 < n <= 1024*1024 and
            off+n == start+pos, "unsupported_zip_directory")
    return total

def index(z, total):
    items = z.infolist()
    require(len(items) == total, "directory_count_conflict")
    rows = {}
    groups = {}
    for i in items:
        name = i.filename
        parts = name.rstrip("/").split("/")
        require(name == i.orig_filename and name not in rows and
                all(p not in ("", ".", "..") for p in parts) and
                "\\" not in name and all(ord(ch) >= 32 for ch in name),
                "ambiguous_or_duplicate_entry")
        require(not (i.flag_bits & (1|0x40)) and
                i.compress_type in (zipfile.ZIP_DEFLATED,zipfile.ZIP_STORED),
                "unsupported_zip_entry")
        rows[name] = i
        if not name.startswith("META-INF/") or name.count("/") != 1:
            continue
        match = SIG.fullmatch(name[9:])
        if match:
            base, ext = match.groups()
            groups.setdefault(base,{})[ext] = name
    # Conservative exclusions: only exact JAR manifest and paired signature records.
    # No META-INF/* wildcard, and no inference that a record name proves a signature.
    omit = {"META-INF/MANIFEST.MF"} & set(rows)
    for members in groups.values():
        if "SF" in members and len(members)>1:
            omit.update(members.values())
    return {k:v for k,v in rows.items() if k not in omit}

def base_result():
    return {"schema":"cf-normal-control-content-v1", "status":"UNVERIFIED",
            "all_retained_payloads_match":None, "storage_methods_match":None,
            "evidence_scope":"logical_archive_entries_only",
            "signature_verified":False, "installed_identity_verified":False,
            "gameplay_verified":False, "rollback_verified":False,
            "trial_authorized":False, "action":"none"}

def audit(original, candidate, profile=OWNER):
    """Streams from open read-only files. An UNVERIFIED result makes no assertion of inequality."""
    r = base_result()
    try:
        require(length(original) == profile.original_bytes, "wrong_original_size")
        require(hmac.compare_digest(file_digest(original), profile.original), "wrong_original_hash")
        r["original_sha256"] = profile.original
        cn = length(candidate)
        require(22 <= cn <= profile.original_bytes + 32*1024*1024, "candidate_size_outside_scope")
        r["comparison_file_sha256"] = file_digest(candidate)
        require(r["comparison_file_sha256"] != profile.original, "original_is_not_a_distinct_control")
        ns,nt = bounded_directory(original,profile.retained_count), bounded_directory(candidate,profile.retained_count)
        with zipfile.ZipFile(original) as za, zipfile.ZipFile(candidate) as zb:
            a,b = index(za,ns),index(zb,nt)
            require(len(a)==profile.retained_count, "original_entry_policy_mismatch")
            ref = a.get(profile.bundle)
            require(ref is not None and ref.file_size == ref.compress_size == profile.bundle_bytes and
                    ref.compress_type == zipfile.ZIP_STORED and ref.CRC == profile.declared_crc,
                    "original_bundle_metadata_mismatch")
            r["original_entries"] = len(a)
            r["comparison_entries"] = len(b)
            if a.keys() != b.keys():
                r.update(status="DIFFERENT",reason="retained_entry_names_differ",
                         all_retained_payloads_match=False,
                         missing_names=len(a.keys()-b.keys()), extra_names=len(b.keys()-a.keys()))
                return r
            # A count/name match is not a content check. Require identical lengths before streaming.
            if any(a[k].file_size != b[k].file_size for k in a):
                r.update(status="DIFFERENT",reason="retained_entry_size_differs",
                         all_retained_payloads_match=False)
                return r
            nmethod = sum(a[k].compress_type != b[k].compress_type for k in a)
            r["storage_methods_match"] = nmethod == 0
            r["storage_method_changes"] = nmethod
            checked = 0
            for name in sorted(a):
                if name == profile.bundle:
                    # The source's entire archive already matched its immutable fingerprint.
                    # Use the independently recorded logical bundle digest. NEVER disable ZIP CRC
                    # verification on the comparison file; never modify either input archive.
                    expected_hash = profile.bundle_sha
                else:
                    with za.open(a[name]) as one:
                        expected_hash = digest(one)
                with zb.open(b[name]) as other:
                    got = digest(other)   # ZipExtFile checks the comparison file CRC on complete read
                if not hmac.compare_digest(got,expected_hash):
                    r.update(status="DIFFERENT",reason="retained_payload_differs",
                             all_retained_payloads_match=False, verified_before_difference=checked)
                    return r
                if name == profile.bundle:
                    require(b[name].CRC == profile.actual_crc, "comparison_bundle_crc_not_canonical")
                checked += 1
            r.update(status="PAYLOADS_MATCH", reason="logical_payloads_match_only",
                     all_retained_payloads_match=True, entries_verified=checked,
                     original_bundle_reference="verified_original_hash_plus_archived_bundle_digest")
            return r
    except Unverified as e:
        r["reason"]=str(e)
    except (OSError, ValueError, RuntimeError, EOFError, NotImplementedError, zipfile.BadZipFile, zlib.error):
        r["reason"]="archive_unreadable_or_crc_failed"
    return r

def file_identity(f):
    s=os.fstat(f.fileno())
    return (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

def compare_paths(original_name, candidate_name, profile=OWNER):
    try:
        # O_NONBLOCK avoids waiting on named pipes even if a nonregular path was supplied;
        # no data is written and links to ordinary local files may be used in Termux.
        def open_ro(path):
            fd=os.open(path,os.O_RDONLY|getattr(os,"O_NONBLOCK",0)|getattr(os,"O_BINARY",0))
            return os.fdopen(fd,"rb")
        with open_ro(original_name) as a,open_ro(candidate_name) as b:
            before=file_identity(a),file_identity(b)
            require(all(stat.S_ISREG(s[2]) for s in before),"not_a_regular_file")
            require(before[0][:2]!=before[1][:2],"same_file")
            r=audit(a,b,profile)
            require((file_identity(a),file_identity(b)) == before, "inputs_changed_during_read")
            # Reject path replacement even if the old descriptor still points to an immutable file.
            for path, old in zip((original_name,candidate_name),before):
                s=os.stat(path)
                require((s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==old,
                        "inputs_changed_during_read")
            return r
    except Unverified as e:
        return dict(base_result(),reason=str(e))
    except (OSError,ValueError):
        return dict(base_result(),reason="inputs_unavailable")

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",help="the owner's exact retained original (read only)")
    p.add_argument("prospective_normal_control",help="one existing candidate control (read only)")
    args=p.parse_args(argv)
    r=compare_paths(args.original,args.prospective_normal_control)
    print(json.dumps(r,indent=2,sort_keys=True))
    # Even exit 0 grants no device/signature/rollback/gameplay approval.
    return 0 if (r["status"]=="PAYLOADS_MATCH" and r["storage_methods_match"]) else (1 if r["status"]=="DIFFERENT" else 2)

if __name__=="__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Read-only normal-control and optional installed identity QA. No install, signing or network."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys

# The sibling authored comparator is immutable and pinned.
AUDIT_SHA = "bb221f001953da93870b21a517bbc480c7109afe3dd340e05c71f0b68e61bfe6"
AUDIT_FILE = Path(__file__).with_name("control_payload_audit.py")
if hashlib.sha256(AUDIT_FILE.read_bytes()).hexdigest() != AUDIT_SHA:
    sys.exit("Pinned control comparison source mismatch")
import control_payload_audit as audit

SAFE_NAME = re.compile(r"cf-control[A-Za-z0-9._-]{0,100}\.apk\Z")
PKG = re.compile(r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+\Z")
VERSION = re.compile(r"[0-9]{1,20}\Z")
CERT = re.compile(r"(?m)^\s*Signer #([0-9]+) certificate SHA-256 digest:\s*([0-9A-Fa-f]{64})\s*$")
SCHEME = re.compile(r"(?m)^\s*Verified using v([1-4]) scheme(?: [^\n:]*)?: (true|false)\s*$")
BUDGET = 256

def regular_identity(path):
    s=path.stat()
    if not stat.S_ISREG(s.st_mode):
        raise OSError("not a regular file")
    return s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns

def stable_read_hash(path, maximum=None):
    try:
        before=regular_identity(path)
        if maximum is not None and before[2]>maximum:
            return None
        with path.open("rb") as f:
            fd=os.fstat(f.fileno())
            if (fd.st_dev,fd.st_ino,fd.st_size,fd.st_mtime_ns,fd.st_ctime_ns)!=before:
                return None
            h=audit.file_digest(f)
        return h if before==regular_identity(path) else None
    except (OSError,ValueError):
        return None

def discover(folder):
    rows=[]
    try:
        with os.scandir(folder) as it:
            for index,e in enumerate(it):
                if index>=BUDGET:
                    return {"status":"INVENTORY_LIMIT","prospectives":[]}
                if SAFE_NAME.fullmatch(e.name) and e.is_file(follow_symlinks=False):
                    rows.append(e.name)
        rows=sorted(rows)
        if len(rows)>12:
            return {"status":"TOO_MANY_PROSPECTIVES","prospectives":[]}
        return {"status":"COMPLETE","prospectives":rows}
    except (OSError,ValueError):
        return {"status":"UNAVAILABLE","prospectives":[]}

def run_local(argv,timeout=45):
    exe=shutil.which(argv[0])
    if not exe:
        return None
    try:
        p=subprocess.run([exe,*argv[1:]],stdin=subprocess.DEVNULL,capture_output=True,
                         text=True,encoding="utf-8",errors="replace",timeout=timeout,
                         env={**os.environ,"LC_ALL":"C","LANG":"C"},check=False)
        if len(p.stdout)+len(p.stderr)>2_000_000:
            return None
        return p.returncode,p.stdout,p.stderr
    except (OSError,ValueError,subprocess.TimeoutExpired):
        return None

def parse_aapt(result):
    if result is None or result[0]!=0:return None
    lines=[l for l in result[1].splitlines() if l.startswith("package: ")]
    if len(lines)!=1:return None
    n=re.findall(r"(?:^| )name='([^']+)'",lines[0])
    v=re.findall(r"(?:^| )versionCode='([^']+)'",lines[0])
    if len(n)==len(v)==1 and PKG.fullmatch(n[0]) and VERSION.fullmatch(v[0]):
        return {"package":n[0],"version_code":v[0]}
    return None

def pkg_info(path,runner=run_local):
    x=parse_aapt(runner(["aapt","dump","badging",str(path)]))
    if x:return x
    a=runner(["apkanalyzer","manifest","application-id",str(path)])
    v=runner(["apkanalyzer","manifest","version-code",str(path)])
    if a and v and a[0]==v[0]==0 and PKG.fullmatch(a[1].strip()) and VERSION.fullmatch(v[1].strip()):
        return {"package":a[1].strip(),"version_code":v[1].strip()}
    return None

def signer_info(path,runner=run_local):
    # Standard public certificate verification only (no signing, keys or passwords).
    result=runner(["apksigner","verify","--verbose","--print-certs",str(path)],180)
    if result is None:
        return {"status":"UNAVAILABLE"}
    if result[0]!=0:
        return {"status":"NOT_VERIFIED"}
    # Positive exit alone is insufficient. Reject explicit contradictions from either
    # stream and multi-range signing identities, which need a richer lineage contract.
    lines=[re.sub(r"\x1b\[[0-9;]*m","",z).strip() for z in (result[1]+"\n"+result[2]).splitlines()]
    if (any(re.match(r"(?i)^(DOES NOT VERIFY|ERROR:|Verification failed\b|Failed to verify\b)",z) for z in lines) or
            not any(z.lower()=="verifies" for z in lines)):
        return {"status":"NOT_VERIFIED_POSITIVE_REPORT"}
    if any(re.match(r"(?i)^Signer\s*\(minSdkVersion=",z) for z in lines):
        return {"status":"UNRECOGNIZED_SIGNER_LINEAGE"}
    counts=[];ids=set();digests=[];schemes={}
    for z in lines:
        m=re.fullmatch(r"Number of signers\s*:\s*(\d+)",z,re.I)
        if m:counts.append(int(m.group(1)))
        m=re.match(r"Signer\s*#\s*(\d+)\b",z,re.I)
        if m:ids.add(int(m.group(1)))
        m=re.fullmatch(r"Signer\s*#\s*(\d+)\s+certificate(?:\s*#\s*1)?\s+SHA[- ]?256"
                       r"(?:\s+(?:digest|fingerprint))?\s*:\s*(.+)",z,re.I)
        if m:
            value=m.group(2).strip()
            if re.fullmatch(r"[0-9a-fA-F]{64}",value):v=value.lower()
            elif re.fullmatch(r"(?:[0-9a-fA-F]{2}:){31}[0-9a-fA-F]{2}",value):v=value.replace(":","").lower()
            elif re.fullmatch(r"(?:[0-9a-fA-F]{2}[ \t]+){31}[0-9a-fA-F]{2}",value):v="".join(value.split()).lower()
            else:return {"status":"UNRECOGNIZED_SIGNER_OUTPUT"}
            digests.append((int(m.group(1)),v))
        m=re.fullmatch(r"Verified using v([0-9.]+) scheme\b.*:\s*(true|false)",z,re.I)
        if m:
            k,v=m.group(1),m.group(2).lower()
            if k not in ("1","2","3","3.1","4") or (k in schemes and schemes[k]!=v):
                return {"status":"UNRECOGNIZED_VERIFICATION_SCHEMES"}
            schemes[k]=v
    if (counts and set(counts)!={1}) or ids!={1} or len(set(digests))!=1 or any(i!=1 for i,_ in digests):
        # A valid old v1 verifier may omit the digest. This optional diagnostic
        # does not invoke JAR/keytool fallback: keep absence UNKNOWN, not failure.
        return {"status":"UNRECOGNIZED_SIGNER_OUTPUT"}
    if "true" not in schemes.values():
        return {"status":"UNRECOGNIZED_VERIFICATION_SCHEMES"}
    return {"status":"SDK_VERIFIED_SINGLE_RECOGNIZED_SIGNER",
            "verifier_output_profile":"positive-report-unambiguous-single-digest-v2",
            "cert_sha256":digests[0][1],"reported_schemes":schemes}

def pm_result(package,runner=run_local):
    if not package or not PKG.fullmatch(package):return {"status":"PACKAGE_UNKNOWN"}
    r=runner(["pm","path",package])
    if r is None:return {"status":"QUERY_UNAVAILABLE"}
    if r[0]!=0 or not r[1].strip():return {"status":"PACKAGE_NOT_VISIBLE_OR_QUERY_FAILED"}
    lines=r[1].splitlines()
    if not lines or len(lines)>40 or any(not l.startswith("package:") for l in lines):
        return {"status":"UNRECOGNIZED_PATH_OUTPUT"}
    if len(lines)!=1:return {"status":"MULTIPLE_APK_PATHS","apk_path_count":len(lines)}
    p=lines[0][8:]
    candidate=Path(p)
    # Don't read arbitrary paths from the output of a command. Known app installation area only.
    if (not p.startswith("/data/app/") or not p.endswith(".apk") or
            ".." in candidate.parts or str(candidate)!=p or any(ord(ch)<32 for ch in p)):
        return {"status":"UNSUPPORTED_INSTALLED_PATH","apk_path_count":1}
    return {"status":"ONE_REPORTED_PATH","apk_path_count":1,"path":candidate}

def probe(original, explicit=None, *, installed=False, signing=False, profile=audit.OWNER,
          runner=run_local, matcher=audit.compare_paths, hasher=stable_read_hash):
    r={"schema":"cf-local-baseline-preflight-v1","action":"none",
       "trial_authorized":False,"rollback_verified":False,"gameplay_verified":False,
       "original":{"status":"NOT_CHECKED"},"control":{"status":"NOT_SELECTED"},
       "installed":{"status":"NOT_REQUESTED"},"signing":{"status":"NOT_REQUESTED"}}
    inv=discover(original.parent);r["discovery"]=inv
    selected=explicit
    if selected is None and inv["status"]=="COMPLETE" and len(inv["prospectives"])==1:
        selected=original.parent/inv["prospectives"][0]
        r["control"]["selection"]="SOLE_NAMED_PROSPECTIVE_NOT_AUTHORITY"
    elif selected is None:
        r["control"]["status"]="NO_UNAMBIGUOUS_PROSPECTIVE"
    else:
        r["control"]["selection"]="EXPLICIT_LOCAL_FILE"
    # Refuse nonregular/changed paths, keep path and credentials out of stdout.
    oi=ci=None
    try:
        oi=regular_identity(original)
        if selected is not None:
            ci=regular_identity(selected)
            if ci[:2]==oi[:2]:
                r["control"]["status"]="SAME_FILE"
                selected=None
    except (OSError,ValueError):
        r["control"]["status"]="INPUT_UNAVAILABLE"
        selected=None
    payload=None
    if selected is not None:
        payload=matcher(original,selected,profile)
        r["control"]["payload"]=payload
        r["control"]["status"]=payload["status"]
        r["control"]["comparison_name"]=selected.name if SAFE_NAME.fullmatch(selected.name) else "(explicit nonstandard filename)"
    # Matcher authenticated the source if its explicit hash field is present.
    # Avoid hashing the gigabyte original twice; when no comparator could run, hash once.
    if oi is None or oi[2]!=profile.original_bytes:
        r["original"]["status"]="WRONG_SIZE_OR_UNREADABLE"
    elif payload and payload.get("original_sha256")==profile.original:
        r["original"]={"status":"EXACT_OWNER_ORIGINAL","sha256":profile.original}
    elif hasher(original,profile.original_bytes)==profile.original:
        r["original"]={"status":"EXACT_OWNER_ORIGINAL","sha256":profile.original}
    else:
        r["original"]["status"]="WRONG_HASH_OR_UNREADABLE"
    if r["original"]["status"]!="EXACT_OWNER_ORIGINAL":
        if installed:r["installed"]["status"]="ORIGINAL_IDENTITY_UNKNOWN"
        if signing:r["signing"]["status"]="ORIGINAL_IDENTITY_UNKNOWN"
        return r
    # Package derived from original, not from a guessed name or unrelated installed apps.
    base_info=pkg_info(original,runner) if (installed or signing) else None
    if installed or signing:
        r["original"]["package_metadata"]=base_info
    selected_ok=bool(payload and payload.get("all_retained_payloads_match") is True and payload.get("storage_methods_match") is True)
    if selected_ok and (installed or signing):
        control_info=pkg_info(selected,runner)
        r["control"]["package_metadata"]=control_info
        r["control"]["package_version_match"]=None if not (control_info and base_info) else control_info==base_info
    if signing:
        r["signing"]["status"]="CONTROL_CONTENT_NOT_CONFIRMED"
        if selected_ok:
            sc=signer_info(selected,runner)
            r["signing"]={"status":"CONTROL_CHECKED","control":sc,"installed_certificate_match":None}
    if installed:
        pr=pm_result(base_info["package"] if base_info else None,runner)
        p=pr.pop("path",None)
        r["installed"]=pr
        if p is not None:
            try:
                pi=regular_identity(p)
            except OSError:
                pi=None
            ih=hasher(p,profile.original_bytes+32*1024*1024) if pi else None
            if ih is None:
                r["installed"]["status"]="BASE_NOT_READABLE_OR_CHANGED"
            else:
                r["installed"].update(status="EXACT_SINGLE_BASE_CONTENT_HASH",base_sha256=ih,
                                      matches_original=ih==profile.original,
                                      matches_control=(ih==payload["comparison_file_sha256"]) if payload and payload.get("comparison_file_sha256") else None)
                if signing and selected_ok:
                    # Exact same file bytes inherit the ordinary SDK receipt. Otherwise inspect
                    # this one reported installed path read-only only if readable and stable.
                    sc=r["signing"].get("control",{})
                    if r["installed"]["matches_control"] is True:
                        ins=sc.copy()
                    else:
                        ins=signer_info(p,runner)
                        if regular_identity(p)!=pi:
                            ins={"status":"INSTALLED_FILE_CHANGED"}
                    r["signing"]["installed"]=ins
                    if sc.get("cert_sha256") and ins.get("cert_sha256"):
                        r["signing"]["installed_certificate_match"]=sc["cert_sha256"]==ins["cert_sha256"]
    # Final metadata checks protect all assessments against ordinary concurrent file replacement.
    # Re-check package path after installed read (without reporting absolute path).
    try:
        stale=regular_identity(original)!=oi or (selected is not None and regular_identity(selected)!=ci)
        if installed and p is not None:
            verify=pm_result(base_info["package"],runner)
            if verify.get("path")!=p or (pi is not None and regular_identity(p)!=pi):
                r["installed"]={"status":"PACKAGE_PATH_OR_FILE_CHANGED"}
                if signing:r["signing"]["installed_certificate_match"]=None;r["signing"].pop("installed",None)
    except OSError:
        stale=True
    if stale:
        return {"schema":r["schema"],"action":"none","status":"INPUT_CHANGED_OR_UNREADABLE",
                "trial_authorized":False,"rollback_verified":False,"gameplay_verified":False}
    return r

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",type=Path)
    p.add_argument("--control",type=Path,help="one existing prospective normal-speed control")
    p.add_argument("--installed",action="store_true",help="optional read of known package path and hash")
    p.add_argument("--signing",action="store_true",help="optional standard SDK signature checks")
    a=p.parse_args(argv)
    try:
        result=probe(a.original,a.control,installed=a.installed,signing=a.signing)
    except (OSError,ValueError,KeyError):
        result={"schema":"cf-local-baseline-preflight-v1","status":"UNVERIFIED",
                "action":"none","trial_authorized":False,"rollback_verified":False,"gameplay_verified":False}
    print(json.dumps(result,indent=2,sort_keys=True))
    # A report is not approval; code 0 means the diagnostic itself completed.
    return 0 if "status" not in result else 2
if __name__=="__main__":sys.exit(main())

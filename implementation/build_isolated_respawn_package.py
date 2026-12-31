#!/usr/bin/env python3
"""Future owner-local standalone timed-team-respawn package adapter.

The public build entry point is disabled until code-pinned loader, unwind and
observed rollback evidence exists. Never installs or writes the original. No
password capture, signature bypass, arbitrary manifest or runtime gate override.
"""
import argparse
import hashlib
import json
import os
import pathlib
import shutil
import struct
import subprocess
import sys
import tempfile
import types
import zipfile

PAGE=4096
NATIVE="lib/armeabi-v7a/libil2cpp.so"
ORIG_SHA="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
CAND_SHA="0f9a061f34d35e82873fce4e3a47c6d64137488c8864f964edce35fa8588f130"
PHASE_SHA="258166d57ae5f35f4dd4bfc3dbdf9d33885720730b6ee4675268fafc72090eeb"
SPAWN_SHA="7cf5a0a9e13c3874d43088305f3a1dcd15f44dff60746590746393841f7fbdf6"
PINS={
 "build_packaging_control.py":"a7c4747d92d5742103965a0cb71d6d8a71eea2542cfc8e47e38a822dff2d144c",
 "build_phase2_package.py":"a7610ffe1e97132b746cb5733b40aa5d23577c6d91f158869aab2489be205791",
 "transform_isolated_respawn.py":"3bb42fb9ef684eab36df048d70189b11e03185ff98f87b2201c805e04becf75a"
}
# Only a future independently reviewed source revision can fill this evidence.
# Do not use argv, environment variables, owner-provided JSON or synthetic pass
# results to switch either loader/unwind gate or create a rollback expectation.
LOADER_PIN=None
UNWIND_PIN=None
ROLLBACK_APK_SHA=None
ROLLBACK_CERT_SHA=None
ROLLBACK_OBSERVATION_PIN=None
INSTALLED_PACKAGE_ID=None
INSTALLED_APK_SHA=None
INSTALLED_OBSERVATION_PIN=None
class Refusal(ValueError):pass
def need(c,m):
    if not c:raise Refusal(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def is_hash(s):return isinstance(s,str) and len(s)==64 and all(x in "0123456789abcdef" for x in s)
def admission():
    gaps=[]
    if LOADER_PIN is None:gaps.append("actual Android loader evidence")
    if UNWIND_PIN is None:gaps.append("reviewed wrapper unwind evidence")
    if not is_hash(ROLLBACK_APK_SHA) or not is_hash(ROLLBACK_CERT_SHA) or ROLLBACK_OBSERVATION_PIN is None:
        gaps.append("exact normal-speed signed rollback and successful-device observation")
    if (not is_hash(INSTALLED_APK_SHA) or not isinstance(INSTALLED_PACKAGE_ID,str) or not INSTALLED_PACKAGE_ID or INSTALLED_OBSERVATION_PIN is None):
        gaps.append("current installed exact package identity and observation")
    return {"schema":"cf-isolated-respawn-local-package-admission-v1","variant":"ordinary-sa1-timed-respawn-only",
            "blocked":bool(gaps),"gaps":gaps,"loader_evidence_pin":LOADER_PIN,"unwind_evidence_pin":UNWIND_PIN,
            "rollback_observation_pin":ROLLBACK_OBSERVATION_PIN,"installed_observation_pin":INSTALLED_OBSERVATION_PIN,"android_install_verified":False,"install_action":"none"}
def enforce():
    state=admission()
    need(not state["blocked"],"Package build refused before I/O: "+"; ".join(state["gaps"]))
    return state
def fixed_module(path,digest,name):
    raw=path.read_bytes();need(sha(raw)==digest,"pinned authored source differs: "+path.name)
    mod=types.ModuleType(name);mod.__file__=str(path);sys.modules[name]=mod
    exec(compile(raw,str(path),"exec"),mod.__dict__)
    return mod
def load_tools(folder):
    names=list(PINS)
    c,p,t=[fixed_module(folder/name,PINS[name],"_fixed_"+name.removesuffix(".py")) for name in names]
    # The previous package module is imported solely for verified helper
    # functions. Its run/load_fixed_tools/transformer are never used here.
    return c,p,t
def file_digest(p,c):
    with p.open("rb") as f:return c.digest(f)
def stat_id(p):
    s=p.stat()
    return s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns
def content_record(b):return {"bytes":len(b),"sha256":sha(b)}
def inventory(z,c):
    rows=c.entries(z)
    need(rows and all(x.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED) for x in rows),"unsupported payload inventory")
    return rows
def methods(z,c):
    return {i.filename:i.compress_type for i in inventory(z,c)}
def original_snapshot(source,c,recovery,count):
    with zipfile.ZipFile(source,"r") as z:
        rows=inventory(z,c)
        need(len(rows)==count and sum(x.filename==NATIVE for x in rows)==1,"unexpected original entries")
        target=z.getinfo(NATIVE)
        need(target.compress_type==zipfile.ZIP_STORED,"native must be stored")
        if recovery is not None:
            b=z.getinfo(recovery[0]);need(b.CRC==recovery[1] and b.compress_type==zipfile.ZIP_STORED,"wrong pinned stale bundle metadata")
        snap=c.snapshot(z,recovery)
        met=methods(z,c)
    return snap,met
def rollback_payloads(rollback,c,original,original_methods):
    with zipfile.ZipFile(rollback,"r") as z:
        need(c.snapshot(z)==original and methods(z,c)==original_methods,"rollback payloads or compression differ from original")
    return True
def rebuild_zip(source,dest,c,recovery,original,original_methods,candidate):
    # Reusable internal writer: callers supply only a checked candidate from
    # host_candidate_image. Tests use small opaque non-game fixtures instead.
    expected=dict(original);expected[NATIVE]=content_record(candidate)
    need(expected[NATIVE]!=original[NATIVE],"replacement payload is not different")
    with zipfile.ZipFile(source,"r") as zi,zipfile.ZipFile(dest,"w") as zo:
        rows=inventory(zi,c)
        need(set(x.filename for x in rows)==set(original) and methods(zi,c)==original_methods,"source inventory changed")
        for i in rows:
            old=zipfile.ZipInfo(i.filename,i.date_time)
            old.compress_type=i.compress_type;old.external_attr=i.external_attr;old.internal_attr=i.internal_attr
            old.create_system=i.create_system;old.file_size=len(candidate) if i.filename==NATIVE else i.file_size
            if old.compress_type==zipfile.ZIP_STORED:
                alignment=PAGE if old.filename.startswith("lib/") and old.filename.endswith(".so") else 4
                enc="ascii" if old.filename.isascii() else "utf-8"
                off=zo.fp.tell()+30+len(old.filename.encode(enc));pad=(-off-4)%alignment
                old.extra=struct.pack("<HH",0xd935,pad)+b"\0"*pad
            with zo.open(old,"w") as out:
                rec=c.record(zi,i,recovery,None if i.filename==NATIVE else out)
                need(rec==original[i.filename],"source payload changed: "+i.filename)
                if i.filename==NATIVE:out.write(candidate)
    return expected
def verify_zip(archive,c,p,original,expected,original_methods,candidate,native_count=6):
    need(set(original)==set(expected) and [k for k in original if original[k]!=expected[k]]==[NATIVE],"not one isolated target")
    with zipfile.ZipFile(archive,"r") as z:
        need(c.snapshot(z)==expected and methods(z,c)==original_methods,"archive payload/metadata mismatch")
        need(z.read(NATIVE)==candidate,"native candidate readback differs")
    geometry=p.geometry(archive,c)
    need(geometry["all_stored_aligned"] and geometry["native_stored_count"]==native_count,"stored native alignment wrong")
    return geometry
def verified_signer(path,c,p):
    need(shutil.which("apksigner") and shutil.which("jarsigner") and shutil.which("keytool"),"ordinary Android/JAR signer verification tools unavailable")
    need(not path.with_suffix(path.suffix+".idsig").exists(),"unexpected detached signature")
    identity=stat_id(path)
    p.jarsigner_verify(path)
    with zipfile.ZipFile(path,"r") as z:p.ordinary_v1_layout(z,c)
    cert,kind=p.signer_fingerprint(path,c)
    need(is_hash(cert) and kind.startswith("apksigner_"),"positive Android v1 verification missing")
    need(p.keytool_leaf(path)==cert and stat_id(path)==identity,"APK signer certificate or file changed")
    return cert,kind
def verified_installed(c,p):
    # Local read-only PackageManager query. An inaccessible or split APK is
    # unverified, not permission to ignore the currently installed identity.
    need(shutil.which("pm") and isinstance(INSTALLED_PACKAGE_ID,str) and all(x.isalnum() or x in "._" for x in INSTALLED_PACKAGE_ID),"ordinary PackageManager identity query unavailable")
    cp=subprocess.run(["pm","path",INSTALLED_PACKAGE_ID],check=True,capture_output=True,text=True)
    lines=[x for x in cp.stdout.splitlines() if x]
    need(len(lines)==1 and lines[0].startswith("package:/"),"installed base identity missing or split")
    path=pathlib.Path(lines[0][8:]);need(path.is_file(),"installed base not readable")
    snapshot=stat_id(path)
    need(file_digest(path,c)==INSTALLED_APK_SHA,"installed base hash differs")
    fp,_=verified_signer(path,c,p)
    need(fp==ROLLBACK_CERT_SHA and stat_id(path)==snapshot,"installed signer or identity differs")
    return (str(path),snapshot,fp)
def signer_match(key,rollback,candidate=None):
    need(is_hash(key) and is_hash(rollback) and key==rollback,"rollback certificate and local key differ")
    if candidate is not None:need(is_hash(candidate) and candidate==rollback,"candidate certificate differs from rollback")
    return True
def own_key_fingerprint(keystore,alias):
    need(shutil.which("keytool") and keystore.is_file(),"existing owner local key missing")
    # Password prompt remains interactive on the owner's terminal. No capture.
    cp=subprocess.run(["keytool","-exportcert","-keystore",str(keystore),"-alias",alias],check=True,stdout=subprocess.PIPE)
    der=cp.stdout
    need(2<=len(der)<=65536 and der[0]==0x30,"local certificate DER unavailable")
    return sha(der)
def exact_native(t,raw,phase,spawn):
    candidate,proof=t.host_candidate_image(raw,phase,spawn)
    need(proof["schema"]=="cf-isolated-team-respawn-host-adapter-v1" and sha(raw)==proof["source_native_sha256"]==ORIG_SHA
         and len(candidate)==proof["host_image_bytes"]==16781312
         and sha(candidate)==proof["host_image_sha256"]==CAND_SHA
         and proof["phase_layout_manifest_sha256"]==PHASE_SHA and proof["spawn_manifest_sha256"]==SPAWN_SHA
         and proof["linked_entry_count"]==2 and proof["new_loads"]==1
         and proof["original_other_bytes_preserved"] is True and proof["original_other_phdr_preserved"] is True
         and proof["new_writable_map_added"] is False
         and proof["changed_original_field_ranges"]==[[28,32],[44,46],[5891784,5891788],[5891940,5891944]],"native adapter receipt differs")
    return candidate,proof
def prepare_paths(original,rollback,output,keystore):
    # Resolve source aliases; outputs must be brand-new without existing symlink.
    a,b,k=[p.resolve(strict=True) for p in (original,rollback,keystore)]
    o=output.absolute();receipt=o.with_suffix(o.suffix+".json")
    need(all(p.is_file() for p in (a,b,k)) and len({stat_id(p)[:2] for p in (a,b,k)})==3,"source rollback key must be distinct existing regular files")
    need(o.parent.is_dir() and o.resolve() not in (a,b,k) and receipt.resolve() not in (a,b,k)
         and not os.path.lexists(o) and not os.path.lexists(receipt),"output and receipt must be new distinct paths")
    return a,b,o,k,receipt
def run(original,rollback,output,keystore,alias,folder):
    # Intentionally first. No original read/hash, signer prompt, or temp output
    # while admission is unknown. No flag bypasses this gate.
    state=enforce()
    c,p,t=load_tools(folder)
    phase=(folder/"phase_layout_manifest.json").read_bytes();spawn=(folder/"spawn_manifest.json").read_bytes()
    need(sha(phase)==PHASE_SHA and sha(spawn)==SPAWN_SHA,"unrecognized exact source manifests")
    original,rollback,output,keystore,receipt=prepare_paths(original,rollback,output,keystore)
    fixed={f:stat_id(f) for f in (original,rollback,keystore)}
    recovery=c.checked_original(original)
    # A local receipt alone cannot establish prior successful installed gameplay.
    # This digest is pinned by the reviewed admission evidence in source.
    need(file_digest(rollback,c)==ROLLBACK_APK_SHA,"rollback APK differs from observed control")
    old,old_methods=original_snapshot(original,c,recovery,162)
    need(old[NATIVE]=={"bytes":16776768,"sha256":ORIG_SHA} and old[c.BUNDLE]["sha256"]==c.BUNDLE_SHA,"wrong original gameplay input")
    rollback_payloads(rollback,c,old,old_methods)
    control_fp,control_kind=verified_signer(rollback,c,p)
    need(control_fp==ROLLBACK_CERT_SHA,"rollback signer differs from admitted certificate")
    installed=verified_installed(c,p)
    key_fp=own_key_fingerprint(keystore,alias);signer_match(key_fp,control_fp,installed[2])
    need(all(stat_id(f)==v for f,v in fixed.items()),"original, key, or rollback changed")
    need(shutil.disk_usage(output.parent).free>=3*c.APK_SIZE+256*1024**2,"insufficient independent working and output space (~3.4 GB)")
    with zipfile.ZipFile(original,"r") as z:raw=z.read(NATIVE)
    candidate,proof=exact_native(t,raw,phase,spawn)
    created=[]
    try:
        with tempfile.TemporaryDirectory(prefix=".isolated-respawn-",dir=output.parent) as d:
            work=pathlib.Path(d);temp=work/"isolated-respawn.apk"
            expected=rebuild_zip(original,temp,c,recovery,old,old_methods,candidate)
            verify_zip(temp,c,p,old,expected,old_methods,candidate)
            c.sign_existing_key(temp,keystore,alias)
            # JAR signing may move stored entries; check payloads and signature
            # prior to separately verified alignment, then both again.
            with zipfile.ZipFile(temp,"r") as z:
                need(c.snapshot(z)==expected and methods(z,c)==old_methods and z.read(NATIVE)==candidate,"signing changed payload")
            signed_fp,_=verified_signer(temp,c,p);signer_match(key_fp,control_fp,signed_fp)
            aligned,g=p.signed_alignment(temp,work,c)
            geometry=verify_zip(aligned,c,p,old,expected,old_methods,candidate)
            after_fp,scheme=verified_signer(aligned,c,p);signer_match(key_fp,control_fp,after_fp)
            c.checked_original(original)
            need(file_digest(rollback,c)==ROLLBACK_APK_SHA and all(stat_id(f)==v for f,v in fixed.items()),"original, rollback, or key changed")
            need(verified_installed(c,p)==installed,"installed identity changed")
            checked=stat_id(aligned);out_sha=file_digest(aligned,c);need(stat_id(aligned)==checked,"signed output changed")
            with output.open("xb") as out:
                f=os.fstat(out.fileno());created.append((output,f.st_dev,f.st_ino))
                with aligned.open("rb") as inp:shutil.copyfileobj(inp,out,c.CHUNK)
                out.flush();os.fsync(out.fileno())
            need(stat_id(aligned)==checked and file_digest(output,c)==out_sha,"final output hash mismatch")
            note={"schema":"cf-local-isolated-respawn-package-v1","variant":"ordinary-sa1-timed-respawn-only",
                  "original_apk_sha256":c.APK_SHA,"rollback_apk_sha256":ROLLBACK_APK_SHA,
                  "rollback_full_payload_equivalence":True,"rollback_certificate_sha256":control_fp,
                  "rollback_observation_pin":ROLLBACK_OBSERVATION_PIN,"installed_package_id":INSTALLED_PACKAGE_ID,
                  "installed_base_sha256":INSTALLED_APK_SHA,"installed_observation_pin":INSTALLED_OBSERVATION_PIN,
                  "installed_certificate_sha256":installed[2],"owner_key_certificate_sha256":key_fp,
                  "output_apk_sha256":out_sha,"output_certificate_sha256":after_fp,"signer_certificate_match":True,
                  "apksigner_check":scheme,"jar_signature_verified":True,"all_non_target_payloads_preserved":True,
                  "native_candidate_before_after_signing_alignment_verified":True,"non_signature_payload_count":len(expected),
                  "unchanged_non_target_payload_count":len(expected)-1,"stored_zip_geometry":{**g,**geometry},
                  "native_receipt":proof,"original_and_rollback_rechecked":True,"loader_evidence_pin":LOADER_PIN,
                  "unwind_evidence_pin":UNWIND_PIN,"actual_candidate_android_install_verified":False,
                  "actual_gameplay_verified":False,"install_action":"none"}
            with receipt.open("x") as f:
                s=os.fstat(f.fileno());created.append((receipt,s.st_dev,s.st_ino))
                json.dump(note,f,indent=2,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
            return note
    except BaseException:
        for f,dev,ino in reversed(created):
            try:
                s=f.lstat()
                if (s.st_dev,s.st_ino)==(dev,ino):f.unlink()
            except FileNotFoundError:pass
        raise
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--status",action="store_true")
    ap.add_argument("--original",type=pathlib.Path);ap.add_argument("--rollback",type=pathlib.Path);ap.add_argument("--output",type=pathlib.Path)
    ap.add_argument("--keystore",type=pathlib.Path,default=pathlib.Path.home()/"cfmobileoffline-control-20261231.keystore")
    ap.add_argument("--alias",default="cfmobileoffline-control")
    a=ap.parse_args()
    if a.status:print(json.dumps(admission(),indent=2,sort_keys=True));return
    enforce()
    need(a.original is not None and a.rollback is not None and a.output is not None,"original, rollback and new output are all mandatory")
    print(json.dumps(run(a.original,a.rollback,a.output,a.keystore,a.alias,pathlib.Path(__file__).resolve().parent),indent=2,sort_keys=True))
if __name__=="__main__":
    try:main()
    except (OSError,ValueError,KeyError,struct.error,zipfile.BadZipFile,subprocess.CalledProcessError) as e:sys.exit(str(e))

#!/usr/bin/env python3
"""Owner-local exact-build temporary stationary TDM test package. No install."""
import argparse
import base64
import binascii
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import struct
import subprocess
import sys
import tempfile
import types
import zipfile

PAGE=4096
NATIVE="lib/armeabi-v7a/libil2cpp.so"
NATIVE_SHA="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
NATIVE_SIZE=16776768
CANDIDATE_SIZE=16785408
CONTROL_TOOL_SHA="a7c4747d92d5742103965a0cb71d6d8a71eea2542cfc8e47e38a822dff2d144c"
# Immutable reviewed temporary stationary diagnostic source and exact native recipe.
TRANSFORMER_SHA="2f2f0d45176d9b7649fd0ed522d8906980f5004f25780e4889f3da88b532c53f"
MANIFEST_SHA="9a37c5dbec50a27b52218ddaaf32a438a71a71e8e4af69407e287690c268150c"
APPROVED_ENTRIES=(
    (13731760,"22c3e6c6f5e09b8b8b48fdf71daf6556605838fea4a72c1e4d22c9678e4e848e","c3d8535edabcb7451a6169f59ffc6df6b5e316b4226c42ad8f03f9ed907d4f61"),
    (13731864,"f5f360698e44cfa4fe91b6d2eb149c97880caa174e95f01cfadc3cb6757eacdb","8bbc0e80a37d4fbcb1db530c97c59de90a4597f0e9900aaee5962af637dcc3ad"),
    (13732088,"da478fbe6ef1c3c5ce48b315bd92125d3340a4955af7107279116ad1208e0f6d","77399f9a92ba00a9b009059bad4498cf9f90c69fca467dca04c4a8db986a28c6"),
    (13734192,"6c5dfa9033baa3c0bff862233b209d46c490162ecc23c49ace94076a1ed31ba1","ce569fdad0cb5100b843458eea7ca19fc5b5592554db8c2994063b7f5b3b5094"),
)
APPROVED_WRAPPERS=(
    (17306112,152,"dfca38151178acfdb95183dbb70fb8bf48b9becf26a64aeff9c48866628f4560"),
    (17306624,412,"cb3608f57b601b00e2192a5bf6e102e065b7399f2f691cd785bdbd15e6387f78"),
    (17307136,380,"ca58dafba70a4011753997a49b5efc805612026e7bae45639f2a36d9dc797593"),
    (17307648,516,"40dd685f2baa9cb2fa27dc46dc5e1f2b4d2ca4a814b6ea295cffa242a5a907ba"),
)
STATIONARY_TAG="CFTeamNoMove"
STATIONARY_MARKER="entry-stationary-v1"
STATIONARY_SCHEMA="phase2-stationary-diagnostic-elf-v1"
STATIONARY_FLAG="temporary_stationary_diagnostic"
STATIONARY_SCOPE="strict_sa1_living_ordinary_3_or_6_only_to_zero"
STATIONARY_COMPONENTS=("observer","death_gate","stale_guard","stationary_guard")
TRANSFORMER_FILE="transform_stationary_elf.py"
MANIFEST_FILE="manifest.json"
COMPONENT_FIELDS=("name","entry","entry_original_sha256","entry_branch_sha256",
                  "slot_offset","slot_rva","payload_len","payload_sha256","external_branches","entry_link")
VARIANT_NAME="team-stationary-test-v01"
RX=(1,16777216,17305600,17305600,4096,4096,5,4096)
RW=(1,16781312,17321984,17321984,4096,4096,6,4096)
ELF_HEADER="<16sHHIIIIIHHHHHH"


def need(condition,reason):
    if not condition: raise ValueError(reason)


def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()


def up(a,p=PAGE):
    return ((a+p-1)//p)*p


def verified_module(path,expected,name):
    source=path.read_bytes()
    need(digest_bytes(source)==expected,"Pinned authored tool SHA mismatch")
    mod=types.ModuleType(name)
    mod.__file__=str(path)
    sys.modules[name]=mod
    exec(compile(source,str(path),"exec"),mod.__dict__)
    return mod


@dataclass(frozen=True)
class Policy:
    before_sha:str
    original_size:int
    candidate_size:int
    entries:tuple
    rx:tuple
    rw:tuple
    wrappers:tuple
    manifest_sha:str
    marker:str
    tag:str
    components:tuple


def load_fixed_tools():
    here=Path(__file__).resolve().parent
    need(TRANSFORMER_SHA is not None and MANIFEST_SHA is not None
         and len(APPROVED_ENTRIES)==len(APPROVED_WRAPPERS)==4 and STATIONARY_TAG and STATIONARY_MARKER,
         "Stationary diagnostic recipe not finalized")
    c=verified_module(here/"build_packaging_control.py",CONTROL_TOOL_SHA,"_fixed_packaging_control")
    raw=(here/MANIFEST_FILE).read_bytes()
    need(digest_bytes(raw)==MANIFEST_SHA,"Stationary diagnostic manifest SHA mismatch")
    spec=json.loads(raw)
    need((spec["native_size"],spec["native_sha256"])==(NATIVE_SIZE,NATIVE_SHA),
         "Stationary diagnostic source identity mismatch")
    components=tuple({field:row[field] for field in COMPONENT_FIELDS} for row in spec["patches"])
    need(tuple(row["name"] for row in components)==STATIONARY_COMPONENTS
         and tuple(sorted((row["entry"],row["entry_original_sha256"],row["entry_branch_sha256"]) for row in components))==APPROVED_ENTRIES
         and tuple(sorted((row["slot_rva"],row["payload_len"],row["payload_sha256"]) for row in components))==APPROVED_WRAPPERS
         and (spec["tag"],spec["message"])==(STATIONARY_TAG,STATIONARY_MARKER)
         and tuple(row["entry_link"] for row in components)==(False,False,False,True)
         and all(row["slot_offset"]==row["slot_rva"]-RX[2] for row in components),
         "Stationary diagnostic manifest component identities differ")
    x=verified_module(here/TRANSFORMER_FILE,TRANSFORMER_SHA,"_fixed_stationary_transformer")
    p=Policy(NATIVE_SHA,NATIVE_SIZE,CANDIDATE_SIZE,APPROVED_ENTRIES,RX,RW,
             APPROVED_WRAPPERS,MANIFEST_SHA,STATIONARY_MARKER,STATIONARY_TAG,components)
    return c,x,p


def phdrs(data,count):
    need(len(data)>=52,"Truncated native ELF")
    e=struct.unpack_from(ELF_HEADER,data)
    need(e[0][:7]==b"\x7fELF\x01\x01\x01" and e[1:4]==(3,40,1)
         and e[8:11]==(52,32,count),"Unexpected ARM32 ELF header")
    off=e[5]
    need(off>=52 and off%4==0 and off+32*count<=len(data),"Truncated program header table")
    rows=[struct.unpack_from("<8I",data,off+i*32) for i in range(count)]
    prior=0
    for t,o,v,pa,fs,ms,f,a in rows:
        need(o+fs<=len(data) and v+ms<=2**32,"ELF header range overflow")
        if t==1:
            need(fs<=ms and ms>0 and f in (4,5,6) and a>=PAGE and a&(a-1)==0
                 and o%a==v%a and v//PAGE*PAGE>=prior,"Unsafe or overlapping ELF LOAD")
            prior=up(v+ms)
    return off,rows


def independent_native(original,candidate,p):
    need(type(original) is bytes and type(candidate) is bytes,"Native transform must return bytes")
    need(len(original)==p.original_size and digest_bytes(original)==p.before_sha,
         "Native source identity mismatch")
    need(len(candidate)==p.candidate_size and len(candidate)>len(original),"Unexpected candidate extent")
    need(len(p.entries)==4 and len(set(x[0] for x in p.entries))==4
         and list(p.entries)==sorted(p.entries),"Expected four distinct ordered reviewed entry transfers")
    ranges=[(28,32),(44,46)]+[(offset,offset+4) for offset,_,_ in p.entries]
    prior=0
    for left,right in ranges:
        need(prior<=left<right<=len(original),"Approved prefix range invalid")
        need(original[prior:left]==candidate[prior:left],"Unexpected original-prefix modification")
        need(original[left:right]!=candidate[left:right],"Expected original-prefix field unchanged")
        prior=right
    need(original[prior:]==candidate[prior:len(original)],"Unexpected original-prefix tail change")
    for offset,before,after in p.entries:
        need(offset%4==0 and digest_bytes(original[offset:offset+4])==before
             and digest_bytes(candidate[offset:offset+4])==after,"Entry transfer identity mismatch")
    old_off,old=phdrs(original,8)
    new_off,new=phdrs(candidate,10)
    need(old_off==52 and new_off==p.rx[1] and old[0][0]==6 and old[1:]==new[1:8],
         "Old program headers changed")
    need(new[0]==(6,new_off,p.rx[2],p.rx[2],320,320,4,4)
         and new[8]==p.rx and new[9]==p.rw,"New PHDR/RX/RW geometry mismatch")
    rx,rw=p.rx,p.rw
    need(rx[1]==up(len(original)) and rx[2]>=up(max(r[2]+r[5] for r in old if r[0]==1))
         and rx[6:]==(5,PAGE) and rw[6:]==(6,PAGE)
         and rx[1]+rx[4]==rw[1] and rw[1]+rw[4]==len(candidate)
         and rx[4]==rx[5]==rw[4]==rw[5]==PAGE
         and rx[2]+PAGE<=rw[2],"Appended file/VM placement invalid")
    need(not any(candidate[len(original):rx[1]]) and not any(candidate[rw[1]:]),
         "Unexpected nonzero padding or state")
    need(len(p.wrappers)==4 and list(p.wrappers)==sorted(p.wrappers),"Expected four isolated wrapper slots")
    prev=rx[1]+320
    for rva,length,sha in p.wrappers:
        offset=rx[1]+rva-rx[2]
        need(length>0 and rva%4==0 and prev<=offset and offset+length<=rw[1],
             "Wrapper slots overlap or escape appended RX")
        need(not any(candidate[prev:offset]) and digest_bytes(candidate[offset:offset+length])==sha,
             "Wrapper or RX padding identity mismatch")
        prev=offset+length
    need(not any(candidate[prev:rw[1]]),"Unexpected appended RX tail")
    return digest_bytes(candidate)


def inspect_candidate(original,candidate,tool,p):
    expected=independent_native(original,candidate,p)
    proof=tool.verify_native(original,candidate)
    need(proof["native_sha256"]==p.before_sha and proof["candidate_sha256"]==expected
         and proof["candidate_bytes"]==p.candidate_size
         and proof["append_bytes"]==p.candidate_size-p.original_size
         and proof["manifest_sha256"]==p.manifest_sha,
         "Transformer receipt identity mismatch")
    spans=[{"offset":28,"length":4},{"offset":44,"length":2}]+[
        {"offset":offset,"length":4} for offset,_,_ in p.entries]
    changed=sum(sum(u!=v for u,v in zip(original[z["offset"]:z["offset"]+z["length"]],
                                      candidate[z["offset"]:z["offset"]+z["length"]])) for z in spans)
    actual_spans=proof["approved_prefix_spans"]
    need(isinstance(actual_spans,list) and len(actual_spans)==len(spans)
         and sorted(actual_spans,key=lambda z:z["offset"])==spans and proof["prefix_changed_bytes"]==changed,
         "Transformer diff receipt disagrees with independent prefix comparison")
    # The exact component and marker receipt must agree with the pinned manifest.
    require_stationary_proof(proof,p)
    for field in ("original_prefix_elsewhere_identical","old_BSS_RELRO_GOT_EXIDX_unchanged",
                  "mapped_relocated_phdr","separate_RX_RW_no_RWX","original_log_import_verified"):
        need(proof[field] is True,"Transformer proof missing: "+field)
    for field in ("new_unwind_coverage","actual_Android_loader_verified","gameplay_verified","apk_built"):
        need(proof[field] is False,"Transformer scope mismatch: "+field)
    need(proof["install_action"]=="none","Transformer scope mismatch")
    return expected,proof


def require_stationary_proof(proof,p):
    need(proof["schema"]==STATIONARY_SCHEMA
         and proof["experimental_behavior_guards"] is True and proof["debug_only"] is True
         and proof[STATIONARY_FLAG] is True and proof["stationary_speed_scope"]==STATIONARY_SCOPE,
         "Stationary test must explicitly identify temporary movement change")
    rows=proof["components"]
    need(isinstance(rows,list) and tuple({field:row[field] for field in COMPONENT_FIELDS}
         for row in rows)==p.components and (proof["tag"],proof["message"])==(p.tag,p.marker),
         "Stationary marker or component proof differs")


def variant_rebuild(src,dst,recovery,c,tool,p,entry_count=162):
    with zipfile.ZipFile(src,"r") as zi, zipfile.ZipFile(dst,"w") as zo:
        rows=c.entries(zi)
        need(len(rows)==entry_count and sum(i.filename==NATIVE for i in rows)==1,"Unexpected original entry inventory")
        b=zi.getinfo(recovery[0])
        need(b.CRC==recovery[1] and b.compress_type==zipfile.ZIP_STORED,"Unexpected bundle metadata")
        old_native=zi.getinfo(NATIVE)
        need(old_native.file_size==p.original_size and old_native.compress_type==zipfile.ZIP_STORED,
             "Unexpected native member metadata")
        original=zi.read(old_native)
        need(digest_bytes(original)==p.before_sha,"Unexpected original native digest")
        candidate=tool.build_native(original)
        new_sha,proof=inspect_candidate(original,candidate,tool,p)
        original_manifest={}
        expected={}
        methods={}
        for old in rows:
            new=zipfile.ZipInfo(old.filename,old.date_time)
            new.compress_type=old.compress_type
            new.external_attr=old.external_attr
            new.internal_attr=old.internal_attr
            new.create_system=old.create_system
            target=old.filename==NATIVE
            new.file_size=len(candidate) if target else old.file_size
            if new.compress_type==zipfile.ZIP_STORED:
                align=PAGE if new.filename.startswith("lib/") and new.filename.endswith(".so") else 4
                encoding="ascii" if new.filename.isascii() else "utf-8"
                off=zo.fp.tell()+30+len(new.filename.encode(encoding))
                pad=(-off-4)%align
                new.extra=struct.pack("<HH",0xd935,pad)+b"\0"*pad
            with zo.open(new,"w") as out:
                if target:
                    original_manifest[old.filename]={"bytes":len(original),"sha256":p.before_sha}
                    out.write(candidate)
                    expected[old.filename]={"bytes":len(candidate),"sha256":new_sha}
                else:
                    original_manifest[old.filename]=c.record(zi,old,recovery,out)
                    expected[old.filename]=original_manifest[old.filename]
            methods[old.filename]=old.compress_type
    need(original_manifest[recovery[0]]["sha256"]==recovery[3],"Bundle hash mismatch")
    need(set(original_manifest)==set(expected) and
         [k for k in original_manifest if original_manifest[k]!=expected[k]]==[NATIVE],
         "Not exactly one expected modified native member")
    return original_manifest,expected,methods,original,candidate,proof


def verify_variant(archive,original_manifest,expected,methods,original,candidate,c,tool,p):
    with zipfile.ZipFile(archive,"r") as z:
        current=c.snapshot(z)
        need(current==expected,"Variant payload manifest mismatch")
        need({i.filename:i.compress_type for i in c.entries(z)}==methods,"Unexpected compression method change")
        need([k for k in original_manifest if original_manifest[k]!=current[k]]==[NATIVE],
             "Not exactly one modified native member")
        checked=z.read(NATIVE)
    need(checked==candidate,"Candidate byte-for-byte readback mismatch")
    new_sha,proof=inspect_candidate(original,checked,tool,p)
    need(new_sha==expected[NATIVE]["sha256"],"Unexpected candidate digest")
    return proof


def geometry(archive,c):
    rows=[]
    with zipfile.ZipFile(archive,"r") as z:
        all_rows=z.infolist()
        offsets=sorted(i.header_offset for i in all_rows)
        need(len(offsets)==len(set(offsets)),"Duplicate ZIP local entry offsets")
        for i in c.entries(z):
            z.fp.seek(i.header_offset)
            h=z.fp.read(30)
            need(len(h)==30 and h[:4]==b"PK\x03\x04","Invalid ZIP local header")
            fl,method=struct.unpack_from("<HH",h,6)
            crc,cs,us,nl,el=struct.unpack_from("<IIIHH",h,14)
            encoding="utf-8" if fl&0x800 else "cp437"
            name=i.filename.encode(encoding)
            need(fl==i.flag_bits and method==i.compress_type and z.fp.read(nl)==name,
                 "ZIP local metadata differs")
            need(fl&8 or (crc,cs,us)==(i.CRC,i.compress_size,i.file_size),
                 "ZIP local data identity mismatch")
            pos=i.header_offset+30+nl+el
            j=offsets.index(i.header_offset)
            limit=offsets[j+1] if j+1<len(offsets) else z.start_dir
            need(pos+i.compress_size<=limit,"ZIP native/payload extent overlaps")
            if method==zipfile.ZIP_STORED:
                need(i.file_size==i.compress_size,"ZIP stored size differs")
                native=i.filename.startswith("lib/") and i.filename.endswith(".so")
                align=PAGE if native else 4
                rows.append((i.filename,pos%align,align))
    return {"all_stored_aligned":all(not mod for _,mod,_ in rows),
            "native_stored_count":sum(align==PAGE for _,_,align in rows),
            "misaligned_count":sum(bool(mod) for _,mod,_ in rows)}


def jarsigner_verify(path):
    r=subprocess.run(["jarsigner","-J-Duser.language=en","-J-Duser.country=US","-verify","-verbose",str(path)],
                     capture_output=True,text=True,check=True)
    output=(r.stdout+r.stderr).lower()
    need("jar verified." in output and "unsigned entries" not in output,
         "Ordinary JAR signature not verified or unsigned payloads reported")


def signer_lines(text):
    return [re.sub(r"\x1b\[[0-9;]*m","",line).strip() for line in text.splitlines()]


def normalized_sha256(value):
    value=value.strip()
    if re.fullmatch(r"[0-9a-fA-F]{64}",value):
        return value.lower()
    if re.fullmatch(r"(?:[0-9a-fA-F]{2}:){31}[0-9a-fA-F]{2}",value):
        return value.replace(":","").lower()
    if re.fullmatch(r"(?:[0-9a-fA-F]{2}[ \t]+){31}[0-9a-fA-F]{2}",value):
        return "".join(value.split()).lower()
    raise ValueError("Malformed verified signer certificate SHA-256")


def parse_apksigner_report(stdout,stderr):
    lines=signer_lines(stdout+"\n"+stderr)
    need(not any(re.match(r"(?i)^(DOES NOT VERIFY|ERROR:|Verification failed\b|Failed to verify\b)",line)
                 for line in lines),"APK SDK verifier reported failure")
    need(any(line.lower()=="verifies" for line in lines),"APK SDK verifier returned no positive Verifies report")
    schemes={}
    for line in lines:
        m=re.fullmatch(r"Verified using v([0-9.]+) scheme\b.*:\s*(true|false)",line,re.I)
        if m:
            key,value=m.group(1),m.group(2).lower()
            need(key not in schemes or schemes[key]==value,"Conflicting APK signature-scheme reports")
            schemes[key]=value
    need(schemes.get("1")=="true","APK SDK verifier did not positively verify JAR/v1")
    need(not any(key!="1" and value=="true" for key,value in schemes.items()),
         "Unexpected non-v1 verified signing scheme")
    counts=[]
    signer_ids=set()
    digests=[]
    for line in lines:
        m=re.fullmatch(r"Number of signers\s*:\s*(\d+)",line,re.I)
        if m:counts.append(int(m.group(1)))
        m=re.match(r"Signer\s*#\s*(\d+)\b",line,re.I)
        if m:signer_ids.add(int(m.group(1)))
        need(not re.match(r"Signer\s*\(minSdkVersion=",line,re.I),
             "Unexpected signing lineage / multiple SDK signer ranges")
        m=re.fullmatch(r"Signer\s*#\s*(\d+)\s+certificate(?:\s*#\s*1)?\s+SHA[- ]?256"
                       r"(?:\s+(?:digest|fingerprint))?\s*:\s*(.+)",line,re.I)
        if m:digests.append((int(m.group(1)),normalized_sha256(m.group(2))))
    need(not counts or set(counts)=={1},"Expected exactly one verified SDK signer")
    need(not signer_ids or signer_ids=={1},"Unexpected multiple or non-original SDK signer labels")
    need(bool(counts or signer_ids),"SDK signer cardinality unavailable")
    unique=set(digests)
    need(len(unique)<=1 and all(i==1 for i,_ in unique),"Conflicting SDK signer certificate fingerprints")
    if unique:
        return next(iter(unique))[1]
    # A positive verified v1 report with explicit single-signer count can use
    # the independently verified JAR leaf DER when display digest is absent.
    need(counts and set(counts)=={1},"SDK signer certificate identity unavailable")
    return None


def parse_keytool_leaf_pem(stdout,stderr):
    lines=signer_lines(stdout+"\n"+stderr)
    need(not any(re.match(r"(?i)^(keytool error:|error:|not a signed jar|exception\b)",line)
                 for line in lines),"Keytool reported signer certificate failure")
    signers=[(i,int(m.group(1))) for i,line in enumerate(lines)
             if (m:=re.fullmatch(r"Signer\s*#\s*(\d+)\s*:",line,re.I))]
    need(len(signers)==1 and signers[0][1]==1,"Expected exactly one JAR signer certificate chain")
    certs=[(i,int(m.group(1))) for i,line in enumerate(lines)
           if (m:=re.fullmatch(r"Certificate\s*#\s*(\d+)\s*:",line,re.I))]
    need(bool(certs) and certs[0][1]==1 and all(i>signers[0][0] and n==j+1 for j,(i,n) in enumerate(certs)),
         "Missing or ambiguous JAR leaf certificate")
    leaf=lines[certs[0][0]+1:certs[1][0] if len(certs)>1 else len(lines)]
    begin=[i for i,line in enumerate(leaf) if line=="-----BEGIN CERTIFICATE-----"]
    end=[i for i,line in enumerate(leaf) if line=="-----END CERTIFICATE-----"]
    need(len(begin)==len(end)==1 and begin[0]<end[0],"Keytool leaf certificate PEM unavailable")
    try:
        der=base64.b64decode("".join(leaf[begin[0]+1:end[0]]),validate=True)
    except (binascii.Error,ValueError):
        raise ValueError("Invalid keytool leaf certificate PEM")
    need(2<=len(der)<=65536 and der[0]==0x30,"Invalid DER leaf certificate")
    n=der[1]
    if n&128:
        length_bytes=n&127
        need(1<=length_bytes<=4 and len(der)>=2+length_bytes and der[2]!=0,"Invalid DER leaf length")
        content_len=int.from_bytes(der[2:2+length_bytes],"big");header_len=2+length_bytes
        need(content_len>=128,"Noncanonical DER length")
    else:
        content_len=n;header_len=2
    need(header_len+content_len==len(der),"Incomplete DER leaf certificate")
    return digest_bytes(der)


def keytool_leaf(path):
    r=subprocess.run(["keytool","-J-Duser.language=en","-J-Duser.country=US","-printcert","-rfc","-jarfile",str(path)],
                     check=True,capture_output=True,text=True)
    return parse_keytool_leaf_pem(r.stdout,r.stderr)


def signer_fingerprint(path,c=None):
    # Caller has independently verified full ordinary JAR signature and payloads.
    if shutil.which("apksigner"):
        r=subprocess.run(["apksigner","verify","--verbose","--print-certs",str(path)],
                         check=True,capture_output=True,text=True)
        sdk_fp=parse_apksigner_report(r.stdout,r.stderr)
        if shutil.which("keytool"):
            jar_fp=keytool_leaf(path)
            if sdk_fp is not None:
                need(sdk_fp==jar_fp,"SDK and JAR leaf certificate identities disagree")
                return sdk_fp,"apksigner_verified_keytool_certificate_match"
            need(c is not None and not path.with_suffix(path.suffix+".idsig").exists(),
                 "Cannot establish plain v1-only signer certificate identity")
            with zipfile.ZipFile(path,"r") as z:ordinary_v1_layout(z,c)
            return jar_fp,"apksigner_v1_verified_keytool_certificate"
        need(sdk_fp is not None,"No SDK certificate digest or independent keytool certificate")
        return sdk_fp,"apksigner_verified"
    if shutil.which("keytool"):
        return keytool_leaf(path),"jar_verified_keytool_certificate"
    raise ValueError("No ordinary signer certificate identity tool available")


def ordinary_v1_layout(z,c):
    """Require a plain ZIP32 JAR with no unknown data/signing block."""
    entries=sorted(z.infolist(),key=lambda i:i.header_offset)
    names=[i.filename for i in entries]
    need(entries and len(names)==len(set(names)) and entries[0].header_offset==0,
         "Unsupported JAR layout or duplicate entries")
    signatures=[i.filename.upper() for i in entries if c.signature(i.filename)]
    need("META-INF/MANIFEST.MF" in signatures and
         any(n.endswith(".SF") for n in signatures) and
         any(n.endswith((".RSA",".DSA",".EC")) for n in signatures),"Missing ordinary JAR signature records")
    if z.start_dir>=16:
        z.fp.seek(z.start_dir-16)
        need(z.fp.read(16)!=b"APK Sig Block 42","Modern APK signing block: ordinary alignment refused")
    for j,i in enumerate(entries):
        need(not i.flag_bits&1 and i.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED),
             "Unsupported signed JAR compression or encryption")
        z.fp.seek(i.header_offset)
        header=z.fp.read(30)
        need(len(header)==30 and header[:4]==b"PK\x03\x04","Invalid signed JAR local header")
        flags,method=struct.unpack_from("<HH",header,6)
        crc,cs,us,nl,el=struct.unpack_from("<IIIHH",header,14)
        name=i.filename.encode("utf-8" if flags&0x800 else "cp437")
        need(flags==i.flag_bits and method==i.compress_type and z.fp.read(nl)==name,
             "JAR local/central metadata differs")
        end=i.header_offset+30+nl+el+i.compress_size
        limit=entries[j+1].header_offset if j+1<len(entries) else z.start_dir
        gap=limit-end
        if flags&8:
            need(gap in (12,16) and all(x in (0,y) for x,y in zip((crc,cs,us),(i.CRC,i.compress_size,i.file_size))),
                 "Unknown archive gap or data-descriptor geometry")
            z.fp.seek(end);desc=z.fp.read(gap)
            if gap==16:
                need(desc[:4]==b"PK\x07\x08","Unknown data-descriptor signature")
                desc=desc[4:]
            need(len(desc)==12 and struct.unpack("<III",desc)==(i.CRC,i.compress_size,i.file_size),
                 "Invalid JAR data descriptor")
        else:
            need(gap==0 and (crc,cs,us)==(i.CRC,i.compress_size,i.file_size),
                 "Unknown extra bytes / signing block or local sizes differ")
    z.fp.seek(0,2);total=z.fp.tell()
    tail_len=min(total,65557)
    z.fp.seek(total-tail_len);tail=z.fp.read(tail_len)
    pos=tail.rfind(b"PK\x05\x06")
    need(pos>=0 and len(tail)-pos>=22,"Missing standard ZIP end record")
    sig,disk,cd_disk,disk_count,count,cdsize,cdoff,clen=struct.unpack_from("<4s4H2IH",tail,pos)
    need(disk==cd_disk==0 and disk_count==count==len(entries)
         and z.start_dir==cdoff and cdoff+cdsize==total-tail_len+pos
         and pos+22+clen==len(tail),"Unknown ZIP64, trailer or central directory layout")
    return entries


def ordinary_v1_realign(src,dst,c):
    # Called only after signing and ordinary JAR verify of our own fresh APK.
    # Payload bytes including manifest/.SF/certificate records are *identical*.
    with zipfile.ZipFile(src,"r") as zi,zipfile.ZipFile(dst,"w") as zo:
        entries=ordinary_v1_layout(zi,c)
        expected={}
        zo.comment=zi.comment
        for old in entries:
            new=zipfile.ZipInfo(old.filename,old.date_time)
            new.compress_type=old.compress_type
            new.external_attr=old.external_attr
            new.internal_attr=old.internal_attr
            new.create_system=old.create_system
            new.file_size=old.file_size
            new.comment=old.comment
            if new.compress_type==zipfile.ZIP_STORED:
                align=PAGE if new.filename.startswith("lib/") and new.filename.endswith(".so") else 4
                encoding="ascii" if new.filename.isascii() else "utf-8"
                off=zo.fp.tell()+30+len(new.filename.encode(encoding))
                pad=(-off-4)%align
                new.extra=struct.pack("<HH",0xd935,pad)+b"\0"*pad
            with zo.open(new,"w") as out:
                expected[old.filename]=c.record(zi,old,None,out)
    with zipfile.ZipFile(dst,"r") as z:
        rows=ordinary_v1_layout(z,c)
        actual={i.filename:c.record(z,i) for i in rows}
    need(actual==expected,"Signed-entry payload or signature record changed during alignment")
    g=geometry(dst,c)
    need(g["all_stored_aligned"],"Ordinary aligned ZIP geometry failed")


def signed_alignment(path,work,c):
    g=geometry(path,c)
    aligner=shutil.which("zipalign")
    official="unavailable"
    fallback_used=False
    if aligner:
        args=[aligner,"-c","-P","4","4",str(path)]
        check=subprocess.run(args,capture_output=True,text=True).returncode==0
        if not g["all_stored_aligned"] or not check:
            aligned=work/"ordinary-aligned.apk"
            subprocess.run([aligner,"-P","4","4",str(path),str(aligned)],check=True)
            path=aligned
            g=geometry(path,c)
        subprocess.run([aligner,"-c","-P","4","4",str(path)],check=True,capture_output=True)
        official="verified"
    elif not g["all_stored_aligned"]:
        need(not path.with_suffix(path.suffix+".idsig").exists(),"Detached signing sidecar: alignment refused")
        jarsigner_verify(path)
        aligned=work/"ordinary-v1-aligned.apk"
        need(not os.path.lexists(aligned),"Alignment output already exists")
        ordinary_v1_realign(path,aligned,c)
        jarsigner_verify(aligned)
        path=aligned
        g=geometry(path,c)
        fallback_used=True
    need(g["all_stored_aligned"] and g["native_stored_count"]==6,
         "Signed stored-entry alignment failed; no compatible ordinary alignment result")
    g["zipalign_check"]=official
    g["ordinary_v1_repack_alignment"]=fallback_used
    return path,g


def control_fingerprint(control,c,p):
    with zipfile.ZipFile(control,"r") as z:
        need(len(c.entries(z))==162 and z.getinfo(NATIVE).file_size==p.original_size
             and digest_bytes(z.read(NATIVE))==p.before_sha,"Comparator is not same original native")
    jarsigner_verify(control)
    fp,status=signer_fingerprint(control,c)
    need(fp is not None,"Existing control certificate comparison unavailable")
    return fp,status


def local_signer_preflight(original,c):
    """Small disposable signature-format check; never a playable/install step."""
    need(shutil.which("jarsigner") and shutil.which("keytool"),
         "Existing ordinary jarsigner and keytool are required for local signer preflight")
    # APK verifier needs binary AndroidManifest min-SDK metadata. Read only
    # this supplied local entry, not assets/code, to test a non-game fixture.
    with zipfile.ZipFile(original,"r") as z:
        c.entries(z)
        info=z.getinfo("AndroidManifest.xml")
        need(0<info.file_size<=2*1024**2,"Unsupported local manifest size for signer preflight")
        manifest=z.read(info)
    disposable_password=secrets.token_hex(16) # synthetic key ONLY, never owner's password.
    with tempfile.TemporaryDirectory(prefix="cf-disposable-signer-check-") as td:
        work=Path(td);key=work/"disposable.p12";fixture=work/"SIGNING-TEST-ONLY.apk"
        with zipfile.ZipFile(fixture,"w",compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr("AndroidManifest.xml",manifest)
            z.writestr("assets/signing-check-fixture.txt",b"Non-game synthetic signing fixture. Never install.")
        subprocess.run(["keytool","-genkeypair","-alias","fixture","-keyalg","RSA","-keysize","2048",
                        "-validity","2","-storetype","PKCS12","-dname","CN=Disposable CF signer-output test",
                        "-keystore",str(key),"-storepass",disposable_password,"-keypass",disposable_password],
                       check=True,capture_output=True,text=True)
        subprocess.run(["jarsigner","-sigalg","SHA256withRSA","-digestalg","SHA-256","-keystore",str(key),
                        "-storepass",disposable_password,"-keypass",disposable_password,str(fixture),"fixture"],
                       check=True,capture_output=True,text=True)
        jarsigner_verify(fixture)
        fp,status=signer_fingerprint(fixture,c)
        need(fp is not None,"Disposable signer preflight found no verified certificate identity")
    print("Signing-tool compatibility preflight passed; disposable fixture deleted.",file=sys.stderr)
    return status


def stat_id(path):
    s=path.stat()
    return s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns


def run(original,output,keystore,alias,control=None):
    c,tool,p=load_fixed_tools()
    original,output=original.resolve(),output.absolute()
    receipt=output.with_suffix(output.suffix+".json")
    need(original!=output.resolve() and not os.path.lexists(output) and not os.path.lexists(receipt),
         "Output and receipt must be new, distinct files")
    need(output.parent.is_dir() and keystore.is_file() and shutil.which("jarsigner"),
         "Existing output directory, signing key and jarsigner required")
    if control is not None:
        control=control.resolve()
        need(control!=original and control!=output.resolve() and control!=receipt.resolve(),
             "Comparator must be a distinct existing control")
    if control is not None:
        control_before=stat_id(control)
        control_fp,control_verification=control_fingerprint(control,c,p)
    else:
        control_fp,control_verification=None,"not_provided"
    source_before=stat_id(original)
    recovery=c.checked_original(original)
    need(shutil.disk_usage(output.parent).free>=2*c.APK_SIZE+256*1024**2,
         "Require about 2.4 GB extra free space beside original")
    signer_preflight="existing_control_verified" if control is not None else local_signer_preflight(original,c)
    owned=[]
    try:
        with tempfile.TemporaryDirectory(prefix=".cf-stationary-test-",dir=output.parent) as tmp:
            work=Path(tmp);packed=work/"team-stationary-test.apk"
            old,expected,methods,orig_data,new_data,_=variant_rebuild(original,packed,recovery,c,tool,p)
            before_proof=verify_variant(packed,old,expected,methods,orig_data,new_data,c,tool,p)
            g=geometry(packed,c)
            need(g["all_stored_aligned"] and g["native_stored_count"]==6,"Unsigned ZIP geometry mismatch")
            c.sign_existing_key(packed,keystore,alias)
            # Independently verify all payloads immediately after signer, and again after optional zipalign.
            post_sign_proof=verify_variant(packed,old,expected,methods,orig_data,new_data,c,tool,p)
            signed_before_alignment=packed
            signed_identity=stat_id(packed)
            packed,g=signed_alignment(packed,work,c)
            if packed==signed_before_alignment:
                need(stat_id(packed)==signed_identity,"Signed APK changed during read-only alignment verification")
            # SDK/ordinary alignment only rewrites to a distinct temporary file.
            # Avoid a duplicate gigabyte reread on the unchanged aligned signed archive.
            after_proof=post_sign_proof if packed==signed_before_alignment else verify_variant(
                packed,old,expected,methods,orig_data,new_data,c,tool,p)
            need(before_proof["candidate_sha256"]==after_proof["candidate_sha256"],"Native verifier disagreement")
            checked_identity=stat_id(packed)
            jarsigner_verify(packed)
            fp,sig_status=signer_fingerprint(packed,c)
            need(stat_id(packed)==checked_identity,"Signed APK changed during certificate verification")
            if control_fp is not None:
                need(fp==control_fp and stat_id(control)==control_before,"Control signer/source changed or differs")
            if packed!=signed_before_alignment:
                signed_before_alignment.unlink()  # owned temporary only, after complete verification
            c.checked_original(original)
            need(stat_id(original)==source_before,"Original file identity changed")
            with packed.open("rb") as r: result_sha=c.digest(r)
            need(stat_id(packed)==checked_identity,"Signed APK changed after verified payload readback")
            with output.open("xb") as f:
                st=os.fstat(f.fileno());owned.append((output,st.st_dev,st.st_ino))
                with packed.open("rb") as r: shutil.copyfileobj(r,f,c.CHUNK)
                f.flush();os.fsync(f.fileno())
            with output.open("rb") as r: need(c.digest(r)==result_sha,"Final APK readback mismatch")
            note={"experiment":"Temporary team-respawn voluntary movement-zero diagnostic","variant":VARIANT_NAME,
                  "input_apk_sha256":c.APK_SHA,
                  "output_apk_sha256":result_sha,"native_source_sha256":p.before_sha,
                  "native_candidate_sha256":after_proof["candidate_sha256"],
                  "native_candidate_bytes":p.candidate_size,"append_bytes":after_proof["append_bytes"],
                  "stationary_manifest_sha256":p.manifest_sha,
                  "approved_gameplay_entry_transfers":[offset for offset,_,_ in p.entries],
                  "stationary_wrapper_sha256":[sha for _,_,sha in p.wrappers],
                  "expected_observer_tag":p.tag,"expected_observer_marker":p.marker,"observer_marker_runtime_seen":False,
                  "non_signature_payload_count":len(expected),"unchanged_non_target_payloads":len(expected)-1,
                  "preserved_non_target_payloads_before_and_after_signing":True,
                  "candidate_readback_verified_before_and_after_signing":True,"original_sha_rechecked":True,
                  "stationary_native_diff_verified":True,"local_JAR_signed_package_verified":True,
                  "known_stale_bundle_crc_normalized_after_payload_hash_check":True,
                  "stored_zip_geometry":g,"jar_signature_verified":True,"apk_signer_check":sig_status,
                  "signer_compatibility_preflight":signer_preflight,
                  "signer_certificate_sha256":fp,"control_certificate_match":True if control_fp else None,
                  "control_certificate_check":control_verification,"control_full_payload_equivalence_verified":False,
                  "debug_only":True,"new_unwind_coverage_verified":False,
                  "android_install_verified":False,"actual_android_loader_verified":False,
                  "gameplay_change_intended":True,
                  "intended_gameplay_changes":["Team-respawn: permit a confirmed defeated bot's existing movement-stop path on an otherwise-skipped controller callback",
                                               "Team-respawn: suppress stale targetless firing request under reviewed conditions while retaining independently due reloads",
                                               "Temporary test only: set living ordinary TDM voluntary roam/aim movement speed to zero for reviewed speed values; preserve offmesh speed, unknown states and other modes"],
                  "temporary_voluntary_movement_zero_test":True,"stationary_speed_scope":STATIONARY_SCOPE,
                  "actual_gameplay_verified":False,"guard_runtime_result":"not_tested","install_action":"none"}
            with receipt.open("x") as f:
                st=os.fstat(f.fileno());owned.append((receipt,st.st_dev,st.st_ino))
                json.dump(note,f,indent=2);f.write("\n")
            return note
    except BaseException:
        for path,dev,ino in reversed(owned):
            try:
                s=path.lstat()
                if (s.st_dev,s.st_ino)==(dev,ino): path.unlink()
            except FileNotFoundError: pass
        raise


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("original",type=Path)
    ap.add_argument("output",type=Path)
    ap.add_argument("--keystore",type=Path,default=Path.home()/"cfmobileoffline-control-20261231.keystore")
    ap.add_argument("--alias",default="cfmobileoffline-control")
    ap.add_argument("--control",type=Path)
    args=ap.parse_args()
    try:
        print(json.dumps(run(args.original,args.output,args.keystore,args.alias,args.control),indent=2))
    except (OSError,ValueError,KeyError,struct.error,zipfile.BadZipFile,subprocess.CalledProcessError) as exc:
        sys.exit("Stationary diagnostic package refused: "+str(exc))


if __name__=="__main__":
    main()

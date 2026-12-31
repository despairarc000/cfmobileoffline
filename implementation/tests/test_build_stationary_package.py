"""Synthetic ZIP/ELF only. No protected payloads, signing keys or actual game input."""
import hashlib
import base64
import subprocess
import io
from pathlib import Path
import struct
import sys
import types
import unittest
from unittest import mock
import warnings
import zipfile
import zlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import build_stationary_package as a
import build_packaging_control as c

def h(x):return hashlib.sha256(x).hexdigest()
WRAPPERS=((0x4200,b"fictional marker"),(0x4400,b"fictional death fixture"),(0x4600,b"fictional action fixture"),(0x4800,b"fictional stationary fixture"))
# Actual stationary hook is before the existing stale hook by file offset,
# but after it by RX component slot. Exercise independent sorted prefix proof.
WORDS=((0x400,b"OLD!",b"NEW!"),(0x500,b"OLD2",b"NEW2"),(0x700,b"OLD3",b"NEW3"),(0x600,b"OLD4",b"NEW4"))
def native_fixture():
    b=bytearray(0x1e40)
    struct.pack_into(a.ELF_HEADER,b,0,b"\x7fELF\x01\x01\x01"+b"\0"*9,3,40,1,0,52,0,0,52,32,8,0,0,0)
    rows=[(6,52,52,52,256,256,4,4),(1,0,0,0,0x1000,0x1000,5,4096),
          (1,0x1000,0x2000,0x2000,0x600,0x1000,6,4096),
          (2,0x1100,0x2100,0x2100,80,80,6,4),
          (4,0x180,0x180,0x180,4,4,4,4),
          (0x6474e551,0,0,0,0,0,6,16),
          (0x70000001,0x200,0x200,0x200,24,24,4,4),
          (0x6474e552,0x1000,0x2000,0x2000,0x100,0x100,6,16)]
    for i,row in enumerate(rows):struct.pack_into("<8I",b,52+i*32,*row)
    for offset,old,_ in WORDS:b[offset:offset+4]=old
    return bytes(b)
BEFORE=native_fixture()
RX=(1,0x2000,0x4000,0x4000,4096,4096,5,4096)
RW=(1,0x3000,0x6000,0x6000,4096,4096,6,4096)
COMPONENTS=tuple({"name":role,"entry":off,"entry_original_sha256":h(old),"entry_branch_sha256":h(new),
                  "slot_offset":rva-RX[2],"slot_rva":rva,"payload_len":len(data),
                  "payload_sha256":h(data),"external_branches":[],"entry_link":role=="stationary_guard"}
                 for role,(off,old,new),(rva,data) in zip(a.STATIONARY_COMPONENTS,WORDS,WRAPPERS))
P=a.Policy(h(BEFORE),len(BEFORE),0x4000,tuple(sorted((off,h(old),h(new)) for off,old,new in WORDS)),
           RX,RW,tuple((rva,len(data),h(data)) for rva,data in WRAPPERS),"a"*64,
           "fictional-stationary-marker","fictional-stationary-tag",COMPONENTS)
def candidate(b=BEFORE,p=P):
    result=bytearray(b+b"\0"*(p.candidate_size-len(b)))
    struct.pack_into("<I",result,28,p.rx[1])
    struct.pack_into("<H",result,44,10)
    for offset,_,new in WORDS:result[offset:offset+4]=new
    off,rows=a.phdrs(b,8)
    rows[0]=(6,p.rx[1],p.rx[2],p.rx[2],320,320,4,4)
    rows += [p.rx,p.rw]
    for i,row in enumerate(rows):struct.pack_into("<8I",result,p.rx[1]+i*32,*row)
    for rva,data in WRAPPERS:
        code=p.rx[1]+rva-p.rx[2]
        result[code:code+len(data)]=data
    return bytes(result)
AFTER=candidate()
def proof(b,x,p=P):
    spans=[{"offset":28,"length":4},{"offset":44,"length":2}]+[{"offset":row["entry"],"length":4} for row in p.components]
    changed=sum(sum(u!=v for u,v in zip(b[s["offset"]:s["offset"]+s["length"]],
                                x[s["offset"]:s["offset"]+s["length"]])) for s in spans)
    return {"native_sha256":h(b),"candidate_sha256":h(x),"candidate_bytes":len(x),
            "approved_prefix_spans":spans,"prefix_changed_bytes":changed,
            "append_bytes":len(x)-len(b),"wrapper_sha256":[sha for _,_,sha in p.wrappers],
            "manifest_sha256":p.manifest_sha,"message":p.marker,"tag":p.tag,
            "schema":a.STATIONARY_SCHEMA,"experimental_behavior_guards":True,a.STATIONARY_FLAG:True,"stationary_speed_scope":a.STATIONARY_SCOPE,"components":list(p.components),
            "original_prefix_elsewhere_identical":True,"old_BSS_RELRO_GOT_EXIDX_unchanged":True,
            "mapped_relocated_phdr":True,"separate_RX_RW_no_RWX":True,"original_log_import_verified":True,
            "debug_only":True,"new_unwind_coverage":False,"actual_Android_loader_verified":False,
            "gameplay_verified":False,"apk_built":False,"install_action":"none"}
TOOL=types.SimpleNamespace(build_native=candidate,verify_native=proof)
BUNDLE=b"fictional unchanged bundle"*10
REC=(c.BUNDLE,c.OLD_CRC,zlib.crc32(BUNDLE),h(BUNDLE))
KEPT={a.NATIVE:BEFORE,c.BUNDLE:BUNDLE,"AndroidManifest.xml":b"fictional",
      "lib/armeabi-v7a/other.so":b"not a real library","META-INF/NOTICE.txt":b"unchanged"}
def zip_fixture(stale=True,entries=KEPT):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w") as z:
        for name,body in {**entries,"META-INF/OLD.SF":b"placeholder"}.items():
            z.writestr(name,body,compress_type=zipfile.ZIP_STORED if name in (c.BUNDLE,a.NATIVE,"lib/armeabi-v7a/other.so") else zipfile.ZIP_DEFLATED)
    if stale:
        with zipfile.ZipFile(buf) as z:
            local=z.getinfo(c.BUNDLE).header_offset;cd=z.start_dir
        b=bytearray(buf.getvalue())
        struct.pack_into("<I",b,local+14,c.OLD_CRC)
        while b[cd:cd+4]==b"PK\x01\x02":
            nl,el,cl=struct.unpack_from("<HHH",b,cd+28)
            if b[cd+46:cd+46+nl]==c.BUNDLE.encode():
                struct.pack_into("<I",b,cd+16,c.OLD_CRC);break
            cd+=46+nl+el+cl
        buf=io.BytesIO(b)
    return buf
def rebuild(src=None,tool=TOOL):
    out=io.BytesIO()
    src=src if src is not None else zip_fixture()
    values=a.variant_rebuild(src,out,REC,c,tool,P,len(KEPT))
    return out,values
def verify(out,values,tool=TOOL):
    old,new,methods,b,x,_=values
    return a.verify_variant(out,old,new,methods,b,x,c,tool,P)
def change(b,idx,val=None):
    data=bytearray(b);data[idx]=data[idx]^1 if val is None else val;return bytes(data)

class NativeTests(unittest.TestCase):
    def test_independent_expected_four_entries_and_append(self):
        self.assertEqual(a.independent_native(BEFORE,AFTER,P),h(AFTER))
        self.assertEqual(a.inspect_candidate(BEFORE,AFTER,TOOL,P)[0],h(AFTER))
    def test_wrong_source_refused(self):
        with self.assertRaises(ValueError):a.independent_native(change(BEFORE,400),AFTER,P)
    def test_wrong_candidate_size(self):
        with self.assertRaises(ValueError):a.independent_native(BEFORE,AFTER[:-1],P)
    def test_unrelated_original_prefix_byte_refused(self):
        with self.assertRaises(ValueError):a.independent_native(BEFORE,change(AFTER,0x780),P)
    def test_old_unwind_table_change_refused(self):
        with self.assertRaises(ValueError):a.independent_native(BEFORE,change(AFTER,0x200),P)
    def test_entry_word_mismatch_refused(self):
        for offset,_,_ in P.entries:
            with self.assertRaises(ValueError):a.independent_native(BEFORE,change(AFTER,offset+1),P)
    def test_original_program_header_change_refused(self):
        with self.assertRaises(ValueError):a.independent_native(BEFORE,change(AFTER,RX[1]+32+20),P)
    def test_rwx_refused(self):
        with self.assertRaises(ValueError):a.independent_native(BEFORE,change(AFTER,RX[1]+8*32+24,7),P)
    def test_rw_overlap_refused(self):
        b=bytearray(AFTER);struct.pack_into("<I",b,RX[1]+9*32+8,RX[2])
        with self.assertRaises(ValueError):a.independent_native(BEFORE,bytes(b),P)
    def test_ro_gaps_refused(self):
        for offset in (len(BEFORE),RX[1]+350,RW[1]-1,RW[1]):
            with self.assertRaises(ValueError):a.independent_native(BEFORE,change(AFTER,offset),P)
    def test_wrapper_change_refused(self):
        for rva,_,_ in P.wrappers:
            with self.assertRaises(ValueError):a.independent_native(BEFORE,change(AFTER,RX[1]+rva-RX[2]),P)
    def test_single_missing_guard_refused(self):
        for offset,old,_ in WORDS:
            x=bytearray(AFTER);x[offset:offset+4]=old
            with self.assertRaises(ValueError):a.independent_native(BEFORE,bytes(x),P)
    def test_nonzero_between_new_rx_slots_refused(self):
        for slot in (RX[1]+0x300,RX[1]+0x500,RX[1]+0x700,RX[1]+0x900):
            with self.assertRaises(ValueError):a.independent_native(BEFORE,change(AFTER,slot),P)
    def test_temporary_stationary_marker_and_scope_must_be_exact(self):
        for field,value in (("experimental_behavior_guards",False),(a.STATIONARY_FLAG,False),("stationary_speed_scope","other scope"),("message","old marker"),
                            ("components",[P.components[0]]),("schema","diagnostic-only"),("tag","old tag")):
            tool=types.SimpleNamespace(verify_native=lambda b,x:{**proof(b,x),field:value})
            with self.assertRaises(ValueError):a.inspect_candidate(BEFORE,AFTER,tool,P)
    def test_transformer_receipt_must_be_debug_only(self):
        for field,value in (("debug_only",False),("actual_Android_loader_verified",True),
                            ("new_unwind_coverage",True),("native_sha256","0"*64),("candidate_sha256","0"*64),
                            ("original_log_import_verified",False),("install_action","install"),
                            ("approved_prefix_spans",[]),("prefix_changed_bytes",0)):
            tool=types.SimpleNamespace(verify_native=lambda b,x:{**proof(b,x),field:value})
            with self.assertRaises(ValueError):a.inspect_candidate(BEFORE,AFTER,tool,P)

class ZipTests(unittest.TestCase):
    def test_only_one_native_changed_and_original_unchanged(self):
        src=zip_fixture();saved=src.getvalue()
        out,values=rebuild(src)
        self.assertEqual(src.getvalue(),saved)
        old,new,methods,b,x,_=values
        self.assertEqual([k for k in old if old[k]!=new[k]],[a.NATIVE])
        self.assertEqual(new[a.NATIVE]["bytes"],len(AFTER))
        self.assertEqual(verify(out,values)["candidate_sha256"],h(AFTER))
        with zipfile.ZipFile(out) as z:
            self.assertEqual(z.read(a.NATIVE),AFTER)
            self.assertEqual(z.read(c.BUNDLE),BUNDLE)
            self.assertEqual(z.testzip(),None)
    def test_zip_stored_native_and_other_payload_alignment(self):
        out,_=rebuild()
        self.assertEqual(a.geometry(out,c),{"all_stored_aligned":True,"native_stored_count":2,"misaligned_count":0})
    def test_non_signature_meta_inf_kept(self):
        out,_=rebuild()
        with zipfile.ZipFile(out) as z:
            self.assertEqual(z.read("META-INF/NOTICE.txt"),b"unchanged")
            self.assertNotIn("META-INF/OLD.SF",z.namelist())
    def test_unexpected_crc_refused(self):
        with self.assertRaises(ValueError):rebuild(zip_fixture(stale=False))
    def test_duplicate_native_refused(self):
        src=zip_fixture()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with zipfile.ZipFile(src,"a") as z:z.writestr(a.NATIVE,BEFORE)
        with self.assertRaises(ValueError):rebuild(src)
    def test_unexpected_non_target_inventory_refused(self):
        with self.assertRaises(ValueError):rebuild(zip_fixture(entries={**KEPT,"extra":b"x"}))
    def test_new_signing_metadata_allowed_but_not_claimed_signed(self):
        out,values=rebuild()
        with zipfile.ZipFile(out,"a") as z:z.writestr("META-INF/LOCAL.SF",b"fake signature metadata")
        self.assertEqual(verify(out,values)["candidate_sha256"],h(AFTER))
    def test_after_signing_extra_unrelated_member_refused(self):
        out,values=rebuild()
        with zipfile.ZipFile(out,"a") as z:z.writestr("META-INF/extra.txt",b"fake")
        with self.assertRaises(ValueError):verify(out,values)
    def rewrite(self,mutate=None,change_method=False):
        out,values=rebuild()
        replacement=io.BytesIO()
        with zipfile.ZipFile(out) as this,zipfile.ZipFile(replacement,"w") as new:
            for i in this.infolist():
                body=this.read(i)
                if mutate==i.filename:body=change(body,0)
                method=zipfile.ZIP_DEFLATED if change_method and i.filename==a.NATIVE else i.compress_type
                new.writestr(i.filename,body,compress_type=method)
        return replacement,values
    def test_same_length_postsign_asset_mutation_refused(self):
        out,values=self.rewrite("AndroidManifest.xml")
        with self.assertRaises(ValueError):verify(out,values)
    def test_same_length_postsign_native_mutation_refused(self):
        out,values=self.rewrite(a.NATIVE)
        with self.assertRaises(ValueError):verify(out,values)
    def test_compression_method_change_refused(self):
        out,values=self.rewrite(change_method=True)
        with self.assertRaises(ValueError):verify(out,values)
    def test_postsign_rewrite_alignment_is_separate_check(self):
        out,values=self.rewrite()
        self.assertTrue(verify(out,values))
        self.assertFalse(a.geometry(out,c)["all_stored_aligned"])
    def test_local_header_inconsistent_refused(self):
        out,_=rebuild()
        raw=bytearray(out.getvalue());raw[30]^=1
        with self.assertRaises(ValueError):a.geometry(io.BytesIO(raw),c)

def fake_signed_zip(include_cert=True,stream=False):
    # Signature placeholders deliberately not real signing; only ZIP geometry/payload tests.
    class NonSeek(io.BytesIO):
        def seek(self,*args): raise io.UnsupportedOperation("not seekable")
    buf=NonSeek() if stream else io.BytesIO()
    files={**KEPT,a.NATIVE:AFTER,"META-INF/MANIFEST.MF":b"fake manifest",
           "META-INF/LOCAL.SF":b"fake .SF",**({"META-INF/LOCAL.RSA":b"fake certificate"} if include_cert else {})}
    with zipfile.ZipFile(buf,"w") as z:
        for name,body in files.items():
            z.writestr(name,body,compress_type=zipfile.ZIP_STORED if name.endswith(".so") else zipfile.ZIP_DEFLATED)
    return io.BytesIO(buf.getvalue())
def gap_before_central(src,gap):
    raw=src.getvalue()
    with zipfile.ZipFile(src) as z:off=z.start_dir
    b=bytearray(raw[:off]+gap+raw[off:])
    e=b.rfind(b"PK\x05\x06")
    struct.pack_into("<I",b,e+16,off+len(gap))
    return io.BytesIO(b)

class V1AlignmentTests(unittest.TestCase):
    def test_plain_zip_realign_preserves_all_signature_records_and_payloads(self):
        src=fake_signed_zip()
        self.assertFalse(a.geometry(src,c)["all_stored_aligned"])
        aligned=io.BytesIO()
        a.ordinary_v1_realign(src,aligned,c)
        with zipfile.ZipFile(src) as old,zipfile.ZipFile(aligned) as new:
            self.assertEqual({n:old.read(n) for n in old.namelist()},
                             {n:new.read(n) for n in new.namelist()})
        self.assertTrue(a.geometry(aligned,c)["all_stored_aligned"])
    def test_streaming_data_descriptors_verified(self):
        src=fake_signed_zip(stream=True);aligned=io.BytesIO()
        a.ordinary_v1_realign(src,aligned,c)
        self.assertTrue(a.geometry(aligned,c)["all_stored_aligned"])
    def test_missing_signature_records_refused(self):
        with self.assertRaisesRegex(ValueError,"Missing ordinary JAR signature"):
            a.ordinary_v1_realign(fake_signed_zip(False),io.BytesIO(),c)
    def test_modern_apk_block_refused(self):
        with self.assertRaisesRegex(ValueError,"Modern APK signing block"):
            a.ordinary_v1_realign(gap_before_central(fake_signed_zip(),b"placeholderAPK Sig Block 42"),io.BytesIO(),c)
    def test_unknown_signing_or_padding_gap_refused(self):
        with self.assertRaisesRegex(ValueError,"Unknown extra bytes"):
            a.ordinary_v1_realign(gap_before_central(fake_signed_zip(),b"unknown extra data"),io.BytesIO(),c)
    def test_unknown_trailing_bytes_refused(self):
        raw=fake_signed_zip().getvalue()
        with self.assertRaisesRegex(ValueError,"trailer"):
            a.ordinary_v1_realign(io.BytesIO(raw+b"unknown trailer"),io.BytesIO(),c)
    def test_detached_signing_sidecar_refused(self):
        with mock.patch.object(a.shutil,"which",return_value=None),mock.patch.object(a.Path,"exists",return_value=True),mock.patch.object(a,"geometry",return_value={"all_stored_aligned":False,"native_stored_count":6,"misaligned_count":1}):
            with self.assertRaisesRegex(ValueError,"Detached signing sidecar"):
                a.signed_alignment(Path("mock.apk"),Path("mockdir"),c)

class IntegrationTests(unittest.TestCase):
    def test_stationary_transformer_fixture_through_packaging(self):
        # Exact reviewed stationary transformer's synthetic fixture only.
        import transform_stationary_elf as actual
        from test_transform_stationary_elf import fixture
        b,spec=fixture()
        x=actual._build(b,spec)
        rxoff=a.up(len(b));rwoff=rxoff+4096
        rx=(1,rxoff,spec["rx"],spec["rx"],4096,4096,5,4096)
        rw=(1,rwoff,spec["rw"],spec["rw"],4096,4096,6,4096)
        components=tuple({key:row[key] for key in a.COMPONENT_FIELDS} for row in spec["patches"])
        entries=tuple(sorted((row["entry"],row["entry_original_sha256"],row["entry_branch_sha256"]) for row in components))
        wrappers=tuple(sorted((row["slot_rva"],row["payload_len"],row["payload_sha256"]) for row in components))
        p=a.Policy(h(b),len(b),rwoff+4096,entries,rx,rw,wrappers,"b"*64,spec["message"],spec["tag"],components)
        def verified(raw,output):
            return {**actual._verify(raw,output,spec),"manifest_sha256":p.manifest_sha}
        tool=types.SimpleNamespace(build_native=lambda raw:actual._build(raw,spec),verify_native=verified)
        source=zip_fixture(entries={**KEPT,a.NATIVE:b})
        out=io.BytesIO()
        old,new,methods,raw,result,_=a.variant_rebuild(source,out,REC,c,tool,p,len(KEPT))
        self.assertEqual(result,x)
        self.assertTrue(a.verify_variant(out,old,new,methods,raw,result,c,tool,p)[a.STATIONARY_FLAG])
        with zipfile.ZipFile(out,"a") as z:z.writestr("META-INF/LOCAL.SF",b"mock signing metadata only")
        self.assertEqual(a.verify_variant(out,old,new,methods,raw,result,c,tool,p)["candidate_sha256"],h(x))
        for component in components:
            altered=change(x,rxoff+component["slot_offset"])
            with self.assertRaises(ValueError):a.inspect_candidate(b,altered,tool,p)


class SignTests(unittest.TestCase):
    def test_signature_missing_or_unsigned_refused(self):
        for output in ("no verification","jar verified. Warning: unsigned entries"):
            with mock.patch.object(a.subprocess,"run",return_value=types.SimpleNamespace(stdout=output,stderr="")):
                with self.assertRaises(ValueError):a.jarsigner_verify(Path("mock.apk"))
    def sdk_report(self,digest=None,signers=1):
        base="Verifies\nVerified using v1 scheme (JAR signing): true\nVerified using v2 scheme (APK Signature Scheme v2): false\nNumber of signers: "+str(signers)+"\n"
        return base+("Signer #1 certificate SHA-256 digest: "+digest+"\n" if digest else "")
    def leaf(self,chain=False):
        # Deliberately fake DER-sequence shape, not an X.509 or actual signature.
        der=b"\x30\x03\x02\x01\x01"
        txt="Signer #1:\nCertificate #1:\n-----BEGIN CERTIFICATE-----\n"+base64.b64encode(der).decode()+"\n-----END CERTIFICATE-----\n"
        if chain:txt+="Certificate #2:\n-----BEGIN CERTIFICATE-----\nMAMCAQI=\n-----END CERTIFICATE-----\n"
        return h(der),txt
    def test_apksigner_fingerprint_standard(self):
        fp,pem=self.leaf()
        with mock.patch.object(a.shutil,"which",return_value="/mock"),mock.patch.object(a.subprocess,"run",side_effect=[
            types.SimpleNamespace(stdout=self.sdk_report(fp),stderr=""),
            types.SimpleNamespace(stdout=pem,stderr="")]):
            self.assertEqual(a.signer_fingerprint(Path("mock.apk"),c),(fp,"apksigner_verified_keytool_certificate_match"))
    def test_sdk_stderr_colon_digest_and_duplicate_identical_labels(self):
        digest="ab"*32;colon=":".join(["AB"]*32)
        stdout=self.sdk_report()
        line=" \x1b[32mSigner #1 certificate SHA256 fingerprint: "+colon+"\x1b[0m\r\n"
        self.assertEqual(a.parse_apksigner_report(stdout,line+line),digest)
    def test_sdk_multiple_or_conflicting_signer_refused(self):
        for text in (self.sdk_report("a"*64,2),
                     self.sdk_report("a"*64)+"Signer #2 certificate SHA-256 digest: "+"b"*64+"\n",
                     self.sdk_report("a"*64)+"Signer #1 certificate SHA-256 digest: "+"b"*64+"\n"):
            with self.assertRaises(ValueError):a.parse_apksigner_report(text,"")
    def test_sdk_unverified_or_unrecognized_cannot_fallback(self):
        for text in ("usage: apksigner verify --verbose --print-certs",
                     "Signer #1 certificate SHA-256 digest: "+"a"*64,
                     self.sdk_report()+"DOES NOT VERIFY\n",
                     self.sdk_report()+"ERROR: invalid signature\n",
                     self.sdk_report().replace("true","false")):
            with self.assertRaises(ValueError):a.parse_apksigner_report(text,"")
    def test_sdk_modern_scheme_refused_for_v1_recipe(self):
        with self.assertRaises(ValueError):a.parse_apksigner_report(
            self.sdk_report().replace("v2): false","v2): true"),"")
    def test_sdk_missing_digest_requires_positive_explicit_count(self):
        self.assertIsNone(a.parse_apksigner_report(self.sdk_report(),""))
        with self.assertRaises(ValueError):a.parse_apksigner_report("Verifies\nVerified using v1 scheme (JAR signing): true\n","")
    def test_missing_sdk_digest_uses_verified_v1_jar_leaf(self):
        fp,pem=self.leaf()
        with mock.patch.object(a.shutil,"which",return_value="/mock"),mock.patch.object(a.subprocess,"run",side_effect=[
            types.SimpleNamespace(stdout=self.sdk_report(),stderr=""),types.SimpleNamespace(stdout=pem,stderr="")]), \
            mock.patch.object(a.Path,"exists",return_value=False),mock.patch.object(a.zipfile,"ZipFile"), \
            mock.patch.object(a,"ordinary_v1_layout") as plain:
            self.assertEqual(a.signer_fingerprint(Path("mock.apk"),c),(fp,"apksigner_v1_verified_keytool_certificate"))
            plain.assert_called_once()
    def test_sdk_failure_never_skips_to_java(self):
        with mock.patch.object(a.shutil,"which",return_value="/mock"),mock.patch.object(a.subprocess,"run",
            side_effect=subprocess.CalledProcessError(1,"apksigner")) as call, mock.patch.object(a,"keytool_leaf") as kt:
            with self.assertRaises(subprocess.CalledProcessError):a.signer_fingerprint(Path("mock.apk"),c)
            kt.assert_not_called()
    def test_sdk_and_jar_identity_mismatch_refused(self):
        fp,pem=self.leaf()
        with mock.patch.object(a.shutil,"which",return_value="/mock"),mock.patch.object(a.subprocess,"run",side_effect=[
            types.SimpleNamespace(stdout=self.sdk_report("0"*64),stderr=""),types.SimpleNamespace(stdout=pem,stderr="")]):
            with self.assertRaisesRegex(ValueError,"identities disagree"):a.signer_fingerprint(Path("mock.apk"),c)
    def test_keytool_fingerprint_without_apksigner_standard(self):
        fp,pem=self.leaf(True)
        with mock.patch.object(a.shutil,"which",side_effect=[None,"/mock"]),mock.patch.object(a.subprocess,"run",return_value=types.SimpleNamespace(stdout=pem,stderr="")):
            self.assertEqual(a.signer_fingerprint(Path("mock.apk"),c),(fp,"jar_verified_keytool_certificate"))
    def test_keytool_multiple_signers_and_corrupt_leaf_refused(self):
        _,pem=self.leaf()
        for text in (pem+pem.replace("Signer #1:","Signer #2:",1),pem.replace("MAMCAQE=","bad#base64"),
                     pem.replace("Certificate #1:","Certificate #2:"),pem.replace("Signer #1:","Other:")):
            with self.assertRaises(ValueError):a.parse_keytool_leaf_pem(text,"")
    def test_no_certificate_detector_refused_instead_of_unknown(self):
        with mock.patch.object(a.shutil,"which",return_value=None):
            with self.assertRaises(ValueError):a.signer_fingerprint(Path("mock.apk"),c)
    def test_preflight_missing_signer_tools_refused_before_owner_read(self):
        with mock.patch.object(a.shutil,"which",return_value=None),mock.patch.object(a.zipfile,"ZipFile") as z:
            with self.assertRaises(ValueError):a.local_signer_preflight(Path("owner.apk"),c)
            z.assert_not_called()
    def test_no_zipalign_realign_requires_preexisting_valid_signature(self):
        with mock.patch.object(a.shutil,"which",return_value=None),mock.patch.object(a,"geometry",return_value={"all_stored_aligned":False,"native_stored_count":6,"misaligned_count":1}),mock.patch.object(a,"jarsigner_verify",side_effect=ValueError("not signed")),mock.patch.object(a,"ordinary_v1_realign") as repack:
            with self.assertRaises(ValueError):a.signed_alignment(Path("mock.apk"),Path("mockdir"),c)
            repack.assert_not_called()
    def test_no_zipalign_uses_only_verified_ordinary_v1_fallback(self):
        bad={"all_stored_aligned":False,"native_stored_count":6,"misaligned_count":1}
        good={"all_stored_aligned":True,"native_stored_count":6,"misaligned_count":0}
        with mock.patch.object(a.shutil,"which",return_value=None),mock.patch.object(a,"geometry",side_effect=[bad,good]),mock.patch.object(a,"jarsigner_verify") as sig,mock.patch.object(a,"ordinary_v1_realign") as repack,mock.patch.object(a.os.path,"lexists",return_value=False):
            path,g=a.signed_alignment(Path("mock.apk"),Path("mockdir"),c)
            self.assertEqual(sig.call_count,2)
            repack.assert_called_once()
            self.assertTrue(g["ordinary_v1_repack_alignment"])
            self.assertEqual(g["zipalign_check"],"unavailable")
    def test_aligned_without_sdk_check_explicit(self):
        with mock.patch.object(a.shutil,"which",return_value=None),mock.patch.object(a,"geometry",return_value={"all_stored_aligned":True,"native_stored_count":6,"misaligned_count":0}):
            _,g=a.signed_alignment(Path("mock"),Path("mockdir"),c)
            self.assertEqual(g["zipalign_check"],"unavailable")
    def test_existing_output_refused_before_native_read(self):
        with mock.patch.object(a,"load_fixed_tools",return_value=(c,TOOL,P)),mock.patch.object(a.os.path,"lexists",return_value=True),mock.patch.object(c,"checked_original") as v:
            with self.assertRaises(ValueError):a.run(Path("src.apk"),Path("out.apk"),Path("key.jks"),"owner")
            v.assert_not_called()

if __name__=="__main__":unittest.main()

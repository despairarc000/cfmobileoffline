#!/usr/bin/env python3
"""Toy ZIPs only. No owner originals, signer, network, phone, writes to game files or builds."""
import contextlib
import hashlib
import io
import json
import os
import struct
import tempfile
import unittest
import warnings
import zipfile
import zlib
from unittest.mock import patch

import control_payload_audit as q

BASICS = {"lib/example-native":"abcd","assets/menu":"orange","assets/world":"unit-world",
          "META-INF/services/registry":"xml","assets/tiles":"ab"}
SIG1 = {"META-INF/MANIFEST.MF":"fake manifest a","META-INF/DEMO.SF":"fake SF",
        "META-INF/DEMO.RSA":"fake record (not a signature)"}
SIG2 = {"META-INF/MANIFEST.MF":"different manifest","META-INF/SECOND.SF":"other SF",
        "META-INF/SECOND.EC":"also not a real signature"}

def archive(rows, signatures=SIG1, deflate=(), comment=b""):
    f=io.BytesIO()
    with zipfile.ZipFile(f,"w") as z:
        z.comment=comment
        for name,value in list(rows.items())+list(signatures.items()):
            info=zipfile.ZipInfo(name,(2020,1,2,3,4,6))
            info.compress_type=zipfile.ZIP_DEFLATED if name in deflate else zipfile.ZIP_STORED
            z.writestr(info,value.encode("utf-8"))
    return f.getvalue()

def patch_crc(data,name,new):
    d=bytearray(data)
    with zipfile.ZipFile(io.BytesIO(d)) as z:
        i=z.getinfo(name)
        struct.pack_into("<I",d,i.header_offset+14,new)
        p=z.start_dir
        while d[p:p+4]==b"PK\x01\x02":
            ln,le,lc=struct.unpack_from("<HHH",d,p+28)
            if d[p+46:p+46+ln] == name.encode():
                struct.pack_into("<I",d,p+16,new)
                break
            p+=46+ln+le+lc
        else:raise AssertionError("missing central entry")
    return bytes(d)

def hx(b):return hashlib.sha256(b).hexdigest()
Z0=patch_crc(archive(BASICS),"assets/world",12345)
P=q.Profile(hx(Z0),len(Z0),len(BASICS),"assets/world",len(BASICS["assets/world"]),
            hx(BASICS["assets/world"].encode()),12345,zlib.crc32(BASICS["assets/world"].encode()))
GOOD=archive(BASICS,SIG2)
def check(candidate=GOOD,source=Z0,profile=P):
    return q.audit(io.BytesIO(source),io.BytesIO(candidate),profile)

@contextlib.contextmanager
def test_file(data):
    if hasattr(os,"memfd_create") and os.path.isdir("/proc/self/fd"):
        with os.fdopen(os.memfd_create("qa-toy-zip"),"wb+") as f:
            f.write(data);f.flush();yield "/proc/self/fd/%d"%f.fileno()
    else:
        with tempfile.TemporaryDirectory() as d:
            fn=os.path.join(d,"toy.zip")
            with open(fn,"wb") as f:f.write(data)
            yield fn

class Audit(unittest.TestCase):
    def test_01_paired_signing_records_not_payload(self):
        r=check()
        self.assertEqual((r["status"],r["entries_verified"],r["storage_methods_match"]),("PAYLOADS_MATCH",5,True))
        self.assertEqual(r["comparison_file_sha256"],hx(GOOD))
        self.assertFalse(any(r[n] for n in ("trial_authorized","rollback_verified","gameplay_verified","signature_verified","installed_identity_verified")))
    def test_02_count_and_native_unchanged_but_other_data_changed(self):
        rows={**BASICS,"assets/menu":"violet"}
        self.assertEqual((len(rows),rows["lib/example-native"]),(len(BASICS),BASICS["lib/example-native"]))
        self.assertEqual(check(archive(rows,SIG2))["reason"],"retained_payload_differs")
    def test_03_bundle_mismatch_same_length(self):
        self.assertEqual(check(archive({**BASICS,"assets/world":"bait-world"},SIG2))["status"],"DIFFERENT")
    def test_04_native_mismatch(self):
        self.assertEqual(check(archive({**BASICS,"lib/example-native":"wxyz"},SIG2))["status"],"DIFFERENT")
    def test_05_manifestlike_unrelated_payload_not_omitted(self):
        self.assertEqual(check(archive({**BASICS,"META-INF/services/registry":"ZZZ"},SIG2))["reason"],"retained_payload_differs")
    def test_06_unpaired_siglike_extra_not_omitted(self):
        self.assertEqual(check(archive({**BASICS,"META-INF/ORPHAN.SF":"extra"},SIG2))["extra_names"],1)
    def test_07_unknown_SIG_prefix_not_omitted(self):
        self.assertEqual(check(archive({**BASICS,"META-INF/SIG-SETTINGS":"data"},SIG2))["status"],"DIFFERENT")
    def test_08_renamed_file_same_count(self):
        d=dict(BASICS);d["assets/room"]=d.pop("assets/menu")
        r=check(archive(d,SIG2));self.assertEqual((r["missing_names"],r["extra_names"]),(1,1))
    def test_09_changed_storage_is_not_changed_payload(self):
        r=check(archive(BASICS,SIG2,deflate=("assets/menu",)))
        self.assertEqual((r["status"],r["storage_methods_match"],r["storage_method_changes"]),("PAYLOADS_MATCH",False,1))
    def test_10_unsigned_comparison_is_never_marked_signed(self):
        r=check(archive(BASICS,{}));self.assertTrue(r["all_retained_payloads_match"]);self.assertFalse(r["signature_verified"])
    def test_11_wrong_reference_hash_same_length(self):
        d=bytearray(Z0);d[15]^=2
        self.assertEqual(check(source=bytes(d))["reason"],"wrong_original_hash")
    def test_12_wrong_reference_size(self):
        self.assertEqual(check(source=Z0+b"X")["reason"],"wrong_original_size")
    def test_13_wrong_known_reference_crc(self):
        from dataclasses import replace
        self.assertEqual(check(profile=replace(P,declared_crc=0))["reason"],"original_bundle_metadata_mismatch")
    def test_14_no_exemption_for_corrupt_comparison_bundle(self):
        r=check(patch_crc(GOOD,"assets/world",87654))
        self.assertEqual((r["status"],r["all_retained_payloads_match"]),("UNVERIFIED",None))
    def test_15_other_bad_crc_rejected(self):
        self.assertEqual(check(patch_crc(GOOD,"assets/menu",123))["reason"],"archive_unreadable_or_crc_failed")
    def test_16_bad_archive_truncated(self):
        self.assertEqual(check(GOOD[:-5])["status"],"UNVERIFIED")
    def test_17_duplicate_names_not_merged(self):
        d=io.BytesIO(GOOD)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with zipfile.ZipFile(d,"a") as z:z.writestr("assets/menu","orange")
        self.assertEqual(check(d.getvalue())["reason"],"ambiguous_or_duplicate_entry")
    def test_18_extra_payload_named_like_path(self):
        self.assertEqual(check(archive({**BASICS,"assets/../menu":"x"}))["reason"],"ambiguous_or_duplicate_entry")
    def test_19_directory_entry_count_bounded(self):
        z=archive({**BASICS,**{f"x/{i}":"q" for i in range(30)}})
        self.assertEqual(check(z)["reason"],"unsupported_zip_directory")
    def test_20_central_directory_length_bounded(self):
        d=bytearray(GOOD);p=d.rfind(b"PK\x05\x06");struct.pack_into("<I",d,p+12,2*1024**2)
        self.assertEqual(check(bytes(d))["reason"],"unsupported_zip_directory")
    def test_21_wrong_expected_retained_count(self):
        from dataclasses import replace
        self.assertEqual(check(profile=replace(P,retained_count=2))["reason"],"original_entry_policy_mismatch")
    def test_22_original_not_a_separate_control(self):
        self.assertEqual(check(Z0)["reason"],"original_is_not_a_distinct_control")
    def test_23_same_file_descriptor_rejected(self):
        with test_file(Z0) as a:self.assertEqual(q.compare_paths(a,a,P)["reason"],"same_file")
    def test_24_path_entry_point_no_writes(self):
        with test_file(Z0) as a,test_file(GOOD) as b:
            status=q.compare_paths(a,b,P)
            self.assertEqual(status["entries_verified"],5)
            with open(a,"rb") as f,open(b,"rb") as g:self.assertEqual((f.read(),g.read()),(Z0,GOOD))
    def test_25_cli_owner_profile_cannot_be_overridden(self):
        out=io.StringIO()
        with test_file(Z0) as a,test_file(GOOD) as b,contextlib.redirect_stdout(out):
            self.assertEqual(q.main([a,b]),2)
        self.assertEqual(json.loads(out.getvalue())["reason"],"wrong_original_size")
    def test_26_cli_reports_different_and_never_grants_approval(self):
        out=io.StringIO();r=check(archive({**BASICS,"assets/menu":"violet"},SIG2))
        with patch.object(q,"compare_paths",return_value=r),contextlib.redirect_stdout(out):
            self.assertEqual(q.main(["x","y"]),1)
        self.assertFalse(json.loads(out.getvalue())["trial_authorized"])
    def test_27_reordered_payload_rows(self):
        self.assertEqual(check(archive(dict(reversed(list(BASICS.items()))),SIG2))["status"],"PAYLOADS_MATCH")
    def test_28_empty_missing_path_does_not_certify(self):
        r=q.compare_paths("","");self.assertEqual((r["status"],r["rollback_verified"]),("UNVERIFIED",False))
    def test_29_changed_during_read_fails_closed(self):
        with test_file(Z0) as a,test_file(GOOD) as b:
            ident=q.file_identity
            n=[0]
            def mutated(f):
                n[0]+=1;t=ident(f);return t if n[0]<=2 else t[:-1]+(t[-1]+1,)
            with patch.object(q,"file_identity",mutated):
                r=q.compare_paths(a,b,P)
        self.assertEqual((r["reason"],r["all_retained_payloads_match"]),("inputs_changed_during_read",None))

if __name__=="__main__":unittest.main()

#!/usr/bin/env python3
"""Synthetic orchestration and verifier-output checks only; no Android/SDK calls."""
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from dataclasses import replace
import control_payload_audit as audit
import local_baseline_preflight as q

O=Path("/owner/cf.apk")
C=Path("/owner/cf-control-signed.apk")
P=Path("/data/app/fixture/base.apk")
A="a"*64
B="b"*64
D="d"*64
PROFILE=replace(audit.OWNER,original=A,original_bytes=100)
META={"package":"example.game","version_code":"42"}
AAPT=(0,"package: name='example.game' versionCode='42' versionName='toy'\n","")
SDK=(0,"Verifies\nVerified using v1 scheme (JAR signing): true\nVerified using v2 scheme (APK Signature Scheme v2): false\nNumber of signers: 1\nSigner #1 certificate SHA-256 digest: "+D+"\n","")
INV={"status":"COMPLETE","prospectives":[C.name]}
MATCH={"status":"PAYLOADS_MATCH","all_retained_payloads_match":True,"storage_methods_match":True,
       "original_sha256":A,"comparison_file_sha256":B}
class FakeDir:
    def __init__(self,names):self.names=names
    def __enter__(self):return iter(self.names)
    def __exit__(self,*a):pass
class Entry:
    def __init__(self,name,file=True):self.name=name;self.f=file
    def is_file(self,*,follow_symlinks=True):
        assert follow_symlinks is False
        return self.f
class Lab:
    def __init__(self):
        self.inv=INV
        self.payload=MATCH
        self.call=[]
        self.match_calls=[]
        self.hash_calls=[]
        self.pm_calls=0
        self.pm_paths=[str(P)]
        self.hashmap={O:A,P:B}
        self.identity={O:(1,10,100,1,1),C:(1,11,101,1,1),P:(1,12,101,1,1)}
        self.sdk={C:SDK,P:SDK}
        self.pkg={}
    def id(self,p):
        try:return self.identity[p]
        except KeyError:raise OSError("unknown file")
    def hash(self,p,*a):self.hash_calls.append(p);return self.hashmap.get(p)
    def matcher(self,a,b,profile):
        self.match_calls.append((a,b))
        self.profile=profile
        return self.payload
    def runner(self,args,timeout=45):
        self.call.append(args)
        if args[0]=="aapt":return self.pkg.get(Path(args[-1]),AAPT)
        if args[0]=="apkanalyzer":return None
        if args[0]=="apksigner":return self.sdk.get(Path(args[-1]))
        if args==["pm","path","example.game"]:
            self.pm_calls+=1
            p=self.pm_paths[min(self.pm_calls-1,len(self.pm_paths)-1)]
            return 0,"package:"+p+"\n",""
        raise AssertionError("unexpected command")
    def run(self,control=None,**kwargs):
        with patch.object(q,"discover",return_value=self.inv),patch.object(q,"regular_identity",side_effect=self.id):
            return q.probe(O,control,profile=PROFILE,matcher=self.matcher,hasher=self.hash,runner=self.runner,**kwargs)

class Workflow(unittest.TestCase):
    def test_01_sole_candidate_not_assumed_signed(self):
        l=Lab();r=l.run()
        self.assertEqual(r["control"]["status"],"PAYLOADS_MATCH")
        self.assertEqual(r["control"]["selection"],"SOLE_NAMED_PROSPECTIVE_NOT_AUTHORITY")
        self.assertEqual(r["signing"]["status"],"NOT_REQUESTED")
        self.assertEqual(l.match_calls,[(O,C)]);self.assertEqual(l.hash_calls,[]);self.assertEqual(l.call,[])
    def test_02_multiple_candidates_not_arbitrarily_selected(self):
        l=Lab();l.inv={"status":"COMPLETE","prospectives":[C.name,"cf-control-unsigned.apk"]};r=l.run()
        self.assertEqual(r["control"]["status"],"NO_UNAMBIGUOUS_PROSPECTIVE")
        self.assertEqual(l.match_calls,[]);self.assertEqual(l.hash_calls,[O])
    def test_03_explicit_selection_with_ambiguous_inventory(self):
        l=Lab();l.inv={"status":"INVENTORY_LIMIT","prospectives":[]};r=l.run(C)
        self.assertEqual(r["control"]["selection"],"EXPLICIT_LOCAL_FILE");self.assertEqual(l.match_calls,[(O,C)])
    def test_04_same_file_never_match(self):
        l=Lab();r=l.run(O)
        self.assertEqual(r["control"]["status"],"SAME_FILE");self.assertEqual(l.match_calls,[])
    def test_05_original_identity_failure_prevents_pm_and_signer(self):
        l=Lab();l.hashmap[O]="z";l.payload={"status":"UNVERIFIED"};r=l.run(installed=True,signing=True)
        self.assertEqual(r["original"]["status"],"WRONG_HASH_OR_UNREADABLE")
        self.assertEqual(l.call,[])
    def test_06_byte_match_identifies_installed_comparison_without_second_sweep(self):
        l=Lab();r=l.run(installed=True,signing=True)
        self.assertEqual(r["installed"]["matches_control"],True)
        self.assertEqual(r["signing"]["installed_certificate_match"],True)
        self.assertEqual(l.hash_calls,[P])
        self.assertEqual(sum(c[0]=="apksigner" for c in l.call),1)
        self.assertEqual(l.pm_calls,2)
        self.assertFalse(any(r[k] for k in ("trial_authorized","rollback_verified","gameplay_verified")))
        self.assertNotIn(str(P),json.dumps(r))
    def test_07_signed_different_bytes_same_cert_not_rollback(self):
        l=Lab();l.hashmap[P]="c"*64;r=l.run(installed=True,signing=True)
        self.assertFalse(r["installed"]["matches_control"])
        self.assertTrue(r["signing"]["installed_certificate_match"])
        self.assertFalse(r["rollback_verified"])
        self.assertEqual(sum(c[0]=="apksigner" for c in l.call),2)
    def test_08_wrong_cert_does_not_pass(self):
        l=Lab();l.hashmap[P]="c"*64;l.sdk[P]=(0,SDK[1].replace(D,"f"*64),"")
        self.assertFalse(l.run(installed=True,signing=True)["signing"]["installed_certificate_match"])
    def test_09_unknown_signer_stays_unknown(self):
        l=Lab();l.sdk[C]=(0,"jar signed.","")
        r=l.run(installed=True,signing=True)
        self.assertEqual(r["signing"]["control"]["status"],"NOT_VERIFIED_POSITIVE_REPORT")
        self.assertIsNone(r["signing"]["installed_certificate_match"])
    def test_10_payload_difference_blocks_candidate_signing(self):
        l=Lab();l.payload={**MATCH,"status":"DIFFERENT","all_retained_payloads_match":False}
        r=l.run(installed=True,signing=True)
        self.assertEqual(r["signing"]["status"],"CONTROL_CONTENT_NOT_CONFIRMED")
        self.assertTrue(all(c[0]!="apksigner" for c in l.call))
    def test_11_storage_difference_blocks_normal_comparison_signing(self):
        l=Lab();l.payload={**MATCH,"storage_methods_match":False}
        self.assertEqual(l.run(signing=True)["signing"]["status"],"CONTROL_CONTENT_NOT_CONFIRMED")
    def test_12_package_metadata_unavailable_never_guess(self):
        l=Lab();l.pkg[O]=None;r=l.run(installed=True)
        self.assertEqual(r["installed"]["status"],"PACKAGE_UNKNOWN");self.assertEqual(l.pm_calls,0)
    def test_13_pm_path_changed_after_read(self):
        l=Lab();l.pm_paths=[str(P),"/data/app/else/base.apk"];r=l.run(installed=True,signing=True)
        self.assertEqual(r["installed"]["status"],"PACKAGE_PATH_OR_FILE_CHANGED")
        self.assertIsNone(r["signing"]["installed_certificate_match"])
    def test_14_installed_base_unreadable(self):
        l=Lab();l.hashmap[P]=None
        r=l.run(installed=True,signing=True)
        self.assertEqual(r["installed"]["status"],"BASE_NOT_READABLE_OR_CHANGED")
        self.assertIsNone(r["signing"]["installed_certificate_match"])
    def test_15_control_changed_after_comparison(self):
        l=Lab();id0=l.id
        def mut(a,b,profile):
            l.identity[C]=(1,11,102,2,2)
            return MATCH
        l.matcher=mut
        r=l.run(signing=True);self.assertEqual(r["status"],"INPUT_CHANGED_OR_UNREADABLE")
        self.assertFalse(r["rollback_verified"])
    def test_16_split_file_list_no_base_hash(self):
        r=q.pm_result("example.game",lambda *args:(0,"package:/data/app/fixture/base.apk\npackage:/data/app/fixture/split.apk\n",""))
        self.assertEqual(r,{"status":"MULTIPLE_APK_PATHS","apk_path_count":2})
    def test_17_pm_denied_unknown_not_absent(self):
        self.assertEqual(q.pm_result("example.game",lambda *a:(1,"","denied"))["status"],"PACKAGE_NOT_VISIBLE_OR_QUERY_FAILED")
    def test_18_pm_path_outside_install_domain_refused(self):
        for p in ("/sdcard/cf.apk","/data/app/../secret.apk","/data/app//fixture.apk","/data/app/file.txt"):
            self.assertEqual(q.pm_result("example.game",lambda *a:(0,"package:"+p,""))["status"],"UNSUPPORTED_INSTALLED_PATH")
    def test_19_pm_reject_invalid_package_before_tool(self):
        self.assertEqual(q.pm_result("looks;bad",lambda *a:self.fail("invoked"))["status"],"PACKAGE_UNKNOWN")
    def test_20_sdk_parser_reject_duplicate_or_conflicting_signers(self):
        for out in (SDK[1]+"Signer #2 certificate SHA-256 digest: "+D,SDK[1].replace("Number of signers: 1","Number of signers: 2"),SDK[1]+"Signer #2 certificate DN: demo"):
            self.assertEqual(q.signer_info(C,lambda *a:(0,out,""))["status"],"UNRECOGNIZED_SIGNER_OUTPUT")
    def test_21_sdk_parser_requires_scheme_success_and_success_code(self):
        self.assertEqual(q.signer_info(C,lambda *a:(2,SDK[1],""))["status"],"NOT_VERIFIED")
        self.assertEqual(q.signer_info(C,lambda *a:(0,SDK[1].replace("true","false"),""))["status"],"UNRECOGNIZED_VERIFICATION_SCHEMES")
    def test_22_sdk_parser_valid(self):
        r=q.signer_info(C,lambda *a:SDK)
        self.assertEqual(r["cert_sha256"],D);self.assertEqual(r["reported_schemes"],{"1":"true","2":"false"})
    def test_23_aapt_parsing_refuses_conflicting_package(self):
        self.assertEqual(q.parse_aapt(AAPT),META)
        self.assertIsNone(q.parse_aapt((0,AAPT[1]+AAPT[1],"")))
        self.assertIsNone(q.parse_aapt((0,"package: name='x;rm' versionCode='1'","")))
    def test_24_discovery_bound_and_symlink_exclusion(self):
        entries=[Entry(O.name),Entry(C.name),Entry("cf-control-ghost.apk",False),Entry("personal.apk")]
        with patch.object(q.os,"scandir",return_value=FakeDir(entries)):
            self.assertEqual(q.discover(O.parent),INV)
        with patch.object(q.os,"scandir",return_value=FakeDir([Entry("other")]*257)):
            self.assertEqual(q.discover(O.parent)["status"],"INVENTORY_LIMIT")
    def test_25_cli_stdout_and_zero_is_completion_not_approval(self):
        l=Lab();r=l.run();out=io.StringIO()
        with patch.object(q,"probe",return_value=r),redirect_stdout(out):
            self.assertEqual(q.main([str(O),"--installed","--signing"]),0)
        self.assertFalse(json.loads(out.getvalue())["trial_authorized"])
    def test_26_actual_prior_comparator_via_workflow(self):
        import test_control_payload_audit as prior
        with prior.test_file(prior.Z0) as a,prior.test_file(prior.GOOD) as b:
            with patch.object(q,"discover",return_value={"status":"COMPLETE","prospectives":[]}):
                r=q.probe(Path(a),Path(b),profile=prior.P)
            self.assertEqual(r["original"]["status"],"EXACT_OWNER_ORIGINAL")
            self.assertEqual(r["control"]["payload"]["entries_verified"],5)
            self.assertFalse(r["rollback_verified"])
    def test_27_package_version_mismatch_never_means_safe_return(self):
        l=Lab();l.pkg[C]=(0,AAPT[1].replace("versionCode='42'","versionCode='43'"),"")
        r=l.run(installed=True,signing=True)
        self.assertFalse(r["control"]["package_version_match"])
        self.assertFalse(r["rollback_verified"])
if __name__=="__main__":unittest.main()

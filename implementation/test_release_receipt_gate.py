import io
import json
import unittest
from copy import deepcopy
from unittest.mock import patch
from contextlib import redirect_stdout
import release_receipt_gate as gate
import local_baseline_preflight as qa
import test_local_baseline_preflight as prior

D="d"*64
B="b"*64
M={"package":"example.game","version_code":"42"}
SDK={"status":"SDK_VERIFIED_SINGLE_RECOGNIZED_SIGNER","verifier_output_profile":"positive-report-unambiguous-single-digest-v2",
     "cert_sha256":D,"reported_schemes":{"1":"true"}}

def reported():
    return {"schema":"cf-local-baseline-preflight-v1","action":"none","trial_authorized":False,
        "rollback_verified":False,"gameplay_verified":False,
        "original":{"status":"EXACT_OWNER_ORIGINAL","sha256":gate.OWNER,"package_metadata":M.copy()},
        "control":{"status":"PAYLOADS_MATCH","package_metadata":M.copy(),"package_version_match":True,
                   "payload":{"status":"PAYLOADS_MATCH","original_sha256":gate.OWNER,
                       "comparison_file_sha256":B,"entries_verified":162,"original_entries":162,"comparison_entries":162,
                       "all_retained_payloads_match":True,"storage_methods_match":True,"storage_method_changes":0,
                       "original_bundle_reference":"verified_original_hash_plus_archived_bundle_digest",
                       "signature_verified":False,"installed_identity_verified":False,"gameplay_verified":False,
                       "rollback_verified":False,"trial_authorized":False}},
        "installed":{"status":"EXACT_SINGLE_BASE_CONTENT_HASH","apk_path_count":1,"base_sha256":B,
                     "matches_control":True,"matches_original":False},
        "signing":{"status":"CONTROL_CHECKED","control":deepcopy(SDK),"installed":deepcopy(SDK),
                   "installed_certificate_match":True}}

class Gate(unittest.TestCase):
    def assertHold(self,r,classification):
        x=gate.analyze(r);self.assertEqual(x["classification"],classification)
        self.assertEqual(x["release_status"],"HOLD");self.assertFalse(x["trial_authorized"])
        self.assertFalse(x["rollback_verified"]);self.assertFalse(x["actual_file_or_device_verified"])
        return x
    def test_01_complete_report_is_not_authority(self):self.assertHold(reported(),"COMPLETE_REPORTED_BASELINE_RELATION")
    def test_02_wrong_exact_original(self):
        r=reported();r["original"]["sha256"]="c"*64
        self.assertHold(r,"INVALID_CONTRADICTORY_RECEIPT")
    def test_03_unbound_count_false_pass(self):
        r=reported();r["control"]["payload"]["entries_verified"]=161
        self.assertHold(r,"INVALID_CONTRADICTORY_RECEIPT")
    def test_04_wrong_bundle_provenance(self):
        r=reported();r["control"]["payload"]["original_bundle_reference"]="guessed"
        self.assertHold(r,"INVALID_CONTRADICTORY_RECEIPT")
    def test_05_install_digest_mismatch_claims_match(self):
        r=reported();r["installed"]["base_sha256"]="c"*64
        self.assertHold(r,"INVALID_CONTRADICTORY_RECEIPT")
    def test_06_install_digest_mismatch_reported_correctly(self):
        r=reported();r["installed"].update(base_sha256="c"*64,matches_control=False)
        self.assertHold(r,"INCOMPLETE_REPORTED_BASELINE")
    def test_07_split_base_never_complete(self):
        r=reported();r["installed"]={"status":"MULTIPLE_APK_PATHS","apk_path_count":2}
        self.assertHold(r,"INCOMPLETE_REPORTED_BASELINE")
    def test_08_same_bytes_different_certificate_contradiction(self):
        r=reported();r["signing"]["installed"]["cert_sha256"]="e"*64;r["signing"]["installed_certificate_match"]=False
        self.assertHold(r,"INVALID_CONTRADICTORY_RECEIPT")
    def test_09_missing_cert_unknown(self):
        r=reported();r["signing"]={"status":"CONTROL_CHECKED","control":{"status":"UNAVAILABLE"}}
        self.assertHold(r,"INCOMPLETE_REPORTED_BASELINE")
    def test_10_report_only_legacy_signer_not_strict_profile(self):
        r=reported()
        for k in ("installed","control"):r["signing"][k].pop("verifier_output_profile")
        self.assertHold(r,"INCOMPLETE_REPORTED_BASELINE")
    def test_11_wrong_metadata_claim(self):
        r=reported();r["control"]["package_metadata"]["version_code"]="43"
        self.assertHold(r,"INVALID_CONTRADICTORY_RECEIPT")
    def test_12_missing_metadata_unknown(self):
        r=reported();r["control"].pop("package_metadata");r["control"]["package_version_match"]=None
        self.assertHold(r,"INCOMPLETE_REPORTED_BASELINE")
    def test_13_false_trial_authority_refused(self):
        r=reported();r["rollback_verified"]=True
        self.assertHold(r,"INVALID_CONTRADICTORY_RECEIPT")
    def test_14_bad_storage_claim(self):
        r=reported();r["control"]["payload"]["storage_method_changes"]=1
        self.assertHold(r,"INVALID_CONTRADICTORY_RECEIPT")
    def test_15_bad_payload_authority(self):
        r=reported();r["control"]["payload"]["signature_verified"]=True
        self.assertHold(r,"INVALID_CONTRADICTORY_RECEIPT")
    def test_16_sdk_scheme_missing(self):
        r=reported();r["signing"]["installed"]["reported_schemes"]={"1":"false"}
        self.assertHold(r,"INCOMPLETE_REPORTED_BASELINE")
    def test_17_base_count_bool_rejected(self):
        r=reported();r["installed"]["apk_path_count"]=True
        self.assertHold(r,"INVALID_CONTRADICTORY_RECEIPT")
    def test_18_json_duplicate_fields_refused(self):
        with patch("builtins.open",return_value=io.BytesIO(b'{"x":1,"x":2}')),self.assertRaises(ValueError):
            gate.read_json("toy")
    def test_19_stdout_is_report_not_trial(self):
        out=io.StringIO()
        with patch.object(gate,"read_json",return_value=reported()),redirect_stdout(out):
            self.assertEqual(gate.main(["toy"]),0)
        self.assertEqual(json.loads(out.getvalue())["release_status"],"HOLD")

class StrictParser(unittest.TestCase):
    def report(self,stdout=None,stderr="",code=0):
        return qa.signer_info(prior.C,lambda *args:(code,stdout if stdout is not None else prior.SDK[1],stderr))
    def test_20_positive_explicit_profile(self):
        self.assertEqual(self.report()["verifier_output_profile"],SDK["verifier_output_profile"])
    def test_21_missing_positive_rejected(self):
        self.assertEqual(self.report(prior.SDK[1].replace("Verifies\n",""))["status"],"NOT_VERIFIED_POSITIVE_REPORT")
    def test_22_explicit_stderr_failure_rejected(self):
        self.assertEqual(self.report(stderr="ERROR: verification failed")["status"],"NOT_VERIFIED_POSITIVE_REPORT")
    def test_23_lineage_report_not_single_scope(self):
        self.assertEqual(self.report(prior.SDK[1]+"Signer (minSdkVersion=28) example\n")["status"],"UNRECOGNIZED_SIGNER_LINEAGE")
    def test_24_colon_digest_normalized(self):
        self.assertEqual(self.report(prior.SDK[1].replace(D,":".join(["dd"]*32)))["cert_sha256"],D)
    def test_25_legacy_missing_display_unknown_no_implicit_fallback(self):
        self.assertEqual(self.report(prior.SDK[1].split("Signer #1 certificate")[0])["status"],"UNRECOGNIZED_SIGNER_OUTPUT")
    def test_26_positive_v2_not_claimed_v1_only(self):
        result=self.report(prior.SDK[1].replace("v2): false","v2): true"))
        self.assertEqual(result["reported_schemes"]["2"],"true")
        self.assertEqual(result["status"],"SDK_VERIFIED_SINGLE_RECOGNIZED_SIGNER")
    def test_27_new_strict_workflow_binds_cert_profile(self):
        l=prior.Lab();r=l.run(installed=True,signing=True)
        self.assertEqual(r["signing"]["control"]["verifier_output_profile"],SDK["verifier_output_profile"])
        self.assertFalse(r["rollback_verified"])
if __name__=="__main__":unittest.main()

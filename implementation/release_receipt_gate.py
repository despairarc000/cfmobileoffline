#!/usr/bin/env python3
"""Review reported local-baseline evidence, never authorize a device action."""
import argparse
import json
import re
import sys

OWNER = "96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209"
HEX = re.compile(r"[0-9a-f]{64}\Z")
PKG = re.compile(r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+\Z")
VC = re.compile(r"[0-9]{1,20}\Z")
LIMIT = 32768

def obj(value):
    return value if isinstance(value,dict) else {}

def sha(value):
    return isinstance(value,str) and bool(HEX.fullmatch(value))

def meta(value):
    v=obj(value);p=v.get("package");n=v.get("version_code")
    return (p,n) if isinstance(p,str) and isinstance(n,str) and PKG.fullmatch(p) and VC.fullmatch(n) else None

def cert(value):
    v=obj(value);s=obj(v.get("reported_schemes"))
    if (v.get("status")!="SDK_VERIFIED_SINGLE_RECOGNIZED_SIGNER" or
            v.get("verifier_output_profile")!="positive-report-unambiguous-single-digest-v2" or
            not sha(v.get("cert_sha256")) or not s or
            any(k not in ("1","2","3","3.1","4") or x not in ("true","false") for k,x in s.items()) or
            "true" not in s.values()):
        return None
    return v["cert_sha256"]

def analyze(receipt):
    r=obj(receipt);fail=[];unknown=[]
    if r.get("schema")!="cf-local-baseline-preflight-v1":
        fail.append("wrong_schema")
    if r.get("action")!="none" or any(r.get(k) is not False for k in ("trial_authorized","rollback_verified","gameplay_verified")):
        fail.append("receipt_claims_unexpected_action_or_authority")
    original=obj(r.get("original"));control=obj(r.get("control"));pl=obj(control.get("payload"))
    installed=obj(r.get("installed"));sg=obj(r.get("signing"))
    expected=(original.get("status")=="EXACT_OWNER_ORIGINAL" and original.get("sha256")==OWNER)
    if original.get("status")=="EXACT_OWNER_ORIGINAL" and not expected:
        fail.append("wrong_exact_original_claim")
    if not expected:unknown.append("original_identity_not_confirmed")
    cs=pl.get("comparison_file_sha256")
    payload_ok=(expected and control.get("status")=="PAYLOADS_MATCH" and pl.get("status")=="PAYLOADS_MATCH" and
                pl.get("original_sha256")==OWNER and sha(cs) and cs!=OWNER and
                all(type(pl.get(k)) is int and pl[k]==162 for k in ("entries_verified","original_entries","comparison_entries")) and
                pl.get("all_retained_payloads_match") is True and pl.get("storage_methods_match") is True and
                type(pl.get("storage_method_changes")) is int and pl["storage_method_changes"]==0 and
                pl.get("original_bundle_reference")=="verified_original_hash_plus_archived_bundle_digest")
    if pl.get("all_retained_payloads_match") is True:
        if (pl.get("status")!="PAYLOADS_MATCH" or control.get("status")!="PAYLOADS_MATCH" or
                pl.get("original_sha256")!=OWNER or not sha(cs) or cs==OWNER or
                any(type(pl.get(k)) is not int or pl[k]!=162 for k in ("entries_verified","original_entries","comparison_entries")) or
                pl.get("original_bundle_reference")!="verified_original_hash_plus_archived_bundle_digest"):
            fail.append("unbound_full_payload_claim")
    if pl.get("storage_methods_match") is True and (type(pl.get("storage_method_changes")) is not int or pl["storage_method_changes"]!=0):
        fail.append("contradictory_storage_method_claim")
    if not payload_ok:unknown.append("full_unchanged_control_not_confirmed")
    pm,cm=meta(original.get("package_metadata")),meta(control.get("package_metadata"))
    md_ok=bool(pm and cm and pm==cm)
    if control.get("package_version_match") is not None:
        if type(control["package_version_match"]) is not bool or not (pm and cm) or control["package_version_match"]!=md_ok:
            fail.append("contradictory_package_version_claim")
    if payload_ok and pm and cm and pm!=cm:fail.append("identical_manifest_but_metadata_disagreement")
    if not md_ok:unknown.append("package_or_version_not_confirmed")
    ih=installed.get("base_sha256");single=type(installed.get("apk_path_count")) is int and installed["apk_path_count"]==1
    path_ok=(installed.get("status")=="EXACT_SINGLE_BASE_CONTENT_HASH" and single and sha(ih))
    if installed.get("status")=="EXACT_SINGLE_BASE_CONTENT_HASH" and not path_ok:fail.append("unbound_installed_hash_claim")
    eq=bool(path_ok and sha(cs) and ih==cs)
    for k,recomputed,evidenced in (("matches_original",ih==OWNER,path_ok),("matches_control",eq,path_ok and sha(cs))):
        flag=installed.get(k)
        if flag is not None and (type(flag) is not bool or not evidenced or flag!=recomputed):
            fail.append("contradictory_"+k)
    if not eq:unknown.append("installed_single_base_not_exact_retained_control")
    cc,ic=cert(sg.get("control")),cert(sg.get("installed"))
    signed_ok=(sg.get("status")=="CONTROL_CHECKED" and bool(cc and ic and cc==ic))
    flag=sg.get("installed_certificate_match")
    if flag is not None:
        # Old report-only receipts lack the stricter profile; leave their signer
        # relation incomplete rather than calling a legitimate historical receipt invalid.
        rawc=obj(sg.get("control")).get("cert_sha256")
        rawi=obj(sg.get("installed")).get("cert_sha256")
        if type(flag) is not bool or not (sha(rawc) and sha(rawi)) or flag!=(rawc==rawi) or sg.get("status")!="CONTROL_CHECKED":
            fail.append("contradictory_installed_certificate_match")
    if eq and cc and ic and cc!=ic:fail.append("identical_apk_bytes_but_different_single_cert_claim")
    if not signed_ok:unknown.append("ordinary_sdk_signer_identity_not_confirmed")
    for k in ("signature_verified","installed_identity_verified","gameplay_verified","rollback_verified","trial_authorized"):
        if k in pl and pl[k] is not False:
            fail.append("payload_tool_claimed_unrelated_authority")
            break
    if fail:classification="INVALID_CONTRADICTORY_RECEIPT"
    elif unknown:classification="INCOMPLETE_REPORTED_BASELINE"
    else:classification="COMPLETE_REPORTED_BASELINE_RELATION"
    return {"schema":"cf-release-receipt-review-v1","classification":classification,
            "inconsistent_fields":sorted(set(fail)),"missing_reported_relations":sorted(set(unknown)),
            "reported_only":True,"actual_file_or_device_verified":False,
            "release_status":"HOLD","trial_authorized":False,"rollback_verified":False,
            "remaining_independent_gates":["retained_control_proven_playable_on_this_device",
                "ordinary_package_signature_alignment_and_version_of_named_candidate",
                "native_loader_and_unwind_authority","non_destructive_return_and_save_compatibility",
                "owner_approval_and_observed_narrow_gameplay_opportunity"]}

def read_json(path):
    with open(path,"rb") as f: data=f.read(LIMIT+1)
    if len(data)>LIMIT:raise ValueError("receipt too large")
    def no_duplicates(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError("duplicate JSON key")
            d[k]=v
        return d
    return json.loads(data,object_pairs_hook=no_duplicates)

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("receipt",help="small previously returned JSON file; no APK or device")
    a=p.parse_args(argv)
    try:r=analyze(read_json(a.receipt))
    except (OSError,ValueError,TypeError,RecursionError):
        r={"schema":"cf-release-receipt-review-v1","classification":"UNREADABLE_OR_INVALID_JSON",
           "reported_only":True,"release_status":"HOLD","trial_authorized":False,"rollback_verified":False}
    print(json.dumps(r,indent=2,sort_keys=True));return 0 if r["classification"]=="COMPLETE_REPORTED_BASELINE_RELATION" else 2
if __name__=="__main__":sys.exit(main())

#!/usr/bin/env python3
"""Independent replay of exact authored signer-output parser functions, no APK or SDK action."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import sys

OLD="a7610ffe1e97132b746cb5733b40aa5d23577c6d91f158869aab2489be205791"
NEW="423fe131d0e27b5b8c5fa7ec1b27e3a688aa46dfb1cf172ab720a3c885ca3321"
CERT="a"*64
POS="Verifies\nVerified using v1 scheme (JAR signing): true\nNumber of signers: 1\n"
DIG="Signer #1 certificate SHA-256 digest: "+CERT+"\n"

def extract(source,expected,names,variables=()):
    assert hashlib.sha256(source.encode()).hexdigest()==expected,"wrong pinned source"
    tree=ast.parse(source)
    selected=[]
    for n in tree.body:
        if isinstance(n,ast.FunctionDef) and n.name in names:selected.append(n)
        elif isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in variables:
            selected.append(n)
    got={n.name if isinstance(n,ast.FunctionDef) else n.targets[0].id for n in selected}
    assert got==set(names)|set(variables),"unexpected source structure"
    return compile(ast.Module(body=selected,type_ignores=[]),"<pinned-authored-functions>","exec")

def run(old,new):
    def need(c,m):
        if not c:raise ValueError(m)
    oldenv={"re":re,"need":need}
    exec(extract(old,OLD,("signer_lines","normalized_sha256","parse_apksigner_report")),oldenv)
    newenv={"re":re,"run_local":lambda *args:None}
    exec(extract(new,NEW,("signer_info",),("CERT","SCHEME")),newenv)
    oldparse=oldenv["parse_apksigner_report"];newparse=newenv["signer_info"]
    cases=[
      ("positive_v1_digest",0,POS+DIG,"","digest","digest"),
      ("positive_v1_missing_display_digest",0,POS,"","separate_jar_leaf_required","unknown"),
      ("colon_fingerprint",0,POS+"Signer #1 certificate SHA-256 digest: "+":".join(["aa"]*32)+"\n","","digest","unknown"),
      ("missing_positive_verifies_line",0,POS.replace("Verifies\n","")+DIG,"","reject","digest"),
      ("contradictory_stderr",0,POS+DIG,"ERROR: Verification failed","reject","digest"),
      ("nonzero_process_even_with_positive_text",1,POS+DIG,"","reject","unknown"),
      ("not_verified_stdout",0,"DOES NOT VERIFY\n"+POS+DIG,"","reject","unknown"),
      ("two_signers",0,POS.replace("Number of signers: 1","Number of signers: 2")+DIG,"","reject","unknown"),
      ("multiple_sdk_signer_range",0,POS+DIG+"Signer (minSdkVersion=28) note\n","","reject","digest"),
      ("v1_and_v2_positive",0,POS+DIG+"Verified using v2 scheme: true\n","","reject","digest"),
      ("all_schemes_false",0,POS.replace("true","false")+DIG,"","reject","unknown"),
      ("conflicting_scheme_same_number",0,POS+DIG+"Verified using v1 scheme: false\n","","reject","unknown")
    ]
    results=[]
    for label,code,stdout,stderr,ex1,ex2 in cases:
        # Old caller uses subprocess.run(check=True): nonzero means parser cannot run.
        if code: a="reject"
        else:
            try:
                v=oldparse(stdout,stderr);a="digest" if v==CERT else ("separate_jar_leaf_required" if v is None else "unexpected")
            except ValueError:a="reject"
        r=newparse(Path("toy-no-file"),lambda *args:(code,stdout,stderr))
        b="digest" if r.get("cert_sha256")==CERT else "unknown"
        assert (a,b)==(ex1,ex2),(label,a,b,ex1,ex2)
        results.append({"fixture":label,"old_v1_parser":a,"wave2_report_only_parser":b})
    return {"schema":"cf-independent-signer-output-replay-v1","all_cases_passed":len(results),"results":results,
            "actual_android_sdk_run":False,"actual_signed_apk_read":False,"release_status":"HOLD"}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("prior_phase2_source",type=Path);p.add_argument("wave2_preflight_source",type=Path)
    a=p.parse_args(argv);print(json.dumps(run(a.prior_phase2_source.read_text(),a.wave2_preflight_source.read_text()),indent=2))
if __name__=="__main__":main()

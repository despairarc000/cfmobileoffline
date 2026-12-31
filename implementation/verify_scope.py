#!/usr/bin/env python3
"""Run the scoped-ownership matrix on local authored C source; no device or game."""
import argparse, hashlib, json, os, subprocess, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent
NAMES = ("phase4_policy.c", "phase4_observation_bridge.c", "phase4_callable_abi.c")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline", type=Path, help="optional db49695 implementation directory")
    p.add_argument("--ubsan", action="store_true", help="also run the bounded suite under UBSan")
    p.add_argument("--mutations", action="store_true", help="drop each one of the five identity fields in both new checks and require detection")
    args = p.parse_args()
    pins = json.loads((ROOT/"upstream_pins.json").read_text())
    if args.baseline:
        for n in [*NAMES, *(n[:-1]+"h" for n in NAMES)]:
            if hashlib.sha256((args.baseline/n).read_bytes()).hexdigest() != pins[n]:
                raise ValueError("wrong archived source: "+n)
    with tempfile.TemporaryDirectory(prefix="cf-policy-scope-") as tmp:
        for path,old in ([(args.baseline,True)] if args.baseline else [])+[(ROOT,False)]:
            for mode,extra in [("optimized", ["-O2"])] + ([("ubsan", ["-O1","-fsanitize=undefined","-fno-sanitize-recover=undefined"])] if args.ubsan else []):
                # Locate headers through the selected source directory, including for the external fixture.
                fixture = Path(tmp)/"ownership_fixture.c"
                fixture.write_bytes((ROOT/fixture.name).read_bytes())
                exe = Path(tmp)/"scope-check"
                subprocess.run([os.environ.get("CC","cc"),"-std=c11","-Wall","-Wextra","-Werror","-pedantic",*extra,
                               "-I",str(path),*(str(path/n) for n in NAMES),str(fixture),"-o",str(exe)],check=True)
                result = subprocess.run([str(exe)]+(["--baseline"] if old else []),text=True,capture_output=True)
                print("baseline" if old else "candidate",mode,result.stdout.strip(),flush=True)
                if result.returncode:
                    raise SystemExit(result.stderr[:1500] or "unexpected regression result")
        if args.mutations:
            fields = ("scene","round","slot","birth","epoch")
            work = Path(tmp)/"mutants"
            work.mkdir()
            for n in [*NAMES, *(n[:-1]+"h" for n in NAMES)]:
                (work/n).write_bytes((ROOT/n).read_bytes())
            original = (ROOT/"phase4_policy.c").read_text()
            for omitted in fields:
                code = original
                for expr, rhs in (("scope_eq(b->scope,p->owner)","p->owner"),("scope_eq(b->scope,p->offer.token.owner)","p->offer.token.owner")):
                    if code.count(expr) != 1: raise ValueError("candidate guards changed; repair mutation definition")
                    body = "("+ "&&".join("b->scope."+f+"=="+rhs+"."+f for f in fields if f!=omitted)+")"
                    code = code.replace(expr,body)
                (work/"phase4_policy.c").write_text(code)
                exe=Path(tmp)/"mutant-check"
                subprocess.run([os.environ.get("CC","cc"),"-std=c11","-Wall","-Wextra","-Werror","-pedantic","-O2",
                                "-I",str(work),*(str(work/n) for n in NAMES),str(fixture),"-o",str(exe)],check=True)
                run=subprocess.run([str(exe)],text=True,capture_output=True)
                numbers=dict(item.split("=") for item in run.stdout.strip().split())
                if run.returncode!=1 or int(numbers.get("cross_owner_failures",0))<=0 or numbers.get("control_failures")!="0":
                    raise RuntimeError("unexpected mutation result: "+omitted)
                print("omitted",omitted,"detected in",numbers["cross_owner_failures"],"histories",flush=True)
if __name__ == "__main__":
    main()

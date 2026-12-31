#!/usr/bin/env python3
"""Compare existing CF9.99 authored catalogs; does not read or write a game file.
Usage: python3 check_mode_oracles.py OFFLINE_AI_MODE_WIRING.json  (or - for stdin).
The Git blob pin detects accidental data/version mixes, not game authenticity.
"""
import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

WIRING = "44ff816eb108e752af52276a6c40cabf61634287"
MODES = (0, 1, 2, 4, 5, 6, 7, 8, 9)
ORDINARY = (1, 4, 7, 8)
ACTORS = {"TD": ("grs", "bls"), "GR": ("rl",), "dz": ("grs", "bls")}

def confirmed_difference(left, right, keys):
    # Missing means unobserved, not False.
    return any(k in left and k in right and left[k] != right[k] for k in keys)

def report(w):
    ordered = defaultdict(list)
    values = defaultdict(dict)
    for r in w["mode_activations"]:
        mode, key, value = r["mode_sa"], (r["operation"], r["field"]), r["value"]
        if value not in ("0", "1") or key[0] not in ("active", "enabled"):
            raise ValueError("unrecognized setter value or operation")
        ordered[mode].append((key, value))
        values[mode][key] = value  # post-prefix request, not observed engine state
    if sorted(values) != list(MODES):
        raise ValueError("unexpected selector domain")
    all_keys = set.union(*(set(row) for row in values.values()))
    active = {k for k in all_keys if k[0] == "active"}
    enable = all_keys - active
    def projection(modes, keys):
        pairs = list(itertools.combinations(modes, 2))
        unknown = [list(p) for p in pairs if not confirmed_difference(
            values[p[0]], values[p[1]], keys)]
        return {"total_pairs": len(pairs), "separated": len(pairs)-len(unknown),
                "not_separated": unknown}
    names, sigs, roots = defaultdict(set), defaultdict(set), defaultdict(set)
    entries = []
    for m in w["manager_wiring"]:
        owner = m["manager"]
        for field in ACTORS[owner]:
            for a in m["prefab_registries"][field]:
                root = (a["file"], a["path_id"])
                sig = tuple(sorted(c["class"] for c in a["application_components"] if c["enabled"]))
                names[a["name"]].add(owner)
                sigs[sig].add(owner)
                roots[root].add(owner)
                entries.append((owner, a["name"], root, sig))
    # Count entries, not projected runtime frequencies or estimated error rates.
    by_owner = {}
    for owner in ACTORS:
        e = [x for x in entries if x[0] == owner]
        by_owner[owner] = {"entries":len(e),"cross_family_name":sum(len(names[x[1]])>1 for x in e)}
    observation_keys = {
        "all": all_keys, "active_only": active, "enabled_only": enable,
        "three_managers": {("enabled",x) for x in ("td","grd","dz")},
        "three_managers_and_tdhps": {("enabled",x) for x in ("td","grd","dz","tdhps")}}
    ans = {
      "schema":"cf-cross-mode-static-observation-oracles-v1", "wiring_git_blob":WIRING,
      "records":sum(map(len,ordered.values())), "modes":list(MODES),
      "field_counts":{"active":len(active),"enabled":len(enable)},
      "projections":{name:projection(MODES,keys) for name,keys in observation_keys.items()},
      "ordinary_active_only":projection(ORDINARY,active),
      "td_ordered_requests_equal_after_omitting_site":ordered[1] == ordered[7],
      "td_ordered_lengths":[len(ordered[m]) for m in (1,7)],
      "grd_explicitly_disabled_by":[m for m in MODES if values[m].get(("enabled","grd"))=="0"],
      "grd_explicitly_enabled_by":[m for m in MODES if values[m].get(("enabled","grd"))=="1"],
      "prefabs":{"entries":len(entries),"distinct_roots":len(roots), "distinct_names":len(names),
                 "names_by_number_of_families":dict(sorted(Counter(map(len,names.values())).items())),
                 "cross_family_name_entries":sum(len(names[e[1]])>1 for e in entries),
                 "owners":by_owner, "cross_family_roots":sum(len(v)>1 for v in roots.values()),
                 "enabled_component_class_sets":[{"classes":list(k),"owners":sorted(v)}
                    for k,v in sorted(sigs.items())]}
    }
    return ans

def main(args):
    if len(args)!=1: raise SystemExit(__doc__)
    raw = sys.stdin.buffer.read() if args[0]=="-" else Path(args[0]).read_bytes()
    blob = hashlib.sha1(("blob %d\0" % len(raw)).encode("ascii")+raw).hexdigest()
    if blob!=WIRING: raise SystemExit("source pin mismatch; no report produced")
    print(json.dumps(report(json.loads(raw)),indent=2,sort_keys=True))
if __name__=="__main__":
    main(sys.argv[1:])

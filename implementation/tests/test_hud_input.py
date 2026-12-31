"""Synthetic archive fixtures only; execute with PYTHONPATH=implementation."""
import hashlib
import io
import unittest
from unittest.mock import patch
import probe_hud_input as h
import collect_map_metadata as b
from test_visual_sample import p,s,ptr,go,file,pack

def fixture(modules=("TouchInputModule",), enabled=True, active=True,
            broken_owner=False, ext="scripts.assets", include_script=True,
            wrong_namespace=False, wrong_assembly=False, bad_script_ptr=False,
            short_prefix=False):
    cids=[11]+list(range(12,12+len(modules)))+[99,100]
    script_ids=[(pid,('EventSystem',*modules,'FP_Lookpad','FP_Joystick')[i])
                for i,pid in enumerate(cids)]
    primary=[]; ext_records=[]
    for pid,name in script_ids:
        ns="UnityEngine.EventSystems" if pid<99 else ""
        assembly="UnityEngine.UI.dll" if pid<99 else "Assembly-CSharp.dll"
        if wrong_namespace and pid==12:ns="Other"
        if wrong_assembly and pid==12:assembly="Other.dll"
        # Real target identity in external; colliding local script ID with different class.
        ext_records.append((pid,115,s("unimportant display")+bytes(20)+s(name)+s(ns)+s(assembly)))
        script=(1,pid)
        if bad_script_ptr and pid==12:script=(2,pid)
        body=ptr((0,1 if pid<99 else 2))+p("B3x",int(enabled or pid!=12))+ptr(script)+s("")
        if short_prefix and pid==12:body=body[:24]
        primary.append((pid+1000,114,body))
        primary.append((pid,115,s(name)+bytes(20)+s("Unrelated")+s(ns)+s(assembly)))
    owner=[(0,pid+1000) for pid in cids if pid<99 and not(broken_owner and pid==12)]
    first=go("system",owner)
    if not active:first=first[:-1]+b"\0"
    primary += [(1,1,first),(2,1,go("controls",[(0,1099),(0,1100)]))]
    root=file(primary,[ext])
    nodes=[("level9",root)]
    if include_script:nodes.append(("scripts.assets",file(ext_records)))
    apk,ident=pack(nodes)
    return apk,ident,root

def collect(fx,**changes):
    apk,identity,root=fx
    opts={"SCENES":{"level9":(len(root),hashlib.sha256(root).hexdigest())}}
    opts.update(changes)
    with patch.multiple(h,**opts):
        x=io.BytesIO(apk)
        out=h.inspect(x,identity,b.get_decoder()[1],"level9")
        assert x.getvalue()==apk
        return out

class Cases(unittest.TestCase):
    def test_legacy(self):
        r=collect(fixture())
        self.assertEqual(r["input_module_summary"]["classification"],"legacy_candidate")
        self.assertEqual(r["input_module_summary"]["runtime_route"],"unknown")
        self.assertEqual(r["script_identities_resolved"],4)
        rows=r["owner_backlinks_verified_rows"]
        self.assertEqual(len(rows),4)
        self.assertEqual({x["script"]["node"] for x in rows},{"scripts.assets"})
        self.assertEqual({x["owner"]["node"] for x in rows},{"level9"})
        self.assertTrue(r["source_sha_rechecked"])
        self.assertFalse(r["raw_content_exported"])
    def test_standalone(self):
        r=collect(fixture(modules=("StandaloneInputModule",)))
        self.assertEqual(r["input_module_summary"]["classification"],"standalone_candidate")
    def test_multiple(self):
        for mods in (("TouchInputModule","StandaloneInputModule"),("TouchInputModule","TouchInputModule")):
            with self.subTest(mods=mods):
                self.assertEqual(collect(fixture(modules=mods))["input_module_summary"]["classification"],
                                 "multiple_enabled_serialized_candidates")
    def test_disabled_and_inactive(self):
        for opts in ({"enabled":False},{"active":False}):
            r=collect(fixture(**opts))
            self.assertEqual(r["input_module_summary"]["classification"],"none_confirmed_in_scanned_scene")
            self.assertEqual(r["input_module_summary"]["runtime_route"],"unknown")
    def test_script_identity(self):
        for opts in ({"wrong_namespace":True},{"wrong_assembly":True}):
            r=collect(fixture(**opts))
            self.assertNotIn("TouchInputModule",r["selected_count_before_owner_check"])
            self.assertEqual(r["input_module_summary"]["classification"],"none_confirmed_in_scanned_scene")
    def test_unresolved(self):
        for opts in ({"ext":"archive:/x/scripts.assets"},{"include_script":False},{"bad_script_ptr":True},
                     {"short_prefix":True},{"broken_owner":True}):
            with self.subTest(opts=opts):
                r=collect(fixture(**opts))
                self.assertTrue(r["unresolved_record_reasons"])
                self.assertEqual(r["input_module_summary"]["scan_coverage"],"partial")
                self.assertEqual(r["input_module_summary"]["runtime_route"],"unknown")
    def test_source_mismatch(self):
        with self.assertRaisesRegex(h.Refused,"scene_node_identity"):
            collect(fixture(),SCENES={"level9":(1,"0"*64)})
    def test_budget(self):
        with self.assertRaisesRegex(h.Refused,"node_size_bound"):
            collect(fixture(),MAX_FILE=10)
        with self.assertRaisesRegex(h.Refused,"decode_budget"):
            collect(fixture(),MAX_DECODE=1)
        out=collect(fixture(),MAX_RESIDENT=len(fixture()[2]))
        self.assertTrue(out["unresolved_record_reasons"])
        self.assertEqual(out["input_module_summary"]["scan_coverage"],"partial")
    def test_row_cap(self):
        out=collect(fixture(),MAX_ROWS=1)
        self.assertEqual(out["truncated_rows"],3)
        self.assertEqual(out["input_module_summary"]["scan_coverage"],"partial")
    def test_owner_identity_exact_node(self):
        def row(kind,node):
            return {"kind":kind,"owner":{"node":node,"path_id":"5"},"enabled_serialized":True,"owner_active_self":True}
        r=h.classify([row("EventSystem","level9"),row("TouchInputModule","elsewhere")],True)
        self.assertEqual(r["classification"],"none_confirmed_in_scanned_scene")
if __name__=="__main__":unittest.main()

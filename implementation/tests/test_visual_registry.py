"""New registry-join tests with invented serialized files; never the original APK."""
import contextlib
import hashlib
import io
import json
import os
import sys
import unittest
from unittest.mock import patch
import collect_map_metadata as b
import probe_visual_sample as v
import probe_visual_registry as g
from test_visual_sample import file,pack,p,s,ptr,go

def candidate(pid,itemid,name):
    return [(pid,1,go(name,[(0,itemid)])),
            (itemid,114,ptr((0,pid))+p("B3x",1)+ptr((1,6))+s("")+
             p("f",1.0)+ptr((0,7))+ptr((0,0))*2+p("if",1,1.0))]

def fixture(*,swap=False,wrong_fid=False,bad_scene=False,script_cls="gose",
            wrong_owner=False,external_name=v.ROOT_FILE,extra_tail=b"",
            wrong_name=False,short_bank=False,script_external="scripts.assets",script_namespace="",
            script_assembly="Assembly-CSharp.dll",slot_null=False):
    scene="level9";pid=g.SCENES[scene][0]
    root=[]
    for i,(fid,model_pid,name) in enumerate(g.BANKS["nanwen1"][:2]):
        root+=candidate(model_pid,30001+i,"not matched" if wrong_name and i==1 else name)
    root.extend([(7,1,go("effect",[(0,10),(0,11)])),
                 (10,4,ptr((0,7))+bytes(40)+p("i",0)+ptr((0,0))),
                 (11,120,ptr((0,7))+bytes(24))])
    primary=file(root,["scripts.assets"])
    scripts=file([(6,115,s("ignored")+bytes(20)+s("iteme")+s("")+s("Assembly-CSharp")),
                  (40,115,s("ignored")+bytes(20)+s(script_cls)+s(script_namespace)+s(script_assembly))])
    payload=ptr((0,2))+p("B3x",1)+ptr((1,40))+s("")
    for field in g.FIELDS:
        refs=[(r[0],r[1]) for r in g.BANKS.get(field,[])]
        if field=="nanwen1":
            if swap: refs[0],refs[1]=refs[1],refs[0]
            if wrong_fid: refs[0]=(1,refs[0][1])
            if short_bank: refs=refs[:-1]
            if slot_null: refs[0]=(0,0)
        payload+=p("i",len(refs))+b"".join(map(ptr,refs))
    scenecontents=file([(2,1,go("registry",[] if wrong_owner else [(0,pid)])),
                        (pid,114,payload+extra_tail)],[script_external,external_name])
    scenes={scene:[pid,len(scenecontents),hashlib.sha256(scenecontents).hexdigest()]}
    if bad_scene: scenes[scene][2]="0"*64
    return (*pack([(scene,scenecontents),(v.ROOT_FILE,primary),("scripts.assets",scripts)]),
            primary,scenes)

def collect(*,bank="nanwen1",slot=0,**kwargs):
    apk,ident,node,scenes=fixture(**kwargs)
    with patch.multiple(v,ROOT_BYTES=len(node),ROOT_SHA=hashlib.sha256(node).hexdigest()),patch.object(g,"SCENES",scenes):
        f=io.BytesIO(apk)
        result=g.inspect(f,ident,b.get_decoder()[1],"level9",bank,slot)
        assert f.getvalue()==apk
        return result

class Join(unittest.TestCase):
    def test_archived_bank_catalog_32_rows_unique(self):
        rows=g.archived_rows()
        self.assertEqual([len(rows[k]) for k in g.BANKS],[20,4,8])
        self.assertEqual(len({r["model_path_id"] for rs in rows.values() for r in rs}),32)
        with patch.object(sys,"argv",["probe_visual_registry.py","--list"]),contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(g.main(),0)
            self.assertEqual(json.loads(out.getvalue())["evidence"],"archived_index_not_new_collection")

    def test_two_distinct_static_join_choices(self):
        for idx in range(2):
            with self.subTest(idx=idx):
                r=collect(slot=idx)
                self.assertEqual(r["selection_status"],"verified_static_registry_to_model")
                self.assertEqual(r["visual"]["sample"]["path_id"],str(g.BANKS["nanwen1"][idx][1]))
                self.assertEqual(r["visual"]["subjects"][0]["renderer_components"][0]["class"],"LineRenderer")
                self.assertIsNone(r["actual_live_model"])
                self.assertTrue(r["source_sha_rechecked"])
                self.assertEqual(sum(len(x["slots"]) for x in r["registry"]["banks"].values()),32)

    def test_no_guess_same_basename_alias(self):
        r=collect(external_name="archive:/fixture/"+v.ROOT_FILE)
        self.assertEqual(r["registry_status"],"decoded_static")
        self.assertIsNone(r["visual"])
        self.assertTrue(r["registry"]["banks"]["nanwen1"]["matches_archived_tuples"])

    def test_wrong_slot_order_file_id_null_refuse_selection(self):
        for key in ("swap","wrong_fid","slot_null"):
            with self.subTest(key=key):
                r=collect(**{key:True})
                self.assertEqual(r["registry_status"],"decoded_static")
                self.assertIsNone(r["visual"])
                self.assertFalse(r["registry"]["banks"]["nanwen1"]["matches_archived_tuples"])

    def test_peer_bank_drift_keeps_known_independent_slot(self):
        r=collect(short_bank=True)
        self.assertFalse(r["registry"]["banks"]["nanwen1"]["matches_archived_tuples"])
        self.assertEqual(r["selection_status"],"verified_static_registry_to_model")
        self.assertIsNotNone(r["visual"])
        r=collect(short_bank=True,slot=19)
        self.assertEqual(r["reason"],"missing_selected_slot")

    def test_external_script_refusal_preserves_bounded_identity_diagnostics(self):
        r=collect(script_external="archive:/fixture/scripts.assets")
        self.assertEqual(r["registry_status"],"unresolved")
        self.assertEqual(r["registry_identity_progress"]["script_reference"]["resolution"],"unresolved_external")
        self.assertEqual(r["registry_identity_progress"]["script_reference"]["basename_candidates_only"],["scripts.assets"])
        self.assertEqual(r["registry_identity_progress"]["native_class"],"MonoBehaviour")
        self.assertIsNone(r["visual"])
        self.assertIsNone(r["registry"])

    def test_wrong_script_namespace_owner_tail_all_refuse_schema(self):
        for kw in (dict(script_cls="fake"),dict(script_namespace="fake"),dict(script_assembly="other"),
                   dict(wrong_owner=True),dict(extra_tail=b"x")):
            with self.subTest(kw=kw):
                r=collect(**kw)
                self.assertEqual(r["registry_status"],"unresolved")
                self.assertIsNone(r["visual"])

    def test_wrong_root_name_or_missing_root_stops_selected_join(self):
        r=collect(slot=1,wrong_name=True)
        self.assertEqual(r["registry_status"],"decoded_static")
        self.assertIsNone(r["visual"])
        self.assertEqual(r["reason"],"root_name_does_not_match_registry")
        r=collect(slot=2)
        self.assertEqual(r["reason"],"missing_referenced_object")
        self.assertIsNone(r["visual"])

    def test_wrong_scene_digest_refuses_receipt(self):
        with self.assertRaisesRegex(v.Refused,"scene_node_identity"):
            collect(bad_scene=True)

    @unittest.skipUnless(hasattr(os,"memfd_create") and os.path.isdir("/proc/self/fd"),"Linux memory-file fixture")
    def test_registry_cli_on_synthetic_apk(self):
        apk,ident,node,scenes=fixture()
        fd=os.memfd_create("invented-registry-fixture")
        try:
            os.write(fd,apk);buf=io.StringIO()
            with patch.object(g,"SCENES",scenes),patch.object(b,"ORIGINAL",ident),patch.multiple(v,ROOT_BYTES=len(node),ROOT_SHA=hashlib.sha256(node).hexdigest()),patch.object(sys,"argv",["probe_visual_registry.py","/proc/self/fd/"+str(fd),"--scene","level9","--bank","nanwen1","--slot","1"]),contextlib.redirect_stdout(buf):
                self.assertEqual(g.main(),0)
            r=json.loads(buf.getvalue())
            self.assertEqual(r["selection_status"],"verified_static_registry_to_model")
            self.assertEqual(r["visual"]["sample"]["path_id"],str(g.BANKS["nanwen1"][1][1]))
            self.assertNotIn("invented-registry-fixture",buf.getvalue())
            self.assertNotIn("raw_bytes",buf.getvalue())
            self.assertIsNone(r["actual_live_model"])
        finally:
            os.close(fd)

    def test_invalid_slot_cli_and_no_apk(self):
        with patch.object(sys,"argv",["probe_visual_registry.py","/dev/null","--slot","99"]),contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as ctx: g.main()
            self.assertEqual(ctx.exception.code,2)
        with patch.object(sys,"argv",["probe_visual_registry.py","/dev/null"]),contextlib.redirect_stderr(io.StringIO()) as out:
            self.assertEqual(g.main(),2)
            self.assertEqual(json.loads(out.getvalue())["reason"],"apk_size")

if __name__=="__main__": unittest.main()

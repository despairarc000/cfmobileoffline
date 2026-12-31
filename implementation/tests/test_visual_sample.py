"""Synthetic data only; CLI and full compressed archive exercised. No game assets."""
import contextlib
import ctypes
import ctypes.util
import hashlib
import io
import json
import os
import struct
import sys
import unittest
from unittest.mock import patch
import zipfile
import zlib
import probe_visual_sample as v
import collect_map_metadata as b

def p(fmt,*values):
    return struct.pack("<"+fmt,*values)

def z(s):
    return s.encode()+b"\0"

def s(s):
    data=s.encode()
    return p("I",len(data))+data+bytes(-len(data)%4)

def ptr(x):
    return p("iq",*x)

def go(name,component):
    return p("i",len(component))+b"".join(map(ptr,component))+p("I",4)+s(name)+p("HB",0,1)

def file(records, extern=(),version=22):
    meta=bytearray(z("2020.3.12f1c1")+p("iB",13,0))
    types=list(dict.fromkeys(cid for _,cid,_ in records))
    meta+=p("i",len(types))
    for cid in types: meta+=p("iBh",cid,0,-1)+bytes(32 if cid==114 else 16)
    meta+=p("i",len(records))
    data=bytearray()
    for pid,cid,raw in records:
        meta+=bytes(-len(meta)%4)
        data+=bytes(-len(data)%8)
        meta+=p("qqIi",pid,len(data),len(raw),types.index(cid))
        data+=raw
    meta+=p("ii",0,len(extern))
    for name in extern:
        meta+=b"\0"+bytes(16)+p("i",0)+z(name)
    meta+=p("i",0)+b"\0"
    off=(48+len(meta)+15)&~15
    head=struct.pack(">IIIIB3xIQQQ",0,0,version,0,0,len(meta),off+len(data),off,0)
    return head+meta+bytes(off-len(meta)-48)+data

def pack(records):
    try:
        import lz4.block
        comp=lambda x:lz4.block.compress(x,store_size=False)
    except ImportError:
        lib=ctypes.CDLL(ctypes.util.find_library("lz4") or "liblz4.so")
        f=lib.LZ4_compress_default
        f.argtypes=(ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int)
        f.restype=ctypes.c_int
        def comp(x):
            buf=ctypes.create_string_buffer(len(x)+len(x)//255+32)
            n=f(x,buf,len(x),len(buf)); assert n; return buf.raw[:n]
    raw=b"".join(x[1] for x in records)
    blocks=[raw[i:i+128] for i in range(0,len(raw),128)]
    zipped=[comp(x) for x in blocks]
    desc=bytes(16)+struct.pack(">I",len(blocks))
    for x,y in zip(blocks,zipped): desc+=struct.pack(">IIH",len(x),len(y),3)
    desc+=struct.pack(">I",len(records))
    off=0
    for name,x in records:
        desc+=struct.pack(">QQI",off,len(x),4)+z(name);off+=len(x)
    cd=comp(desc); prefix=b"UnityFS\0"+struct.pack(">I",7)+z("5.x.x")+z("2020.3.12f1c1")
    tail=bytes(-(len(prefix)+20)%16)+cd+b"".join(zipped)
    bundle=prefix+struct.pack(">QIII",len(prefix)+20+len(tail),len(cd),len(desc),0x43)+tail
    fos=io.BytesIO()
    with zipfile.ZipFile(fos,"w") as out: out.writestr(b.ENTRY,bundle,compress_type=0)
    apk=fos.getvalue(); crc=zlib.crc32(bundle)
    return apk,b.Identity(hashlib.sha256(apk).hexdigest(),len(apk),hashlib.sha256(bundle).hexdigest(),
                          len(bundle),crc,crc,len(blocks),len(records))

def fixture(effect=(0,7), owner=(0,26751), renderer_owner=(0,7), script=(1,6),
            root_name="ak12 (1)", root_c=((0,4),), cls="iteme", namespace="",assembly="Assembly-CSharp.dll",
            ext="scripts.assets", include_script=True, tail=b"", renderer=96,wrong_effect=False,
            body_override=None, child=False, bad_parent=False, bad_comp=False, cycle=False):
    header=ptr(owner)+p("B3x",1)+ptr(script)+s("")
    rest=p("f",0.5)+ptr(effect)+ptr((0,0))*2+p("if",9,1.0)
    item=header+rest+tail if body_override is None else body_override
    tr=lambda who,kids,parent:ptr((0,who))+bytes(40)+p("i",len(kids))+b"".join(ptr((0,k)) for k in kids)+ptr((0,parent))
    record=[(26751,1,go(root_name,root_c)),(4,114,item),(5,114,item),
            (6,115,s("label")+bytes(20)+s("unrelated")+s("")+s("Assembly-CSharp")),
            (7,1 if not wrong_effect else 4,go("sample effect",[(0,10)]+([] if child else [(0,11)]))),
            (10,4,tr(7,[30] if child else [],30 if cycle else 0)),
            (11,renderer,ptr(renderer_owner)+bytes(24))]
    if child:
        record += [(20,1,go("nested fx",[(0,11)]+([] if bad_comp else [(0,30)]))),
                   (30,4,tr(20,[10] if cycle else [],77 if bad_parent else 10))]
    primary=file(record,[ext])
    other=file([(6,115,s("ignored display name")+bytes(20)+s(cls)+s(namespace)+s(assembly))])
    nodes=[(v.ROOT_FILE,primary)]+([("scripts.assets",other)] if include_script else [])
    return *pack(nodes),primary

def collect(fx,**overrides):
    apk,ident,root=fx
    opt=dict(ROOT_BYTES=len(root),ROOT_SHA=hashlib.sha256(root).hexdigest())
    opt.update(overrides)
    with patch.multiple(v,**opt):
        stream=io.BytesIO(apk)
        result=v.inspect(stream,ident,b.get_decoder()[1])
        assert stream.getvalue()==apk
        return result

class Cases(unittest.TestCase):
    def test_same_numeric_id_in_two_files(self):
        out=collect(fixture())
        self.assertEqual(out["binding_status"],"resolved_static")
        row=out["subjects"][0]
        self.assertEqual(row["script"]["node"],"scripts.assets")
        self.assertEqual(row["direct_effect"]["path_id"],"7")
        self.assertEqual(row["renderer_components"][0]["class"],"TrailRenderer")
        self.assertIsNone(out["visible_streak"])
        self.assertIsNone(out["actual_selected_model"])
        self.assertTrue(out["source_sha_rechecked"])
        self.assertFalse(out["raw_content_exported"])

    def test_null_is_not_unresolved(self):
        explicit=collect(fixture(effect=(0,0)))
        self.assertEqual(explicit["binding_status"],"explicit_null")
        for args in (dict(effect=(1,0)),dict(effect=(0,999)),dict(effect=(2,7)),dict(wrong_effect=True)):
            with self.subTest(args=args):
                a=collect(fixture(**args));self.assertEqual(a["binding_status"],"inconclusive")
                self.assertTrue(a["incomplete"])

    def test_no_basename_fallback(self):
        for kw in (dict(ext="archive:/x/scripts.assets"),dict(include_script=False)):
            with self.subTest(kw=kw):
                r=collect(fixture(**kw));self.assertEqual(r["incomplete"],["unresolved_external"])

    def test_script_identity_not_displayname_or_pathid(self):
        for kw in (dict(cls="different"),dict(namespace="elsewhere"),dict(assembly="Plugin"),
                   dict(script=(0,6))):
            with self.subTest(kw=kw):
                r=collect(fixture(**kw));self.assertEqual(r["subjects"],[])

    def test_consume_full_component_or_abstain(self):
        for kw in (dict(tail=b"x"),dict(body_override=b"\0"),dict(owner=(1,26751))):
            with self.subTest(kw=kw):
                r=collect(fixture(**kw));self.assertTrue(r["incomplete"]);self.assertFalse(r["subjects"])

    def test_two_transforms_is_incomplete_not_absence(self):
        r=collect(fixture(renderer=4))["subjects"][0]
        self.assertEqual(r["hierarchy_coverage"],"incomplete")
        self.assertIn("no_single_supported_transform",r["renderer_unknown"])

    def test_nested_renderer_needs_reciprocal_transform(self):
        for kw in ({},{"bad_parent":True},{"bad_comp":True},{"cycle":True}):
            with self.subTest(kw=kw):
                r=collect(fixture(child=True,renderer_owner=(0,20),**kw))["subjects"][0]
                self.assertEqual(r["hierarchy_coverage"],"incomplete" if kw else "listed_effect_subtree")
                matches=r["renderer_components"]
                if kw.get("bad_parent") or kw.get("bad_comp"): self.assertFalse(matches)
                else: self.assertEqual([(x["class"],x["depth"]) for x in matches],[("TrailRenderer",1)])

    def test_root_corrob_and_authentication(self):
        for fx,kw,err in ((fixture(root_name="other"),{},"root_name"),
                          (fixture(),{"ROOT_SHA":"0"*64},"root_node"),
                          (fixture(),{"ROOT_BYTES":8},"root_node")):
            with self.subTest(err=err),self.assertRaisesRegex(v.Refused,err):
                collect(fx,**kw)

    def test_missing_extra_component_never_unique(self):
        r=collect(fixture(root_c=[(0,4),(0,999)]))
        self.assertEqual(r["subjects"][0]["binding"],"resolved_static")
        self.assertEqual(r["binding_status"],"inconclusive")

    def test_ambiguous_or_duplicate_component(self):
        self.assertEqual(collect(fixture(root_c=[(0,4),(0,5)]))["binding_status"],"ambiguous_multiple_items")
        with self.assertRaisesRegex(v.Refused,"component_list"):
            collect(fixture(root_c=[(0,4),(0,4)]))

    def test_renderer_owner_and_render_class(self):
        for kw,expected in ((dict(renderer_owner=(1,7)),[]),(dict(renderer=33),[]),
                            (dict(renderer=120),["LineRenderer"]),(dict(renderer=198),["ParticleSystem"])):
            with self.subTest(kw=kw):
                r=collect(fixture(**kw))["subjects"][0]
                self.assertEqual([x["class"] for x in r["renderer_components"]],expected)
                self.assertEqual(bool(r.get("renderer_unknown")),"renderer_owner" in kw)

    def test_limits_and_incorrect_archive(self):
        fx=fixture()
        for kw,err in (({"MAX_DECODE":128},"decode_budget"),({"MAX_META":12},"metadata_extent")):
            with self.subTest(err=err),self.assertRaisesRegex(v.Refused,err): collect(fx,**kw)
        apk,ident,root=fx
        with self.assertRaisesRegex(v.Refused,"apk_hash"):
            collect((apk[:-1]+bytes([apk[-1]^1]),ident,root))

    @unittest.skipUnless(hasattr(os,"memfd_create") and os.path.isdir("/proc/self/fd"),"Linux memory-file CLI fixture")
    def test_cli_reads_synthetic_archive_and_prints_metadata_only(self):
        apk,identity,root=fixture(child=True,renderer_owner=(0,20))
        fd=os.memfd_create("invented-scene-fixture")
        try:
            os.write(fd,apk);buf=io.StringIO()
            # Only tests replace the pinned fingerprints; no CLI option can.
            with patch.object(b,"ORIGINAL",identity),patch.multiple(v,ROOT_BYTES=len(root),ROOT_SHA=hashlib.sha256(root).hexdigest()),patch.object(sys,"argv",["probe_visual_sample.py","/proc/self/fd/"+str(fd)]),contextlib.redirect_stdout(buf):
                self.assertEqual(v.main(),0)
            receipt=json.loads(buf.getvalue())
            self.assertEqual(receipt["subjects"][0]["renderer_components"][0]["depth"],1)
            self.assertIsNone(receipt["visible_streak"])
            self.assertNotIn("invented-scene-fixture",buf.getvalue())
            self.assertNotIn("nested fx",buf.getvalue())
            self.assertNotIn("sample effect",buf.getvalue())
            self.assertNotIn("raw_bytes",buf.getvalue())
        finally:
            os.close(fd)

    def test_cli_refuses_empty_and_emits_only_reason(self):
        buf=io.StringIO()
        with patch.object(sys,"argv",["probe_visual_sample.py","/dev/null"]),contextlib.redirect_stderr(buf):
            self.assertEqual(v.main(),2)
        self.assertEqual(json.loads(buf.getvalue()),{"status":"no_verified_receipt","reason":"apk_size"})

if __name__=="__main__": unittest.main()

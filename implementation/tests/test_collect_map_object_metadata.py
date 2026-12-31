"""Host synthetic SerializedFile and local bundle metadata tests; no game files."""
import collections
import hashlib
import io
import struct
import unittest
import zipfile
import zlib

import collect_map_metadata as base
import collect_map_object_metadata as obj
from test_collect_map_metadata import compressor

def z(s):
    return s.encode("utf-8")+b"\0"

def serialized(*, types=((1,-1),(114,0),(114,1)), objects=((10,0,8,0),(11,8,8,1),(12,16,8,2)),
               scripts=((0,10),(1,10)), externals=((0,"globalgamemanagers.assets"),),
               version=22, unity="2020.3.12f1c1", endian=0, trees=False,
               bad_tree=False, duplicate_depth=False, unknown_tail=False,
               ref_types=(), bad_flag=False):
    meta=bytearray(z(unity)+struct.pack("<iB",13,2 if bad_flag else int(trees)))
    def append_type(cid,index,ref=False):
        meta.extend(struct.pack("<iBh",cid,0,index))
        if cid in (-1,114) or index>=0:
            meta.extend(b"\0"*16)
        meta.extend(b"\0"*16)
        if trees:
            st=b"Root\0Base\0"
            node=struct.pack("<hBBIIiiiQ",1,0,0,100 if bad_tree else 0,5,0,0,0,0)
            if duplicate_depth:
                node+=node
            meta.extend(struct.pack("<ii",len(node)//32,len(st))+node+st)
            if ref:
                meta.extend(z("Example")+z("Test")+z("Test.dll"))
            else:
                meta.extend(struct.pack("<i",0))
    meta.extend(struct.pack("<i",len(types)))
    for cid,index in types:
        append_type(cid,index)
    meta.extend(struct.pack("<i",len(objects)))
    for row in objects:
        meta.extend(b"\0"*((-len(meta))%4))
        meta.extend(struct.pack("<qqIi",*row))
    meta.extend(struct.pack("<i",len(scripts)))
    for fid,pid in scripts:
        meta.extend(struct.pack("<i",fid))
        meta.extend(b"\0"*((-len(meta))%4))
        meta.extend(struct.pack("<q",pid))
    meta.extend(struct.pack("<i",len(externals)))
    for kind,path in externals:
        meta.extend(z("")+b"\0"*16+struct.pack("<i",kind)+z(path))
    meta.extend(struct.pack("<i",len(ref_types)))
    for cid,index in ref_types:
        append_type(cid,index,True)
    meta.extend(z(""))
    if unknown_tail:
        meta.extend(b"extra")
    offset=(48+len(meta)+15)&~15
    data=b"\xa5"*64
    header=struct.pack(">IIIIQQQB7s",0,0,version,0,len(meta),
                       offset+len(data),offset,endian,b"\0"*7)
    return header+meta+b"\0"*(offset-48-len(meta))+data

def bundle_fixture(records):
    comp=compressor()
    data=b"".join(v for _,v in records)
    blocks=[data[i:i+256] for i in range(0,len(data),256)]
    desc=b"\0"*16+struct.pack(">I",len(blocks))
    for raw in blocks:
        desc+=struct.pack(">IIH",len(raw),len(raw),0)
    desc+=struct.pack(">I",len(records))
    start=0
    for name,raw in records:
        desc+=struct.pack(">QQI",start,len(raw),4)+z(name)
        start+=len(raw)
    enc=comp(desc)
    prefix=b"UnityFS\0"+struct.pack(">I",7)+z("5.x.x")+z("2020.3.12f1c1")
    suffix=enc+data
    bundle=prefix+struct.pack(">QIII",len(prefix)+20+len(suffix),len(enc),len(desc),0x43)+suffix
    file=io.BytesIO()
    with zipfile.ZipFile(file,"w") as zp:
        zp.writestr(base.ENTRY,bundle,compress_type=zipfile.ZIP_STORED)
    apk=file.getvalue()
    crc=zlib.crc32(bundle)
    return apk,base.Identity(hashlib.sha256(apk).hexdigest(),len(apk),
                             hashlib.sha256(bundle).hexdigest(),len(bundle),
                             crc,crc,len(blocks),len(records))

class Metadata(unittest.TestCase):
    def test_stripped_types_and_object_counts(self):
        d=obj.parse_serialized(serialized())
        self.assertEqual(len(d["types"]),3)
        self.assertEqual(len(d["objects"]),3)
        self.assertEqual(d["types"][1][0],114)
        self.assertEqual(d["types"][2][2],1)
        self.assertFalse(d["type_trees"])
        self.assertEqual(d["scripts"],[(0,10),(1,10)])
        self.assertEqual(d["externals"],[(0,"globalgamemanagers.assets")])

    def test_embedded_tree_shape_only(self):
        d=obj.parse_serialized(serialized(trees=True,ref_types=((115,0),)))
        self.assertTrue(d["type_trees"])
        self.assertEqual(d["types"][1][3],1)
        self.assertEqual(d["ref_types"],1)

    def test_defined_native_and_undefined_script_reference_layout(self):
        d=obj.parse_serialized(serialized(types=((115,0),(-1,-1)),objects=((10,0,8,0),),
                                           scripts=((0,10),)))
        self.assertEqual(d["types"][0][2],0)
        self.assertEqual(d["types"][1][0],-1)
        self.assertEqual(obj.parse_serialized(serialized(unity="0.0.0"))["unity"],"0.0.0")

    def test_bad_embedded_tree_string(self):
        with self.assertRaisesRegex(obj.MetadataError,"type_tree_string_index"):
            obj.parse_serialized(serialized(trees=True,bad_tree=True))

    def test_bad_embedded_tree_depth(self):
        with self.assertRaisesRegex(obj.MetadataError,"type_tree_depth"):
            obj.parse_serialized(serialized(trees=True,duplicate_depth=True))

    def test_duplicate_path_id(self):
        with self.assertRaisesRegex(obj.MetadataError,"object_path_null_or_duplicate"):
            obj.parse_serialized(serialized(objects=((10,0,8,0),(10,8,8,1))))

    def test_null_path_id(self):
        with self.assertRaisesRegex(obj.MetadataError,"object_path_null_or_duplicate"):
            obj.parse_serialized(serialized(objects=((0,0,8,0),)))

    def test_invalid_type_index(self):
        for v in (3,-1):
            with self.assertRaisesRegex(obj.MetadataError,"object_type_index"):
                obj.parse_serialized(serialized(objects=((10,0,8,v),)))

    def test_bad_data_extent(self):
        for off,size in ((-1,8),(100,8),(40,80)):
            with self.assertRaisesRegex(obj.MetadataError,"object_data_extent"):
                obj.parse_serialized(serialized(objects=((10,off,size,0),)))

    def test_overlap(self):
        with self.assertRaisesRegex(obj.MetadataError,"object_data_overlap"):
            obj.parse_serialized(serialized(objects=((10,0,8,0),(11,4,8,1))))

    def test_inner_version_endian_revision_and_boolean(self):
        for args,code in (({"version":21},"unsupported_serialized_version"),
                          ({"endian":1},"unsupported_serialized_endian"),
                          ({"unity":"2021.1.0f1"},"unsupported_serialized_unity"),
                          ({"bad_flag":True},"invalid_boolean")):
            with self.assertRaisesRegex(obj.MetadataError,code):
                obj.parse_serialized(serialized(**args))

    def test_invalid_inner_header(self):
        data=bytearray(serialized())
        with self.assertRaisesRegex(obj.MetadataError,"serialized_header_truncated"):
            obj.parse_serialized(data[:47])
        with self.assertRaisesRegex(obj.MetadataError,"serialized_file_size"):
            obj.parse_serialized(data[:-1])
        struct.pack_into(">q",data,32,4)
        with self.assertRaisesRegex(obj.MetadataError,"serialized_metadata_data_extent"):
            obj.parse_serialized(data)

    def test_metadata_truncated_with_full_file(self):
        raw=bytearray(serialized())
        struct.pack_into(">Q",raw,16,30)
        with self.assertRaisesRegex(obj.MetadataError,"metadata_truncated"):
            obj.parse_serialized(raw)

    def test_trailing_nonzero_metadata_refused(self):
        with self.assertRaisesRegex(obj.MetadataError,"serialized_metadata_trailing"):
            obj.parse_serialized(serialized(unknown_tail=True))

    def test_local_and_external_same_id_different_classes(self):
        menu=obj.parse_serialized(serialized())
        external=obj.parse_serialized(serialized(types=((115,-1),),objects=((10,0,8,0),),
                                               scripts=(),externals=()))
        graph={"level0":menu,"globalgamemanagers.assets":external}
        one=obj.resolve_script("level0",1,graph)
        two=obj.resolve_script("level0",2,graph)
        self.assertEqual(one["status"],"target_not_monoscript")
        self.assertEqual(one["target_native_class_id"],1)
        self.assertEqual(two["status"],"target_monoscript_metadata")
        self.assertEqual(two["target_file"],"globalgamemanagers.assets")
        self.assertEqual(two["script_class_name"],"not_decoded")

    def test_basename_hint_never_resolution(self):
        menu=obj.parse_serialized(serialized(externals=((0,"archive:/x/globalgamemanagers.assets"),)))
        external=obj.parse_serialized(serialized(types=((115,-1),),objects=((10,0,8,0),),
                                               scripts=(),externals=()))
        row=obj.resolve_script("level0",2,{"level0":menu,"globalgamemanagers.assets":external})
        self.assertEqual(row["status"],"external_not_resolved")
        self.assertEqual(row["basename_candidates"],["globalgamemanagers.assets"])
        self.assertNotIn("target_native_class_id",row)

    def test_missing_null_and_invalid_script_ref(self):
        for pair,status in (((1,0),"null_path_id"),((3,5),"file_index_unresolved"),
                            ((0,9999),"target_path_missing"),((-1,8),"file_index_unresolved")):
            menu=obj.parse_serialized(serialized(scripts=((0,10),pair)))
            self.assertEqual(obj.resolve_script("level0",2,{"level0":menu})["status"],status)
        menu=obj.parse_serialized(serialized(scripts=((0,10),)))
        self.assertEqual(obj.resolve_script("level0",2,{"level0":menu})["status"],"script_index_unresolved")

    def test_companion_and_buildsettings_identity(self):
        menu=serialized()
        manager=serialized(types=((78,-1),(141,-1)),objects=((14,0,8,0),(25,8,8,1)),
                           scripts=(),externals=())
        scripts=serialized(types=((115,-1),),objects=((10,0,8,0),),scripts=(),externals=())
        apk,ident=bundle_fixture([("level0",menu),("globalgamemanagers",manager),
                                  ("globalgamemanagers.assets",scripts)])
        f=io.BytesIO(apk)
        backend,decode=base.get_decoder()
        d=obj.scan(f,ident,backend,decode,hashlib.sha256(menu).hexdigest(),len(menu))
        self.assertEqual(f.getvalue(),apk)
        self.assertTrue(d["source_sha_rechecked"])
        self.assertFalse(d["raw_content_exported"])
        self.assertTrue(all(row["metadata_status"]=="validated" for row in d["targets"]))
        ms=d["targets"][0]["metadata"]["mono_behaviour_group_sample"]
        self.assertEqual([x["script_reference"]["status"] for x in ms],["target_not_monoscript","target_monoscript_metadata"])
        mgr=d["targets"][1]["metadata"]
        self.assertEqual(mgr["native_class_census"][1],{"id":141,"label":"BuildSettings","count":1})
        self.assertEqual(mgr["build_settings_paths"],"not_decoded")

    def test_wrong_menu_digest_and_wrong_apk(self):
        menu=serialized()
        apk,ident=bundle_fixture([("level0",menu)])
        backend,decode=base.get_decoder()
        with self.assertRaisesRegex(base.BadSource,"menu_node_identity"):
            obj.scan(io.BytesIO(apk),ident,backend,decode,"0"*64,len(menu))
        with self.assertRaisesRegex(base.BadSource,"apk_sha_identity"):
            obj.scan(io.BytesIO(apk[:-1]+b"x"),ident,backend,decode)

    def test_node_memory_bound(self):
        f=io.BytesIO()
        with self.assertRaisesRegex(obj.MetadataError,"node_size_bound"):
            obj.read_node(f,[],("level0",0,obj.MAX_NODE+1),None,500)

    def test_metadata_refusal_not_whole_zip_failure(self):
        menu=serialized(version=21)
        apk,ident=bundle_fixture([("level0",menu)])
        backend,decode=base.get_decoder()
        out=obj.scan(io.BytesIO(apk),ident,backend,decode,hashlib.sha256(menu).hexdigest(),len(menu))
        self.assertEqual(out["targets"][0]["status"],"fully_decoded")
        self.assertEqual(out["targets"][0]["metadata_status"],"refused")
        self.assertEqual(out["targets"][0]["metadata_reason"],"unsupported_serialized_version")
        self.assertNotIn("metadata",out["targets"][0])

if __name__=="__main__":
    unittest.main()

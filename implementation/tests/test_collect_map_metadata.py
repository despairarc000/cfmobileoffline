"""Synthetic fixtures only. No game or vendor files are read."""
import ctypes
import ctypes.util
import hashlib
import io
import struct
import unittest
import zipfile
import zlib

import collect_map_metadata as m

def compressor():
    try:
        from lz4 import block
        return lambda raw: block.compress(raw, store_size=False)
    except ImportError:
        name = ctypes.util.find_library("lz4") or "liblz4.so"
        lib = ctypes.CDLL(name)
        f = lib.LZ4_compress_default
        f.argtypes = (ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int)
        f.restype = ctypes.c_int
        def pack(data):
            dst = ctypes.create_string_buffer(len(data) + len(data)//255+32)
            n = f(data,dst,len(data),len(dst))
            assert n > 0
            return dst.raw[:n]
        return pack

def fixture(*, aligned=True, broken=-1, bad_codec=-1, duplicate=False,
            ambiguous=False, bad_flags=False, crc_stale=True, add_tail=False,
            malformed_directory=False, transform=None):
    raw = bytes((i*73+19)%256 for i in range(1024))
    plain = bytearray(raw)
    # Test scene0 starts mid-block and spans the next block.
    entries = [("level0",123,200),("level0.resS",323,35),
               ("sharedassets0.assets",358,19),("level9",385,75),
               ("level28",600,150),("unused/resource.bin",750,200)]
    if duplicate:
        entries.append(entries[0])
    if ambiguous:
        entries.append(("other/level0",123,200))
    if malformed_directory:
        entries.append(("../level30",900,100))
    comp = compressor()
    blocks = []
    data = []
    for i in range(0,len(plain),256):
        b = bytes(plain[i:i+256])
        j = i//256
        if j == 1:
            encoded, codec = b, 0
        else:
            encoded = comp(b)
            codec = 3
        if j == broken:
            encoded, codec = b"\x11\x00", 3
        if j == bad_codec:
            codec = 63
        blocks.append(struct.pack(">IIH",len(b),len(encoded),codec))
        data.append(encoded)
    desc = b"\x00"*16+struct.pack(">I",len(blocks))+b"".join(blocks)+struct.pack(">I",len(entries))
    for name,off,length in entries:
        desc += struct.pack(">QQI",off,length,4)+name.encode()+b"\x00"
    if add_tail:
        desc += b"unexpected"
    enc = comp(desc)
    prefix = b"UnityFS\x00"+struct.pack(">I",7)+b"5.x.x\x002020.3.12f1\x00"
    header_end = len(prefix)+20
    pad = ((-header_end)%16)*b"\x00" if aligned else b""
    suffix = pad+enc+b"".join(data)
    bundle = prefix+struct.pack(">QIII",header_end+len(suffix),len(enc),len(desc),0x42 if bad_flags else 0x43)+suffix
    archive = io.BytesIO()
    with zipfile.ZipFile(archive,"w") as z:
        z.writestr(m.ENTRY,bundle,compress_type=zipfile.ZIP_STORED)
        z.writestr("classes.dex",b"synthetic")
    apk = archive.getvalue()
    crc = zlib.crc32(bundle)
    recorded = crc
    if crc_stale:
        recorded ^= 0x12345678
        new = bytearray(apk)
        struct.pack_into("<I",new,14,recorded)
        first_central = apk.find(b"PK\x01\x02",len(bundle))
        assert first_central>0
        struct.pack_into("<I",new,first_central+16,recorded)
        apk=bytes(new)
    if transform:
        apk = transform(apk)
    ident=m.Identity(hashlib.sha256(apk).hexdigest(),len(apk),hashlib.sha256(bundle).hexdigest(),
                      len(bundle),recorded,crc,len(blocks),len(entries))
    return apk,ident,raw

class Collector(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.backend,cls.decode=m.get_decoder()

    def call(self, apk, ident, targets=("level0","level9","level28","level30","level23")):
        stream=io.BytesIO(apk)
        result=m.inspect(stream,ident,targets,self.backend,m.get_decoder()[1])
        self.assertEqual(stream.getvalue(),apk)
        self.assertTrue(result["source_sha_rechecked"])
        return result

    def test_aligned_and_stale_crc(self):
        apk,ident,raw=fixture()
        d=self.call(apk,ident)
        r=d["targets"]
        self.assertEqual(len(r),5)
        self.assertEqual(r[0]["serialized_scene"]["sha256"],hashlib.sha256(raw[123:323]).hexdigest())
        self.assertEqual(r[0]["named_resource_candidates"][0]["sha256"],hashlib.sha256(raw[323:358]).hexdigest())
        self.assertEqual(r[0]["named_shared_assets_candidates"][0]["status"],"not_scanned")
        self.assertEqual(r[0]["reference_completeness"],"not_assessed")
        self.assertEqual(r[3]["serialized_scene"]["status"],"missing")
        self.assertFalse(d["raw_content_exported"])

    def test_unaligned(self):
        apk,ident,raw=fixture(aligned=False,crc_stale=False)
        d=self.call(apk,ident,("level9",))
        self.assertEqual(d["targets"][0]["serialized_scene"]["sha256"],hashlib.sha256(raw[385:460]).hexdigest())

    def test_bad_selected_block_never_partial_hash(self):
        apk,ident,raw=fixture(broken=0)
        d=self.call(apk,ident)
        r=d["targets"]
        self.assertEqual(r[0]["serialized_scene"]["status"],"unreadable")
        self.assertIsNone(r[0]["serialized_scene"]["sha256"])
        self.assertEqual(r[0]["serialized_scene"]["block_index"],0)
        self.assertEqual(r[1]["serialized_scene"]["status"],"fully_decoded")

    def test_bad_unselected_block_does_not_taint_scene_receipt(self):
        apk,ident,raw=fixture(broken=3)
        d=self.call(apk,ident,("level0",))
        self.assertEqual(d["targets"][0]["serialized_scene"]["status"],"fully_decoded")

    def test_unknown_selected_codec(self):
        apk,ident,_=fixture(bad_codec=0)
        r=self.call(apk,ident)["targets"][0]["serialized_scene"]
        self.assertEqual(r["reason"],"unknown_codec")
        self.assertIsNone(r["sha256"])

    def test_duplicate_names_fail_closed(self):
        apk,ident,_=fixture(duplicate=True)
        with self.assertRaises(m.BadSource):
            self.call(apk,ident)

    def test_same_basename_ambiguous(self):
        apk,ident,_=fixture(ambiguous=True)
        r=self.call(apk,ident)["targets"][0]["serialized_scene"]
        self.assertEqual(r["status"],"ambiguous")

    def test_malformed_directory(self):
        apk,ident,_=fixture(malformed_directory=True)
        with self.assertRaises(m.BadSource):
            self.call(apk,ident)
        apk,ident,_=fixture(add_tail=True)
        with self.assertRaises(m.BadSource):
            self.call(apk,ident)

    def test_unknown_layout(self):
        apk,ident,_=fixture(bad_flags=True)
        with self.assertRaisesRegex(m.BadSource,"unityfs_layout_flags"):
            self.call(apk,ident)

    def test_wrong_apk_hash(self):
        apk,ident,_=fixture()
        with self.assertRaisesRegex(m.BadSource,"apk_sha_identity"):
            self.call(apk[:-1]+b"x",ident)

    def test_wrong_size(self):
        apk,ident,_=fixture()
        with self.assertRaisesRegex(m.BadSource,"apk_size_identity"):
            self.call(apk+b"x",ident)

    def test_wrong_bundle_hash(self):
        from dataclasses import replace
        apk,ident,_=fixture()
        with self.assertRaisesRegex(m.BadSource,"bundle_content_identity"):
            self.call(apk,replace(ident,bundle_sha="0"*64))

    def test_wrong_bundle_crc(self):
        from dataclasses import replace
        apk,ident,_=fixture()
        with self.assertRaisesRegex(m.BadSource,"bundle_content_identity"):
            self.call(apk,replace(ident,actual_crc=0))

    def test_budget(self):
        apk,ident,_=fixture()
        old=m.MAX_SCAN
        try:
            m.MAX_SCAN=300
            r=self.call(apk,ident,("level0",))["targets"][0]["serialized_scene"]
            self.assertEqual(r["status"],"scan_budget")
            self.assertIsNone(r["sha256"])
        finally:
            m.MAX_SCAN=old

    def test_local_header_metadata_fail(self):
        def mutate(apk):
            a=bytearray(apk)
            struct.pack_into("<I",a,14,0)
            return bytes(a)
        apk,ident,_=fixture(transform=mutate)
        with self.assertRaisesRegex(m.BadSource,"zip_local_header"):
            self.call(apk,ident)

    def test_source_changed_during_collection(self):
        apk,ident,_=fixture()
        stream=io.BytesIO(apk)
        original=m.choose_nodes
        def mutate(*args):
            result=original(*args)
            stream.seek(-1,2)
            stream.write(b"x")
            return result
        try:
            m.choose_nodes=mutate
            with self.assertRaisesRegex(m.BadSource,"source_changed"):
                m.inspect(stream,ident,("level0",),self.backend,m.get_decoder()[1])
        finally:
            m.choose_nodes=original

if __name__ == "__main__":
    unittest.main()

"""Pure synthetic ELF/ZIP fixtures; no original game APK, vendor bytes, or storage writes."""
import hashlib
import io
import struct
import types
import unittest
from unittest import mock
import warnings
import zipfile
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import collect_elf_layout as c

def fixture():
    b=bytearray(0x1600)
    fmt="<16sHHIIIIIHHHHHH"
    ident=b"\x7fELF\x01\x01\x01"+b"\0"*9
    struct.pack_into(fmt,b,0,ident,3,40,1,0,52,0,0x5000000,52,32,8,0,0,0)
    strings=b"\0__android_log_print\0liblog.so\0"
    tags=[(1,strings.index(b"liblog.so")),(5,0x2200),(6,0x2300),
          (10,len(strings)),(11,16),(20,17),(2,8),(23,0x2400),(19,8),(0,0)]
    rows=[(6,52,52,52,256,256,4,4),(1,0,0,0,0x1000,0x1000,5,4096),
          (1,0x1000,0x2000,0x2000,0x500,0x900,6,4096),
          (2,0x1100,0x2100,0x2100,len(tags)*8,len(tags)*8,6,4),
          (4,0x180,0x180,0x180,4,4,4,4),
          (0x6474e551,0,0,0,0,0,6,16),
          (0x70000001,0x200,0x200,0x200,24,24,4,4),
          (0x6474e552,0x1000,0x2000,0x2000,0x100,0x100,6,16)]
    for i,row in enumerate(rows):
        struct.pack_into("<8I",b,52+i*32,*row)
    rel=lambda target,place:(target-place)&0x7fffffff
    for i,(start,second) in enumerate([(0x150,0x80000000),(0x600,rel(0x300,0x20c)),(0x700,1)]):
        struct.pack_into("<II",b,0x200+i*8,rel(start,0x200+i*8),second)
    for i,tag in enumerate(tags):
        struct.pack_into("<II",b,0x1100+i*8,*tag)
    b[0x1200:0x1200+len(strings)]=strings
    struct.pack_into("<IIIBBH",b,0x1310,1,0,0,0x12,0,0)
    struct.pack_into("<II",b,0x1400,0x2280,(1<<8)|22)
    return b

def put(b,offset,fmt,value):
    struct.pack_into(fmt,b,offset,value)
    return b

def zip_fixture(data=None,duplicate=False):
    data=bytes(data if data is not None else fixture())
    f=io.BytesIO()
    with zipfile.ZipFile(f,"w") as z:
        info=zipfile.ZipInfo(c.NATIVE)
        off=30+len(c.NATIVE.encode())+4
        pad=(-off)%4096
        info.extra=struct.pack("<HH",0x1234,pad)+b"\0"*pad
        z.writestr(info,data)
        z.writestr("lib/armeabi-v7a/example.so",b"not an actual .so",compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("ignored.bin",b"not inspected")
        if duplicate:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                z.writestr(c.NATIVE,data)
    return f.getvalue()

class ELFTests(unittest.TestCase):
    def status(self,b,name):
        return c.inspect_elf(b,4096)[name]["status"]

    def test_good_elf(self):
        out=c.inspect_elf(fixture(),4096)
        self.assertTrue(out["phdr_mapped_readable"])
        self.assertTrue(out["reported_page_load_congruence"])
        self.assertTrue(out["reported_page_vm_ranges_disjoint"])
        self.assertEqual(out["program_header_count"],8)
        self.assertEqual(out["next_page_aligned_vm_address"],0x3000)
        self.assertEqual(out["next_page_aligned_file_offset"],0x2000)
        ex=out["arm_exidx"]
        self.assertEqual(ex["entries"],3)
        self.assertEqual(ex["terminal_entries"][0]["start_rva"],0x150)
        self.assertEqual(ex["terminal_entries"][0]["next_start_rva"],0x600)
        self.assertEqual(ex["terminal_entries"][1]["encoding_kind"],"external_encoding_reference_mapped")
        self.assertIsNone(ex["terminal_entries"][-1]["next_start_rva"])
        self.assertFalse(ex["new_wrapper_unwind_verified"])
        dyn=out["liblog_import"]
        self.assertEqual(dyn["status"],"verified_import_relocation")
        self.assertEqual(dyn["logger_relocations"][0]["relocation_type"],22)
        self.assertFalse(dyn["resolved_executable_stub_verified"])

    def test_archived_original_geometry_only(self):
        # Synthetic zero-filled file, historical E3 metadata geometry only.
        # Not a copy of the vendor ELF; no exidx or code bytes asserted.
        b=bytearray(16776768)
        b[:52]=fixture()[:52]
        rows=[(6,0x34,0x34,0x34,0x100,0x100,4,4),
              (1,0,0,0,0xf60030,0xf60030,5,0x1000),
              (1,0xf60ed0,0xf61ed0,0xf61ed0,0x9e81c,0x11da30,6,0x1000),
              (2,0xf94ef4,0xf95ef4,0xf95ef4,0x108,0x108,6,4),
              (4,0x134,0x134,0x134,0xbc,0xbc,4,4),
              (0x6474e551,0,0,0,0,0,6,0x10),
              (0x70000001,0xd26764,0xd26764,0xd26764,0x5f908,0x5f908,4,4),
              (0x6474e552,0xf60ed0,0xf61ed0,0xf61ed0,0x34130,0x34130,6,0x10)]
        for i,row in enumerate(rows):
            struct.pack_into("<8I",b,52+i*32,*row)
        _,loads,out=c.elf_layout(b,4096)
        self.assertTrue(out["reported_page_load_congruence"])
        self.assertTrue(out["reported_page_vm_ranges_disjoint"])
        # Historical file-page boundary is shared; virtual pages are distinct.
        self.assertEqual(c.up(loads[0]["offset"]+loads[0]["filesz"],4096),0xf61000)
        self.assertEqual(c.down(loads[1]["offset"],4096),0xf60000)
        self.assertEqual(out["next_page_aligned_file_offset"],0x1000000)
        self.assertEqual(out["next_page_aligned_vm_address"],0x1080000)

    def test_16k_not_inferred_from_4k(self):
        out=c.inspect_elf(fixture(),16384)
        self.assertFalse(out["reported_page_load_congruence"])
        self.assertFalse(out["reported_page_vm_ranges_disjoint"])

    def test_reject_invalid_header_machine(self):
        with self.assertRaises(c.Refusal):
            c.inspect_elf(put(fixture(),18,"<H",62),4096)

    def test_reject_short_and_oversized_table(self):
        for b in (fixture()[:40],put(fixture(),44,"<H",65535)):
            with self.assertRaises(c.Refusal):
                c.inspect_elf(b,4096)

    def test_reject_phdr_bad_mapping(self):
        with self.assertRaises(c.Refusal):
            c.inspect_elf(put(fixture(),52+8,"<I",0x4000),4096)

    def test_reject_phdr_duplicate(self):
        with self.assertRaises(c.Refusal):
            c.inspect_elf(put(fixture(),52+4*32,"<I",6),4096)

    def test_reject_rwx(self):
        with self.assertRaises(c.Refusal):
            c.inspect_elf(put(fixture(),52+32+24,"<I",7),4096)

    def test_reject_load_incongruent(self):
        with self.assertRaises(c.Refusal):
            c.inspect_elf(put(fixture(),52+64+8,"<I",0x2002),4096)

    def test_reject_load_overlap(self):
        b=put(fixture(),52+32+20,"<I",0x2100)
        with self.assertRaises(c.Refusal):
            c.inspect_elf(b,4096)

    def test_reject_segment_file_beyond_end(self):
        b=put(fixture(),52+32+16,"<I",0x9999999)
        with self.assertRaises(c.Refusal):
            c.inspect_elf(b,4096)

    def test_reject_mapped_special_header_mismatch(self):
        with self.assertRaises(c.Refusal):
            c.inspect_elf(put(fixture(),52+3*32+4,"<I",0x1200),4096)

    def test_unresolved_bad_exidx_top_bit(self):
        self.assertEqual(self.status(put(fixture(),0x200,"<I",0x80000000),"arm_exidx"),"unresolved")

    def test_unresolved_exidx_unsorted(self):
        self.assertEqual(self.status(put(fixture(),0x208,"<I",(0x140-0x208)&0x7fffffff),"arm_exidx"),"unresolved")

    def test_unresolved_exidx_unmapped_extab(self):
        self.assertEqual(self.status(put(fixture(),0x20c,"<I",0x500000),"arm_exidx"),"unresolved")

    def test_unresolved_exidx_invalid_extent(self):
        b=put(fixture(),52+6*32+16,"<I",23)
        self.assertEqual(self.status(b,"arm_exidx"),"unresolved")

    def test_unresolved_logger_relocation_wrong_kind(self):
        self.assertEqual(self.status(put(fixture(),0x1404,"<I",(1<<8)|21),"liblog_import"),"unresolved")

    def test_unresolved_logger_symbol_defined(self):
        self.assertEqual(self.status(put(fixture(),0x131e,"<H",1),"liblog_import"),"unresolved")

    def test_unresolved_logger_wrong_permissions(self):
        self.assertEqual(self.status(put(fixture(),0x1400,"<I",0x500),"liblog_import"),"unresolved")

    def test_unresolved_missing_liblog(self):
        self.assertEqual(self.status(put(fixture(),0x1104,"<I",0),"liblog_import"),"unresolved")

    def test_unresolved_dynamic_index_outside(self):
        self.assertEqual(self.status(put(fixture(),0x1404,"<I",0xffff0016),"liblog_import"),"unresolved")

    def test_unresolved_bad_symbol_name(self):
        self.assertEqual(self.status(put(fixture(),0x1310,"<I",0x100000),"liblog_import"),"unresolved")

    def test_unresolved_duplicate_dynamic_format_tag(self):
        self.assertEqual(self.status(put(fixture(),0x1140,"<I",5),"liblog_import"),"unresolved")

class APKTests(unittest.TestCase):
    def test_inventory_separates_direct_map_from_deflated(self):
        raw=zip_fixture()
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            rows=c.native_inventory(z,4096)
        n=next(x for x in rows if x["entry"]==c.NATIVE)
        self.assertTrue(n["stored_page_aligned"])
        self.assertEqual(n["data_offset"],4096)
        self.assertIsNone(next(x for x in rows if x["entry"]!=c.NATIVE)["stored_page_aligned"])

    def test_inventory_reports_16k_zip_misalignment(self):
        with zipfile.ZipFile(io.BytesIO(zip_fixture())) as z:
            n=next(x for x in c.native_inventory(z,16384) if x["entry"]==c.NATIVE)
        self.assertFalse(n["stored_page_aligned"])

    def test_inventory_refuses_duplicate_names(self):
        with zipfile.ZipFile(io.BytesIO(zip_fixture(duplicate=True))) as z:
            with self.assertRaises(c.Refusal):
                c.native_inventory(z,4096)

    def test_inventory_refuses_local_header_mismatch(self):
        raw=bytearray(zip_fixture())
        raw[30]=ord("x")
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            with self.assertRaises(c.Refusal):
                c.native_inventory(z,4096)

    def make_archive(self,raw):
        st=types.SimpleNamespace(st_dev=1,st_ino=2,st_size=len(raw),st_mtime_ns=7,st_ctime_ns=9)
        fake=mock.Mock()
        fake.open.return_value=io.BytesIO(raw)
        fake.stat.return_value=st
        return fake,(1,2,len(raw),7,9)

    def inspect(self,raw, native=None,override_sha=None,hash_seq=None,signed=False):
        data=bytes(native if native is not None else fixture())
        fake,ident=self.make_archive(raw)
        apt=hashlib.sha256(raw).hexdigest()
        with mock.patch.multiple(c,APK_BYTES=len(raw),APK_SHA=override_sha or apt,
                                 NATIVE_BYTES=len(data),NATIVE_SHA=hashlib.sha256(data).hexdigest()), \
            mock.patch.object(c,"identity",return_value=ident):
            if hash_seq is None:
                return c.inspect_archive(fake,4096,not signed)
            with mock.patch.object(c,"sha_file",side_effect=hash_seq):
                return c.inspect_archive(fake,4096,not signed)

    def test_source_hash_recheck_and_no_signature_claim(self):
        raw=zip_fixture()
        out=self.inspect(raw)
        self.assertTrue(out["source_sha_rechecked"])
        self.assertEqual(out["apk_sha256"],hashlib.sha256(raw).hexdigest())
        self.assertFalse(out["android_signature_verified"])
        self.assertFalse(out["all_native_entries_direct_map_geometry"])

    def test_bad_original_hash_refused(self):
        with self.assertRaisesRegex(c.Refusal,"unsupported_original_apk_sha"):
            self.inspect(zip_fixture(),override_sha="0"*64)

    def test_bad_native_hash_refused(self):
        data=fixture()
        data[-1]=1
        with self.assertRaisesRegex(c.Refusal,"unsupported_native_sha"):
            self.inspect(zip_fixture(data))

    def test_source_mutation_refused(self):
        raw=zip_fixture()
        with self.assertRaisesRegex(c.Refusal,"source_changed"):
            self.inspect(raw,hash_seq=[hashlib.sha256(raw).hexdigest(),"0"*64])

    def test_existing_control_hash_is_measured_not_trusted(self):
        raw=zip_fixture()
        out=self.inspect(raw,signed=True,override_sha="0"*64)
        self.assertFalse(out["android_signature_verified"])
        self.assertNotIn("elf",out)

if __name__ == "__main__":
    unittest.main()

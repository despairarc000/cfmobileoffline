"""Synthetic validation of the input envelope and bounded interpreter; no vendor files."""
import hashlib
import io
import struct
import unittest
import warnings
import zipfile
from contextlib import ExitStack
from unittest.mock import patch
import team_shot_replay as t


class MemoryPath:
    def __init__(self, payload):
        self.payload = payload

    def open(self, mode):
        if mode != 'rb':
            raise AssertionError('tool attempted a write')
        return io.BytesIO(self.payload)


def identity(raw):
    return len(raw), hashlib.sha256(raw).hexdigest()


def synthetic_elf(duplicate=False, executable=True):
    img = bytearray(0x300+(0xd191b4-t.K1))
    img[:6] = b'\x7fELF\x01\x01'
    struct.pack_into('<H',img,18,40)
    struct.pack_into('<I',img,28,52)
    struct.pack_into('<HH',img,42,32,2 if duplicate else 1)
    seg = (1,0x300,t.K1,0,len(img)-0x300,len(img)-0x300,5 if executable else 4,4)
    struct.pack_into('<8I',img,52,*seg)
    if duplicate:
        struct.pack_into('<8I',img,84,*seg)
    return bytes(img)


def synthetic_apk(native,meta,variation=None):
    buf = io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',UserWarning)
        with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr(t.NATIVE_PATH,native)
            if variation == 'duplicate-native':
                z.writestr(t.NATIVE_PATH,native)
            if variation != 'missing-metadata':
                z.writestr(t.META_PATH,meta)
    return buf.getvalue()


class GateTests(unittest.TestCase):
    def test_wrong_size(self):
        with self.assertRaises(t.Invalid): t.source(MemoryPath(b'wrong'))

    def test_wrong_identity(self):
        h = identity(b'aaaa')
        with self.assertRaises(t.Invalid): t.verify(b'aaab',h,'fixture')

    def test_well_formed_elf_mapped_by_vaddr_not_file_offset(self):
        original = synthetic_elf()
        spans = t.elf_ranges(original)
        self.assertEqual({a:len(v) for a,v in spans.items()},{a:b-a for a,(b,_) in t.SPANS.items()})
        with patch.object(t,'ELF',identity(original)):
            form,again=t.source(MemoryPath(original))
            self.assertEqual((form,again),('exact-native',spans))

    def test_arch_and_table(self):
        for idx,byte in ((5,2),(18,0),(28,255),(42,0)):
            with self.subTest(idx=idx):
                v=bytearray(synthetic_elf());v[idx]=byte
                with self.assertRaises(t.Invalid): t.elf_ranges(v)

    def test_missing_or_ambiguous_executable_mapping(self):
        for v in (synthetic_elf(duplicate=True),synthetic_elf(executable=False)):
            with self.assertRaises(t.Invalid): t.elf_ranges(v)

    def test_checked_apk_members_and_unchanged_source(self):
        n=synthetic_elf();m=b'metadata-fixture'
        for case in ('OK','duplicate-native','missing-metadata','changed-metadata','changed-whole-apk','changed-native'):
            with self.subTest(case=case):
                actual=synthetic_apk(n,m if case!='changed-metadata' else b'metadata-Fixture',case)
                sig=identity(actual) if case!='changed-whole-apk' else (len(actual),'0'*64)
                with ExitStack() as ctx:
                    ctx.enter_context(patch.object(t,'APK',sig))
                    ctx.enter_context(patch.object(t,'ELF',identity(n) if case!='changed-native' else (len(n),'1'*64)))
                    ctx.enter_context(patch.object(t,'META',identity(m)))
                    if case=='OK':
                        form,spans=t.source(MemoryPath(actual))
                        self.assertEqual(form,'exact-owner-apk-native-and-metadata')
                        self.assertEqual(set(spans),set(t.SPANS))
                    else:
                        with self.assertRaises(t.Invalid): t.source(MemoryPath(actual))

    def test_no_arbitrary_methods_or_modified_windows(self):
        with self.assertRaises(t.Invalid): t.replay({})
        fake={a:b'\x00'*(b-a) for a,(b,_) in t.SPANS.items()}
        with self.assertRaises(t.Invalid): t.replay(fake)

    def test_unsupported_instruction_and_unmapped_memory(self):
        with self.assertRaises(t.Invalid): t.Mem().get(0)
        with self.assertRaises(t.Invalid): t.Slice([0xffffffff],64,t.Mem()).step(64)

    def test_owner_archive_member_paths(self):
        # Both entry-point paths accept only an 'rb' opener as exercised above.
        self.assertEqual(t.NATIVE_PATH,'lib/armeabi-v7a/libil2cpp.so')
        self.assertEqual(t.META_PATH,'assets/bin/Data/global-metadata.dat')


if __name__=='__main__':
    unittest.main()

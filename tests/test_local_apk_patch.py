"""Synthetic ZIP/library tests; no proprietary APK or signing credentials needed."""
import importlib.util
from pathlib import Path
import tempfile
import hashlib
import shutil
from unittest import mock
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('local_apk_patch', ROOT / 'termux' / 'local_apk_patch.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class LocalPatchTests(unittest.TestCase):
    def library_bytes(self):
        data = bytearray(b'\x00' * (max(p[1] for p in module.PATCHES) + 4))
        for _, off, old, _ in module.PATCHES:
            data[off:off + len(old)] = old
        return bytes(data)

    def test_patch_exact_expected_bytes_preserves_everything_else(self):
        original = self.library_bytes()
        with tempfile.TemporaryDirectory() as td:
            lib = Path(td) / 'libil2cpp.so'
            lib.write_bytes(original)
            module.patch_extracted_library(lib)
            new = lib.read_bytes()
            self.assertEqual(len(original), len(new))
            self.assertEqual(sum(a != b for a, b in zip(original, new)), 5)
            for _, off, old, replacement in module.PATCHES:
                self.assertEqual(new[off:off + len(old)], replacement)

    def test_bad_patch_bytes_refused(self):
        original = bytearray(self.library_bytes())
        original[module.PATCHES[1][1]] ^= 0xFF
        with tempfile.TemporaryDirectory() as td:
            lib = Path(td) / 'libil2cpp.so'
            lib.write_bytes(original)
            with self.assertRaises(module.PatchError):
                module.patch_extracted_library(lib)

    def test_recognize_only_known_sha_and_extract_specific_zip_entry(self):
        original = self.library_bytes()
        expected = hashlib.sha256(original).hexdigest()
        with tempfile.TemporaryDirectory() as td:
            file = Path(td) / 'old.apk'
            with zipfile.ZipFile(file, 'w') as archive:
                archive.writestr('assets/a-large-other-file.dat', b'UNTOUCHED')
                archive.writestr(module.LIBRARY, original, compress_type=zipfile.ZIP_STORED)
            self.assertEqual(module.inspect_apk(file)['state'], 'unknown')
            native = Path(td) / 'libil2cpp.so'
            self.assertEqual(module.inspect_apk(file, native, known_original=expected)['state'], 'original')
            self.assertEqual(native.read_bytes(), original)
            with zipfile.ZipFile(file) as archive:
                self.assertEqual(archive.read('assets/a-large-other-file.dat'), b'UNTOUCHED')

    def test_missing_native_library_refused(self):
        with tempfile.TemporaryDirectory() as td:
            file = Path(td) / 'different.apk'
            with zipfile.ZipFile(file, 'w') as archive:
                archive.writestr('AndroidManifest.xml', b'x')
            with self.assertRaises(module.PatchError):
                module.inspect_apk(file)

    def test_duplicate_native_library_refused(self):
        with tempfile.TemporaryDirectory() as td:
            file = Path(td) / 'malformed.apk'
            with zipfile.ZipFile(file, 'w') as archive:
                archive.writestr(module.LIBRARY, b'A')
                archive.writestr(module.LIBRARY, b'B')
            with self.assertRaises(module.PatchError):
                module.inspect_apk(file)

    def test_same_source_output_refused(self):
        with tempfile.TemporaryDirectory() as td:
            file = Path(td) / 'test.apk'
            with self.assertRaises(module.PatchError):
                module.build(file, file, key_store=Path(td) / 'key', key_pass='temp-pass')

    def test_mocked_end_to_end_repack_preserves_other_files(self):
        # Real ZIP replacement, mocked Android signing/alignment executables.
        # This tests packaging logic, NOT a valid Android signature.
        original = self.library_bytes()
        patched = bytearray(original)
        for _, off, old, new in module.PATCHES:
            patched[off:off + len(old)] = new
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / 'source.apk'
            dst = Path(td) / 'patched.apk'
            keystore = Path(td) / 'testkey'
            keystore.write_bytes(b'FAKE KEY FOR UNIT TEST')
            with zipfile.ZipFile(src, 'w') as archive:
                archive.writestr('assets/levels.bin', b'UNCHANGED LEVEL DATA')
                archive.writestr(module.LIBRARY, original, compress_type=zipfile.ZIP_STORED)
            source_bytes = src.read_bytes()
            actions = []
            real_run = module.run

            def mocked_android_tools(argv, cwd=None, acceptable=(0,)):
                actions.append(argv[0] + ':' + ('check' if '-c' in argv else 'run'))
                if argv[0] == 'zipalign':
                    if '-c' not in argv:
                        shutil.copy2(argv[-2], argv[-1])
                elif argv[0] == 'apksigner':
                    pass
                else:
                    return real_run(argv, cwd=cwd, acceptable=acceptable)

            real_inspect = module.inspect_apk

            def inspect_fixture(path, extracted_library=None):
                return real_inspect(path, extracted_library,
                                    known_original=hashlib.sha256(original).hexdigest(),
                                    known_patched=hashlib.sha256(patched).hexdigest())

            with mock.patch.object(module, 'PATCHED_SHA256', hashlib.sha256(patched).hexdigest()), \
                 mock.patch.object(module, 'inspect_apk', inspect_fixture), \
                 mock.patch.object(module, 'require_commands', lambda items: None), \
                 mock.patch.object(module, 'run', mocked_android_tools):
                result = module.build(src, dst, key_store=keystore, key_pass='fixture-only')
            self.assertTrue(dst.exists())
            self.assertEqual(src.read_bytes(), source_bytes)
            with zipfile.ZipFile(dst) as archive:
                self.assertEqual(archive.read('assets/levels.bin'), b'UNCHANGED LEVEL DATA')
                self.assertEqual(archive.read(module.LIBRARY), patched)
                self.assertEqual(archive.namelist().count(module.LIBRARY), 1)
            self.assertLess(actions.index('zipalign:run'), actions.index('apksigner:run'))
            self.assertEqual(result['patched_library_sha256'], hashlib.sha256(patched).hexdigest())

    def test_command_inspect_unknown_binary_does_not_modify(self):
        with tempfile.TemporaryDirectory() as td:
            file = Path(td) / 'test.apk'
            with zipfile.ZipFile(file, 'w') as archive:
                archive.writestr(module.LIBRARY, b'unknown')
            original = file.read_bytes()
            self.assertEqual(module.main(['inspect', str(file)]), 0)
            self.assertEqual(file.read_bytes(), original)


if __name__ == '__main__':
    unittest.main()

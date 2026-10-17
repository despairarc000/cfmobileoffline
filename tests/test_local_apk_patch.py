"""Synthetic ZIP/library tests; no proprietary APK or signing credentials needed."""
import importlib.util
from pathlib import Path
import tempfile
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
        from hashlib import sha256
        expected = sha256(original).hexdigest()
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

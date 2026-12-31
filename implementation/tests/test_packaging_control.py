"""Synthetic fixtures only: no game, native library, APK assets or audio."""
import copy
import hashlib
import io
import pathlib
import struct
import sys
import unittest
from unittest import mock
import warnings
import zipfile
import zlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "termux"))
import build_packaging_control as c

PAYLOAD = b"synthetic fixture, not game content" * 25
NATIVE = b"synthetic ARM record, not machine code"
RECOVERY = (c.BUNDLE, c.OLD_CRC, zlib.crc32(PAYLOAD), hashlib.sha256(PAYLOAD).hexdigest())
KEPT = {"AndroidManifest.xml":b"test", "lib/example.so":NATIVE,
        c.BUNDLE:PAYLOAD, "META-INF/NOTICE.txt":b"keep me",
        "extra/long-name.bin":bytes(range(256))*19}
OLD_SIGN = {"META-INF/MANIFEST.MF":b"fake", "META-INF/CERT.RSA":b"test sig",
            "META-INF/CERT.SF":b"test signer record"}

def fixture(stale=True, extra=None):
    raw = io.BytesIO()
    with zipfile.ZipFile(raw, "w") as z:
        for name, value in {**KEPT, **OLD_SIGN, **(extra or {})}.items():
            z.writestr(name, value, compress_type=zipfile.ZIP_STORED
                       if name in (c.BUNDLE,"lib/example.so") else zipfile.ZIP_DEFLATED)
    if stale:
        with zipfile.ZipFile(raw) as z:
            local = z.getinfo(c.BUNDLE).header_offset
            central = z.start_dir
        buf = bytearray(raw.getvalue())
        struct.pack_into("<I", buf, local+14, c.OLD_CRC)
        while buf[central:central+4] == b"PK\x01\x02":
            nl, el, cl = struct.unpack_from("<HHH", buf, central+28)
            if buf[central+46:central+46+nl] == c.BUNDLE.encode():
                struct.pack_into("<I", buf, central+16, c.OLD_CRC)
                break
            central += 46+nl+el+cl
        raw = io.BytesIO(buf)
    return raw

def repack(original=None, recovery=RECOVERY):
    original = original if original is not None else fixture()
    rebuilt = io.BytesIO()
    expected = c.rebuild(original, rebuilt, recovery)
    return rebuilt, expected

class ControlTests(unittest.TestCase):
    def test_exact_payloads_and_original_unchanged(self):
        src = fixture()
        before = src.getvalue()
        dst, m = repack(src)
        self.assertEqual(src.getvalue(), before)
        self.assertEqual(set(m), set(KEPT))
        with zipfile.ZipFile(dst) as z:
            self.assertEqual(set(z.namelist()), set(KEPT))
            self.assertEqual({n:z.read(n) for n in z.namelist()}, KEPT)
            self.assertEqual(z.testzip(), None)
            self.assertEqual(z.getinfo(c.BUNDLE).CRC, RECOVERY[2])
        self.assertEqual(c.verify(m, dst), len(KEPT))

    def test_non_signature_meta_inf_preserved(self):
        dst,m = repack()
        self.assertIn("META-INF/NOTICE.txt", m)

    def test_refuses_wrong_bundle_sha(self):
        bad = (*RECOVERY[:3], "0"*64)
        with self.assertRaises(ValueError):
            repack(recovery=bad)

    def test_refuses_wrong_actual_crc(self):
        bad = (*RECOVERY[:2], RECOVERY[2]^1, RECOVERY[3])
        with self.assertRaises(ValueError):
            repack(recovery=bad)

    def test_refuses_unexpected_original_crc(self):
        with self.assertRaises(ValueError):
            repack(fixture(stale=False))

    def test_refuses_changed_local_header(self):
        src = fixture()
        with zipfile.ZipFile(src) as z:
            off = z.getinfo(c.BUNDLE).header_offset
        data = bytearray(src.getvalue())
        struct.pack_into("<I", data, off+14, RECOVERY[2])
        with self.assertRaises(ValueError):
            repack(io.BytesIO(data))

    def test_refuses_duplicate_entries(self):
        src = fixture()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            with zipfile.ZipFile(src, "a") as z:
                z.writestr("AndroidManifest.xml", b"another")
        with self.assertRaises(ValueError):
            repack(src)

    def test_new_signature_entries_dont_change_payload_manifest(self):
        dst,m = repack()
        with zipfile.ZipFile(dst,"a") as z:
            z.writestr("META-INF/LOCAL.SF", b"synthetic signing metadata")
        self.assertEqual(c.verify(m,dst), len(KEPT))

    def test_refuses_additional_non_signature_payload(self):
        dst,m = repack()
        with zipfile.ZipFile(dst,"a") as z:
            z.writestr("META-INF/EXTRA.txt", b"new file")
        with self.assertRaises(ValueError):
            c.verify(m,dst)

    def test_same_length_changed_payload_detected(self):
        dst,m = repack()
        changed = io.BytesIO()
        with zipfile.ZipFile(changed,"w") as z:
            for name, value in KEPT.items():
                z.writestr(name, b"best" if name == "AndroidManifest.xml" else value)
        with self.assertRaises(ValueError):
            c.verify(m,changed)

    def test_stored_alignment(self):
        dst,m = repack()
        with zipfile.ZipFile(dst) as z:
            for info in z.infolist():
                if info.compress_type != zipfile.ZIP_STORED:
                    continue
                dst.seek(info.header_offset+26)
                nl,el=struct.unpack("<HH",dst.read(4))
                self.assertEqual((info.header_offset+30+nl+el)%4,0)

    def test_missing_base_refused(self):
        with mock.patch.object(pathlib.Path, "is_file", return_value=False):
            with self.assertRaises(ValueError):
                c.checked_original(pathlib.Path("nonexistent.apk"))

    def test_existing_output_refused_without_reading_original(self):
        with mock.patch.object(c.os.path, "lexists", return_value=True):
            with mock.patch.object(c, "checked_original") as verify:
                with self.assertRaises(ValueError):
                    c.run(pathlib.Path("base.apk"), pathlib.Path("out.apk"), None, "user")
                verify.assert_not_called()

    def test_normal_signing_prompt_and_verification(self):
        success = mock.Mock(stdout="jar verified.")
        with mock.patch.object(c.shutil, "which", return_value="/bin/jarsigner"), \
             mock.patch.object(pathlib.Path, "is_file", return_value=True), \
             mock.patch.object(c.subprocess, "run", side_effect=[mock.Mock(), success]) as launch:
            c.sign_existing_key(pathlib.Path("control.apk"), pathlib.Path("user.keystore"), "user")
        first, second = launch.call_args_list
        self.assertEqual(first.args[0][0], "jarsigner")
        self.assertIn("-keystore", first.args[0])
        self.assertNotIn("-storepass", first.args[0])
        self.assertNotIn("-keypass", first.args[0])
        self.assertNotIn("capture_output", first.kwargs)
        self.assertIn("-verify", second.args[0])

    def test_signature_verification_failure_not_accepted(self):
        with mock.patch.object(c.shutil, "which", return_value="/bin/jarsigner"), \
             mock.patch.object(pathlib.Path, "is_file", return_value=True), \
             mock.patch.object(c.subprocess, "run", side_effect=[mock.Mock(), mock.Mock(stdout="not verified")]):
            with self.assertRaises(ValueError):
                c.sign_existing_key(pathlib.Path("control.apk"), pathlib.Path("user.keystore"), "user")

    def test_signature_classifier(self):
        self.assertTrue(c.signature("META-INF/CERT.SF"))
        self.assertTrue(c.signature("META-INF/LOCAL.DSA"))
        for name in ("META-INF/NOTICE.txt", "META-INF/nested/CERT.RSA", "assets/CERT.SF"):
            self.assertFalse(c.signature(name))

if __name__ == "__main__":
    unittest.main()

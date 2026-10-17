import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "apply_grAI_policy_patch", ROOT / "tools" / "apply_grAI_policy_patch.py"
)
PATCH_TOOL = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules[SPEC.name] = PATCH_TOOL
SPEC.loader.exec_module(PATCH_TOOL)


class NativePatchToolTests(unittest.TestCase):
    def test_inspect_recognizes_original_and_patched_bytes(self):
        original = bytearray(b"\x00" * 0xCC9D68)
        for patch in PATCH_TOOL.PATCHES:
            original[patch.offset : patch.offset + len(patch.expected)] = patch.expected
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "libil2cpp.so"
            path.write_bytes(original)
            states = [item["state"] for item in PATCH_TOOL.inspect(path)]
            self.assertEqual(states, ["original", "original"])
            output = Path(directory) / "patched.so"
            manifest = PATCH_TOOL.apply(path, output)
            self.assertEqual(
                [item["state"] for item in manifest["postcheck"]],
                ["patched", "patched"],
            )

    def test_patch_fails_closed_on_unexpected_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "bad.so"
            source.write_bytes(b"\x00" * 0xCC9D68)
            with self.assertRaises(ValueError):
                PATCH_TOOL.apply(source, Path(directory) / "out.so")

    def test_patch_does_not_overwrite_source(self):
        original = bytearray(b"\x00" * 0xCC9D68)
        for patch in PATCH_TOOL.PATCHES:
            original[patch.offset : patch.offset + len(patch.expected)] = patch.expected
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "libil2cpp.so"
            path.write_bytes(original)
            with self.assertRaises(ValueError):
                PATCH_TOOL.apply(path, path)


if __name__ == "__main__":
    unittest.main()

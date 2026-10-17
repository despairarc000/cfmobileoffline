"""Command-only Termux wrapper: syntax and safe, offline CLI behavior."""
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "termux" / "cfbot.sh"


def invoke(*arguments: str):
    return subprocess.run(["bash", str(SCRIPT), *arguments],
                          capture_output=True, text=True, check=False)


class CommandOnlyToolkitTests(unittest.TestCase):
    def test_shell_syntax(self):
        result = subprocess.run(["bash", "-n", str(SCRIPT)],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_help_documents_each_command(self):
        result = invoke("help")
        self.assertEqual(result.returncode, 0, result.stderr)
        for command in ("setup", "find", "packages", "recover", "inspect",
                        "patch", "doctor", "update"):
            self.assertIn(command, result.stdout)
        self.assertIn("NOT integrated", result.stdout)

    def test_inspect_requires_explicit_local_path(self):
        result = invoke("inspect")
        self.assertEqual(result.returncode, 2)
        self.assertIn("/path/game.apk", result.stderr)

    def test_patch_requires_explicit_local_path(self):
        result = invoke("patch")
        self.assertEqual(result.returncode, 2)
        self.assertIn("/path/game.apk", result.stderr)

    def test_recovery_requires_explicit_android_package_name(self):
        result = invoke("recover")
        self.assertEqual(result.returncode, 2)
        self.assertIn("PACKAGE", result.stderr)

    def test_unrecognized_command_fails(self):
        result = invoke("download-game")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown command", result.stderr)


if __name__ == "__main__":
    unittest.main()

"""Test restricted Termux bridge without GitHub access, a game APK or phone."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parents[1]
WORKER_PATH = ROOT / "bridge" / "termux_worker.py"
spec = importlib.util.spec_from_file_location("cfbridge_worker", WORKER_PATH)
worker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(worker)


def issue(number=100, action="health", author="despairarc000", label="cfbridge"):
    return {
        "number": number, "title": "[CFBRIDGE] Read-only task",
        "body": f'CFBRIDGE_TASK_V1\n{{"action":"{action}"}}',
        "user": {"login": author},
        "labels": [{"name": label}],
    }


class BridgeSecurityTests(unittest.TestCase):
    def test_owner_task_with_correct_payload_is_accepted(self):
        for action in worker.ALLOWED:
            self.assertEqual(worker.parse_task(issue(action=action)), action)

    def test_other_user_cannot_trigger_any_task(self):
        self.assertIsNone(worker.parse_task(issue(author="untrusted-user")))

    def test_issue_labels_are_optional_no_permission_needed(self):
        entry = issue(label="other-label")
        entry["labels"] = []
        self.assertEqual(worker.parse_task(entry), "health")

    def test_wrong_title_is_ignored_even_from_repo_owner(self):
        entry = issue()
        entry["title"] = "Running arbitrary command"
        self.assertIsNone(worker.parse_task(entry))

    def test_pull_requests_are_ignored(self):
        entry = issue()
        entry["pull_request"] = {"url": "https://example.invalid"}
        self.assertIsNone(worker.parse_task(entry))

    def test_no_generic_shell_or_commands_or_paths(self):
        for action in ("shell", "exec", "download", "install", "patch", "upload", "ssh"):
            self.assertIsNone(worker.parse_task(issue(action=action)))
        entry = issue()
        entry["body"] = 'CFBRIDGE_TASK_V1\n{"action":"health","command":"rm -rf /"}'
        self.assertIsNone(worker.parse_task(entry))
        entry["body"] = 'CFBRIDGE_TASK_V1\n{"action":"health","path":"/sdcard"}'
        self.assertIsNone(worker.parse_task(entry))

    def test_invalid_or_long_message_refused(self):
        entry = issue()
        entry["body"] = "Do anything!"
        self.assertIsNone(worker.parse_task(entry))
        entry["body"] = "CFBRIDGE_TASK_V1\n" + "x" * 220
        self.assertIsNone(worker.parse_task(entry))
        entry["body"] = 'CFBRIDGE_TASK_V1\n{"action":"health"}\n{"action":"health"}'
        self.assertIsNone(worker.parse_task(entry))

    def test_avoid_too_large_automated_result(self):
        results = []

        def mock_gh(path, method="GET", fields=None):
            results.append((path, method, fields))
            return {}

        with mock.patch.object(worker, "gh_api", side_effect=mock_gh):
            worker.publish_result(101, "health", {"oversize": "a" * 30000})
        self.assertEqual(results[0][1], "POST")
        self.assertIn("output_limited", results[0][2]["body"])
        self.assertNotIn("a" * 500, results[0][2]["body"])

    def test_apk_inspects_only_native_zip_entry(self):
        content = b"FAKE ARM LIBRARY"
        digest = hashlib.sha256(content).hexdigest()
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "fixture.apk"
            with zipfile.ZipFile(f, "w") as apk:
                apk.writestr("private/customer.bin", b"NOT TO UPLOAD")
                apk.writestr(worker.LIBRARY, content)
            original_bytes = f.read_bytes()
            with mock.patch.object(worker, "ORIGINAL_SHA", digest):
                result = worker.read_native_hash(f)
            self.assertTrue(result["present"])
            self.assertEqual(result["native_status"], "original")
            self.assertEqual(f.read_bytes(), original_bytes)
            self.assertNotIn("NOT TO UPLOAD", str(result))

    def test_read_missing_apk_without_path_disclosure(self):
        with tempfile.TemporaryDirectory() as td:
            result = worker.read_native_hash(Path(td) / "secret-path.apk")
        self.assertEqual(result, {"present": False})
        self.assertNotIn("secret", str(result))

    def test_polls_only_author_issues_and_runs_valid_tasks(self):
        actual = issue(42)
        invalid = issue(41, author="different-user")
        requests = []

        def fake_gh(resource, method="GET", fields=None):
            requests.append((resource, method, fields))
            if resource.startswith("issues?"):
                return [invalid, actual]
            return {}

        with tempfile.TemporaryDirectory() as td, \
             mock.patch.object(worker, "WORKDIR", Path(td)), \
             mock.patch.object(worker, "RECEIPTS", Path(td) / ".processed.json"), \
             mock.patch.object(worker, "check_auth", lambda: None), \
             mock.patch.object(worker, "gh_api", side_effect=fake_gh):
            self.assertEqual(worker.poll_once(), 1)
            self.assertEqual(worker.poll_once(), 0)
            self.assertEqual(worker.load_receipts(), {42})
        self.assertTrue(requests[0][0].startswith("issues?state=open&creator=despairarc000"))
        self.assertEqual(sum(x[1] == "POST" for x in requests), 1)
        self.assertTrue(any(x[1] == "PATCH" and x[0] == "issues/42" for x in requests))
        self.assertFalse(any(x[0] == "issues/41" for x in requests))

    def test_diagnostic_failure_does_not_leak_traceback(self):
        messages = []

        def fake_gh(resource, method="GET", fields=None):
            if resource.startswith("issues?"):
                return [issue(76, action="health")]
            if method == "POST":
                messages.append(fields["body"])
            return {}

        with tempfile.TemporaryDirectory() as td, \
             mock.patch.object(worker, "WORKDIR", Path(td)), \
             mock.patch.object(worker, "RECEIPTS", Path(td) / ".processed.json"), \
             mock.patch.object(worker, "check_auth", lambda: None), \
             mock.patch.object(worker, "gh_api", side_effect=fake_gh), \
             mock.patch.dict(worker.OPERATIONS, {"health": lambda: 1 / 0}):
            self.assertEqual(worker.poll_once(), 1)
        self.assertEqual(len(messages), 1)
        self.assertIn("local_diagnostic_failed", messages[0])
        self.assertNotIn("ZeroDivisionError", messages[0])

    def test_receipts_are_private(self):
        with tempfile.TemporaryDirectory() as td, \
             mock.patch.object(worker, "WORKDIR", Path(td)), \
             mock.patch.object(worker, "RECEIPTS", Path(td) / ".processed.json"):
            worker.save_receipts({5, 8})
            self.assertEqual(worker.load_receipts(), {5, 8})
            self.assertEqual(worker.RECEIPTS.stat().st_mode & 0o777, 0o600)

    def test_watch_rejects_too_frequent_checks(self):
        self.assertEqual(worker.main(["watch", "--minutes", "1"]), 2)

    def test_phase2_does_not_download_code_or_read_arbitrary_paths(self):
        self.assertEqual(worker.parse_task(issue(action="phase2_flow")), "phase2_flow")
        with tempfile.TemporaryDirectory() as td, \
             mock.patch.object(worker, "WORKDIR", Path(td)), \
             mock.patch.object(worker, "gh_api", side_effect=AssertionError("network")):
            self.assertEqual(
                worker.phase2_flow(),
                {"status": "unavailable", "reason": "phase2_companion_missing"},
            )

    def test_phase2_requires_original_apk_before_loading_code(self):
        with tempfile.TemporaryDirectory() as td, \
             mock.patch.object(worker, "WORKDIR", Path(td)), \
             mock.patch.object(worker, "LOCAL_APKS", {"original": Path(td) / "missing.apk"}):
            (Path(td) / "phase2_flow.py").write_text("raise AssertionError('must not load')")
            self.assertEqual(
                worker.phase2_flow(),
                {"status": "unavailable", "reason": "original_apk_missing"},
            )

    def test_status_does_not_access_github(self):
        with mock.patch.object(worker, "gh_api", side_effect=AssertionError("network")):
            self.assertEqual(worker.main(["status"]), 0)


if __name__ == "__main__":
    unittest.main()

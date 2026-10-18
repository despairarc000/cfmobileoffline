#!/usr/bin/env python3
"""Restricted low-bandwidth GitHub Issues / Termux bridge.

This is NOT SSH, remote shell access or an automatic APK patcher.
Only the authorized repo owner can queue one of five read-only operations.
Termux runs only when the user invokes 'once' or 'watch'.

Issue title: [CFBRIDGE] descriptive title
Issue label: optional (no permission needed to create one)
Exact issue body:
CFBRIDGE_TASK_V1
{"action":"health"}

Operations: health, apk_status, phase1_static, phase2_flow, runtime_precheck.
No task can supply a path, URL, command, code, or shell arguments.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
import zipfile

REPO = "despairarc000/cfmobileoffline"
OWNER = "despairarc000"
LABEL = "cfbridge"  # historical optional label, NOT required for setup
TITLE_PREFIX = "[CFBRIDGE] "
MARKER = "CFBRIDGE_TASK_V1"
ALLOWED = frozenset(("health", "apk_status", "phase1_static", "phase2_flow", "runtime_precheck"))
WORKDIR = Path.home() / "cfbridge"
APK_DIR = Path.home() / "storage" / "shared" / "cfmobileoffline"
LOCAL_APKS = {
    "original": APK_DIR / "cf.apk",
    "basic_patch": APK_DIR / "cf_botpatch.apk",
}
LIBRARY = "lib/armeabi-v7a/libil2cpp.so"
ORIGINAL_SHA = "ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
PATCHED_SHA = "fc459343673783a836536b1f03400d0f62a0bc2a16e3379407c7b2cb7b5eabcd"
RECEIPTS = WORKDIR / ".processed.json"
MAX_TASKS = 3


class BridgeError(Exception):
    pass


def ensure_workdir():
    WORKDIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        WORKDIR.chmod(0o700)
    except OSError:
        pass


def gh_api(resource, method="GET", fields=None):
    if shutil.which("gh") is None:
        raise BridgeError("github_cli_unavailable")
    command = ["gh", "api", "-X", method, "-H",
               "Accept: application/vnd.github+json", f"repos/{REPO}/{resource}"]
    for key, value in (fields or {}).items():
        command += ["-f", f"{key}={value}"]
    try:
        p = subprocess.run(command, capture_output=True, text=True, timeout=25)
    except (OSError, subprocess.TimeoutExpired):
        raise BridgeError("github_connection_failed")
    if p.returncode != 0:
        # Never output gh stderr; it may contain private account context.
        raise BridgeError("github_request_failed")
    try:
        return json.loads(p.stdout)
    except (ValueError, TypeError):
        raise BridgeError("github_invalid_response")


def check_auth():
    if shutil.which("gh") is None:
        raise BridgeError("github_cli_unavailable")
    try:
        p = subprocess.run(["gh", "auth", "status"], capture_output=True,
                           text=True, timeout=7)
    except (OSError, subprocess.TimeoutExpired):
        raise BridgeError("github_auth_failed")
    if p.returncode:
        raise BridgeError("login_with_gh_auth_login")


def parse_task(issue):
    if not isinstance(issue, dict) or issue.get("pull_request"):
        return None
    if not isinstance(issue.get("user"), dict):
        return None
    if issue["user"].get("login", "").lower() != OWNER:
        return None
    if not isinstance(issue.get("title"), str):
        return None
    if not issue["title"].startswith(TITLE_PREFIX):
        return None
    body = issue.get("body")
    if not isinstance(body, str) or len(body.encode("utf-8")) > 200:
        return None
    lines = body.splitlines()
    if len(lines) != 2 or lines[0] != MARKER:
        return None
    try:
        task = json.loads(lines[1])
    except ValueError:
        return None
    if not isinstance(task, dict) or set(task) != {"action"}:
        return None
    action = task["action"]
    return action if isinstance(action, str) and action in ALLOWED else None


def read_native_hash(path):
    if not path.is_file():
        return {"present": False}
    try:
        with zipfile.ZipFile(path) as archive:
            infos = [x for x in archive.infolist() if x.filename == LIBRARY]
            if len(infos) != 1 or infos[0].file_size > 64 * 1024 * 1024:
                return {"present": True, "native_status": "unrecognized_or_split"}
            sha = hashlib.sha256()
            with archive.open(infos[0]) as stream:
                while True:
                    chunk = stream.read(1024 * 1024)
                    if not chunk:
                        break
                    sha.update(chunk)
        digest = sha.hexdigest()
        state = "original" if digest == ORIGINAL_SHA else (
            "old_basic_patch" if digest == PATCHED_SHA else "unknown")
        return {"present": True, "native_bytes": infos[0].file_size,
                "native_sha256": digest, "native_status": state}
    except (OSError, EOFError, RuntimeError, zipfile.BadZipFile):
        return {"present": True, "native_status": "unreadable"}


def health():
    return {"worker": "cfbridge/1", "ready": True, "read_only": True,
            "actions": sorted(ALLOWED), "apk_uploaded": False}


def apk_status():
    return {"apk": {name: read_native_hash(path)
                    for name, path in LOCAL_APKS.items()},
            "apk_uploaded": False}


def phase1_static():
    companion = WORKDIR / "phase1_probe.py"
    if not companion.is_file():
        return {"status": "unavailable", "reason": "phase1_companion_missing"}
    if not LOCAL_APKS["original"].is_file():
        return {"status": "unavailable", "reason": "original_apk_missing"}
    spec = importlib.util.spec_from_file_location("_bridge_phase1", companion)
    if spec is None or spec.loader is None:
        return {"status": "unavailable", "reason": "analyzer_load_failed"}
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    image, digest = module.read_library(LOCAL_APKS["original"])
    if digest != ORIGINAL_SHA:
        return {"status": "refused", "reason": "unknown_native_build"}
    report, unused_guards = module.analyze_native(image, digest)
    return {
        "status": "static_analysis_only",
        "native_sha256": digest,
        "windows": [
            {"name": entry["name"],
             "possible_bl_calls": entry["arm_bl_heuristic_count"],
             "known_target_calls": entry["calls_to_known_starts"][:4]}
            for entry in report.get("function_windows", [])
        ],
        "live_game_traced": False,
        "caveat": "Linear ARM BL scan, not a full call graph or runtime proof",
    }


def phase2_flow():
    """Read-only A32 bounded branch/angle summary from pinned local companion."""
    helper = WORKDIR / "phase2_flow.py"
    if not helper.is_file():
        return {"status": "unavailable", "reason": "phase2_companion_missing"}
    if not LOCAL_APKS["original"].is_file():
        return {"status": "unavailable", "reason": "original_apk_missing"}
    spec = importlib.util.spec_from_file_location("_bridge_phase2", helper)
    if spec is None or spec.loader is None:
        return {"status": "unavailable", "reason": "phase2_analyzer_not_loadable"}
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    report = module.read_local_apk(LOCAL_APKS["original"])
    return module.bridge_summary(report)


def runtime_precheck():
    result = {"adb_installed": shutil.which("adb") is not None,
              "frida_installed": shutil.which("frida") is not None,
              "game_instrumented": False}
    if result["adb_installed"]:
        try:
            p = subprocess.run(["adb", "devices"], capture_output=True,
                               text=True, timeout=5)
            result["adb_authorized"] = bool(
                p.returncode == 0 and any(
                    row.strip().endswith("\tdevice")
                    for row in p.stdout.splitlines()[1:]))
        except (OSError, subprocess.TimeoutExpired):
            result["adb_authorized"] = False
    else:
        result["adb_authorized"] = False
    result["note"] = "ADB authorization alone does not grant Frida process access"
    return result


OPERATIONS = {
    "health": health, "apk_status": apk_status,
    "phase1_static": phase1_static, "phase2_flow": phase2_flow,
    "runtime_precheck": runtime_precheck,
}


def load_receipts():
    if not RECEIPTS.is_file():
        return set()
    try:
        raw = json.loads(RECEIPTS.read_text(encoding="utf8"))
        return {x for x in raw if type(x) is int and x > 0} if isinstance(raw, list) else set()
    except (OSError, ValueError):
        return set()


def save_receipts(ids):
    ensure_workdir()
    temp = WORKDIR / ".processed.tmp"
    try:
        with temp.open("w", encoding="utf8") as out:
            json.dump(sorted(ids)[-300:], out)
        temp.chmod(0o600)
        temp.replace(RECEIPTS)
    finally:
        if temp.exists():
            temp.unlink()


def publish_result(number, action, data):
    result = json.dumps(data, separators=(",", ":"), ensure_ascii=True)
    if len(result) > 5500:
        result = json.dumps({"status": "output_limited", "reason": "too_much_output"})
    message = "\n".join([
        "CFBRIDGE_RESULT_V1",
        "Action: " + action,
        "UTC: " + datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "Result: " + result,
        "No APK, native ELF or device identifiers were uploaded.",
    ])
    gh_api(f"issues/{number}/comments", "POST", {"body": message})


def close_task(number):
    gh_api(f"issues/{number}", "PATCH", {"state": "closed"})


def poll_once():
    check_auth()
    # No label-management permission required. GitHub's creator filter keeps
    # polls small; parse_task still requires exact owner, prefix and body.
    issues = gh_api(f"issues?state=open&creator={OWNER}&per_page=25")
    if not isinstance(issues, list):
        raise BridgeError("invalid_issue_listing")
    ids = load_receipts()
    count = 0
    for issue in sorted(issues, key=lambda x: x.get("number", 0)):
        if count >= MAX_TASKS:
            break
        action = parse_task(issue)
        if action is None:
            continue
        number = issue.get("number")
        if type(number) is not int or number <= 0:
            continue
        if number in ids:
            close_task(number)
            continue
        try:
            data = OPERATIONS[action]()
        except Exception:
            # Return no stack traces or local paths to the GitHub issue.
            data = {"status": "error", "reason": "local_diagnostic_failed"}
        publish_result(number, action, data)
        ids.add(number)
        save_receipts(ids)
        try:
            close_task(number)
        except BridgeError:
            # Next poll retries closing, without rerunning the diagnostic.
            pass
        count += 1
        print(f"Finished task #{number}: {action}")
    if count == 0:
        print("No approved tasks waiting.")
    return count


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("setup", help="verify GitHub login and private local directory")
    commands.add_parser("once", help="check approved tasks one time")
    watch = commands.add_parser("watch", help="repeat checks while Termux stays running")
    watch.add_argument("--minutes", type=int, default=30,
                       help="poll every 15-120 minutes (default 30)")
    commands.add_parser("status", help="show local state with no Internet request")
    opts = parser.parse_args(argv)
    try:
        if opts.command == "status":
            print(json.dumps({"repo": REPO, "actions": sorted(ALLOWED),
                              "completed": len(load_receipts()),
                              "network_used": False}, indent=2))
        elif opts.command == "setup":
            check_auth()
            ensure_workdir()
            print("Bridge is ready. No issue-label permission needed.")
            print("Worker runs only when you call 'once' or 'watch'.")
        elif opts.command == "once":
            print(f"Completed {poll_once()} task(s).")
        elif opts.command == "watch":
            if not 15 <= opts.minutes <= 120:
                raise BridgeError("watch_interval_must_be_15_to_120_minutes")
            print(f"Watching every {opts.minutes} minutes. Ctrl+C stops the worker.")
            while True:
                try:
                    poll_once()
                except BridgeError as err:
                    print(f"Check failed ({err}); will retry after interval.")
                time.sleep(opts.minutes * 60)
        return 0
    except KeyboardInterrupt:
        print("\nBridge stopped by user.")
        return 0
    except BridgeError as err:
        print("Bridge stopped: " + str(err), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

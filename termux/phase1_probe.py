#!/usr/bin/env python3
"""Phase 1: safe, local-only CrossFire native bot evidence collector.

Consumes an APK already on the phone. No Internet, root, APK modification,
signing, native loading, or game process instrumentation is done by this tool.

  python3 phase1_probe.py inspect cf.apk
  python3 phase1_probe.py doctor
  python3 phase1_probe.py prepare cf.apk

Only the two previously SHA-verified 32-bit ARM IL2CPP builds are eligible for
known RVA analysis. The report is sanitized, but leave local output private.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import zipfile

ORIGINAL_SHA = "ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
BASIC_PATCH_SHA = "fc459343673783a836536b1f03400d0f62a0bc2a16e3379407c7b2cb7b5eabcd"
LIBRARY = "lib/armeabi-v7a/libil2cpp.so"
DEFAULT_DIRECTORY = Path.home() / "cfbot_local" / "phase1"

# Start+bounded ARM-mode windows, NOT inferred full function boundaries.
WINDOWS = {
    "BP.AddAI": (0x780D20, 0x350),
    "BP.grss": (0x781154, 0x250),
    "grAI.Start": (0xCC8B40, 0x480),
    "grAI.Update": (0xCC90F0, 0x600),
    "grAI.NewDestination": (0xCC9CEC, 0x114),
    "grAI.checkTargetDirForMe": (0xCC9E00, 0x130),
    "grAI.raw": (0xCCA030, 0x280),
    "grAI.kd": (0xCCA5C4, 0xBC),
}
RVA_NAMES = {rva: label for label, (rva, _) in WINDOWS.items()}
GUARD_TARGETS = ("BP.AddAI", "grAI.Start", "grAI.Update", "grAI.NewDestination")


class ProbeError(RuntimeError):
    pass


def ensure_safe_dir(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    if directory.resolve() == Path("/storage/emulated/0"):
        raise ProbeError("write only to a private Termux directory")
    try:
        directory.chmod(0o700)
    except OSError:
        pass


def write_private(path: Path, content: str) -> None:
    ensure_safe_dir(path.parent)
    # An atomic replace avoids leaving truncated reports/scripts.
    temp = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    try:
        with temp.open("x", encoding="utf-8") as writer:
            writer.write(content)
        temp.chmod(0o600)
        temp.replace(path)
    finally:
        if temp.exists():
            temp.unlink()


def read_library(apk_path: Path) -> tuple[bytes, str]:
    if not apk_path.is_file():
        raise ProbeError(f"APK not found: {apk_path}")
    try:
        with zipfile.ZipFile(apk_path) as zf:
            infos = [entry for entry in zf.infolist() if entry.filename == LIBRARY]
            if len(infos) != 1:
                raise ProbeError("expected one ARM32 libil2cpp.so; split or different APK?")
            if infos[0].file_size > 64 * 1024 * 1024:
                raise ProbeError("unexpected native library size; refusing in-memory extraction")
            with zf.open(infos[0]) as source:
                data = source.read()
            if len(data) != infos[0].file_size:
                raise ProbeError("truncated library")
    except (zipfile.BadZipFile, OSError, EOFError, RuntimeError) as exc:
        raise ProbeError(f"failed to inspect APK: {exc}") from exc
    return data, hashlib.sha256(data).hexdigest()


def parse_elf32_arm(image: bytes) -> list[tuple[int, int, int]]:
    """Returns (segment virtual address, file offset, file size) for PT_LOAD."""
    if len(image) < 52 or image[:4] != b"\x7fELF":
        raise ProbeError("native library is not ELF")
    if image[4] != 1 or image[5] != 1:
        raise ProbeError("expected little-endian ELF32")
    fields = struct.unpack_from("<HHIIIIIHHHHHH", image, 16)
    e_type, e_machine, _, _, phoff, _, _, _, phentsize, phnum, _, _, _ = fields
    if e_machine != 40 or e_type not in (2, 3):
        raise ProbeError("expected ARM32 executable/shared-object ELF")
    if phentsize < 32 or phnum > 128 or phoff + phentsize * phnum > len(image):
        raise ProbeError("invalid ELF program header table")
    segments = []
    for i in range(phnum):
        entry = struct.unpack_from("<IIIIIIII", image, phoff + i * phentsize)
        p_type, p_offset, p_vaddr, _, p_filesz, _, _, _ = entry
        if p_type == 1:
            if p_offset + p_filesz > len(image):
                raise ProbeError("ELF load segment exceeds actual file")
            segments.append((p_vaddr, p_offset, p_filesz))
    if not segments:
        raise ProbeError("ELF has no PT_LOAD segment")
    return segments


def map_virtual(image: bytes, segments: list[tuple[int, int, int]],
                address: int, length: int) -> bytes:
    if address < 0 or length <= 0:
        raise ProbeError("invalid virtual address range")
    for start, offset, file_size in segments:
        if start <= address and address + length <= start + file_size:
            file_offset = offset + address - start
            return image[file_offset:file_offset + length]
    raise ProbeError(f"RVA 0x{address:x} is not fully file-backed in a PT_LOAD segment")


def arm_branch_links(data: bytes, start_va: int) -> list[dict]:
    """Read ARM-mode immediate BL instructions. Data/Thumb islands can false-match."""
    results = []
    for index in range(0, len(data) - 3, 4):
        instruction = struct.unpack_from("<I", data, index)[0]
        # ARM cond[31:28] | 1011 | imm24 (BL); omit unconditional BLX.
        if ((instruction >> 24) & 0xF) != 0xB or (instruction >> 28) == 0xF:
            continue
        signed = instruction & 0xFFFFFF
        if signed & 0x800000:
            signed -= 0x1000000
        call_site = start_va + index
        target = (call_site + 8 + (signed << 2)) & 0xFFFFFFFF
        results.append({
            "site": f"0x{call_site:08X}",
            "target": f"0x{target:08X}",
            "known_target": RVA_NAMES.get(target),
        })
    return results


def analyze_native(image: bytes, sha: str) -> tuple[dict, list[dict]]:
    status = ("original" if sha == ORIGINAL_SHA else
              "old_basic_patch" if sha == BASIC_PATCH_SHA else "unknown")
    report = {
        "status": status,
        "library_sha256": sha,
        "native_bytes": len(image),
        "safe_to_apply_saved_RVAs": status != "unknown",
        "read_only": True,
        "apk_modified": False,
        "live_game_traced": False,
    }
    if status == "unknown":
        report["next_step"] = "Different IL2CPP build; do not reuse prior function offsets or probes"
        return report, []
    segments = parse_elf32_arm(image)
    report["elf"] = {"class": "ELF32", "architecture": "ARM", "pt_load_count": len(segments)}
    summary = []
    for label, (rva, window_length) in WINDOWS.items():
        window = map_virtual(image, segments, rva, window_length)
        calls = arm_branch_links(window, rva)
        count_targets = Counter(item["target"] for item in calls)
        known = [item for item in calls if item["known_target"]]
        summary.append({
            "name": label, "rva": f"0x{rva:08X}",
            "sample_window_bytes": window_length,
            "first_32_bytes_sha256_prefix": hashlib.sha256(window[:32]).hexdigest()[:16],
            "arm_bl_heuristic_count": len(calls),
            "unique_direct_call_targets": len(count_targets),
            "calls_to_known_starts": known[:15],
            "most_frequent_direct_calls": [
                {"rva": address, "count": n}
                for address, n in count_targets.most_common(12)
            ],
            "limitations": "bounded ARM-mode linear scan, not full disassembly; "
                           "literal pools/Thumb/control flow may make calls incomplete",
        })
    report["function_windows"] = summary
    report["next_step"] = "Check live game process and actual grAI.Update/Start activity; inspect native call graph locally"
    guards = [{
        "name": label, "rva": rva,
        "bytes": list(map_virtual(image, segments, rva, 16)),
    } for label in GUARD_TARGETS for rva, _ in [WINDOWS[label]]]
    return report, guards


def check_apk(apk_path: Path, destination: Path = DEFAULT_DIRECTORY,
              render_script: bool = False,
              template_path: Path | None = None) -> dict:
    image, sha = read_library(apk_path)
    report, guards = analyze_native(image, sha)
    ensure_safe_dir(destination)
    report_path = destination / "phase1_report.json"
    report["report_saved_to"] = str(report_path)
    write_private(report_path, json.dumps(report, indent=2) + "\n")
    if render_script:
        if not guards:
            raise ProbeError("cannot create a live trace for unrecognized native build")
        template = template_path or Path(__file__).with_name("phase1_activity_template.js")
        if not template.is_file():
            raise ProbeError("missing small JS template; download phase1_activity_template.js")
        source = template.read_text(encoding="utf-8")
        token = "const GUARDS = __GUARDS_PLACEHOLDER__;"
        if source.count(token) != 1:
            raise ProbeError("invalid Frida template")
        rendered = source.replace(token, "const GUARDS = " + json.dumps(guards) + ";")
        output = destination / "phase1_activity.js"
        write_private(output, rendered)
        report["guarded_script_saved_to"] = str(output)
    return report


def executable_info(name: str) -> dict:
    path = shutil.which(name)
    if not path:
        return {"installed": False}
    version = ""
    for option in ("--version", "-V"):
        try:
            result = subprocess.run([path, option], capture_output=True,
                                    text=True, timeout=4, check=False)
            if result.stdout:
                version = result.stdout.splitlines()[0][:100]
                break
        except (OSError, subprocess.TimeoutExpired):
            break
    return {"installed": True, "version": version}


def adb_status() -> dict:
    tool = shutil.which("adb")
    if not tool:
        return {"installed": False, "authorized": False}
    try:
        device = subprocess.run(["adb", "devices"], capture_output=True, text=True,
                                timeout=7, check=False)
        lines = device.stdout.splitlines()
        authorized = any(re.search(r"\sdevice$", row.strip()) for row in lines[1:])
        result = {"installed": True, "authorized": authorized}
        if not authorized:
            result["note"] = "Wireless debugging/ADB not connected or not authorized"
            return result
        arch = subprocess.run(["adb", "shell", "getprop", "ro.product.cpu.abilist"],
                              capture_output=True, text=True, timeout=7, check=False)
        result["device_supported_abis"] = arch.stdout.strip().split(",")[:6]
        packages = subprocess.run(["adb", "shell", "pm", "list", "packages"],
                                  capture_output=True, text=True, timeout=9, check=False)
        names = [row.replace("package:", "").strip() for row in packages.stdout.splitlines()
                 if row.startswith("package:")]
        result["candidate_packages"] = [
            name for name in names if re.search(r"cross|fire|(^|[.])cf", name, re.I)
        ][:15]
        result["note"] = "Candidates are NOT proof of a matching installed APK or a live grAI controller"
        return result
    except (subprocess.TimeoutExpired, OSError):
        return {"installed": True, "authorized": False, "note": "ADB timed out or failed"}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    for action in ("inspect", "prepare"):
        p = subs.add_parser(action)
        p.add_argument("apk", type=Path, help="local cf.apk or cf_botpatch.apk")
        p.add_argument("--output-dir", type=Path, default=DEFAULT_DIRECTORY)
    subs.add_parser("doctor")
    args = parser.parse_args(argv)
    try:
        if args.action == "doctor":
            print(json.dumps({
                "adb": adb_status(),
                "frida_cli": executable_info("frida-ps"),
                "frida": executable_info("frida"),
                "node": executable_info("node"),
                "next_step": "Static inspect requires only Python; live Frida requires authorized attachment",
            }, indent=2))
        else:
            info = check_apk(args.apk.expanduser(), args.output_dir.expanduser(),
                             render_script=args.action == "prepare")
            print(json.dumps({
                "status": info["status"],
                "library_sha256": info["library_sha256"],
                "native_bytes": info["native_bytes"],
                "safe_to_apply_saved_RVAs": info["safe_to_apply_saved_RVAs"],
                "report_saved_to": info["report_saved_to"],
                "guarded_script_saved_to": info.get("guarded_script_saved_to"),
                "function_windows": [
                    {"name": f["name"], "arm_bl_heuristic_count": f["arm_bl_heuristic_count"],
                     "calls_to_known_starts": f["calls_to_known_starts"]}
                    for f in info.get("function_windows", [])
                ],
                "next_step": info["next_step"],
            }, indent=2))
        return 0
    except (ProbeError, OSError, ValueError, struct.error) as err:
        print(f"Phase 1 stopped: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Audit small *already checked-in* grAI evidence without any game APK/native ELF.

Find named native functions in recovered IL2CPP classes and determine whether
their start address is present in the partial ARM disassembly text.

Never infer a complete function body from the presence of a start instruction.
Never infer function absence from a missing disassembly window.
Run: python3 tools/research_evidence_audit.py [--json]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ASM = ROOT / "analysis" / "grAI_key_methods_arm.txt"
GR_AI = ROOT / "analysis" / "grAI_definition.txt"
BOTS = ROOT / "analysis" / "bot_classes.txt"

TARGETS = {
    "grAI.Start": ("grAI", "Start", 0xCC8B40),
    "grAI.Update": ("grAI", "Update", 0xCC90F0),
    "grAI.NewDestination": ("grAI", "NewDestination", 0xCC9CEC),
    "grAI.checkTargetDirForMe": ("grAI", "checkTargetDirForMe", 0xCC9E00),
    "grAI.raw": ("grAI", "raw", 0xCCA030),
    "grAI.kd": ("grAI", "kd", 0xCCA5C4),
    "grAI.setAnim": ("grAI", "setAnim", 0xCCA680),
    "grAI.kidd": ("grAI", "kidd", 0xCCA85C),
    "BP.AddAI": ("BP", "AddAI", 0x780D20),
    "BP.grss": ("BP", "grss", 0x781154),
}
# These dependencies are explicitly UNKNOWN from our existing small extracts.
MISSING_NATIVE_DETAILS = (
    "Unity build and IL2CPP ABI",
    "exact grAI Start/Update disassembly and action ownership",
    "jiaodu rotation and muzzle behavior",
    "coroutine iterator MoveNext control flow",
    "complete path status and real physics visibility access",
    "active BP spawn hook and stable per-instance identity",
    "Android on-device movement / aiming telemetry",
)


def collect() -> dict:
    if not ASM.is_file() or not GR_AI.is_file() or not BOTS.is_file():
        raise FileNotFoundError("Reviewed text extracts unavailable")
    asm = ASM.read_text(encoding="utf-8")
    gr = GR_AI.read_text(encoding="utf-8")
    bots = BOTS.read_text(encoding="utf-8")

    # ARM instruction addresses on lines, not neighboring mentions/comments.
    addresses = set()
    for line in asm.splitlines():
        match = re.match(r"^\s*([0-9a-fA-F]{6,8}):\s+[0-9a-fA-F]{8}\s+", line)
        if match:
            addresses.add(int(match.group(1), 16))

    methods = []
    for label, (cls, name, rva) in TARGETS.items():
        relevant = bots if cls == "BP" else gr
        # A recognized method must appear near its exact RVA, not just a class name.
        rows = relevant.splitlines()
        found = any(
            re.search(rf"\b{re.escape(name)}\s*\(", row)
            and any(f"0x{rva:X}" in earlier.upper().replace("X", "x")
                    for earlier in rows[max(0, idx - 4):idx + 1])
            for idx, row in enumerate(rows)
        )
        # Case-insensitive method address query independent of formatting.
        if not found:
            found = bool(re.search(
                rf"(?is)(?:RVA|Offset):\s*0x{rva:x}.{{0,220}}?\b{re.escape(name)}\s*\(",
                relevant,
            ))
        methods.append({
            "name": label,
            "rva": f"0x{rva:06X}",
            "metadata_method_found": found,
            "arm_entry_present_in_partial_extract": rva in addresses,
        })

    wander = []
    for rva, expected in ((0xCC9D64, "30.0"),
                          (0xCC9DA4, "cc54f4"),
                          (0xCC9DF0, "cc55d4")):
        address = f"{rva:x}:"
        line = next((s.strip() for s in asm.splitlines()
                     if s.strip().startswith(address)), "")
        wander.append({
            "address": f"0x{rva:X}",
            "present": bool(line),
            "expected_mnemonic_or_target_present": expected.lower() in line.lower(),
            "semantic": {
                0xCC9D64: "wander radius original 30 (historical basic patch 12)",
                0xCC9DA4: "NavMesh.SamplePosition helper call",
                0xCC9DF0: "NavMeshAgent.SetDestination call",
            }[rva],
        })

    return {
        "scope": "partial textual evidence; NOT a native binary or live instrumentation",
        "disassembly_instruction_lines": len(addresses),
        "methods": methods,
        "landmarks": wander,
        "critical_missing_evidence": list(MISSING_NATIVE_DETAILS),
    }


def validate() -> list[str]:
    data = collect()
    errors = []
    if not any(x["name"] == "grAI.Update" and x["metadata_method_found"]
               and not x["arm_entry_present_in_partial_extract"]
               for x in data["methods"]):
        errors.append("expected grAI.Update metadata present / ARM body missing")
    if not any(x["name"] == "grAI.NewDestination" and x["metadata_method_found"]
               and x["arm_entry_present_in_partial_extract"]
               for x in data["methods"]):
        errors.append("missing known grAI.NewDestination mapping")
    for item in data["landmarks"]:
        if not (item["present"] and item["expected_mnemonic_or_target_present"]):
            errors.append(f"missing exact known ARM source landmark {item['address']}")
    return errors


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--validate", action="store_true")
    args = parser.parse_args(argv)
    data = collect()
    if args.json:
        print(json.dumps(data, indent=2))
    else:
        print("Source-only grAI evidence audit (no APK involved)")
        for item in data["methods"]:
            state = "ARM entry present" if item["arm_entry_present_in_partial_extract"] else "ARM extract MISSING"
            print(f"  {item['name']:28s} {item['rva']:>10s}  {state}")
        print("Known missing pieces:")
        for item in data["critical_missing_evidence"]:
            print(f"  - {item}")
    problems = validate()
    for problem in problems:
        print("FAIL: " + problem)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())

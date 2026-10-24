#!/usr/bin/env python3
"""Read-only, exact-excerpt ARM32 seam gate for a possible E4 fdis hook.

Validates original instruction bytes and control-flow sites. This is NOT an
installed-game trace, ABI proof, patcher, or proof of a fresh target position.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

ORIGINAL_NATIVE_SHA256 = "ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
SECTIONS = {
    "fdis.Updates": (0x9FD778, 0x9FD8B4, "41204384affbb96ec980dc95325fb61149db68e761e6f2eb3ab0178b0d0469f9"),
    "fdis.cha": (0x9FD8D0, 0x9FDA88, "a731108e45e9ef20dac8f52bba134e020adb7a2a2f0635123ddaf7bccb087e92"),
}
HEADER = re.compile(r"^(fdis\.(?:Updates|cha)) 0x([0-9a-f]+)\.\.0x([0-9a-f]+); bytes SHA-256 ([0-9a-f]{64})$")
INSTRUCTION = re.compile(r"^([0-9a-f]{8}) ([0-9a-f]{8})(?:\s|$)")
# Original ARM bytes as written in the curated disassembly, in memory order.
GUARDS = {
    0x9FD8A4: "140084e5",  # Updates: replace candidate array
    0x9FD8A8: "0400a0e1",  # Updates: r0 = this
    0x9FD8AC: "704cbde8",  # Updates: restore callee-saved regs, not pc
    0x9FD8B0: "060000ea",  # Updates: tail branch into cha
    0x9FD914: "3e0000ea",  # cha: initial jump directly to loop condition
    0x9FD950: "1700000a",  # failed bot raycast -> player/next
    0x9FD9B0: "200000aa",  # bot alive -> accept
    0x9FDA08: "1900000a",  # player alive/not over -> accept
    0x9FDA0C: "016086e2",  # candidate index increment
    0x9FDA10: "bc91c4e1",  # failed iteration clears flags (NOT empty entry)
    0x9FDA14: "145094e5",  # loop test, reached by empty array
    0x9FDA30: "b8ffffba",  # loop back if candidate exists
    0x9FDA34: "f08bbde8",  # no acceptance return
    0x9FDA64: "0100a0e3",  # bot accept: set se
    0x9FDA68: "bc01c4e1",
    0x9FDA6C: "0c1084e5",  # bot accept: store selected GameObject
    0x9FDA70: "f08bbde8",  # bot accept return
    0x9FDA74: "200094e5",  # player accept: load player GameObject
    0x9FDA78: "011ca0e3",  # player accept: set pl
    0x9FDA7C: "bc11c4e1",
    0x9FDA80: "0c0084e5",  # player accept: store selected GameObject
    0x9FDA84: "f08bbde8",  # player accept return
}
BRANCHES = {
    0x9FD8B0: 0x9FD8D0,
    0x9FD914: 0x9FDA14,
    0x9FD950: 0x9FD9B4,
    0x9FD9B0: 0x9FDA38,
    0x9FDA08: 0x9FDA74,
    0x9FDA30: 0x9FD918,
}
RETURNS = (0x9FDA34, 0x9FDA70, 0x9FDA84)


def _branch_target(site, raw):
    word = int.from_bytes(raw, "little")
    if (word >> 25) & 7 != 5:  # ARM B/BL encoding (not BX/BLX)
        raise ValueError(f"0x{site:x}: not an ARM B/BL instruction")
    imm = word & 0xFFFFFF
    if imm & 0x800000:
        imm -= 0x1000000
    return (site + 8 + imm * 4) & 0xFFFFFFFF


def audit(text):
    records = {}
    active = None
    for line in text.splitlines():
        if line.startswith("# native SHA-256 ") and line.split()[-1] != ORIGINAL_NATIVE_SHA256:
            raise ValueError("native identity declaration mismatch")
        match = HEADER.match(line)
        if match:
            name, start, end, digest = match.groups()
            if name in records:
                raise ValueError(f"duplicate section: {name}")
            expected = SECTIONS[name]
            if (int(start, 16), int(end, 16), digest) != expected:
                raise ValueError(f"section identity mismatch: {name}")
            records[name] = {}
            active = name
            continue
        if line and not line[0].isspace() and not line.startswith("0"):
            active = None
        insn = INSTRUCTION.match(line)
        if active and insn:
            address = int(insn.group(1), 16)
            if address in records[active]:
                raise ValueError(f"duplicate instruction: 0x{address:x}")
            records[active][address] = bytes.fromhex(insn.group(2))
    if set(records) != set(SECTIONS):
        raise ValueError("missing fdis sections")
    all_insns = {}
    for name, (start, end, digest) in SECTIONS.items():
        block = records[name]
        expected_addrs = set(range(start, end, 4))
        if set(block) != expected_addrs:
            raise ValueError(f"noncontiguous instruction range: {name}")
        raw = b"".join(block[a] for a in range(start, end, 4))
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f"instruction SHA-256 mismatch: {name}")
        all_insns.update(block)
    for site, expected in GUARDS.items():
        if all_insns[site] != bytes.fromhex(expected):
            raise ValueError(f"seam guard mismatch: 0x{site:x}")
    for site, target in BRANCHES.items():
        if _branch_target(site, all_insns[site]) != target:
            raise ValueError(f"branch mismatch: 0x{site:x}")
    # The three observed return paths are distinct. No unreviewed pop-pc
    # should be silently treated as a successful completed scan.
    observed = tuple(sorted(a for a, raw in records["fdis.cha"].items()
                            if raw == bytes.fromhex("f08bbde8")))
    if observed != RETURNS:
        raise ValueError("unexpected fdis.cha pop-pc return sites")
    return {
        "evidence": "original-byte excerpt gate; no live execution or hook",
        "original_native_sha256": ORIGINAL_NATIVE_SHA256,
        "scan_owner": "fdis.cha (tail-called from fdis.Updates)",
        "completed_scan_exits": [
            {"rva": "0x9fda34", "event": "no_acceptance", "includes_empty_array": True},
            {"rva": "0x9fda70", "event": "bot_accepted", "store_target_rva": "0x9fda6c"},
            {"rva": "0x9fda84", "event": "player_accepted", "store_target_rva": "0x9fda80"},
        ],
        "empty_array_gate": {"initial_branch_rva": "0x9fd914", "loop_test_rva": "0x9fda14",
                             "skipped_flag_clear_rva": "0x9fda10"},
        "limits": [
            "Exit site identifies accepted branch, not fresh raycast/position validity in a live game.",
            "No proven per-bot epoch, stable target ID, monotonic scan counter or timestamp.",
            "Do not read cached se/pl/sde to infer a current acceptance on no_acceptance.",
            "Original ABI, live TD/GRais mode, lifecycle and Android execution remain unverified.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("excerpt", type=Path)
    parser.add_argument("--output", type=Path, help="write JSON using exclusive create")
    args = parser.parse_args()
    result = audit(args.excerpt.read_text(encoding="utf-8"))
    serialized = json.dumps(result, indent=2) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(serialized)
    else:
        print(serialized, end="")


if __name__ == "__main__":
    main()

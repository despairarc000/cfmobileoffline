#!/usr/bin/env python3
"""Phase 2: minimal static ARM32 control-flow checks for the exact original APK.

Local-only, read-only, standard Python. This is NOT dynamic tracing, a full ARM
disassembler, a decompiler, or an APK modifier. Only reports small summaries.

Usage:
    python3 phase2_flow.py ~/storage/shared/cfmobileoffline/cf.apk
"""
from __future__ import annotations

from collections import deque
import json
from pathlib import Path
import struct
import sys

import phase1_probe

# Metadata method boundaries from analysis/grAI_definition.txt and
# analysis/bot_classes.txt. These are not guessed window lengths.
BOUNDS = {
    "BP.AddAI": (0x780D20, 0x781154),
    "grAI.Start": (0xCC8B40, 0xCC90F0),
    "grAI.Update": (0xCC90F0, 0xCC9848),
    "grAI.NewDestination": (0xCC9CEC, 0xCC9E00),
    "grAI.checkTargetDirForMe": (0xCC9E00, 0xCCA030),
    "grAI.raw": (0xCCA030, 0xCCA5C4),
}
KNOWN_CALLS = {
    ("BP.AddAI", 0x780F44): ("BP.grss", 0x781154),
    ("grAI.Update", 0xCC955C): ("grAI.checkTargetDirForMe", 0xCC9E00),
    ("grAI.Update", 0xCC9664): ("grAI.NewDestination", 0xCC9CEC),
    ("grAI.Update", 0xCC96A0): ("grAI.raw", 0xCCA030),
}
CONDITIONS = (
    "eq", "ne", "cs", "cc", "mi", "pl", "vs", "vc",
    "hi", "ls", "ge", "lt", "gt", "le", "al", "reserved",
)
EXPECTED_RAW_ANGLE_WORDS = {
    # 0xCCA56C bl acosf@plt, 0xCCA574 / 0xCCA580 literal loads,
    # 0xCCA584 vcmpe, 0xCCA588 vmrs, 0xCCA58C movhi r0,#0
    # 0xCCA594 mov r0,#0 and 0xCCA598 function epilogue.
    0xCCA56C: 0xEBD0EE1B,
    0xCCA574: 0xED9F0A0B,
    0xCCA580: 0xED9F1A09,
    0xCCA584: 0xEEB40AC1,
    0xCCA588: 0xEEF1FA10,
    0xCCA58C: 0x83A00000,
    0xCCA594: 0xE3A00000,
}
MAX_METHOD_SIZE = 0x1000


def decode_arm_branch(word: int, site: int) -> dict | None:
    """Decode A32 immediate B or BL, not BLX or register branches."""
    cond = (word >> 28) & 15
    if cond == 15 or ((word >> 25) & 7) != 5:
        return None
    imm = word & 0xFFFFFF
    if imm & 0x800000:
        imm -= 0x1000000
    return {
        "kind": "BL" if word & (1 << 24) else "B",
        "condition": CONDITIONS[cond],
        "target": (site + 8 + (imm << 2)) & 0xFFFFFFFF,
    }


def is_return(word: int) -> bool:
    """Recognize common function returns, not an exhaustive ARM model."""
    # bx lr (including condition codes)
    if (word & 0x0FFFFFFF) == 0x012FFF1E:
        return True
    # ldmia sp!, {...,pc}, commonly encoded as POP {...,pc}
    if (word & 0x0FFF8000) == 0x08BD8000:
        return True
    # mov pc,lr, a common tail return
    if (word & 0x0FFFFFFF) == 0x01A0F00E:
        return True
    return False


def load_words(image: bytes, segments: list, start: int, stop: int) -> dict[int, int]:
    if (stop <= start or (stop - start) % 4 or start % 4
            or stop - start > MAX_METHOD_SIZE):
        raise phase1_probe.ProbeError("invalid bounded method interval")
    raw = phase1_probe.map_virtual(image, segments, start, stop - start)
    return {
        start + offset: struct.unpack_from("<I", raw, offset)[0]
        for offset in range(0, len(raw), 4)
    }


def reachable_arm_words(words: dict[int, int], start: int) -> set[int]:
    """Very conservative *syntactic* A32 branch exploration, not a real CFG.

    A32 indirect branches/IT/exception/Thumb changes are not modeled. A 'yes'
    means reachable in this simplified model, NOT proven runtime execution.
    """
    seen = set()
    todo = deque([start])
    while todo:
        pc = todo.popleft()
        if pc in seen or pc not in words:
            continue
        seen.add(pc)
        word = words[pc]
        nxt = pc + 4
        if is_return(word):
            # A conditional return can fall through, but still don't claim
            # perfect reachability; ARM cond is handled conservatively.
            if ((word >> 28) & 15) != 14:
                todo.append(nxt)
            continue
        branch = decode_arm_branch(word, pc)
        if branch and branch["kind"] == "B":
            todo.append(branch["target"])
            if branch["condition"] != "al":
                todo.append(nxt)
            continue
        # BL returns to the next instruction in this model; some real callees
        # do not return or may throw.
        todo.append(nxt)
    return seen


def summarize_method(words: dict[int, int], start: int) -> dict:
    reachable = reachable_arm_words(words, start)
    conditional = 0
    direct_calls = 0
    skipped_words = 0
    for pc, word in words.items():
        if pc not in reachable:
            skipped_words += 1
            continue
        branch = decode_arm_branch(word, pc)
        if branch:
            if branch["condition"] != "al":
                conditional += 1
            if branch["kind"] == "BL":
                direct_calls += 1
    return {
        "method_bytes": len(words) * 4,
        "syntactically_reachable_words": len(reachable),
        "potential_unreachable_words": skipped_words,
        "direct_bl_sites_reachable": direct_calls,
        "conditional_branch_sites_reachable": conditional,
        "note": "A32 syntactic approximation; not live code coverage",
    }


def call_context(words: dict[int, int], reachable: set[int],
                 site: int, expected: int, label: str) -> dict:
    decoded = decode_arm_branch(words[site], site)
    if decoded is None or decoded["kind"] != "BL" or decoded["target"] != expected:
        raise phase1_probe.ProbeError(f"known call site mismatch: {label}")
    # A conditional branch immediately preceding a call may guard execution.
    # The branch does not necessarily dominate the call, so never assert a
    # specific reason to choose that destination.
    guards = []
    for pc in range(max(min(words), site - 0x80), site, 4):
        if pc not in reachable:
            continue
        branch = decode_arm_branch(words[pc], pc)
        if not branch or branch["kind"] != "B":
            continue
        if branch["condition"] == "al" or branch["target"] <= site:
            continue
        guards.append({
            "site": f"0x{pc:08X}",
            "condition": branch["condition"],
            "skip_destination": f"0x{branch['target']:08X}",
        })
    return {
        "caller": label,
        "site": f"0x{site:08X}",
        "target": f"0x{expected:08X}",
        "condition": decoded["condition"],
        "reachable_in_simplified_A32_graph": site in reachable,
        "nearby_forward_conditionals": guards[-3:],
        "uncertainty": "Nearby branches need full predicate/dataflow analysis",
    }


def angle_gate_evidence(words: dict[int, int]) -> dict:
    """Verify exact expected code pattern and literal values, not an aim claim."""
    if any(words.get(pc) != word for pc, word in EXPECTED_RAW_ANGLE_WORDS.items()):
        return {"verified": False, "reason": "guard_pattern_different"}
    # VFP literal values at original method end, not ARM opcodes.
    degree_scale = struct.unpack("<f", struct.pack("<I", words[0xCCA5A8]))[0]
    angle_limit = struct.unpack("<f", struct.pack("<I", words[0xCCA5AC]))[0]
    if not 57.29 < degree_scale < 57.30 or angle_limit != 90.0:
        return {"verified": False, "reason": "literal_value_mismatch"}
    acos_branch = decode_arm_branch(words[0xCCA56C], 0xCCA56C)
    if not acos_branch or acos_branch["kind"] != "BL":
        return {"verified": False, "reason": "acos_call_missing"}
    return {
        "verified": True,
        "degree_conversion_constant": round(degree_scale, 6),
        "candidate_angle_threshold_degrees": angle_limit,
        "acos_call_site": "0x00CCA56C",
        "comparison": "vcmpe.f32 followed by movhi r0,#0",
        "interpretation": "one angle-based false condition (potential target cone)",
        "limitations": "not proof of LOS, view-angle semantics, actual aiming, or live grAI usage",
    }



# Candidate decision branches previously verified on the user's original ELF.
GUARD_BRANCHES = (
    ("grAI.Update", 0xCC9524, "ls", 0xCC9564),
    ("grAI.Update", 0xCC9658, "le", 0xCC9668),
    ("grAI.Update", 0xCC9670, "eq", 0xCC97F4),
    ("grAI.Update", 0xCC967C, "eq", 0xCC96CC),
)
TEST_OPS = {8: "tst", 9: "teq", 10: "cmp", 11: "cmn"}
FLAGS_OPS = {
    0: "ands", 1: "eors", 2: "subs", 3: "rsbs",
    4: "adds", 5: "adcs", 6: "sbcs", 7: "rscs",
    12: "orrs", 13: "movs", 14: "bics", 15: "mvns",
}


def ror32(value: int, amount: int) -> int:
    amount &= 31
    return value if amount == 0 else (
        (value >> amount) | (value << (32 - amount))
    ) & 0xFFFFFFFF


def decode_flags_producer(word: int, site: int) -> dict | None:
    """Decode common A32 flag writers, not a complete CPSR/dataflow model."""
    if word == 0xEEF1FA10:
        return {"site": f"0x{site:08X}", "op": "vmrs",
                "meaning": "VFP flags transferred to APSR; operands unknown"}
    if ((word >> 26) & 3) != 0 or ((word >> 20) & 1) != 1:
        return None
    if ((word >> 25) & 1) == 0 and (word & 0x90) == 0x90:
        return None
    cond = (word >> 28) & 15
    if cond == 15:
        return None
    op = (word >> 21) & 15
    name = TEST_OPS.get(op) or FLAGS_OPS.get(op)
    if name is None:
        return None
    rn = (word >> 16) & 15
    if (word >> 25) & 1:
        rotate = ((word >> 8) & 15) * 2
        operand = "#" + str(ror32(word & 255, rotate))
    else:
        operand = "r" + str(word & 15)
        if (word & 0xFF0) != 0:
            operand += "(shifted)"
    item = {"site": f"0x{site:08X}", "op": name,
            "condition": CONDITIONS[cond], "rhs": operand}
    if op not in (13, 15):
        item["lhs"] = f"r{rn}"
    return item


def decode_immediate_load(word: int, site: int) -> dict | None:
    """Only identify immediate A32 LDR/LDRB register+offset shapes."""
    if ((word >> 26) & 3) != 1 or (word & (1 << 25)) or not (word & (1 << 20)):
        return None
    cond = (word >> 28) & 15
    if cond == 15:
        return None
    rd = (word >> 12) & 15
    rn = (word >> 16) & 15
    disp = word & 4095
    if not (word & (1 << 23)):
        disp = -disp
    return {
        "site": f"0x{site:08X}",
        "op": "ldrb" if word & (1 << 22) else "ldr",
        "dst": f"r{rd}",
        "base": f"r{rn}",
        "byte_offset": disp,
    }


def guard_operand_hints(words: dict[int, int], site: int,
                        expected_condition: str,
                        expected_target: int) -> dict:
    """Bounded preceding-word evidence, NOT proven dataflow/dominance."""
    branch = decode_arm_branch(words[site], site)
    if (not branch or branch["kind"] != "B"
            or branch["condition"] != expected_condition
            or branch["target"] != expected_target):
        raise phase1_probe.ProbeError(
            f"expected A32 branch changed at 0x{site:08X}")
    earlier = [(pc, words[pc]) for pc in range(max(min(words), site - 32), site, 4)
               if pc in words]
    flags = [d for pc, word in earlier
             if (d := decode_flags_producer(word, pc)) is not None]
    loads = [d for pc, word in earlier
             if (d := decode_immediate_load(word, pc)) is not None]
    return {
        "site": f"0x{site:08X}",
        "condition": expected_condition,
        "skip_target": f"0x{expected_target:08X}",
        "nearest_linear_flag_source": flags[-1] if flags else None,
        "nearby_immediate_loads": loads[-2:],
        "scope": "previous 32 bytes, lexical only; NOT proven dataflow/branch dominance",
    }


def analyze_known_guards(words_by_method: dict[str, dict[int, int]]) -> list[dict]:
    return [
        guard_operand_hints(words_by_method[method], site, cond, target)
        for method, site, cond, target in GUARD_BRANCHES
    ]



# This metadata map is only relevant IF grAI.Update's r10 can be traced to
# the instance parameter (r0 at normal ARM32 IL2CPP instance method entry).
CLASS_FIELD_CANDIDATES = (
    {"offset": 36, "field": "grAI.act", "metadata_type": "bool"},
    {"offset": 84, "field": "grAI.zhu", "metadata_type": "bool"},
)


def a32_r10_writer(word: int, site: int) -> dict | None:
    """Find common integer instructions that can replace r10.

    Conservative partial decoder, not a proof of absence of other writers.
    """
    cond = (word >> 28) & 15
    if cond == 15:
        return None
    # ARM MOVW / MOVT immediate source writes r10.
    if ((word >> 20) & 0xFF) in (0x30, 0x34) and (word >> 12) & 15 == 10:
        return {"site": f"0x{site:08X}", "kind": "movw_or_movt", "source": "immediate"}
    # A32 data processing; CMP/CMN/TST/TEQ write flags, not Rd.
    if ((word >> 26) & 3) == 0:
        op = (word >> 21) & 15
        rd = (word >> 12) & 15
        if op in (8, 9, 10, 11) or rd != 10:
            return None
        if ((word >> 25) & 1) == 0 and (word & 0x90) == 0x90:
            return {"site": f"0x{site:08X}", "kind": "special_or_multiply",
                    "source": "unresolved"}
        if op == 13 and ((word >> 25) & 1) == 0 and (word & 0xFF0) == 0:
            return {"site": f"0x{site:08X}", "kind": "mov_register",
                    "source": f"r{word & 15}"}
        return {"site": f"0x{site:08X}", "kind": "data_processing",
                "source": "unresolved"}
    # LDR-style single load into r10 (offset or register); not STR.
    if ((word >> 26) & 3) == 1 and (word & (1 << 20)):
        if ((word >> 12) & 15) == 10:
            return {"site": f"0x{site:08X}", "kind": "memory_load",
                    "source": "unresolved"}
    # LDM-like multiple load with r10 in the register list.
    if ((word >> 25) & 7) == 4 and (word & (1 << 20)) and (word & (1 << 10)):
        return {"site": f"0x{site:08X}", "kind": "load_multiple",
                "source": "unresolved"}
    return None


def grAI_instance_register_hint(words: dict[int, int]) -> dict:
    """Check grAI.Update r10 writers up through candidate act/zhu byte loads."""
    first = BOUNDS["grAI.Update"][0]
    target = 0xCC9674  # second byte field read
    reachable = reachable_arm_words(words, first)
    writers = [
        result for pc in sorted(words)
        if first <= pc <= target and pc in reachable
        if (result := a32_r10_writer(words[pc], pc)) is not None
    ]
    initial = [x for x in writers
               if int(x["site"], 16) <= first + 0x100
               and x["kind"] == "mov_register" and x["source"] == "r0"]
    prior = bool(initial) and writers[0] == initial[0] and len(writers) == 1
    return {
        "candidate_instance_register": "r10",
        "grAI_update_entry": f"0x{first:08X}",
        "early_move_from_r0": initial[0] if initial else None,
        "candidate_writes_until_second_byte_test": writers[:8],
        "candidate_r10_is_this": prior,
        "candidate_fields_if_this": CLASS_FIELD_CANDIDATES,
        "limitations": "No full ARM/Thumb CFG or interprocedural proof; excludes exotic r10 writes, false decoded data and ABI variants",
    }



# All bounds are method-entry RVAs from the recovered grAI IL2CPP metadata.
# Function ends are *following* known method entries and not proven exact.
FIELD_SCAN_BOUNDS = {
    "grAI.Start": (0xCC8B40, 0xCC90F0),
    "grAI.Update": (0xCC90F0, 0xCC9848),
    "grAI.add": (0xCC9848, 0xCC9CEC),
    "grAI.NewDestination": (0xCC9CEC, 0xCC9E00),
    "grAI.checkTargetDirForMe": (0xCC9E00, 0xCCA030),
    "grAI.raw": (0xCCA030, 0xCCA5C4),
    "grAI.kd": (0xCCA5C4, 0xCCA680),
    "grAI.setAnim": (0xCCA680, 0xCCA6F4),
    "grAI.oves": (0xCCA6F4, 0xCCA76C),
    "grAI.rell": (0xCCA76C, 0xCCA7E4),
    "grAI.kii1": (0xCCA7E4, 0xCCA85C),
    "grAI.kidd": (0xCCA85C, 0xCCAF44),
    "grAI.shp": (0xCCAF44, 0xCCAFC8),
    "grAI.ctor": (0xCCAFC8, 0xCCB080),
    "grAI.kii1_MoveNext": (0xCEAACC, 0xCEACF4),
}
FIELD_OFFSETS = {36: "grAI.act", 84: "grAI.zhu"}


def decode_a32_byte_field_access(word: int, site: int) -> dict | None:
    """Decode simple preindexed A32 immediate LDRB/STRB offset 0x24/0x54.

    A match does not establish the base register as a grAI instance or
    semantics for the value written. Thumb/indirect accesses are omitted.
    """
    cond = (word >> 28) & 15
    if cond == 15:
        return None
    if (word >> 26) & 3 != 1:
        return None
    # Immediate offset, pre-index, add, byte access, NO writeback.
    if (word & (1 << 25)) or not (word & (1 << 24)):
        return None
    if not (word & (1 << 23)) or not (word & (1 << 22)):
        return None
    if word & (1 << 21):
        return None
    offset = word & 0xFFF
    if offset not in FIELD_OFFSETS:
        return None
    return {
        "site": f"0x{site:08X}",
        "field_if_base_is_grAI": FIELD_OFFSETS[offset],
        "access": "read" if (word & (1 << 20)) else "write",
        "base_register": f"r{(word >> 16) & 15}",
        "value_register": f"r{(word >> 12) & 15}",
        "condition": CONDITIONS[cond],
    }


def candidate_field_accesses(image: bytes, segments: list) -> dict:
    """Summarize candidate grAI fields accessed in bounded known code methods."""
    groups = []
    total_hits = 0
    for method, (start, stop) in FIELD_SCAN_BOUNDS.items():
        words = load_words(image, segments, start, stop)
        reachable = reachable_arm_words(words, start)
        hits = []
        for site, word in words.items():
            if site not in reachable:
                continue
            entry = decode_a32_byte_field_access(word, site)
            if entry is None:
                continue
            if method == "grAI.Update" and entry["base_register"] == "r10":
                entry["instance_base"] = "consistent_with_phase22_r10_copy"
            else:
                entry["instance_base"] = "UNVERIFIED"
            hits.append(entry)
        if hits:
            total_hits += len(hits)
            groups.append({
                "method": method,
                "candidate_read_count": sum(e["access"] == "read" for e in hits),
                "candidate_write_count": sum(e["access"] == "write" for e in hits),
                "samples": [entry for entry in (
                    next((x for x in hits if x["access"] == "write"), None),
                    next((x for x in hits if x["access"] == "read"), None),
                ) if entry is not None],
            })
    # Put writers first: read-only sites are numerous and can obscure the
    # most useful state mutations in a fixed-size private Issue comment.
    groups.sort(key=lambda x: (-x["candidate_write_count"], x["method"]))
    return {
        "checked_methods": len(FIELD_SCAN_BOUNDS),
        "candidate_hits": total_hits,
        "methods_with_hits": groups[:8],
        "limitations": "Syntactic A32 only; base object, alternate paths and writes outside these methods unverified",
    }



def decode_mov_immediate(word: int, site: int, target_reg: str) -> dict | None:
    """Decode one A32 MOV immediate (not constant propagation)."""
    if not target_reg.startswith("r") or not target_reg[1:].isdigit():
        return None
    if ((word >> 28) & 15) == 15:
        return None
    if ((word >> 25) & 7) != 1:
        return None
    if ((word >> 21) & 15) != 13 or ((word >> 12) & 15) != int(target_reg[1:]):
        return None
    rotate = ((word >> 8) & 15) * 2
    return {
        "site": f"0x{site:08X}",
        "immediate": ror32(word & 255, rotate),
        "condition": CONDITIONS[(word >> 28) & 15],
    }


def register_writer_hint(word: int, site: int, target_reg: int) -> dict | None:
    """Common A32 source-register writes only, no exhaustive register SSA."""
    if not 0 <= target_reg <= 12 or ((word >> 28) & 15) == 15:
        return None
    op = (word >> 25) & 7
    rd = (word >> 12) & 15
    if op in (0, 1):
        func = (word >> 21) & 15
        if func in (8, 9, 10, 11) or rd != target_reg:
            return None
        if op == 0 and (word & 0x90) == 0x90:
            return {"site": f"0x{site:08X}", "kind": "complex", "source": "unknown"}
        if func == 13 and op == 0 and (word & 0xFF0) == 0:
            return {"site": f"0x{site:08X}", "kind": "mov_register",
                    "source": f"r{word & 15}"}
        if func == 13 and op == 1:
            return {"site": f"0x{site:08X}", "kind": "mov_immediate", "source": "constant"}
        return {"site": f"0x{site:08X}", "kind": "other_processing", "source": "unknown"}
    if op in (2, 3) and (word & (1 << 20)) and rd == target_reg:
        return {"site": f"0x{site:08X}", "kind": "memory_load", "source": "unknown"}
    if op == 4 and (word & (1 << 20)) and (word & (1 << target_reg)):
        return {"site": f"0x{site:08X}", "kind": "load_multiple", "source": "unknown"}
    return None


def field_writes_with_context(image: bytes, segments: list) -> dict:
    """Small report of candidate byte field writes. No native bytes/disassembly."""
    writes = []
    for method, (start, stop) in FIELD_SCAN_BOUNDS.items():
        words = load_words(image, segments, start, stop)
        reachable = reachable_arm_words(words, start)
        for site, word in words.items():
            if site not in reachable:
                continue
            access = decode_a32_byte_field_access(word, site)
            if access is None or access["access"] != "write":
                continue
            value_register = access["value_register"]
            register_number = int(access["base_register"][1:])
            nearby_mov = None
            if site - 4 in words and site - 4 in reachable:
                nearby_mov = decode_mov_immediate(
                    words[site - 4], site - 4, value_register)
            writers = [
                hint for pc in sorted(reachable)
                if start <= pc < site
                if (hint := register_writer_hint(words[pc], pc, register_number)) is not None
            ]
            first_copy = next((
                hint for hint in writers
                if hint["kind"] == "mov_register" and hint["source"] == "r0"
                and int(hint["site"], 16) < start + 0x80
            ), None)
            base_hint = (
                "candidate_instance_copy_stable_under_partial_decoder"
                if first_copy is not None and writers[-1] == first_copy
                else "base_identity_unverified"
            )
            writes.append({
                "method": method,
                "site": f"0x{site:08X}",
                "field_if_instance": access["field_if_base_is_grAI"],
                "condition": access["condition"],
                "base": access["base_register"],
                "value_from": value_register,
                "immediately_preceding_mov_immediate": nearby_mov,
                "early_base_copy_from_r0": first_copy,
                "base_hint": base_hint,
                "identified_base_writes_before_site": len(writers),
            })
    return {
        "candidate_write_count": len(writes),
        "writes": writes[:12],
        "limitations": "Syntactic A32 only; incomplete register writers/CFG, no proof of other callers, coroutine ownership or live execution",
    }


def analyze_native(image: bytes, sha: str) -> dict:
    if sha != phase1_probe.ORIGINAL_SHA:
        return {
            "status": "refused_unknown_native_build",
            "native_sha256": sha,
            "note": "Phase 2 exclusively covers the exact previously verified original native build",
        }
    segments = phase1_probe.parse_elf32_arm(image)
    methods = {}
    words_by_method = {}
    for label, (begin, end) in BOUNDS.items():
        words = load_words(image, segments, begin, end)
        words_by_method[label] = words
        methods[label] = summarize_method(words, begin)
    sites = []
    for (caller, site), (target, address) in KNOWN_CALLS.items():
        words = words_by_method[caller]
        sites.append(call_context(words, reachable_arm_words(words, BOUNDS[caller][0]),
                                  site, address, caller + " -> " + target))
    return {
        "status": "read_only_static_A32_control_flow_v1",
        "native_sha256": sha,
        "method_summary": methods,
        "known_calls": sites,
        "guard_operand_hints": analyze_known_guards(words_by_method) if "grAI.Update" in words_by_method else [],
        "instance_register_hint": (
            grAI_instance_register_hint(words_by_method["grAI.Update"])
            if "grAI.Update" in words_by_method else None
        ),
        "field_access_map": candidate_field_accesses(image, segments),
        "write_value_hints": field_writes_with_context(image, segments),
        "raw_angle_gate": angle_gate_evidence(words_by_method["grAI.raw"]),
        "apk_modified": False,
        "live_game_traced": False,
        "limitations": "Bounded ARM32 code model, not exact CFG, full dataflow, dynamic bot activity or patch",
    }


def read_local_apk(apk: Path) -> dict:
    image, sha = phase1_probe.read_library(apk)
    return analyze_native(image, sha)


def bridge_summary(report: dict) -> dict:
    """Keep the GitHub issue reply small; never include native bytes/disassembly."""
    if report["status"] != "read_only_static_A32_control_flow_v1":
        return report
    return {
        "status": report["status"],
        "native_sha256": report["native_sha256"],
        "analyzer_revision": "write-context-v5",
        "write_value_hints": report["write_value_hints"],
        "live_game_traced": False,
        "limitations": report["limitations"],
    }


def main(argv=None) -> int:
    apk = Path(argv[0]) if argv else Path.home() / "storage/shared/cfmobileoffline/cf.apk"
    try:
        print(json.dumps(bridge_summary(read_local_apk(apk)), indent=2))
        return 0
    except (OSError, ValueError, struct.error, phase1_probe.ProbeError):
        print("Phase 2 stopped: local static audit failed", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

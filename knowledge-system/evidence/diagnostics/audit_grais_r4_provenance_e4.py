#!/usr/bin/env python3
"""Read-only exact-original ARM32 GRais.Start r4 provenance and call-argument audit.

This is a conservative *linear* A32 dataflow audit, not CFG reachability,
Unity runtime pointer equality, or proof of the identity of a called method.
No ELF/APK/asset is ever modified.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from probe_grais_start_e4 import (ORIGINAL_NATIVE, ORIGINAL_METADATA, START,
                                  END, decode_bl, elf_rva_region, require,
                                  verify_catalog)
from replay_grais_start_cache_e4 import SITES, CALL_TARGET, validate_original

ENTRY_BYTES = 0x90
LAST_STORE_END = SITES[-1][2] + 4
MOV_R4_R0 = 0xE1A04000


def possible_r4_write(word):
    """Conservative A32 r4 write classification; unknown encodings veto proof.

    This is intentionally not a general ARM decoder. Unknown instructions
    cannot be treated as preserving r4. An overapproximation may refuse a
    true property, but must not silently assert an unsafe one.
    """
    cond = word >> 28
    if cond == 15:
        return "unclassified_cond_f"
    family = (word >> 25) & 7
    if family in (0, 1):  # data-processing, misc, multiply, halfword transfers
        # MOV/ADD/etc destination, plus conservative misc/multiply ambiguity.
        if ((word >> 12) & 15) == 4:
            return "possible_data_destination_r4"
        if family == 0 and ((word >> 4) & 1) and ((word >> 7) & 1):
            return "unclassified_misc"
        return None
    if family in (2, 3):  # LDR/STR and optional base writeback
        rn, rd = (word >> 16) & 15, (word >> 12) & 15
        load = bool(word & (1 << 20))
        pre = bool(word & (1 << 24))
        writeback = bool(word & (1 << 21))
        if load and rd == 4:
            return "load_destination_r4"
        if rn == 4 and (writeback or not pre):
            return "base_writeback_r4"
        return None
    if family == 4:  # LDM/STM
        if (word & (1 << 20)) and (word & (1 << 4)):
            return "block_load_r4"
        if ((word >> 16) & 15) == 4 and (word & (1 << 21)):
            return "block_base_writeback_r4"
        return None
    if family == 5:  # B/BL, no r4 destination
        return None
    return "unclassified_coprocessor"


def summarize_words(region, start):
    require(len(region) % 4 == 0, "unaligned A32 scan")
    return list(struct.unpack("<" + "I" * (len(region) // 4), region))


def inspect_linear_provenance(words, start=START, end=LAST_STORE_END):
    """Return a bounded *linear* candidate, never claim full CFG proof."""
    require(start % 4 == 0 and end % 4 == 0 and end > start, "unaligned bounds")
    require(len(words) == (end - start) // 4, "incomplete original method prefix")
    entry = words[:ENTRY_BYTES // 4]
    seeds = [start + i * 4 for i, w in enumerate(entry) if w == MOV_R4_R0]
    first_bl = next((start + i * 4 for i, w in enumerate(words)
                     if (w >> 28) == 14 and ((w >> 24) & 15) == 11), None)
    seed = seeds[0] if len(seeds) == 1 else None
    writes = [{"rva": hex(start + i * 4), "word": f"{w:08x}",
               "kind": possible_r4_write(w)}
              for i, w in enumerate(words)
              if possible_r4_write(w) is not None and
              (seed is None or start + i * 4 > seed)]
    pre_call = bool(seed is not None and (first_bl is None or seed < first_bl))
    no_intervening = bool(seed is not None and not writes)
    return {
        "entry_mov_r4_r0_candidates": [hex(x) for x in seeds],
        "first_direct_bl_rva": hex(first_bl) if first_bl is not None else None,
        "seed_precedes_first_direct_bl": pre_call,
        "possible_r4_writes_after_seed_count": len(writes),
        "possible_r4_writes_after_seed": writes[:40],
        "linear_r4_from_entry_r0_candidate": bool(pre_call and no_intervening),
        "full_cfg_proven": False,
        "runtime_this_pointer_verified": False,
    }


def analyze(data, catalog):
    verify_catalog(catalog)
    checked = validate_original(data)  # whole ELF SHA, three exact BL/STR pairs
    _, prefix = elf_rva_region(data, START, LAST_STORE_END)
    words = summarize_words(prefix, START)
    linear = inspect_linear_provenance(words)
    contexts = []
    for site, pair, _ in checked:
        name, call, store, field, _, _ = site
        i = (call - START) // 4
        require(i >= 10 and words[i:i+2] == list(struct.unpack("<II", pair)),
                f"{name}: changed or truncated call-site context")
        contexts.append({
            "field": name, "call_rva": hex(call), "store_rva": hex(store),
            "original_context": [{"rva": hex(START + j * 4),
                                  "word": f"{words[j]:08x}",
                                  "bl_target": (hex(decode_bl(words[j], START+j*4))
                                                if decode_bl(words[j], START+j*4) is not None
                                                else None)}
                                 for j in range(i-10, i+2)]
        })
    target_off, target = elf_rva_region(data, CALL_TARGET, CALL_TARGET + 0x60)
    labels = catalog.get("symbols", {}).get(hex(CALL_TARGET), [])
    return {
        "source_native_sha256": ORIGINAL_NATIVE,
        "source_metadata_sha256": ORIGINAL_METADATA,
        "start_rva": hex(START), "last_store_rva": hex(SITES[-1][2]),
        "original_prefix_sha256": hashlib.sha256(prefix).hexdigest(),
        "target_rva": hex(CALL_TARGET),
        "target_original_prefix_sha256": hashlib.sha256(target).hexdigest(),
        "target_original_words": [{"rva": hex(CALL_TARGET + 4*i),
                                   "word": f"{w:08x}"}
                                  for i,w in enumerate(summarize_words(target, CALL_TARGET))],
        "target_catalog_labels": labels,
        "target_managed_identity_verified": False,
        "linear_provenance": linear,
        "callsite_contexts": contexts,
        "method_body_cfg_verified": False,
        "component_types_verified_at_runtime": False,
        "android_gameplay_verified": False,
        "native_or_apk_modified": False,
        "evidence": "exact-original linear A32 audit; no execution, no live pointers",
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("original", type=Path)
    p.add_argument("catalog", type=Path)
    p.add_argument("--output", type=Path, help="exclusive-create JSON; never overwrite")
    args = p.parse_args()
    report = analyze(args.original.read_bytes(), json.loads(args.catalog.read_text()))
    if args.output:
        with args.output.open("x", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
            f.write("\n")
    print(json.dumps({
        "source_native_sha256": report["source_native_sha256"],
        "original_prefix_sha256": report["original_prefix_sha256"],
        "linear_provenance": report["linear_provenance"],
        "target_rva": report["target_rva"],
        "target_catalog_labels": report["target_catalog_labels"],
        "callsite_contexts": report["callsite_contexts"],
        "target_original_words": report["target_original_words"][:16],
        "target_managed_identity_verified": False,
        "native_or_apk_modified": False
    }, indent=2))


if __name__ == "__main__":
    main()

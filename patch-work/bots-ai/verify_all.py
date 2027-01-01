#!/usr/bin/env python3
"""Comprehensive verification suite for bots-ai guarded patches and scripts."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

PY = r"C:\Users\USER\AppData\Local\Programs\Python\Python313\python.exe"
SCRIPT_DIR = Path(__file__).resolve().parent
PATCH_WORK = SCRIPT_DIR.parent
REPO_ROOT = PATCH_WORK.parent
LIB_ORIG = REPO_ROOT / "lib" / "armeabi-v7a" / "libil2cpp.so"
META_ORIG = REPO_ROOT / "assets" / "bin" / "Data" / "Managed" / "Metadata" / "global-metadata.dat"
TEST_OUT = SCRIPT_DIR / "test_out"

sys.path.insert(0, str(SCRIPT_DIR))
import arm32_tool as at  # noqa: E402


def run(cmd: list[str], expect_fail: bool = False) -> str:
    p = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True)
    if not expect_fail and p.returncode != 0:
        raise RuntimeError(f"Command failed ({p.returncode}): {' '.join(cmd)}\nSTDOUT:\n{p.stdout}\nSTDERR:\n{p.stderr}")
    if expect_fail and p.returncode == 0:
        raise RuntimeError(f"Command unexpectedly succeeded: {' '.join(cmd)}")
    return (p.stdout + "\n" + p.stderr).strip()


def main() -> int:
    TEST_OUT.mkdir(parents=True, exist_ok=True)

    # 1. Dry-runs on bots-ai scripts
    print("=== [1] bots-ai CLI dry-runs ===")
    for args in [
        [PY, str(SCRIPT_DIR / "patch_bots_damage.py"), "--dry-run"],
        [PY, str(SCRIPT_DIR / "patch_bots_damage.py"), "--dry-run", "--include-side-ports"],
        [PY, str(SCRIPT_DIR / "patch_bots_damage.py"), "--dry-run", "--mode", "tdm"],
        [PY, str(SCRIPT_DIR / "patch_bots_damage.py"), "--dry-run", "--mode", "ffa"],
        [PY, str(SCRIPT_DIR / "patch_bots_damage.py"), "--dry-run", "--mode", "melee"],
        [PY, str(SCRIPT_DIR / "patch_bots_behavior.py"), "--dry-run"],
    ]:
        out = run(args)
        print(f"$ {' '.join(args[1:])}\n{out}\n")

    # 2. Check builder/apply_patches.py --dry-run on bots-ai + sibling lanes
    # Note: combat-fx and weapons both name a cave 'bug1_cave', so test each lane with bots-ai + input-touch + spawn-death
    print("=== [2] builder/apply_patches.py cross-lane dry-run ===")
    bots_jsons = [str(p) for p in sorted((SCRIPT_DIR / "patches").glob("*.json"))]
    out_bots_builder = run([PY, str(PATCH_WORK / "builder" / "apply_patches.py"), "--dry-run", "--patches", *bots_jsons])
    print(f"bots-ai specs ({len(bots_jsons)}):\n{out_bots_builder}\n")

    common_siblings = []
    for sub in ("input-touch", "spawn-death"):
        for jf in sorted((PATCH_WORK / sub).rglob("*.json")):
            if jf.name.startswith("ref_") or "schema" in jf.name or "script.json" in jf.name:
                continue
            common_siblings.append(str(jf))
    for sub in ("combat-fx", "weapons"):
        lane_files = [str(jf) for jf in sorted((PATCH_WORK / sub).rglob("*.json"))
                      if not jf.name.startswith("ref_") and "schema" not in jf.name and "script.json" not in jf.name]
        combo = [*bots_jsons, *common_siblings, *lane_files]
        out_combo = run([PY, str(PATCH_WORK / "builder" / "apply_patches.py"), "--dry-run", "--patches", *combo])
        print(f"Cross-lane dry-run (bots-ai + input-touch + spawn-death + {sub}, {len(combo)} specs): PASS\n")

    # 3. Apply into test_out and decode patched caves/hooks
    print("=== [3] Apply to test_out + ARM32 decode check ===")
    dmg_out = TEST_OUT / "libil2cpp_bots_all.so"
    out_apply = run([
        PY, str(SCRIPT_DIR / "patch_bots_damage.py"), "--apply",
        "--include-side-ports", "--out", str(dmg_out)
    ])
    print(out_apply)

    beh_out = TEST_OUT / "libil2cpp_bots_full.so"
    out_beh = run([
        PY, str(SCRIPT_DIR / "patch_bots_behavior.py"), "--apply",
        "--input", str(dmg_out), "--out", str(beh_out)
    ], expect_fail=True)  # Must FAIL-CLOSED because dmg_out SHA-256 != pinned original!
    print("[PASS] Fail-closed SHA-256 check rejected pre-patched input:\n" + out_beh)

    # Now apply bug2 alone on original -> verify cleanly, AND combined via builder/apply_patches.py -> test_out/combined
    beh_solo = TEST_OUT / "libil2cpp_behavior_only.so"
    print(run([PY, str(SCRIPT_DIR / "patch_bots_behavior.py"), "--apply", "--out", str(beh_solo)]))

    comb_dir = TEST_OUT / "combined_builder"
    comb_dir.mkdir(parents=True, exist_ok=True)
    bots_jsons = [str(p) for p in sorted((SCRIPT_DIR / "patches").glob("*.json"))]
    print(run([PY, str(PATCH_WORK / "builder" / "apply_patches.py"), "--apply", "--out-dir", str(comb_dir), "--patches", *bots_jsons]))

    # Disassemble patched hooks + caves in combined_builder/libil2cpp.so
    elf_comb = at.Elf32(comb_dir / "libil2cpp.so")
    disasm_path = TEST_OUT / "verified_patched_disasm.txt"
    blocks = [
        ("tdm_kiddai", 0x00D19490, 0x00D194B8),
        ("tdm_goji1", 0x00D190B8, 0x00D19140),
        ("tdm_fdis_null", 0x009FDB30, 0x009FDB44),
        ("tdm_fdis_lift", 0x009FDC38, 0x009FDC4C),
        ("tdm_fdis_walk", 0x009FDD28, 0x009FDD44),
        ("ffa_gr_start", 0x00D15C5C, 0x00D15C74),
        ("ffa_gr_enemys_site", 0x00D15E5C, 0x00D15E70),
        ("ffa_grai_raw_lift", 0x00CCA2F0, 0x00CCA304),
        ("ffa_grai_raw_walk", 0x00CCA3E8, 0x00CCA3FC),
        ("ffa_grai_kidd_site", 0x00CCAC78, 0x00CCAC90),
        ("ffa_grai_roam_interval", 0x00CC9614, 0x00CC9628),
        ("ffa_grai_roam_radius", 0x00CC9D5C, 0x00CC9D70),
        ("melee_dai_zuse", 0x009F25B0, 0x009F25CC),
        ("melee_dai_gosai", 0x00CE72E0, 0x00CE72FC),
        ("melee_dai_gosai_cadence", 0x00CE7568, 0x00CE7588),
        ("port_death_gate_site", 0x00D18810, 0x00D18824),
        ("port_respawn_sites", 0x0059E6C0, 0x0059E6D4),
        ("port_respawn_bl_site", 0x0059E75C, 0x0059E770),
        ("bug1_caves_0x00E3216C", 0x00E3216C, 0x00E32350),
        ("port_respawn_cave", 0x00E2CE48, 0x00E2CE78),
        ("port_death_gate_cave", 0x00E32D10, 0x00E32D40),
        ("port_shot_guard_cave", 0x00E33384, 0x00E333B4),
    ]
    with open(disasm_path, "w", encoding="utf-8") as df:
        for t, s, e in blocks:
            df.write(elf_comb.dump_func(s, e, t) + "\n\n")
    print(f"Wrote patched disassembly verification: {disasm_path}")

    # 4. Fail-closed orig_hex corruption test
    corrupt_bin = TEST_OUT / "corrupt_input.so"
    raw = bytearray(LIB_ORIG.read_bytes())
    raw[0x00D1949C] ^= 0xFF
    corrupt_bin.write_bytes(raw)
    out_corrupt = run([PY, str(SCRIPT_DIR / "patch_bots_damage.py"), "--dry-run", "--input", str(corrupt_bin)], expect_fail=True)
    print("[PASS] Fail-closed orig/hash corruption check rejected corrupted binary:\n" + out_corrupt)
    corrupt_bin.unlink()

    # 5. Verify originals strictly unchanged
    orig_lib_sha = hashlib.sha256(LIB_ORIG.read_bytes()).hexdigest().upper()
    orig_meta_sha = hashlib.sha256(META_ORIG.read_bytes()).hexdigest().upper()
    assert orig_lib_sha == "ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E"
    assert orig_meta_sha == "CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36"
    print(f"[PASS] Immutable originals verified untouched:\n  libil2cpp.so:        {orig_lib_sha}\n  global-metadata.dat: {orig_meta_sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

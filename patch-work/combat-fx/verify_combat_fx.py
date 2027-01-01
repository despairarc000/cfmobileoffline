"""Verify combat-fx patches: apply to temp copy, disassemble hooks & caves, test per-bug & fail-closed."""
import hashlib
import json
import pathlib
import subprocess
import sys

sys.path.insert(0, r'd:\AI WORKSPACE\cfstuff\cfapk\patch-work\combat-fx')
from arm32_disasm import ELF32

PY = r'C:\Users\USER\AppData\Local\Programs\Python\Python313\python.exe'
PATCHER = r'd:\AI WORKSPACE\cfstuff\cfapk\patch-work\combat-fx\patch_combat_fx.py'
BUILDER = r'd:\AI WORKSPACE\cfstuff\cfapk\patch-work\builder\apply_patches.py'
LIB_ORIG = pathlib.Path(r'd:\AI WORKSPACE\cfstuff\cfapk\lib\armeabi-v7a\libil2cpp.so')
META_ORIG = pathlib.Path(r'd:\AI WORKSPACE\cfstuff\cfapk\assets\bin\Data\Managed\Metadata\global-metadata.dat')
SCR = pathlib.Path(r'C:\Users\USER\.gemini\antigravity\brain\84d0574c-569e-48a0-8d55-97bb108e8b8f\scratch')
TEST_OUT = SCR / 'test_libil2cpp.so'

sj = json.loads((SCR / 'script.json').read_text(encoding='utf-8-sig'))
sym_map = {m['Address']: m['Name'] for m in sj.get('ScriptMethod', [])}

print("1. Per-bug --dry-run:")
for b in ('bug1', 'bug2', 'bug3'):
    r = subprocess.run([PY, PATCHER, '--dry-run', '--bug', b], capture_output=True, text=True, check=True)
    print(f"  [{b}]", r.stdout.strip().splitlines()[0])

print("2. Builder apply_patches.py --dry-run:")
r = subprocess.run([PY, BUILDER, '--patches', r'd:\AI WORKSPACE\cfstuff\cfapk\patch-work\combat-fx\patches', '--dry-run', '--target-lib', str(LIB_ORIG)], capture_output=True, text=True, check=True)
print(" ", r.stdout.strip().splitlines()[0])

print("3. Apply to temp copy:")
r = subprocess.run([PY, PATCHER, '--apply', '--out', str(TEST_OUT)], capture_output=True, text=True, check=True)
print(" ", r.stdout.strip())

print("4. Disassemble patched hooks & caves:")
patched_elf = ELF32(TEST_OUT)
for label, va, cnt in [
    ('Hook bug1 fire.tus', 0x00A042C0, 2),
    ('Hook bug1 fire.kus', 0x00A01E54, 2),
    ('Hook bug1 knif4.ttt', 0x00CD8CB4, 2),
    ('Hook bug2 fire.tus raycast', 0x00A041F4, 2),
    ('Hook bug3 fire.tus tracer', 0x00A04238, 2),
    ('Cave 1 (first 24 insns)', 0x00D868AC, 24),
    ('Cave 2 (first 24 insns)', 0x00D8E58C, 24),
    ('Cave 3 (first 24 insns)', 0x00D93AAC, 24),
]:
    print(f"  --- {label} ---")
    for ln in patched_elf.disasm_range(va, cnt, sym_map=sym_map):
        assert '.word 0x' not in ln, f"Undecoded word at {ln}"
        print("   ", ln)

print("5. Fail-closed check on tampered binary:")
r_bad = subprocess.run([PY, PATCHER, '--dry-run', '--target-lib', str(TEST_OUT)], capture_output=True, text=True)
assert r_bad.returncode != 0, "Expected fail-closed non-zero exit!"
print(f"  [PASS] Tampered target rejected (exit={r_bad.returncode})")

print("6. Verify immutable original SHA-256 hashes:")
lib_sha = hashlib.sha256(LIB_ORIG.read_bytes()).hexdigest().upper()
meta_sha = hashlib.sha256(META_ORIG.read_bytes()).hexdigest().upper()
assert lib_sha == "ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E"
assert meta_sha == "CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36"
print(f"  libil2cpp.so:        {lib_sha} OK")
print(f"  global-metadata.dat: {meta_sha} OK")

"""Replay the synthetic route suite through a separately compiled A32 caller."""
import argparse
import hashlib
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
from unicorn import (Uc, UcError, UC_ARCH_ARM, UC_MODE_ARM, UC_MODE_LITTLE_ENDIAN,
                     UC_HOOK_CODE, UC_PROT_READ, UC_PROT_WRITE, UC_PROT_EXEC)
from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3,
                               UC_ARM_REG_R4, UC_ARM_REG_R5, UC_ARM_REG_R6, UC_ARM_REG_R7,
                               UC_ARM_REG_R8, UC_ARM_REG_R9, UC_ARM_REG_R10, UC_ARM_REG_R11,
                               UC_ARM_REG_LR, UC_ARM_REG_SP, UC_ARM_REG_PC, UC_ARM_REG_CPSR)

ROOT = Path(__file__).resolve().parent
SUPPORT = ROOT / "arm"
TEST = ROOT / "test_route_cooldowns.c"
SOURCES = ("phase4_policy.c", "phase4_observation_bridge.c", "phase4_callable_abi.c")
OLD_POLICY = "8bec38bb565814904af8bc476eb84649dbb9b2ecb17c68336ab4acb66af161be"
STRICT = ["-std=c11", "-Wall", "-Wextra", "-Wpedantic", "-Werror"]
TARGET = ["-target", "arm-freestanding-eabi", "-mcpu=cortex_a9", "-marm", "-mfloat-abi=soft"]
FLAGS = ["-Os", "-mno-unaligned-access", "-ffreestanding", "-fno-builtin",
         "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
         "-ffunction-sections", "-fdata-sections", "-I", str(SUPPORT / "freestanding")]
PRESERVED = (UC_ARM_REG_R4, UC_ARM_REG_R5, UC_ARM_REG_R6, UC_ARM_REG_R7,
             UC_ARM_REG_R8, UC_ARM_REG_R9, UC_ARM_REG_R10, UC_ARM_REG_R11)


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def native(src, tmp, old):
    exe = tmp / "routes"
    subprocess.run([os.getenv("CC", "cc"), *STRICT, "-O2", *(src/n for n in SOURCES),
                    TEST, "-o", exe], check=True)
    run = [exe] + (["--baseline"] if old else [])
    subprocess.run(run, check=True)
    data = subprocess.check_output([*run, "--trace"])
    require(len(data) >= 16, "short host trace")
    error, calls, steps, width = struct.unpack_from("<4I", data)
    require((error, steps, width) == (0, 18824, 40) and len(data) == 16 + steps*width,
            "incomplete route schedule or changed trace format")
    require(calls == (56593 if old else 56595), "unexpected call count")
    # Check the trace encoder independently of agreement across architectures.
    route33 = struct.unpack_from("<IIIIQqQ", data, 16+32*width)
    expected = (33000, 7, 0, 0, 33, -1, 0) if old else (33000, 5, 33, 1, 33, -1, 0)
    require(route33 == expected, "missing 33rd route control")
    return data


def build(zig, src, tmp):
    env = dict(os.environ, ZIG_GLOBAL_CACHE_DIR=str(tmp / "global"),
               ZIG_LOCAL_CACHE_DIR=str(tmp / "local"))

    def cc(*args):
        subprocess.run([zig, "cc", *args], cwd=tmp, env=env, check=True)

    # Caller links only to byte helpers. It receives the policy entry as an argument.
    cc(*TARGET, *STRICT, *FLAGS, "-DROUTE_FREESTANDING", "-fno-pic", "-fno-pie",
       "-c", TEST, "-o", "caller.o")
    cc(*TARGET, *STRICT, *FLAGS, "-fPIC", "-fvisibility=hidden", "-c",
       SUPPORT / "freestanding_support.c", "-o", "bytes.o")
    cc(*TARGET, "-nostdlib", "-Wl,--gc-sections", "-Wl,-e,route_entry",
       "-Wl,-T," + str(SUPPORT / "caller.ld"),
       "caller.o", "bytes.o", "-o", "caller.elf")
    objects = []
    for name in SOURCES:
        obj = Path(name).with_suffix(".o")
        cc(*TARGET, *STRICT, *FLAGS, "-fPIC", "-fvisibility=hidden", "-c", src/name, "-o", obj)
        objects.append(obj)
    cc("-target", "arm-linux-gnueabi", *TARGET[2:], "-shared", "-nostdlib",
       "-Wl,--gc-sections", "-Wl,-Bsymbolic", "-Wl,--no-undefined",
       "-Wl,--version-script=" + str(SUPPORT / "exports.map"),
       *objects, "bytes.o", "-o", "policy.so")


def load(uc, path, symbol, base):
    with path.open("rb") as handle:
        elf = ELFFile(handle)
        require(elf.little_endian and elf.elfclass == 32 and elf["e_machine"] == "EM_ARM",
                "wrong CPU or endianness")
        require(elf["e_type"] == ("ET_DYN" if base else "ET_EXEC"), "wrong ELF type")
        symbols = elf.get_section_by_name(".symtab").get_symbol_by_name(symbol)
        require(symbols and len(symbols) == 1, "missing or ambiguous entry")
        entry = symbols[0]["st_value"]
        require(entry and entry % 4 == 0, "expected an A32 entry")
        if not base:
            require(elf["e_entry"] == entry, "unexpected caller entry point")
        for section in elf.iter_sections():
            if isinstance(section, RelocationSection):
                require(not section.num_relocations(), "unresolved relocation")
        if base:
            tags = {tag.entry.d_tag for tag in elf.get_section_by_name(".dynamic").iter_tags()}
            require(not tags & {"DT_NEEDED", "DT_REL", "DT_RELA", "DT_JMPREL", "DT_TEXTREL"},
                    "unexpected runtime dependency")
            exports = [s.name for s in elf.get_section_by_name(".dynsym").iter_symbols() if s.name]
            require(exports == [symbol], "unexpected imports or exports")
        segments = [s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD"]
        low = min(s["p_vaddr"] for s in segments) & ~4095
        high = (max(s["p_vaddr"] + s["p_memsz"] for s in segments) + 4095) & ~4095
        require(0 < high-low < 0x100000, "unexpected segment span")
        uc.mem_map(base+low, high-low)
        for seg in segments:
            if seg["p_filesz"]:
                uc.mem_write(base+seg["p_vaddr"], seg.data())
        if base:
            uc.mem_protect(base+low, high-low, UC_PROT_READ | UC_PROT_EXEC)
        return base+entry


def replay(tmp, bias, old, expected):
    uc = Uc(UC_ARCH_ARM, UC_MODE_ARM | UC_MODE_LITTLE_ENDIAN)
    caller = load(uc, tmp / "caller.elf", "route_entry", 0)
    api = load(uc, tmp / "policy.so", "p4_call_v1", bias)
    output, capacity, stack, stop = 0x200010, 16+20000*40, 0x300000, 0x500000
    uc.mem_map(output-16, (capacity+32+4095) & ~4095, UC_PROT_READ | UC_PROT_WRITE)
    uc.mem_map(stack, 0x20000, UC_PROT_READ | UC_PROT_WRITE)
    uc.mem_map(stop, 4096, UC_PROT_READ | UC_PROT_EXEC)
    guard = b"\xa7"*16
    uc.mem_write(output-16, guard)
    uc.mem_write(output+len(expected), guard)
    sp = stack+0x20000-16
    initial = [(reg, 0x48AA0000+i) for i, reg in enumerate(PRESERVED)]
    for reg, value in initial + [(UC_ARM_REG_R0, api), (UC_ARM_REG_R1, output),
                                 (UC_ARM_REG_R2, int(old)), (UC_ARM_REG_R3, capacity),
                                 (UC_ARM_REG_SP, sp), (UC_ARM_REG_LR, stop)]:
        uc.reg_write(reg, value)
    calls = 0

    def count_api(machine, addr, size, _):
        nonlocal calls
        require(size == 4 and not machine.reg_read(UC_ARM_REG_CPSR) & 0x20, "not A32")
        require(machine.reg_read(UC_ARM_REG_SP) % 8 == 0, "unaligned call")
        calls += 1

    uc.hook_add(UC_HOOK_CODE, count_api, begin=api, end=api)
    try:
        uc.emu_start(caller, stop, timeout=90_000_000, count=2_000_000_000)
    except UcError as exc:
        line = struct.unpack("<I", uc.mem_read(output, 4))[0]
        raise RuntimeError(f"ARM caller stopped at test line {line}, after {calls} calls") from exc
    require(uc.reg_read(UC_ARM_REG_PC) == stop and uc.reg_read(UC_ARM_REG_R0) == 0,
            "incomplete or failed emulation")
    require(uc.reg_read(UC_ARM_REG_SP) == sp and all(uc.reg_read(r) == v for r, v in initial),
            "caller did not restore stack or registers")
    require(uc.mem_read(output-16, 16) == guard == uc.mem_read(output+len(expected), 16),
            "output boundary changed")
    actual = bytes(uc.mem_read(output, len(expected)))
    require(calls == struct.unpack_from("<I", expected, 4)[0], "wrong dispatcher entry count")
    require(actual[:16] == expected[:16], "trace header mismatch")
    if actual != expected:
        first = next(i for i, (a, b) in enumerate(zip(actual, expected)) if a != b)
        raise RuntimeError(f"decision {(first-16)//40+1} differs from native")
    print(f"PASS A32 {bias:#x} calls={calls} steps={(len(actual)-16)//40} "
          f"trace={hashlib.sha256(actual).hexdigest()}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zig", type=Path, help="Zig 0.14.1 executable, defaults to ziglang wheel")
    parser.add_argument("--baseline", type=Path, help="optional b45e61b implementation directory")
    args = parser.parse_args()
    if not args.zig:
        import ziglang
        args.zig = Path(ziglang.__file__).parent / "zig"
    zig = args.zig.resolve()
    require(subprocess.check_output([zig, "version"], text=True).strip() == "0.14.1", "wrong Zig")
    versions = [(ROOT, False)]
    if args.baseline:
        src = args.baseline.resolve()
        require(hashlib.sha256((src/SOURCES[0]).read_bytes()).hexdigest() == OLD_POLICY,
                "baseline must use b45e61b")
        for name in [*SOURCES[1:], *(Path(n).with_suffix(".h") for n in SOURCES)]:
            require((src/name).read_bytes() == (ROOT/name).read_bytes(), f"control differs in {name}")
        versions.insert(0, (src, True))
    with tempfile.TemporaryDirectory(prefix="route-test-") as work:
        for src, old in versions:
            print("baseline" if old else "candidate", hashlib.sha256((src/SOURCES[0]).read_bytes()).hexdigest(), flush=True)
            tmp = Path(work)
            expected = native(src, tmp, old)
            build(zig, src, tmp)
            for bias in (0x900000, 0x1400000):
                replay(tmp, bias, old, expected)


if __name__ == "__main__":
    main()

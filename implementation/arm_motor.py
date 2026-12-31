"""Run the test driver's motor_packet on a persistent emulated ARMv7 CPU."""
import os
from pathlib import Path
import subprocess
import sys

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_MODE_LITTLE_ENDIAN, UC_PROT_READ, UC_PROT_WRITE
from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_SP, UC_ARM_REG_LR,
                               UC_ARM_REG_PC, UC_ARM_REG_CPSR)
from verify_route_arm import ROOT, SUPPORT, TARGET, STRICT, FLAGS, SOURCES, PRESERVED, load, require


def compile_driver(src, work, zig=None):
    if not zig:
        import ziglang
        zig = Path(ziglang.__file__).parent / "zig"
    zig = Path(zig).resolve()
    require(subprocess.check_output([zig, "version"], text=True).strip() == "0.14.1", "wrong Zig")
    env = dict(os.environ, ZIG_GLOBAL_CACHE_DIR=str(work.parent / "zig-global"),
               ZIG_LOCAL_CACHE_DIR=str(work.parent / "zig-local"))
    image = work / "motor.elf"
    subprocess.run([zig, "cc", *TARGET, *STRICT, *FLAGS, "-g", "-DMOTOR_ARM", "-fno-pic", "-fno-pie",
                    "-nostdlib", "-Wl,--gc-sections", "-Wl,-e,motor_packet",
                    "-Wl,-T," + str(SUPPORT / "caller.ld"), *(src/n for n in SOURCES),
                    ROOT/"motor_driver.c", SUPPORT/"freestanding_support.c", "-o", image],
                   cwd=work, env=env, check=True)
    return image


def serve(image):
    uc = Uc(UC_ARCH_ARM, UC_MODE_ARM | UC_MODE_LITTLE_ENDIAN)
    entry = load(uc, image, "motor_packet", 0)
    buf, stack, stop = 0x200000, 0x300000, 0x500000
    uc.mem_map(buf, 4096, UC_PROT_READ | UC_PROT_WRITE)
    uc.mem_map(stack, 0x20000, UC_PROT_READ | UC_PROT_WRITE)
    uc.mem_map(stop, 4096)
    sp = stack+0x20000-16
    guard = bytes([0xa7])*16
    saved = [(r, 0x45A00000+i) for i, r in enumerate(PRESERVED)]
    while True:
        msg = sys.stdin.buffer.read(32)
        if not msg:
            return
        require(len(msg) == 32, "short request")
        uc.mem_write(buf, msg+guard+bytes(24)+guard)
        for reg, value in saved + [(UC_ARM_REG_R0, buf), (UC_ARM_REG_R1, buf+48),
                                   (UC_ARM_REG_SP, sp), (UC_ARM_REG_LR, stop)]:
            uc.reg_write(reg, value)
        uc.emu_start(entry, stop, count=250000)
        require(uc.reg_read(UC_ARM_REG_PC) == stop and uc.reg_read(UC_ARM_REG_R0) == 0,
                "driver failed or exceeded instruction limit")
        require(not uc.reg_read(UC_ARM_REG_CPSR) & 0x20 and uc.reg_read(UC_ARM_REG_SP) == sp and
                all(uc.reg_read(r) == val for r, val in saved), "return state mismatch")
        reply = bytes(uc.mem_read(buf, 88))
        require(reply[:48] == msg+guard and reply[72:] == guard, "message boundary changed")
        sys.stdout.buffer.write(reply[48:72])
        sys.stdout.buffer.flush()


if __name__ == "__main__":
    serve(Path(sys.argv[1]))

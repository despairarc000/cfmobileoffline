"""Run the same 3D course with a native driver and optionally an ARMv7 driver."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
SOURCES = ("phase4_policy.c", "phase4_observation_bridge.c", "phase4_callable_abi.c")
CONTROL = "4aa4c79019035617c11631826cc2da96056871d6b933488c7a84df55916c5681"
CASES = ("short", "long", "detour", "slow", "ceiling", "blocked", "late_block",
         "island", "late", "held", "tour", "interrupt")
EXTENDED = {"long", "detour", "slow", "ceiling", "late_block", "interrupt"}
RATES = (30, 60, 90)


def require(ok, why):
    if not ok:
        raise RuntimeError(why)


def timers(driver):
    # Exact millisecond boundaries without rounding to physics frames.
    def check(inputs, phases, results):
        packets = b"".join(struct.pack("<8I", *row, *([0]*(8-len(row)))) for row in inputs)
        raw = subprocess.check_output(driver, input=packets, timeout=15)
        replies = list(struct.iter_unpack("<6I", raw))
        require([r[4] for r in replies] == phases and [r[0] for r in replies] == results,
                f"unexpected timer results {replies}")
        require(replies[-1][5] == 1, "expected a single stop")

    # A pending move and a running observation have different limits.
    check([(0,t,1,1) for t in (0,449,450)], [1,1,3], [0,0,0])
    check([(0,0,0), (1,1,0,0), (0,3999,0), (0,4000,0)], [1,2,2,3], [0,2,0,0])
    # Accept 50 mm at t=100, then reject a repeat, 49 mm more, the wrong
    # route, the wrong command and a second ACK. None can postpone the stall.
    bad = [(1,1,1,1,50), (1,1,1,1,99), (1,1,2,1,500), (1,2,1,1,500), (1,1,1,0,0)]
    check([(0,0,1,1), (1,1,1,0), (0,100,1,1), (1,1,1,1,50,0,100), (0,1899,1,1),
           *(x+(0,1899) for x in bad), (0,1900,1,1)], [1]+[2]*9+[3], [0,2,0,3]+[0]*7)


def validate(d, name, hz, old):
    def test(ok, why):
        require(ok, f"{name} {hz} Hz control={old}: {why}")

    def events(kind):
        return [e for e in d["events"] if e["event"] == kind]

    frame = math.ceil(1000/hz)
    test((d["scenario"], d["hz"]) == (name, hz), "wrong trace")
    test(d["packets"] > 0 and len(d["transcript"]) == 64, "empty transcript")
    if name == "island":
        test(d["observed"] == hz+1 and d["elapsed_ms"] == 1000 and d["distance"] == 0 and
             not d["arrivals"] and not d["events"] and not d["progress"], "unreachable route")
        return
    accepted, arrived, stopped = (events(k) for k in ("accepted", "arrived", "stopped"))
    test(accepted and accepted[0]["t"] == 0 and d["observed"] == 0, "unexpected startup")
    cutoff = old and name in EXTENDED
    interrupt = name == "interrupt" and not old
    expect_stop = cutoff or name in {"blocked", "late_block", "ceiling", "interrupt"}
    test(len(stopped) == d["stops"] == int(expect_stop), "stop count")
    expected = {"tour": list(range(1,41)), "late": [1,2,1], "blocked": [2]}.get(name, [1])
    if expect_stop and name != "blocked" and not interrupt:
        expected = []
    test([a["route"] for a in arrived] == d["arrivals"] == expected, "arrival order")
    test(all(a["remaining"] <= 0.0031 for a in arrived), "early arrival")
    test(d["progress"] > 0 and len(accepted) == len(arrived)+len(stopped), "lost command")
    serials = [1,3] if interrupt else list(range(1,len(accepted)+1))
    test([a["serial"] for a in accepted] == serials, "serial gap")
    endings = events("held" if name == "held" else "released")
    test([e["serial"] for e in endings] == [e["serial"] for e in accepted] and
         all(e["t"] < a["t"] for e, a in zip(endings,accepted[1:])), "release overlap")
    wall = name == "blocked" or (name == "late_block" and not old)
    test((d["collisions"] > 0) == wall, "collision mismatch")
    if name == "detour":
        test(accepted[0]["corners"] == 4 and abs(accepted[0]["metres"]-14) < 0.01 and
             min(p[2] for p in d["points"]) < -2.99, "detour not taken")
    if cutoff or name == "ceiling":
        speed = {"slow":0.7, "ceiling":0.5}.get(name, 2)
        limit = 4000 if old else 16000
        test(stopped[0]["age"] == limit and stopped[0]["since_progress"] <= 150 and
             abs(d["distance"]-speed*(limit/1000-1/hz)) < 0.01, "moving deadline")
    elif interrupt:
        test([e["event"] for e in d["events"]] == [
            "accepted","stopped","released","recovered","accepted","late_ignored","arrived",
            "released"], "wrong handoff")
        test(stopped[0]["t"] == 4200 and stopped[0]["since_progress"] <= 100 and
             events("recovered")[0]["serial"] == 2 and
             abs(accepted[1]["metres"]-stopped[0]["remaining"]) < 0.005 and
             abs(d["distance"]-10) < 0.01, "urgent command failed to interrupt and resume")
    elif wall:
        stop = stopped[0]
        test(stop["route"] == 1 and 1800 <= stop["since_progress"] <= 1800+frame and
             abs(stop["x"]-(-11.95 if name == "blocked" else -5.45)) < 0.02 and
             (stop["age"] > 4000) == (name == "late_block"), "stall or contact position")
        if name == "blocked":
            test(abs(d["end"][0]+16) < 0.004 and arrivals_after_release(d), "alternate path")
    else:
        metres = {"short":3, "held":3, "detour":14, "late":6, "tour":40}.get(name,10)
        test(abs(d["distance"]-metres) < 0.03, "wrong distance")
        ms = 1000*metres/(0.7 if name == "slow" else 2)/len(arrived)
        test(all(abs(e["age"]-ms) <= frame+1 for e in arrived), "travel time")
    if name == "late" or interrupt:
        test(d["late"] == 1 and len(events("late_ignored")) == 1, "late event missing")
        e = events("late_ignored")[0]
        test((e["serial"],e["current"],e["route"]) == (1,3,1) and
             accepted[-1]["t"] < e["t"] < arrived[-1]["t"], "wrong callback window")
    if name == "held":
        test(d["elapsed_ms"] == 7500 and not events("released") and
             d["end"] == [arrived[0]["x"],arrived[0]["z"]], "premature release")


def arrivals_after_release(d):
    return [e["event"] for e in d["events"]] == [
        "accepted", "stopped", "released", "accepted", "arrived", "released"]


def run(args, tmp):
    versions = {"candidate":ROOT}
    if args.baseline:
        base = args.baseline.resolve()
        require(hashlib.sha256((base/SOURCES[0]).read_bytes()).hexdigest() == CONTROL,
                "expected f16418e policy")
        for path in ROOT.glob("phase4_*.[ch]"):
            if path.name != SOURCES[0]:
                require((base/path.name).read_bytes() == path.read_bytes(), "changed " + path.name)
        versions["control"] = base
    drivers = {}
    for version, src in versions.items():
        work = tmp/version
        work.mkdir()
        binary = work/"driver"
        subprocess.run([os.getenv("CC","cc"), "-std=c11", "-Wall", "-Wextra", "-Wpedantic",
                        "-Werror", "-O2", *(src/n for n in SOURCES), ROOT/"motor_driver.c",
                        "-o", binary], check=True)
        drivers[version,"native"] = [binary]
        if args.arm:
            from arm_motor import compile_driver
            image = compile_driver(src, work)
            drivers[version,"a32"] = [sys.executable, "-B", ROOT/"arm_motor.py", image]
        print(version, hashlib.sha256((src/SOURCES[0]).read_bytes()).hexdigest(), flush=True)

    def trial(key):
        version, arch, case, hz = key
        driver = drivers[version,arch]
        output = tmp/f"{version}-{arch}-{case}-{hz}.json"
        cmd = [args.godot, "--headless", "--fixed-fps", str(hz), "--path", ROOT/"rig",
               "--script", "course.gd", "--", driver[0], case, str(hz), output, *driver[1:]]
        proc = subprocess.run(cmd, capture_output=True, timeout=45, text=True)
        require(proc.returncode == 0 and "ERROR:" not in proc.stderr and output.exists(),
                f"{key} failed: {proc.stderr[-1000:]} {proc.stdout[-300:]}")
        data = json.loads(output.read_text())
        validate(data, case, hz, version == "control")
        if args.traces:
            with (args.traces/output.name).open("xb") as f:
                f.write(output.read_bytes())
        return key, data

    if args.traces:
        args.traces.mkdir(parents=True, exist_ok=True)
    for key, driver in drivers.items():
        timers(driver)
        print("PASS timer boundaries", *key, flush=True)
    results = {}
    with ThreadPoolExecutor(max_workers=3) as workers:
        for driver in drivers:
            tasks = [(*driver, name, hz) for hz in RATES for name in CASES]
            results.update(workers.map(trial, tasks))
            print("PASS", *driver, len(tasks), "runs",
                  sum(results[t]["packets"] for t in tasks), "packets", flush=True)
    comparisons = 0
    for (version, arch, name, hz), data in results.items():
        if arch == "a32":
            require(data == results[version,"native",name,hz],
                    f"CPU mismatch {version} {name} {hz}")
            comparisons += 1
        if name not in EXTENDED and version == "control":
            require(data == results["candidate",arch,name,hz], f"regression {arch} {name} {hz}")
    print(f"PASS {len(results)} physics runs, {comparisons} native/ARM transcript and trace pairs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot", help="Godot binary (tested on 4.8)")
    parser.add_argument("--arm", action="store_true", help="also test the emulated ARMv7 driver")
    parser.add_argument("--baseline", type=Path, help="f16418e implementation directory")
    parser.add_argument("--traces", type=Path, help="save new JSON traces outside the checkout")
    with tempfile.TemporaryDirectory() as folder:
        run(parser.parse_args(), Path(folder))

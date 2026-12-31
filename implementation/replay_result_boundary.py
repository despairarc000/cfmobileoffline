"""Read-only chronological test for the pinned game-specific TDM host replay.

No networking, package processing, game data export, disk writes or Android operations.
All supplied component data, callback order and timing gates are fixture assumptions.
Run with Python -B and the existing harness's pinned dependencies.
"""
import argparse
from collections import Counter
import hashlib
import itertools
import json
import pathlib
import sys
import types

HARNESS_COMMIT = "a9d7a338c69d4471f87d43f19c52a60f889b08f2"
SOURCE_NATIVE = "ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
DIGESTS = {
    "lethal_hit_guard": "a3b9ca2b971e9deb0149ffbaff559d04379d779bb4e4a752718bda00ff113537",
    "test_lethal_hit_guard": "748697ad7f8539e7ce046ff4e39dadd91f3d4e7f451053fb23576ef8ca84fa43",
}

def load_prior(read):
    # Fresh CLI process; refuse to replace a caller's existing module.
    if any(name in sys.modules for name in DIGESTS):
        raise RuntimeError("run this observer in a fresh Python process")
    mods = []
    for name, digest in DIGESTS.items():
        source = read(name + ".py")
        if hashlib.sha256(source).hexdigest() != digest:
            raise ValueError("wrong prior source: " + name)
        mod = types.ModuleType(name)
        sys.modules[name] = mod
        exec(compile(source, name + ".py", "exec"), mod.__dict__)
        mods.append(mod)
    return mods

STAGES = ("before_first", "after_first_before_repeat", "after_repeat_before_publish",
          "after_publish")
def play(h, spans, bias, side, first_head, ids, flag, stage, repeat, revised):
    f = h.F(spans, bias, revised, side)
    f.setstate(3, 0, 0, 0, 999)
    first_id, next_id = ids
    def gate(point):
        if stage == point:
            f.B(f.td + 0x9c, flag)
    accepted_late = None
    def late():
        nonlocal accepted_late
        before = f.state()
        active = f.byte(f.td + 0x9c) == 0
        result = f.hit(1, 1 - first_head, 1, next_id)
        should_hold = bool(revised and active)
        assert (result == before) == should_hold, "later receiver outcome"
        if not should_hold:
            assert result[2] == 1 - first_head and result[-1] == next_id
        accepted_late = not should_hold
    gate("before_first")
    first = f.hit(3, first_head, 1, first_id)
    assert first == (3 - 3 * (6 if first_head else 1), 0, first_head, 1, first_id)
    assert f.death(21) == (0, 0, 0, 0, ())
    gate("after_first_before_repeat")
    if repeat == "before_publish":
        late()
    gate("after_repeat_before_publish")
    chosen = repeat == "before_publish" and bool(accepted_late)
    observed_head = (1 - first_head) if chosen else first_head
    observed_id = next_id if chosen else first_id
    # Deliver original admission and pre-yield statistics slice consecutively.
    # Do not invent an interleaving between the coroutine request and its first yield.
    score = f.death(22)
    team_points = (1, 0) if side == 0 else (0, 1)
    assert score == (1, *team_points, 1 + observed_head,
                     ("death-animation", ("presentation", observed_head), "coroutine")), score
    credits = f.credit()
    assert credits == tuple(int(i == observed_id) for i in range(5)), credits
    gate("after_publish")
    if repeat == "after_publish":
        late()
    assert f.death(24) == score, "repeat death/score"
    assert tuple(f.rd(f.stats + 16 + 4*i) for i in range(5)) == credits
    return (first, score, credits, f.state(), accepted_late)

def run(native, source_reader):
    if not __debug__:
        raise RuntimeError("assertions must be enabled")
    if len(native) != 16776768 or hashlib.sha256(native).hexdigest() != SOURCE_NATIVE:
        raise ValueError("wrong native input")
    g, h = load_prior(source_reader)
    spans = h.extract(native)
    h.check(spans)
    flags = [("never", 0)] + list(itertools.product(STAGES, (1, 2, 255)))
    counts = Counter()
    rows = {}
    for stage, val in flags:
        for repeat, bias, side, head, ids in itertools.product(
            ("before_publish", "after_publish", "absent"), (0, 0x40000000),
            (0, 1), (0, 1), ((999, 999), (1, 2))):
            arg = (h, spans, bias, side, head, ids, val, stage, repeat)
            a, b = play(*arg,False), play(*arg,True)
            assert a[0] == b[0] and a[1][:3] == b[1][:3]
            status = "identical"
            if repeat == "absent":
                assert a == b
                counts["no_repeat_identical_pairs"] += 1
            else:
                assert a[-1] is True
                preserved = b[-1] is False
                if repeat == "before_publish":
                    expected = stage in ("never", "after_repeat_before_publish", "after_publish")
                    assert preserved == expected
                    assert (a[1][3:] != b[1][3:]) == expected
                    assert (a[2] != b[2]) == (expected and ids != (999,999))
                    if expected:
                        status = "first_credit_preserved_before_publication"
                        counts["qualifying_pre_publish_pairs"] += 1
                    else:
                        assert a == b
                        counts["post_result_stock_pre_publish_pairs"] += 1
                else:
                    assert preserved == (stage == "never")
                    assert a[1:3] == b[1:3], "post-publication callback rewrote published outcome"
                    if not preserved:
                        assert a == b
                    status = "post_publication_receiver_only" if preserved else "identical"
                    counts["post_publish_pairs_unchanged_score_credit"] += 1
            key = stage + ":" + repeat
            # Each matrix row has only one outcome across latch encodings, sides,
            # image bases, prior head/body and these two supplied ID families.
            if key in rows:
                assert rows[key] == status
            rows[key] = status
            counts["paired_histories"] += 1
    return {"schema":"cf-team-death-result-boundary-host-v1","source_native_sha256":SOURCE_NATIVE,
            "prior_harness_commit":HARNESS_COMMIT,"guard_sha256":g.recipe()["guard_sha256"],
            "counts":dict(sorted(counts.items())),"by_scenario":dict(sorted(rows.items())),
            "original_instruction_replay":True,"engine_calls_substituted":True,
            "actual_result_transition_or_callback_timing_observed":False,
            "actual_android":False}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("native", type=pathlib.Path)
    ap.add_argument("prior_guard", type=pathlib.Path)
    ap.add_argument("prior_harness", type=pathlib.Path)
    ns=ap.parse_args()
    if ns.native.stat().st_size != 16776768:
        raise ValueError("wrong native size")
    sources={"lethal_hit_guard.py":ns.prior_guard, "test_lethal_hit_guard.py":ns.prior_harness}
    out=run(ns.native.read_bytes(),lambda name:sources[name].read_bytes())
    print(json.dumps(out, indent=2, sort_keys=True))
if __name__=="__main__":
    main()

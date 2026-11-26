#!/usr/bin/env python3
"""Study 5 power by simulation (a planning aid; no test depends on it). Writes analysis8/power_study5.json.

Failure rates come from Study 4 (contended, n = 2, 128 episodes per cell; Qwen from its 20 complete clusters):

    Haiku   s2text 116/128, instr 22/128, signals 43/128; read-then-lock share of s2text failures 91/116
    Sonnet  s2text  57/128, instr 14/128, signals 22/128; read-then-lock share 29/57
    Qwen    s2text  13/21,  instr  1/21,  signals  7/20;  read-then-lock share 7/13

GPT-5.5 and Gemini 4 Argon have no Study 4 rates: each takes an s2text rate from the scenario and Sonnet's ratios
(instr/s2text, signals/s2text, read-then-lock share). At n = 3 a model's s2text rate is 1.5 x its n = 2 rate (at most
0.95); Fable's n = 3 rate is a scenario value. Scenarios:

* ``note``: the wait note's share of the signals' drop: ``none`` (nonote = signals), ``half``, ``all`` (nonote = s2text);
* ``enforcement``: ``rtl`` (enforcement removes exactly the read-then-lock failures: enforced = s2text x (1 - share)) or
  ``displaced`` (half of them reappear as other failures).

Every simulated study applies the registered rules: the pilot rule (Part B entry: at least 2 of 16 pilot failures at
n = 3), the floor rule (stage 2 only with at least 5 stage-1 failures), the feasibility rule and the caps (plan8's lane
order, joint OpenRouter blocks and per-episode estimates; plan8.simulate), instance-major truncation, the 75 % cluster
rule, Holm within each hypothesis over the models whose test runs plus the pooled test. R runs per scenario.

    python3 tools/power8.py [--runs 200]
"""
import argparse
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "analysis8"))
sys.path.insert(0, os.path.join(HERE, "..", "src8"))
sys.dont_write_bytecode = True
import analyze8 as A  # noqa: E402
import core8 as C  # noqa: E402
import plan8 as P  # noqa: E402

S4 = {"Haiku": (116 / 128, 22 / 128, 43 / 128, 91 / 116), "Sonnet": (57 / 128, 14 / 128, 22 / 128, 29 / 57),
      "Qwen": (13 / 21, 1 / 21, 7 / 20, 7 / 13)}
MODEL_OF = {"Haiku": C.HAIKU, "Sonnet": C.SONNET, "Qwen": C.QWEN, "GPT": C.GPT, "Gemini": C.GEMINI, "Fable": C.FABLE}


def rates(s2, ratio_instr, ratio_sig, rtl, note, enforcement):
    instr, sig = s2 * ratio_instr, s2 * ratio_sig
    nonote = {"none": sig, "half": sig + 0.5 * (s2 - sig), "all": s2}[note]
    removed = rtl if enforcement == "rtl" else 0.5 * rtl
    return {A.TWO: s2, A.INSTR: instr, A.SIG: sig, A.NONOTE: nonote, A.ENF: s2 * (1 - removed)}


def scenario_rates(new_s2, fable_s2_n3, note, enforcement):
    out = {}
    for m, (s2, i, s, r) in S4.items():
        out[("A", m)] = rates(s2, i / s2, s / s2, r, note, enforcement)
    _, si, ss, sr = S4["Sonnet"]
    ri, rs = si / S4["Sonnet"][0], ss / S4["Sonnet"][0]
    for m in ("GPT", "Gemini"):
        out[("A", m)] = rates(new_s2, ri, rs, sr, note, enforcement)
        out[("B", m)] = rates(min(0.95, 1.5 * new_s2), ri, rs, sr, note, enforcement)
    out[("B", "Fable")] = rates(fable_s2_n3, ri, rs, sr, note, enforcement)
    return out


def allocate(entered, above):
    """Instances each (part, model, stage) completes, at the plan's estimates, given which gates pass: plan8.simulate
    (lane order, joint OpenRouter blocks visited instance-major, feasibility admission in block order, caps)."""
    plan = P.make_plan()

    def passes(model, part, stage):
        short = P.SHORT[model]
        return (part != "B" or short in entered) and (stage == 1 or bool(above.get((part, short))))
    sim = P.simulate(plan["blocks"], plan["pilot_blocks"], 1.0, passes)
    return {((r["part"], P.SHORT[r["model"]]), r["stage"]): r["instances_done"] for r in sim["blocks"]}


def one(rs, rng):
    entered = []
    for m in ("GPT", "Gemini", "Fable"):  # the pilot: 16 episodes at n = 3 under s2text
        if sum(rng.random() < rs[("B", m)][A.TWO] for _ in range(16)) >= P.PILOT_MIN_FAILED:
            entered.append(m)
    draws, above = {}, {}
    for (part, m), r in rs.items():
        inst = A.PARTS[part]["instances"]
        draws[(part, m)] = {(f, i): {c: float(rng.random() < r[c]) for c in r} for f in A.FAMILIES for i in inst}
        above[(part, m)] = sum(v[A.TWO] for v in draws[(part, m)].values()) >= P.FLOOR_MIN_FAILED
    done = allocate(entered, above)
    sample = {}
    for (part, m), d in draws.items():
        lo = A.PARTS[part]["instances"][0]
        n1, n2 = done.get(((part, m), 1), 0), done.get(((part, m), 2), 0)
        for (f, i), fs in d.items():
            for c, v in fs.items():
                if (c == A.TWO and i < lo + n1) or (c != A.TWO and i < lo + n2):
                    r = {"fs": int(v)}
                    sample[(part, MODEL_OF[m], c, f, i)] = r
    out = {"entered|" + m: m in entered for m in ("GPT", "Gemini", "Fable")}
    for h, (part, (a, b)) in A.HYPOTHESES.items():
        per = {}
        for m in A.PARTS[part]["models"]:
            if part == "B" and A.SHORT[m] not in entered:
                continue
            v = A.values_for(sample, part, m, h)
            if len(v) >= A.PARTS[part]["min"]:
                per[A.SHORT[m]] = v
        names = list(per)
        if len(names) >= 2:
            per["pooled"] = A.pooled_values({k: per[k] for k in names})
        ps = [C.signflip(list(per[n].values()), "greater", "x")["p"] for n in per]
        adj = C.holm(ps)
        for n, q in zip(per, adj):
            out[f"{h}|{n}"] = q is not None and q < 0.05
        for m in list(A.PARTS[part]["models"]) + ["pooled"]:
            out.setdefault(f"{h}|{A.SHORT.get(m, m)}", False)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--runs", type=int, default=200)
    p.add_argument("--out", default=os.path.join(HERE, "..", "analysis8", "power_study5.json"))
    a = p.parse_args(argv)
    scen = []
    for new_s2 in (0.445, 0.10):
        for fable in (0.30, 0.10):
            scen.append((new_s2, fable, "none", "rtl"))
    scen += [(0.445, 0.30, "half", "rtl"), (0.445, 0.30, "all", "rtl"), (0.445, 0.30, "none", "displaced")]
    res = {}
    for new_s2, fable, note, enf in scen:
        key = f"new_s2={new_s2:.3f}|fable_n3={fable:.2f}|note={note}|enforcement={enf}"
        rs = scenario_rates(new_s2, fable, note, enf)
        rng = random.Random(f"power8|{key}")
        acc = {}
        for _ in range(a.runs):
            for k, v in one(rs, rng).items():
                acc[k] = acc.get(k, 0) + int(v)
        res[key] = {k: round(v / a.runs, 2) for k, v in sorted(acc.items())}
        print(key)
        print("   ", " ".join(f"{k}={v}" for k, v in res[key].items()))
    with open(a.out, "w") as f:
        json.dump({"study4_rates": S4, "runs": a.runs, "power": res,
                   "note": "power per test (Holm-adjusted rejection rate); entered|X = share of simulated pilots that "
                           "entered X into Part B"}, f, indent=1, sort_keys=True)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

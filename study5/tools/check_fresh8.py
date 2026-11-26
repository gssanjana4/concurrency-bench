"""Freshness proof for the Study 5 instances (run before filing; no cost).

    python3 -B tools/check_fresh8.py [--study3-src /path/to/study3/src6] [--study4-src /path/to/study4/src7]

Checks every Study 5 instance (Part A 16-31 at n = 2, Part B 32-39 and the pilot 40-41, each also at n = 2) against:
Study 4 (fingerprints, numeric shapes and record names of instances 0-15, from src8/study4_instances.json, or rebuilt from
--study4-src), Studies 1 to 3 (numeric shapes, src8/prior_shapes.json) and, with --study3-src, Study 3's fingerprints
(the frozen study3/src6/instances6.py, i0-i7, n = 2; this also covers the seat and ticket families, which have no
numbers). Prints counts and exits 1 on any overlap.
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "..", "src8"))
import instances8 as I  # noqa: E402
import plan8 as P  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--study3-src")
ap.add_argument("--study4-src")
a = ap.parse_args()
idx = list(P.PART_A_INSTANCES) + list(P.PART_B_INSTANCES) + list(P.PILOT_INSTANCES)
s5 = {(f, i): I.build(f, i, 2) for f in I.CONTENDED for i in idx}
fp5 = {k: I.fingerprint(t) for k, t in s5.items()}
bad = []
if a.study4_src:
    sys.path.insert(0, os.path.abspath(a.study4_src))
    import instances7 as I7  # noqa: E402
    s4 = {f"{f}@i{i}": {"fingerprint": I7.fingerprint(I7.build(f, i, 2)), "shape": I7.shape(I7.build(f, i, 2), f),
                        "records": sorted(I7.build(f, i, 2).initial)} for f in I7.CONTENDED for i in range(16)}
else:
    s4 = json.load(open(os.path.join(HERE, "..", "src8", "study4_instances.json")))["instances"]
fp4 = {v["fingerprint"] for v in s4.values()}
sh4 = {v["shape"] for v in s4.values()}
rec4 = {tuple(v["records"]) for v in s4.values()}
prior = I.prior_shapes()
for (f, i), t in s5.items():
    if fp5[(f, i)] in fp4:
        bad.append(f"{f}@i{i}: Study 4 fingerprint")
    if f in I.NAME_ONLY_FAMILIES:
        if tuple(sorted(t.initial)) in rec4:
            bad.append(f"{f}@i{i}: Study 4 record names")
    else:
        sh = I.shape(t, f)
        if sh in sh4:
            bad.append(f"{f}@i{i}: Study 4 numeric shape")
        if sh.replace(f'"{f}"', f'"{I._family_key(f)}"', 1) in prior:
            bad.append(f"{f}@i{i}: a Study 1-3 numeric shape")
if len(set(fp5.values())) != len(fp5):
    bad.append("a fingerprint repeats within Study 5")
n3 = "not checked (no --study3-src): Study 3 numeric shapes are checked through prior_shapes.json"
if a.study3_src:
    sys.path.insert(0, os.path.abspath(a.study3_src))
    import instances6 as I6  # noqa: E402
    fp3 = {I6.fingerprint(I6.build(f, i, 2)) for f in I6.CONTENDED for i in range(8)}
    hit = [k for k, v in fp5.items() if v in fp3]
    bad += [f"{f}@i{i}: Study 3 fingerprint" for f, i in hit]
    n3 = f"{len(fp3)} Study 3 fingerprints, overlap {len(hit)}"
print(f"Study 5 instances: {len(s5)} (8 families x {len(idx)} indices); Study 4: {len(fp4)} fingerprints, "
      f"{len(sh4)} shapes; Studies 1-3: {len(prior)} shapes; Study 3 fingerprints: {n3}")
print("\n".join(bad) or "FRESH: no overlap")
sys.exit(1 if bad else 0)

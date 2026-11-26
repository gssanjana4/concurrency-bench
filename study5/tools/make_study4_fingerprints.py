"""Build src8/study4_instances.json: fingerprint and numeric shape of every Study 4 instance (the frozen src7 code,
instances 0 to 15, n = 2, the eight contended families), read-only (bytecode off; nothing in src7 is written). Study 5's
tests check that its instances 0 to 15 reproduce these exactly and that no Study 5 instance repeats one of them.

    python3 -B tools/make_study4_fingerprints.py --src7 /path/to/study4/src7 --out src8/study4_instances.json
"""
import argparse, json, os, sys

ap = argparse.ArgumentParser()
ap.add_argument("--src7", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(a.src7))
import instances7 as I7  # noqa: E402

rows = {}
for fam in I7.CONTENDED:
    for i in range(16):
        t = I7.build(fam, i, 2)
        rows[f"{fam}@i{i}"] = {"fingerprint": I7.fingerprint(t), "shape": I7.shape(t, fam),
                               "records": sorted(t.initial)}
out = {"_README": "Study 4 instances (src7/instances7.py, seed space " + I7.SPACE + ", instances 0 to 15, n = 2): "
                  "fingerprint, numeric shape and record names. Written by tools/make_study4_fingerprints.py.",
       "space": I7.SPACE, "instances": rows}
with open(a.out, "w") as f:
    json.dump(out, f, indent=1, sort_keys=True)
    f.write("\n")
print(f"{len(rows)} Study 4 instances -> {a.out}")

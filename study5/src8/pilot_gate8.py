"""Study 5 pilot rule (PREREGISTRATION_STUDY5.md, "Pilot"): which Part B models enter the registration.

The pilot runs before the filing: n = 3, ``locks_s2text`` only, the three Part B models (GPT-5.5, Gemini 4 Argon,
Claude Fable 5), 16 episodes each (8 families x instances 40 and 41), in ``results8/pilot``. A Part B model enters the
registration (and its Part B blocks may run) only if at least ``MIN_FAILED`` (2) of its 16 pilot episodes failed
(``fs_nonserializable``). The pilot is excluded from every registered analysis. The rule reads only that count.

    python3 src8/pilot_gate8.py --pilot-base results8/pilot --write          # decide every model, write pilot_gate.json
    python3 src8/pilot_gate8.py --pilot-base results8/pilot --check MODEL    # exit 0 entered, 10 not entered, 11 no decision

``--dry-run`` reads the ``dry_run`` sub-directories (rehearsal) and writes ``pilot_gate_dry.json``.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import instances8 as I
import plan8 as P

MIN_FAILED = P.PILOT_MIN_FAILED
CONFIG = P.PILOT_CONFIGS[0]


def lane_dirs(base: str, dry_run: bool) -> List[str]:
    sub = os.path.join("dry_run", "transcripts") if dry_run else "transcripts"
    return [os.path.join(d, sub) for d in sorted(glob.glob(os.path.join(base, "n3-*"))) if os.path.isdir(os.path.join(d, sub))]


def count(base: str, dry_run: bool = False) -> Dict[str, Dict[str, Any]]:
    """model -> {episodes, expected, failed} over the pilot cells (first transcript of an episode id only)."""
    eps: Dict[str, Dict[str, int]] = {m: {} for m in P.PART_B_MODELS}
    for d in lane_dirs(base, dry_run):
        for path in sorted(glob.glob(os.path.join(d, "*.json"))):
            with open(path) as f:
                tr = json.load(f)
            t = tr.get("task") or {}
            m = tr.get("model")
            if (m not in eps or tr.get("phase") != "pilot" or tr.get("config") != CONFIG or int(tr.get("n_agents", 0)) != P.N_B
                    or tr.get("study") not in (5, "5") or bool(tr.get("dry_run")) != dry_run
                    or int(t.get("instance", -1)) not in P.PILOT_INSTANCES or str(t.get("factory", "")).endswith("_ctrl")):
                continue
            eps[m].setdefault(f"{t.get('factory')}|{t.get('instance')}",
                              int(bool((tr.get("score") or {}).get("fs_nonserializable"))))
    return {m: {"episodes": len(v), "expected": P.PILOT_EPISODES, "failed": sum(v.values())} for m, v in eps.items()}


def decide(c: Dict[str, Any]) -> str:
    """Entry needs only 2 failed among the written episodes (more episodes cannot undo it), so one stuck episode
    cannot keep a model out; "not entered" needs all 16 (pre-spend review S4)."""
    if c["failed"] >= MIN_FAILED:
        return "entered"
    if c["episodes"] < c["expected"]:
        return "incomplete"
    return "not_entered"


def record_path(base: str, dry_run: bool) -> str:
    return os.path.join(base, "pilot_gate_dry.json" if dry_run else "pilot_gate.json")


def write(base: str, dry_run: bool) -> Dict[str, Any]:
    counts = count(base, dry_run)
    rec = {"utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "rule": f"entered iff >= {MIN_FAILED} of "
           f"{P.PILOT_EPISODES} pilot episodes failed under {CONFIG} at n = {P.N_B}", "dry_run": dry_run,
           "models": {m: {**c, "decision": decide(c)} for m, c in counts.items()}}
    rec["entered"] = [m for m, v in rec["models"].items() if v["decision"] == "entered"]
    with open(record_path(base, dry_run), "w") as f:
        json.dump(rec, f, indent=1, sort_keys=True)
        f.write("\n")
    return rec


def check(base: str, model: str, dry_run: bool) -> int:
    p = record_path(base, dry_run)
    if not os.path.exists(p):
        print(f"pilot gate: no pilot decision ({p}); Part B of {model} is not run")
        return 11
    with open(p) as f:
        rec = json.load(f)
    c = (rec.get("models") or {}).get(model, {})
    # decided from the recorded counts with the current rule (a record written before the S4 rule decides the same
    # for a complete pilot)
    d = decide(c) if {"episodes", "expected", "failed"} <= set(c) else c.get("decision")
    print(f"pilot gate: {model}: {d}")
    return {"entered": 0, "not_entered": 10}.get(d, 11)


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pilot-base", required=True)
    p.add_argument("--dry-run", action="store_true")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", metavar="MODEL")
    a = p.parse_args(argv)
    if a.check:
        return check(a.pilot_base, a.check, a.dry_run)
    rec = write(a.pilot_base, a.dry_run)
    for m, v in rec["models"].items():
        print(f"pilot gate: {P.SHORT[m]:7s} {v['failed']} failed of {v['episodes']} (expected {v['expected']}) -> {v['decision']}")
    return 0 if all(v["decision"] != "incomplete" for v in rec["models"].values()) else 11


if __name__ == "__main__":
    sys.exit(main())

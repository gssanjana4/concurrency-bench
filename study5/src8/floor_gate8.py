"""Study 5, the registered stage rule for every model (PREREGISTRATION_STUDY5.md, Starting and stopping rules).

Study 4's Fable stage rule (src7/floor_gate7.py), generalised to every model and both parts: stage 1 is
``locks_s2text`` for all clusters of the part (Part A: 8 families x 16 instances = 128 episodes at n = 2; Part B:
8 x 8 = 64 at n = 3); stage 2 (the part's other configs) runs only if at least ``MIN_FAILED`` (5) of those episodes
failed (``fs_nonserializable``). The rule reads only the stage-1 transcripts and only that count; the runner calls it
and nobody reads the episodes. The count is over all written stage-1 episodes, before exclusions; a block that ends
short decides on what is written (``decide``).

    python3 src8/floor_gate8.py --out results8/study5/n2-anthropic --model claude-haiku-4-5-20251001 \
        --instances 16-31 --n 2 --record results8/study5/floor_gate.json

Exit 0: above the floor (stage 2 runs). Exit 10: at the floor (stage 2 is not run). Exit 11: stage 1 is incomplete
(for example after a cap stop; stage 2 is not run). The decision is appended to ``--record``.
"""

from __future__ import annotations

import argparse
import glob
import math
import json
import os
import sys
from datetime import datetime, timezone
from typing import Any, Dict, Sequence

import instances8 as I

STAGE1_CONFIG = "locks_s2text"
MIN_FAILED = 5


def _resolve(spec: str) -> list:
    import run8  # noqa: PLC0415
    return run8.resolve_instances(spec)


def count(out: str, model: str, instances: Sequence[int], n: int = 2, phase: str = "main") -> Dict[str, Any]:
    eps: Dict[str, int] = {}
    want = set(instances)
    for path in sorted(glob.glob(os.path.join(out, "transcripts", "*.json"))):
        with open(path) as f:
            tr = json.load(f)
        t = tr.get("task") or {}
        if (tr.get("model") != model or tr.get("config") != STAGE1_CONFIG or tr.get("study") not in (5, "5")
                or tr.get("phase", "main") != phase or int(tr.get("n_agents", 0)) != n
                or str(t.get("factory", "")).endswith("_ctrl") or int(t.get("instance", -1)) not in want):
            continue
        key = f"{t.get('factory')}|{t.get('instance')}"
        eps.setdefault(key, int(bool((tr.get("score") or {}).get("fs_nonserializable"))))  # first transcript only
    return {"episodes": len(eps), "expected": len(I.CONTENDED) * len(want), "failed": sum(eps.values())}


DECIDE_FRACTION = 0.75  # pre-spend review S4: one stuck episode cannot cancel a model's stage 2


def decide(c: Dict[str, Any], min_failed: int = MIN_FAILED) -> tuple:
    """On the written stage-1 episodes (all of them, before any exclusion): at least ``min_failed`` failed is above
    the floor however many are written (more episodes cannot undo it); fewer is the floor once at least 75 % of the
    expected episodes are written (96 of 128, 48 of 64); below that, stage 1 is incomplete."""
    if c["failed"] >= min_failed:
        return "above_floor", 0
    if c["episodes"] >= c["expected"] or c["episodes"] >= math.ceil(DECIDE_FRACTION * c["expected"] - 1e-9):
        return "floor", 10
    return "stage1_incomplete", 11


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", required=True, help="the lane's output directory (with transcripts/)")
    p.add_argument("--model", required=True)
    p.add_argument("--instances", required=True, help="the part's instance indices, e.g. 16-31")
    p.add_argument("--n", type=int, default=2)
    p.add_argument("--part", default="A")
    p.add_argument("--record", required=True)
    a = p.parse_args(argv)
    c = count(a.out, a.model, _resolve(a.instances), a.n)
    decision, rc = decide(c)
    rec = {"utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "model": a.model, "part": a.part, "n": a.n,
           "stage1_config": STAGE1_CONFIG, "min_failed": MIN_FAILED, **c, "decision": decision}
    with open(a.record, "a") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")
    print(f"floor gate: {a.model} part {a.part} (n={a.n}) {STAGE1_CONFIG}: {c['failed']} failed of {c['episodes']} "
          f"(expected {c['expected']}) -> {decision}")
    return rc


if __name__ == "__main__":
    sys.exit(main())

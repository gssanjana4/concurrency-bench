"""Study 5 restart rule for a lane pass that stopped on a provider error (PREREGISTRATION_STUDY5.md, Deviations: the
restart-after-402 rule).

Study 4 lost its OpenRouter lane because the frozen runner treated every OpenRouter 402 as a final credit stop (the
"in-flight budget" 402 clears by itself after its Retry-After). In Study 5 the runner never stops a lane on a provider
error: after a pass that ended with a 402 (run8 exit 4) or a transient provider failure (run8 exit 3; a batch driver
exit other than 0, 1 or 2), it waits and starts the pass again, which resumes from the written transcripts. The wait
is the server's Retry-After when the failed call carried one (run8 writes it to ``<out>/retry_after.txt``), else
``DEFAULT_WAIT`` (180 s; 1 s in a dry run). At most ``--max`` restarts per block (20 for sync blocks, 10 for batch
blocks); then the lane moves on and the block is incomplete (rerunning the script resumes it). Every restart is logged
(one JSON line in ``--log``). A cost-cap stop (exit 2) and a refusal (exit 1) are never restarted.

    wait=$(python3 src8/restart8.py --exit 4 --out results8/study5/n2-openrouter --attempt 3 --max 20 \
           --log results8/study5/restarts.log --lane openrouter --model M [--dry-run]) || give_up

Prints the wait in seconds and exits 0 (restart), or prints the reason and exits 1 (do not restart).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from typing import Optional, Sequence, Tuple

DEFAULT_WAIT = 180
DRY_WAIT = 1
MAX_WAIT = 3600
RETRYABLE_SYNC = (3, 4)
NEVER = (0, 1, 2)


def decide(exit_code: int, attempt: int, max_restarts: int, retry_after: Optional[int], dry_run: bool,
           batch: bool = False) -> Tuple[bool, int, str]:
    """(restart?, wait seconds, reason)."""
    if exit_code in NEVER:
        return False, 0, f"exit {exit_code} is not a provider error"
    if not batch and exit_code not in RETRYABLE_SYNC:
        return False, 0, f"exit {exit_code} is not a provider error"
    if attempt > max_restarts:
        return False, 0, f"{max_restarts} restarts used"
    if dry_run:
        return True, DRY_WAIT, "dry run"
    if retry_after is not None and retry_after > 0:
        return True, min(int(retry_after), MAX_WAIT), "retry-after"
    return True, DEFAULT_WAIT, "default"


def read_retry_after(out: str) -> Optional[int]:
    """The Retry-After run8 saved for the last failed call (the file is consumed)."""
    for d in (out, os.path.join(out, "dry_run")):
        p = os.path.join(d, "retry_after.txt")
        if os.path.exists(p):
            try:
                v = int(float(open(p).read().strip() or 0))
            except ValueError:
                v = None
            os.remove(p)
            return v
    return None


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--exit", type=int, required=True, dest="exit_code")
    p.add_argument("--out", required=True)
    p.add_argument("--attempt", type=int, required=True, help="this restart's number (1 = first restart)")
    p.add_argument("--max", type=int, default=20)
    p.add_argument("--log", required=True)
    p.add_argument("--lane", default="")
    p.add_argument("--model", default="")
    p.add_argument("--batch", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(argv)
    ra = read_retry_after(a.out)
    ok, wait, why = decide(a.exit_code, a.attempt, a.max, ra, a.dry_run, a.batch)
    rec = {"utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "lane": a.lane, "model": a.model,
           "out": a.out, "exit": a.exit_code, "attempt": a.attempt, "max": a.max, "restart": ok, "wait_s": wait,
           "why": why, "retry_after": ra, "dry_run": a.dry_run}
    with open(a.log, "a") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")
    print(wait if ok else why)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

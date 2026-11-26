"""Study 5 pilot summary: failed episodes per Part B model and the pilot rule's decision (no other number is printed).

    python3 src8/pilot_summary.py --pilot-base results8/pilot            # after the paid pilot
    python3 src8/pilot_summary.py --pilot-base results8/pilot --dry-run  # the rehearsal

Prints, per model, failed / episodes under ``locks_s2text`` at n = 3 and whether the model enters the registration
(at least 2 of 16 failed), plus the line to paste into PREREGISTRATION_STUDY5.md in place of ``{{PILOT_RESULT}}``.
Reads only the pilot transcripts' ``fs_nonserializable`` (``pilot_gate8.count``); writes nothing.
"""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

import plan8 as P
import pilot_gate8 as G


def summary_lines(base: str, dry_run: bool) -> List[str]:
    counts = G.count(base, dry_run)
    lines = [f"Study 5 pilot ({'dry run' if dry_run else 'paid'}): n = 3, {G.CONFIG}, instances "
             f"{', '.join(map(str, P.PILOT_INSTANCES))}, rule: enters iff >= {G.MIN_FAILED} of {P.PILOT_EPISODES} failed",
             f"{'model':8s} {'failed':>6s} {'episodes':>8s}  decision"]
    entered = []
    for m, c in counts.items():
        d = G.decide(c)
        if d == "entered":
            entered.append(P.SHORT[m])
        lines.append(f"{P.SHORT[m]:8s} {c['failed']:6d} {c['episodes']:8d}  {d}")
    parts = [f"{P.SHORT[m]} {c['failed']} of {c['episodes']}" for m, c in counts.items()]
    lines += ["", "For {{PILOT_RESULT}}: Pilot failures under locks_s2text at n = 3: " + "; ".join(parts) + ". "
              + (f"Entered Part B: {', '.join(entered)}." if entered else "No Part B model entered; Part B is not run.")]
    return lines


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pilot-base", required=True)
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(argv)
    print("\n".join(summary_lines(a.pilot_base, a.dry_run)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

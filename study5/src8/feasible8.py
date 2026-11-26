"""Study 5 feasibility rule (PREREGISTRATION_STUDY5.md, Starting and stopping rules): admit a model to a block only if
what its tests need fits in what is left.

A block's tests need its whole stage 1 (the floor rule needs all stage-1 episodes; a Part B stage 1 also the stage-2
admission minimum) or, for a stage-2 block, 85 % of its instances (the tests need 75 %; the rest is margin for
excluded episodes). The models of a block (one, or several in a joint OpenRouter block) are tried in block
order; a model is admitted if

    FEASIBILITY_SAFETY (1.10) x per-episode cost x episodes it still needs  +  the same for the models admitted before it
        <=  min(provider cap left, total cap left[, the model's sub-cap left, single-model blocks only])

with the per-episode cost the mean cost of the model's finished main-phase episodes at the same n in this lane once
there are at least ``MIN_OBSERVED`` (32) of them (so stage 2 is judged on the model's own stage-1 cost), else the larger
of the plan's estimate and that mean. Part B blocks (``--pilot-out``): never below the model's mean cost per pilot
episode (n = 3, the same config), read from the pilot transcripts (costs only; pre-spend review B3). A model not admitted is not run in that block ("not run: cap"), so no money goes
to a block that could not reach the 75 % rule. Spend is read from every spend log, as budget8 reads it. Anthropic
blocks also obey the deadline: none starts later than ``--last-start-hours`` before ``--deadline``. Every decision is
appended to ``--record``; the admitted models are printed on the last line (comma list).

    python3 src8/feasible8.py --out results8/study5/n2-openrouter --models M1,M2 --n 2 --ests 0.014,0.061 \
        --episodes 384 --family-cap openrouter=55 --max-usd 100 [--model-cap 14.34] --spend-logs a.jsonl,b.jsonl \
        --record results8/study5/feasibility.json [--deadline 2026-11-28T00:00:00Z --last-start-hours 8]

Exit 0: at least one model admitted. Exit 12: none (cap). Exit 13: past the Anthropic start deadline.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

import budget8 as B
from model_agent8 import provider_family
from plan8 import FEASIBILITY_SAFETY

MIN_OBSERVED = 32


def observed(out: str, model: str, n: int) -> Tuple[Optional[float], int]:
    """(mean cost, number) of the model's finished main-phase episodes at ``n`` in this lane."""
    costs = []
    for path in sorted(glob.glob(os.path.join(out, "transcripts", "*.json"))):
        with open(path) as f:
            tr = json.load(f)
        if tr.get("model") == model and int(tr.get("n_agents", 0)) == n and tr.get("phase", "main") == "main":
            costs.append(float((tr.get("totals") or {}).get("cost_usd") or 0.0))
    return (sum(costs) / len(costs) if costs else None), len(costs)


def pilot_cost(dirs: Sequence[str], model: str, n: int) -> Tuple[Optional[float], int]:
    """(mean cost, number) of the model's pilot episodes at ``n`` (their cost only, never their outcome)."""
    costs = []
    for d in dirs:  # the lane directory as the runner names it (a dry run passes its dry_run sub-directory)
        for path in sorted(glob.glob(os.path.join(d, "transcripts", "*.json"))):
            with open(path) as f:
                tr = json.load(f)
            if tr.get("model") == model and int(tr.get("n_agents", 0)) == n and tr.get("phase") == "pilot":
                costs.append(float((tr.get("totals") or {}).get("cost_usd") or 0.0))
    return (sum(costs) / len(costs) if costs else None), len(costs)


def per_episode(per_est: float, mean: Optional[float], n_observed: int, pilot_mean: Optional[float] = None) -> float:
    base = mean if (mean is not None and n_observed >= MIN_OBSERVED) else max(per_est, mean or 0.0)
    return max(base, pilot_mean or 0.0)


def decide(model: str, per_est: float, observed_mean: Optional[float], episodes: int, spent_family: Dict[str, float],
           spent_model: float, family_caps: Dict[str, float], total_cap: Optional[float],
           model_cap: Optional[float], n_observed: int = 0, already: float = 0.0,
           pilot_mean: Optional[float] = None) -> Dict[str, Any]:
    """One model's admission; ``already``: what the models admitted before it in the same block need."""
    fam = provider_family(model)
    per = per_episode(per_est, observed_mean, n_observed, pilot_mean)
    need = FEASIBILITY_SAFETY * per * episodes
    lefts = [family_caps.get(fam, float("inf")) - spent_family.get(fam, 0.0)]
    if total_cap is not None:
        lefts.append(total_cap - sum(spent_family.values()))
    if model_cap is not None:
        lefts.append(model_cap - spent_model)
    left = min(lefts)
    return {"model": model, "family": fam, "per_episode": round(per, 6), "episodes_needed": episodes,
            "need_usd": round(need, 4), "need_with_earlier_usd": round(need + already, 4), "left_usd": round(left, 4),
            "feasible": need + already <= left}


def past_deadline(deadline: Optional[str], hours: float, now: Optional[datetime] = None) -> bool:
    if not deadline:
        return False
    d = datetime.strptime(deadline, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return (now or datetime.now(timezone.utc)) > d - timedelta(hours=hours)


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", required=True, help="the lane directory (its transcripts/ give the observed cost)")
    p.add_argument("--models", required=True, help="the block's models, in block order (comma list)")
    p.add_argument("--n", type=int, required=True)
    p.add_argument("--ests", required=True, help="the plan's estimate per episode for each model (comma list)")
    p.add_argument("--episodes", required=True, help="episodes each model's tests need (one number, or a comma list)")
    p.add_argument("--family-cap", action="append", default=[])
    p.add_argument("--max-usd", type=float, default=None)
    p.add_argument("--model-cap", type=float, default=None, help="single-model blocks only")
    p.add_argument("--spend-logs", default="")
    p.add_argument("--record", required=True)
    p.add_argument("--label", default="")
    p.add_argument("--pilot-out", default="", help="Part B: the pilot lane directories (comma list); the cost per "
                   "episode is never below the model's pilot mean")
    p.add_argument("--deadline", default=None)
    p.add_argument("--last-start-hours", type=float, default=0.0)
    a = p.parse_args(argv)
    models = [m for m in a.models.split(",") if m]
    ests = [float(x) for x in a.ests.split(",")]
    eps = [int(x) for x in a.episodes.split(",")]
    eps = eps * len(models) if len(eps) == 1 else eps
    utc = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if past_deadline(a.deadline, a.last_start_hours):
        with open(a.record, "a") as f:
            f.write(json.dumps({"utc": utc, "label": a.label, "models": models, "deadline": a.deadline,
                                "decision": "past_deadline"}, sort_keys=True) + "\n")
        print(f"feasibility {a.label}: later than {a.last_start_hours:.0f} h before the deadline {a.deadline}: not started")
        print("")
        return 13
    logs: List[str] = [x for x in a.spend_logs.split(",") if x]
    spent = B.spend_by_family(logs)
    by_model = B.spend_by_model(logs)
    caps = B.parse_family_caps(a.family_cap)
    admitted, already = [], 0.0
    for m, e, k in zip(models, ests, eps):
        if k <= 0:
            admitted.append(m)
            continue
        mean, nobs = observed(a.out, m, a.n)
        pmean, npil = pilot_cost([x for x in a.pilot_out.split(",") if x], m, a.n)
        res = decide(m, e, mean, k, spent, by_model.get(m, 0.0), caps, a.max_usd,
                     a.model_cap if len(models) == 1 else None, nobs, already, pmean)
        res.update(utc=utc, label=a.label, n_observed=nobs, pilot_mean=pmean, n_pilot=npil)
        with open(a.record, "a") as f:
            f.write(json.dumps(res, sort_keys=True) + "\n")
        print(f"feasibility {a.label} {m}: need ${res['need_usd']:.2f} ({k} episodes x ${res['per_episode']:.4f} x "
              f"{FEASIBILITY_SAFETY}) + ${already:.2f} for earlier models, left ${res['left_usd']:.2f} -> "
              f"{'admitted' if res['feasible'] else 'NOT admitted (cap)'}")
        if res["feasible"]:
            admitted.append(m)
            already += res["need_usd"]
    print(",".join(admitted))
    return 0 if admitted else 12


if __name__ == "__main__":
    sys.exit(main())

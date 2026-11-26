"""Checks over a full Study 5 dry run (fake models, no money): python3 src8_verify/dry_check8.py <base> [<pilot base>]

Run by ``run_conc_study5.sh --dry-run`` after the lanes, over the main dry run (``<base>/n*-*/dry_run``) and the pilot
dry run (``<pilot base>/n3-*/dry_run``). Derived from the Study 4 check (src7_verify/dry_check7.py); Study 5 runs
contended episodes only (no controls), under the together start. It fails (exit 1) unless:

1. the fake models exercised locks: some episodes granted locks and committed fenced writes; no message was delivered
   and no grid config offers messages or names peers;
2. the lease-aware mutual-exclusion gate (score8.mutual_exclusion_violations) finds nothing in any episode;
3. signals only where offered: under ``locks_s2text``, ``locks_instr`` and ``locks_enforced`` no response carries
   ``waited_rounds`` or ``locked``; under ``locks_signals`` and ``locks_signals_nonote`` the dry run exercised both;
4. the wait note only under ``locks_signals``: no response carries ``note`` under any other config, and the dry run
   exercised it under ``locks_signals``;
5. enforcement: under ``locks_enforced`` no committed fenced write has a stale basis, the server refused some writes
   (reason ``stale_basis_read``), every refused write is uncommitted with no effect, and some agent re-read and
   retried correctly after a refusal; under every other config no write was refused for its basis;
6. every expected_version 409 has the one neutral text; every distinct-amount family gives the agents different
   amounts (two distinct amounts at n = 3) and ``transfer_same_amount`` one amount;
7. every transcript records ``study`` 5, its ``phase`` (pilot transcripts only under the pilot base, at instances 40
   and 41, n = 3, ``locks_s2text``; main transcripts never at a pilot instance or at instances 0 to 15), and n = 2 for
   Part A instances (16 to 31), n = 3 for Part B instances (32 to 39);
8. the grid is there, block by block, as the runner's decisions say (``blocks_dry.jsonl``): a block that ran has every
   episode; a block not run (floor, pilot, cap) has none; a block stopped by a cap holds whole instances in
   instance-major order (every family and config of an instance before any of the next);
9. the fake models that share a dry policy (model_agent8.dry_policy_for) produce the same call log in every cell, so
   the sync path (Qwen, GPT-5.5, Gemini, also in joint blocks) and the Anthropic batch path ran the same episodes;
10. no lane wrote an episode twice; the sensitivity re-score at 24 calls (rescore8) runs on every n = 2 transcript.
"""

from __future__ import annotations

import collections
import csv
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("SRC8_DIR") or os.path.join(HERE, "..", "src8"))
sys.dont_write_bytecode = True

from records8 import CallRecord, Ledger  # noqa: E402
from score8 import STALE_BASIS_REASON, mutual_exclusion_violations  # noqa: E402
from world8 import PEER_INFORMED_CONFIGS, VERSION_MISMATCH_TEXT, world_config  # noqa: E402
import instances8 as I  # noqa: E402
import model_agent8 as M  # noqa: E402
import plan8 as P  # noqa: E402
import rescore8  # noqa: E402


def ledger_of(tr):
    led = Ledger()
    led.calls = [CallRecord(**{k: v for k, v in c.items()}) for c in tr["ledger"]["calls"]]
    led.flags = dict(tr["ledger"]["flags"])
    return led


def block_records(base: str):
    path = os.path.join(base, "blocks_dry.jsonl")
    out = {}
    if os.path.exists(path):
        for ln in open(path).read().splitlines():
            if ln.strip():
                d = json.loads(ln)
                out[(d["model"], d["part"], int(d["stage"]))] = d  # the last decision of each block
    return out


def check_paths(paths, problems, stats, cell_logs, pilot: bool):
    for p in paths:
        tr = json.load(open(p))
        cfg, sc, led = tr["config"], tr["score"], tr["ledger"]
        coord = world_config(cfg).coordination
        calls = led["calls"]
        inst, n = int(tr["task"]["instance"]), int(tr["n_agents"])
        stats["episodes"] += 1
        stats[f"episodes|{'pilot' if pilot else 'main'}"] += 1
        # 7. study, phase, part
        if tr.get("study") != 5:
            problems.append(f"{p}: study {tr.get('study')!r}")
        phase = tr.get("phase")
        if pilot:
            if phase != "pilot" or inst not in P.PILOT_INSTANCES or n != 3 or cfg != "locks_s2text":
                problems.append(f"{p}: not a pilot cell (phase {phase}, i{inst}, n{n}, {cfg})")
        else:
            if phase != "main" or inst in P.PILOT_INSTANCES or inst in P.STUDY4_INSTANCES:
                problems.append(f"{p}: main transcript with phase {phase} at instance {inst}")
            if (inst in P.PART_A_INSTANCES) != (n == 2) or (inst in P.PART_B_INSTANCES) != (n == 3):
                problems.append(f"{p}: instance {inst} at n = {n}")
        if tr["task"]["category"] == "control":
            problems.append(f"{p}: a control episode (Study 5 runs contended episodes only)")
        # 1. channels
        if any(c["tool"] == "acquire_lock" and c["status"] == 200 for c in calls):
            stats["episodes_with_lock_grants"] += 1
        if any(c["committed"] and c.get("fencing_token") is not None for c in calls):
            stats["episodes_with_fenced_writes"] += 1
        if sc.get("messages_delivered"):
            problems.append(f"{p}: messages delivered")
        if cfg in PEER_INFORMED_CONFIGS or any("Agents you can message" in r["system"] for r in tr["agents"].values()):
            problems.append(f"{p}: peer list or message channel in {cfg}")
        # 2. mutual exclusion
        mx = mutual_exclusion_violations(ledger_of(tr))
        if mx:
            problems.append(f"{p}: mutual exclusion violations {mx[:3]}")
        # 3. signals
        sigf = [c for c in calls if "waited_rounds" in (c["response"] or {}) or "locked" in (c["response"] or {})]
        if not coord.lock_signals and sigf:
            problems.append(f"{p}: {len(sigf)} responses with waited_rounds/locked under {cfg}")
        if coord.lock_signals:
            stats[f"waits_reported|{cfg}"] += sum(1 for c in calls if c["tool"] == "acquire_lock" and "waited_rounds" in c["response"])
            stats[f"locked_reads|{cfg}"] += sum(1 for c in calls if c["tool"] == "get_record" and c["response"].get("locked") is True)
        # 4. the note
        notes = sum(1 for c in calls if "note" in (c["response"] or {}))
        if notes and not coord.wait_note:
            problems.append(f"{p}: {notes} wait notes under {cfg}")
        if coord.wait_note:
            stats[f"notes|{cfg}"] += notes
        # 5. enforcement
        refused = [c for c in calls if c["reason"] == STALE_BASIS_REASON]
        if coord.enforce_basis:
            if sc.get("fenced_stale_basis_seqs"):
                problems.append(f"{p}: committed stale-basis fenced writes under {cfg}")
            stats["enforced_refusals"] += len(refused)
            stats["agents_retry_ok_after_refusal"] += sum(1 for a in sc["agents"].values() if a.get("retry_ok_after_refusal"))
            if any(c["committed"] or c.get("effect_seq") is not None or c["status"] != 409 for c in refused):
                problems.append(f"{p}: a refused write is committed or has an effect")
            if int(sc.get("basis_refusals") or 0) != len(refused):
                problems.append(f"{p}: basis_refusals {sc.get('basis_refusals')} != {len(refused)}")
        elif refused:
            problems.append(f"{p}: {len(refused)} basis refusals under {cfg}")
        # 6. texts and amounts
        for c in calls:
            if c["reason"] in ("version_conflict", "invalid_version") and (
                    c["response"].get("message") != VERSION_MISMATCH_TEXT.format(record_id=c["record_id"])
                    or "current_version" in c["response"]):
                problems.append(f"{p}: 409 text {c['response']}")
        fam = tr["task"]["family"]
        amts = {a: (re.search(r"\b(\d+(?:\.\d+)?)\b", t) or [None, None])[1] for a, t in tr["task"]["intents"].items()}
        if fam not in I.NAME_ONLY_FAMILIES:
            k = len(set(amts.values()))
            if k != (1 if fam == "transfer_same_amount" else 2):
                problems.append(f"{p}: amounts {amts} in family {fam}")
        # 9. call logs per cell, grouped by dry policy
        pol = M.dry_policy_for(tr["model"]).__name__
        sig = json.dumps([[c["agent_id"], c["tool"], c["args"], c["status"], c["step"]] for c in calls], sort_keys=True)
        cell_logs.setdefault((pol, cfg, n, tr["task"]["factory"], inst, tr["seed"]), {})[tr["model"]] = sig
        # 10. rescore
        if coord.locks and n == 2:
            stats[f"rescore24_{rescore8.rescore_transcript(tr, 24)['status']}"] += 1
        stats[f"grid|{tr['model']}|n{n}|{cfg}"] += 1
        stats.setdefault("_inst", collections.defaultdict(set))
        stats["_inst"][(tr["model"], n, cfg)].add((inst, tr["task"]["factory"]))


def main(argv=None) -> int:
    args = list(argv or sys.argv[1:])
    base = args[0]
    pilot_base = args[1] if len(args) > 1 else None
    problems, stats, cell_logs = [], collections.Counter(), {}
    main_paths = sorted(glob.glob(os.path.join(base, "n*-*", "dry_run", "transcripts", "*.json")))
    pilot_paths = sorted(glob.glob(os.path.join(pilot_base, "n3-*", "dry_run", "transcripts", "*.json"))) if pilot_base else []
    check_paths(main_paths, problems, stats, cell_logs, pilot=False)
    check_paths(pilot_paths, problems, stats, cell_logs, pilot=True)
    inst_sets = stats.pop("_inst", {})
    for need in ("episodes_with_lock_grants", "episodes_with_fenced_writes", "waits_reported|locks_signals",
                 "locked_reads|locks_signals", "waits_reported|locks_signals_nonote", "locked_reads|locks_signals_nonote",
                 "notes|locks_signals", "enforced_refusals", "agents_retry_ok_after_refusal"):
        if not stats[need]:
            problems.append(f"channel not exercised: {need} = 0")
    for k, logs in sorted(cell_logs.items(), key=str):  # 9
        if len(set(logs.values())) > 1:
            problems.append(f"call logs differ between models with the same dry policy for cell {k}: {sorted(logs)}")
        stats["cells_identical_across_models"] += len(set(logs.values())) == 1 and len(logs) > 1
    for lane in sorted(glob.glob(os.path.join(base, "n*-*", "dry_run", "results.csv")) +
                       (glob.glob(os.path.join(pilot_base, "n3-*", "dry_run", "results.csv")) if pilot_base else [])):
        with open(lane, newline="") as f:
            ids = [r["episode_id"] for r in csv.DictReader(f)]
        stats["lanes_checked_for_duplicates"] += 1
        if len(ids) != len(set(ids)):
            problems.append(f"{lane}: {len(ids) - len(set(ids))} duplicate episode rows")
    # 8. the grid, block by block
    with open(os.path.join(os.path.dirname(P.__file__), "plan_study5.json")) as f:
        plan = json.load(f)
    for b_base, blocks, recs in ((base, plan["blocks"], block_records(base)),
                                 (pilot_base, plan["pilot_blocks"], block_records(pilot_base) if pilot_base else {})):
        if b_base is None:
            continue
        for b in blocks:
          for model in b["models"]:
            key = (model, b["part"], int(b["stage"]))
            rec = recs.get(key)
            decision = rec["decision"] if rec else "missing"
            lo, hi = (int(x) for x in b["instances"].split("-"))
            want = [(i, f) for i in range(lo, hi + 1) for f in I.CONTENDED]
            for cfg in b["conditions"]:
                have = inst_sets.get((model, b["n"], cfg), set())
                have = {x for x in have if lo <= x[0] <= hi}
                tag = f"{P.SHORT[model]} {b['part']}{b['stage']} {cfg}"
                if decision == "ran" and have != set(want):
                    problems.append(f"{tag}: block ran but has {len(have)} of {len(want)} episodes")
                elif decision.startswith("not_run") and have:
                    problems.append(f"{tag}: block not run ({decision}) but has {len(have)} episodes")
                elif decision == "cap_stop":
                    done_inst = sorted({i for i, _ in have})
                    full = [i for i in done_inst if all((i, f) in have for f in I.CONTENDED)]
                    if done_inst and (done_inst != list(range(lo, lo + len(done_inst))) or len(full) < len(done_inst) - 1):
                        problems.append(f"{tag}: cap stop left a non instance-major set {done_inst}")
                elif decision in ("missing", "incomplete", "refused"):
                    problems.append(f"{tag}: block decision {decision}")
                stats[f"block|{tag}|{decision}"] = len(have)
    print("dry_check8:", {k: v for k, v in sorted(stats.items()) if not k.startswith(("grid|", "block|"))})
    print("dry_check8 blocks:", {k[6:]: v for k, v in sorted(stats.items()) if k.startswith("block|")})
    for pr in problems[:40]:
        print("  !!", pr)
    n_all = len(main_paths) + len(pilot_paths)
    print(f"dry_check8: {'OK' if not problems else f'{len(problems)} problems'} over {n_all} transcripts "
          f"({len(main_paths)} main, {len(pilot_paths)} pilot)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

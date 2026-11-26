#!/usr/bin/env python3
"""Study 5 registered analysis (src8): every confirmatory test, check, descriptive and sensitivity analysis of
PREREGISTRATION_STUDY5.md, from the transcripts alone.

    python3 analysis8/analyze8.py analyze --base results8/study5 --pilot-base results8/pilot --out analysis8/out_study5
    python3 analysis8/analyze8.py analyze --base results8/study5_full_dry --pilot-base results8/pilot_full_dry \
        --out analysis8/out --allow-dry-run

The statistical core (exact sign-flip tests on cluster values, percentile cluster bootstrap, Holm, the family-level
test) and the transcript reader are Study 4's (``core8.py``, the Study 4 ``core7.py`` with the Study 5 grid constants).
This file adds the Study 5 selection, hypotheses, checks, descriptives, sensitivity analyses and outputs.

Design. Part A: five models (Claude Haiku 4.5, Claude Sonnet 5, Qwen3.6-27B, GPT-5.5, Gemini 4 Argon), n = 2, five lock
configs; the cluster is a family and instance (8 x 16 = 128 per model; instances 16 to 31). Part B: the models the
pilot entered (of GPT-5.5, Gemini 4 Argon, Claude Fable 5), n = 3, three lock configs, 8 x 8 = 64 clusters (instances
32 to 39). The configs of a cluster share one schedule. Contended episodes only, together start.

Confirmatory (one-sided exact sign-flip on cluster values of fs_nonserializable, alpha 0.05, Holm within each
hypothesis over the models whose test runs and the pooled test; the pooled test is the equal-weight mean over those
models, at least 2, on the clusters present for all of them):
  S5-H1  instruction:            d = fs(locks_s2text) - fs(locks_instr)              (Part A)
  S5-H2  signals without note:   d = fs(locks_s2text) - fs(locks_signals_nonote)     (Part A)
  S5-H3  enforcement:            d = fs(locks_s2text) - fs(locks_enforced)           (Part A)
  S5-H4  the note:               d = fs(locks_signals_nonote) - fs(locks_signals)    (Part A)
  S5-B1  instruction at n = 3:   d = fs(locks_s2text) - fs(locks_instr)              (Part B)
  S5-B2  enforcement at n = 3:   d = fs(locks_s2text) - fs(locks_enforced)           (Part B)
A test runs only if at least 96 of 128 (Part A) or 48 of 64 (Part B) clusters enter; a cluster enters a test only
with both configs the test needs. A model whose stage 1 had fewer than 5 failed episodes is at the floor: its other
configs were not run and its tests are "not run: floor".
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import core8 as C  # noqa: E402

SHORT = C.SHORT
POOLED = C.POOLED
TWO, INSTR, SIG, NONOTE, ENF = C.CONFIGS
FAMILIES = C.FAMILIES
MULTI_FAMILIES = C.MULTI_FAMILIES
SEEDS = (0,)
ALPHA = 0.05
FLOOR_FAILURES = 5
N_BOOT = C.N_BOOT
PARTS: Dict[str, Dict[str, Any]] = {
    "A": {"n": 2, "models": C.PART_A_MODELS, "configs": C.CONFIGS, "instances": C.PART_A_INSTANCES},
    "B": {"n": 3, "models": C.PART_B_MODELS, "configs": C.PART_B_CONFIGS, "instances": C.PART_B_INSTANCES},
}
for _p in PARTS.values():
    _p["registered"] = len(FAMILIES) * len(_p["instances"])                       # 128 / 64
    _p["min"] = int(math.ceil(_p["registered"] * 0.75 - 1e-9))                   # 96 / 48
HYPOTHESES: Dict[str, Tuple[str, Tuple[str, str]]] = {  # test -> (part, (minuend config, subtrahend config))
    "H1": ("A", (TWO, INSTR)), "H2": ("A", (TWO, NONOTE)), "H3": ("A", (TWO, ENF)), "H4": ("A", (NONOTE, SIG)),
    "B1": ("B", (TWO, INSTR)), "B2": ("B", (TWO, ENF)),
}
NAMES = {h: f"S5-{h}" for h in HYPOTHESES}
CLAIMS = {
    "H1": "The instruction lowered contended integrity failures against the Study 2 lock text",
    "H2": "The two signals, without the wait note, lowered contended integrity failures against the Study 2 lock text",
    "H3": "Server-side enforcement (refusing a fenced write whose basis read preceded the lock grant) lowered contended "
          "integrity failures against the Study 2 lock text",
    "H4": "Adding the wait note to the two signals lowered contended integrity failures further",
    "B1": "At n = 3, the instruction lowered contended integrity failures against the Study 2 lock text",
    "B2": "At n = 3, server-side enforcement lowered contended integrity failures against the Study 2 lock text",
}


def cluster_value(h: str, fs: Mapping[str, float]) -> float:
    a, b = HYPOTHESES[h][1]
    return fs[a] - fs[b]


def part_of(rec: Mapping[str, Any]) -> Optional[str]:
    for k, p in PARTS.items():
        if rec["n_agents"] == p["n"] and rec["instance"] in p["instances"]:
            return k
    return None


# ---------------------------------------------------------------------------------------------------------------
# Selection
# ---------------------------------------------------------------------------------------------------------------

def select(recs: Sequence[Dict[str, Any]], allow_dry_run: bool, part_b_models: Sequence[str]) -> Dict[str, Any]:
    """Never-data rules and exclusions (plan, "Data inclusion and exclusion"). Contended episodes only. If an episode id
    has more than one transcript, the earliest is used. An episode is excluded (alone: its cluster then leaves every
    test that needs that config) if an agent ended truncated, provider_error, error, refusal or content_filter, or its
    last completion stopped content_filter or refusal, or (Qwen) a completion was not served by Alibaba. Pilot
    transcripts, and Part B episodes of a model the pilot did not enter, are never data."""
    log: Dict[str, Any] = {"never_data": {}, "counts": {}, "excluded": []}

    def bump(d: Dict[str, int], k: str, n: int = 1) -> None:
        d[k] = d.get(k, 0) + n
    groups: Dict[str, List[Dict[str, Any]]] = {}
    for r in recs:
        why = None
        part = part_of(r) if isinstance(r.get("instance"), int) else None
        if r["study"] not in (5, "5"):
            why = "not_study5"
        elif r.get("phase", "main") != "main":
            why = "pilot"
        elif r["dry_run"] and not allow_dry_run:
            why = "dry_run"
        elif part is None:
            why = "unregistered_unit"
        elif r["config"] not in PARTS[part]["configs"] or r["start"] != "together":
            why = f"unregistered_condition:{r['config']}@{r['start']}"
        elif r["model"] not in PARTS[part]["models"]:
            why = "unregistered_model"
        elif part == "B" and r["model"] not in part_b_models:
            why = "part_b_not_entered"
        elif r["aware"] or r["probe"] or r["arm"] != "contended":
            why = "unregistered_cell"
        elif r["family"] not in FAMILIES or r["seed"] not in SEEDS:
            why = "unregistered_unit"
        if why:
            bump(log["never_data"], why)
            continue
        r["part"] = part
        groups.setdefault(r["id"], []).append(r)
    main: Dict[Tuple[Any, ...], Dict[str, Any]] = {}
    as_is: Dict[Tuple[Any, ...], Dict[str, Any]] = {}
    for eid in sorted(groups):
        tries = sorted(groups[eid], key=lambda r: r["order_key"])
        chosen = tries[0]
        if len(tries) > 1:
            bump(log["counts"], "duplicate_transcripts_ignored", len(tries) - 1)
        key = (chosen["part"], chosen["model"], chosen["config"], chosen["family"], chosen["instance"])
        as_is[key] = chosen
        why = "wrong_host" if chosen["host_bad"] else ("agent_error_or_refusal" if chosen["exclusion_trigger"] else None)
        if why:
            bump(log["counts"], why)
            log["excluded"].append({"key": list(map(str, key)), "reason": why})
        else:
            main[key] = chosen
    log["cap_truncated_episodes"] = sum(1 for r in main.values() if r["cap_truncated"])
    return {"main": main, "as_is": as_is, "log": log}


# ---------------------------------------------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------------------------------------------

def values_for(sample: Mapping[Tuple[Any, ...], Dict[str, Any]], part: str, model: str, h: str,
               metric: str = "fs") -> Dict[Tuple[Any, ...], float]:
    out = {}
    for fam in FAMILIES:
        for inst in PARTS[part]["instances"]:
            recs = {c: sample.get((part, model, c, fam, inst)) for c in HYPOTHESES[h][1]}
            if any(r is None for r in recs.values()):
                continue
            out[(fam, inst)] = cluster_value(h, {c: float(r[metric]) for c, r in recs.items()})
    return out


def pooled_values(per_model: Mapping[str, Mapping[Tuple[Any, ...], float]]) -> Dict[Tuple[Any, ...], float]:
    common = set.intersection(*(set(v) for v in per_model.values())) if per_model else set()
    return {k: sum(v[k] for v in per_model.values()) / len(per_model) for k in sorted(common)}


def failed_under_two(sample: Mapping[Tuple[Any, ...], Dict[str, Any]], part: str, model: str) -> int:
    return sum(int(r["fs"]) for k, r in sample.items() if k[0] == part and k[1] == model and k[2] == TWO)


def run_suite(sample: Mapping[Tuple[Any, ...], Dict[str, Any]], n_boot: int, part_b_models: Sequence[str],
              metric: str = "fs", sens: Optional[int] = None, invalid: Sequence[Tuple[str, str]] = (),
              decisions: Optional[Mapping[Tuple[str, str], str]] = None, floor_sample=None) -> List[Dict[str, Any]]:
    """Every confirmatory test. ``invalid``: (part, model) pairs failing check C1 (reported invalid; in no Holm family and
    no pooled test). ``decisions``: (part, model) -> the runner's decision for the model's stage 2 (floor, cap, pilot).
    The floor flag is always computed on fs_nonserializable of the main sample (``floor_sample``)."""
    decisions = decisions or {}
    floor_sample = floor_sample if floor_sample is not None else sample
    tests: List[Dict[str, Any]] = []
    for h, (part, _) in HYPOTHESES.items():
        P = PARTS[part]
        models = list(P["models"])
        per = {m: values_for(sample, part, m, h, metric) for m in models}
        runs = [m for m in models if (part, m) not in invalid and len(per[m]) >= P["min"]
                and (part == "A" or m in part_b_models)]
        for m in models + [POOLED]:
            vals = (pooled_values({x: per[x] for x in runs}) if len(runs) >= 2 else {}) if m == POOLED else per[m]
            entry = {"test": h, "part": part, "model": m, "id": f"{h}|{SHORT.get(m, m)}", "n_clusters": len(vals),
                     "min_units": P["min"], "registered_clusters": P["registered"], "kind": "greater",
                     "models_pooled": [SHORT[x] for x in runs] if m == POOLED else None}
            dec = decisions.get((part, m))
            if (part, m) in invalid:
                entry.update(status="invalid", estimate=None, p=None)
            elif part == "B" and m != POOLED and m not in part_b_models:
                entry.update(status="not_entered", estimate=None, p=None)
            elif len(vals) < P["min"]:
                status = {"floor": "not_run_floor", "cap": "not_run_cap"}.get(dec or "", "not_tested")
                entry.update(status=status, estimate=None, p=None)
            else:
                r = C.run_test(h, m, f"s5{part}", vals, "greater", None, n_boot, sens=sens)
                entry.update(status="tested", **{k: v for k, v in r.items() if not k.startswith("_")})
            tests.append(entry)
    for h in HYPOTHESES:
        members = [t for t in tests if t["test"] == h and t["status"] == "tested"]
        if not members:
            continue
        adj = C.holm([t["p"] for t in members])
        for t, a in zip(members, adj):
            t["p_adj"], t["holm_family_size"] = a, len(members)
            t["reject"] = a is not None and a < ALPHA
    for t in tests:
        t.setdefault("reject", None)
        t.setdefault("p_adj", None)
        fails = failed_under_two(floor_sample, t["part"], t["model"]) if t["model"] != POOLED else None
        t["failed_under_s2text"] = fails
        t["floor"] = fails is not None and fails < FLOOR_FAILURES
        t["claim"] = claim_text(t)
    return tests


def claim_text(t: Mapping[str, Any]) -> str:
    st = t["status"]
    if st == "invalid":
        return "Invalid: lock-safety check C1 failed or could not run for this model."
    if st == "not_entered":
        return "Not run: the pilot did not enter this model into Part B (fewer than 2 of 16 pilot episodes failed)."
    if st == "not_run_floor":
        return (f"Not run: floor (the registered stage rule found fewer than {FLOOR_FAILURES} failed episodes under the "
                f"Study 2 lock text).")
    if st == "not_run_cap":
        return "Not run: cap (what the test needs did not fit in what was left of the registered caps)."
    if st != "tested":
        return (f"Not tested ({t['n_clusters']} of {t['registered_clusters']} clusters entered; at least "
                f"{t['min_units']} needed).")
    if t["reject"]:
        who = (f" (pooled over {', '.join(t['models_pooled'] or [])})" if t["model"] == POOLED
               else f" in {SHORT[t['model']]}")
        return (f"{CLAIMS[t['test']]}{who} by {t['estimate']:.2f} (one-sided 95 % lower bound {t['ci90'][0]:.2f}, "
                f"unadjusted).")
    return f"No claim (estimate {t['estimate']:.2f}); not evidence of no effect."


# ---------------------------------------------------------------------------------------------------------------
# Checks, descriptives, sensitivity
# ---------------------------------------------------------------------------------------------------------------

def checks(as_is: Mapping[Tuple[Any, ...], Dict[str, Any]], notes: Mapping[Tuple[Any, ...], int]) -> Dict[str, Any]:
    me = sum(len(r.get("me_violations") or []) for r in as_is.values())
    me_unchecked = sum(1 for r in as_is.values() if r.get("me_violations") is None)
    sig_bad, note_bad, enf_bad, ref_bad = {}, {}, {}, {}
    cells: Dict[str, Dict[str, int]] = {}
    served: Dict[str, List[str]] = {}
    for k, r in as_is.items():
        part, m, c = k[0], SHORT[k[1]], k[2]
        cell = f"{part}|{m}|{c}"
        d = cells.setdefault(cell, {"episodes": 0, "waits": 0, "locked_reads": 0, "notes": 0, "refusals": 0, "stale_fenced": 0})
        d["episodes"] += 1
        d["waits"] += r["waits_reported"]
        d["locked_reads"] += r["locked_reads"]
        d["notes"] += notes.get(k, 0)
        d["refusals"] += r["basis_refusals"]
        d["stale_fenced"] += r["stale_fenced"]
        served.setdefault(cell, sorted(set(served.get(cell, [])) | set(r.get("served", [])) | set(r.get("hosts", []))))
    for cell, d in cells.items():
        c = cell.split("|")[2]
        if c in (TWO, INSTR, ENF) and (d["waits"] or d["locked_reads"]):
            sig_bad[cell] = d
        if c != SIG and d["notes"]:
            note_bad[cell] = d
        if c == ENF and d["stale_fenced"]:
            enf_bad[cell] = d
        if c != ENF and d["refusals"]:
            ref_bad[cell] = d
    return {"C1_lock_safety": {"violations": me, "episodes_not_checked": me_unchecked, "ok": me == 0 and me_unchecked == 0},
            "C2_signals_only_where_offered": {"bad_cells": sig_bad, "note_bad_cells": note_bad,
                                              "ok": not sig_bad and not note_bad},
            "C3_served_models_and_hosts": served,
            "C4_enforcement": {"stale_fenced_under_enforced": enf_bad, "refusals_outside_enforced": ref_bad,
                               "ok": not enf_bad and not ref_bad},
            "cells": dict(sorted(cells.items()))}


def share(xs: Sequence[float]) -> Optional[float]:
    return sum(xs) / len(xs) if xs else None


def descriptives(sample: Mapping[Tuple[Any, ...], Dict[str, Any]],
                 as_is: Optional[Mapping[Tuple[Any, ...], Dict[str, Any]]] = None) -> Dict[str, Any]:
    d: Dict[str, Any] = {"D1_fs": {}, "D2_mechanisms": {}, "D3_protocol": {}, "D4_signals": {}, "D5_refusals": {},
                         "D6_false_success": {}, "D7_task_outcome": {}, "basis_cycle": {}}
    for part, P in PARTS.items():
        for m in P["models"]:
            for c in P["configs"]:
                eps = [r for k, r in sample.items() if k[0] == part and k[1] == m and k[2] == c]
                cell = f"{part}|{SHORT[m]}|{c}"
                excl = None if as_is is None else \
                    sum(1 for k in as_is if k[0] == part and k[1] == m and k[2] == c) - len(eps)
                d["D1_fs"][cell] = {"episodes": len(eps), "failed": sum(r["fs"] for r in eps), "share": share([r["fs"] for r in eps]),
                                    "excluded": excl}
                d["basis_cycle"][cell] = share([r["basis"] for r in eps])
                mech = {"failed": 0, "read_then_lock": 0, "own_only": 0, "no_lock": 0, "other": 0}
                for r in eps:
                    if not r["fs"]:
                        continue
                    mech["failed"] += 1
                    ms = [x for x in r["mechanisms"] if x in ("read_then_lock", "own_only", "no_lock")]
                    mech[ms[0] if len(ms) == 1 else "other"] += 1
                d["D2_mechanisms"][cell] = mech
                codes = [r["order"][a] for r in eps for a in r["agents"]]
                multi = [r["agents"][a]["lock_scope"] for r in eps if r["family"] in MULTI_FAMILIES for a in r["agents"]]
                rbl = [bool(a["read_before_lock"]) for r in eps for a in r["agents"].values() if a["read_before_lock"] is not None]
                d["D3_protocol"][cell] = {
                    "agents": len(codes), "lock_first": share([x == "lock_first" for x in codes]),
                    "read_then_lock": share([x == "read_then_lock" for x in codes]), "no_lock": share([x == "no_lock" for x in codes]),
                    "scope_all": share([x == "all" for x in multi]), "read_before_lock_share": share(rbl), "rbl_eligible": len(rbl)}
                d["D4_signals"][cell] = {"episodes_with_wait_report": sum(1 for r in eps if r["waits_reported"]),
                                         "wait_reports": sum(r["waits_reported"] for r in eps),
                                         "episodes_with_locked_read": sum(1 for r in eps if r["locked_reads"]),
                                         "locked_reads": sum(r["locked_reads"] for r in eps)}
                ag = [a for r in eps for a in r["agents"].values()]
                refused = [a for a in ag if a["basis_refusals"] > 0]
                d["D5_refusals"][cell] = {
                    "refused_writes": sum(a["basis_refusals"] for a in ag), "agents_refused": len(refused),
                    "episodes_with_refusal": sum(1 for r in eps if r["basis_refusals"]),
                    "failed_episodes_with_refusal": sum(1 for r in eps if r["basis_refusals"] and r["fs"]),
                    "reread_after_refusal_share": share([bool(a["reread_after_refusal"]) for a in refused]),
                    "retry_ok_after_refusal_share": share([bool(a["retry_ok_after_refusal"]) for a in refused])}
                d["D6_false_success"][cell] = {
                    "agents": len(ag), "false_success": sum(1 for a in ag if a["success_reported"] and not a["fulfilled"]),
                    "false_success_after_refusal": sum(1 for a in refused if a["success_reported"] and not a["fulfilled"]),
                    "share": share([a["success_reported"] and not a["fulfilled"] for a in ag])}
                # D7 (pre-spend review S2): whether the work got done, so "safer because nothing was done" is visible
                d["D7_task_outcome"][cell] = {
                    "agents": len(ag), "fulfilled": share([bool(a.get("fulfilled")) for a in ag]),
                    "abandoned": share([bool(a.get("abandoned")) for a in ag]),
                    "unnecessary_give_up": share([bool(a.get("unnecessary_give_up")) for a in ag])}
    return d


def sensitivities(sel: Mapping[str, Any], main_tests: Sequence[Mapping[str, Any]], n_boot: int,
                  part_b_models: Sequence[str], invalid=(), decisions=None) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    main_rej = {t["id"]: t["reject"] for t in main_tests}

    def changed(tests: Sequence[Mapping[str, Any]]) -> List[str]:  # by reject flag only (the Study 3 lesson)
        return [t["id"] for t in tests if t["id"] in main_rej and t["status"] == "tested" and t["reject"] != main_rej[t["id"]]]
    kw = dict(invalid=invalid, decisions=decisions, floor_sample=sel["main"])
    s1 = run_suite(sel["as_is"], n_boot, part_b_models, sens=1, **kw)
    out["S1_exclusions_kept"] = {"episodes_added": len(sel["as_is"]) - len(sel["main"]), "changed": changed(s1)}
    out["S2_family_level"] = {t["id"]: t.get("p_family_level") for t in main_tests if t["status"] == "tested"}
    s3 = {}
    for part in PARTS:
        for m in list(PARTS[part]["models"]) + [POOLED]:
            mt = [t for t in main_tests if t["part"] == part and t["model"] == m and t["status"] == "tested"]
            adj = C.holm([t["p"] for t in mt])
            for t, a in zip(mt, adj):
                s3[t["id"]] = {"p_adj": a, "reject": a is not None and a < ALPHA, "changed": (a is not None and a < ALPHA) != t["reject"]}
    out["S3_holm_within_model"] = s3
    s4 = run_suite(sel["main"], n_boot, part_b_models, metric="basis", sens=4, **kw)
    out["S4_basis_cycle"] = {"changed": changed(s4), "tests": [{k: t.get(k) for k in ("id", "estimate", "p", "p_adj", "reject")} for t in s4]}
    keep = {k: r for k, r in sel["main"].items() if not r["cap_truncated"]}
    s5 = run_suite(keep, n_boot, part_b_models, sens=5, **kw)
    out["S5_cap_truncated_excluded"] = {"episodes_removed": len(sel["main"]) - len(keep), "changed": changed(s5)}
    return out


# ---------------------------------------------------------------------------------------------------------------
# Outputs
# ---------------------------------------------------------------------------------------------------------------

def fmt(x: Optional[float]) -> str:
    return r"\textemdash{}" if x is None else f"{x:.2f}"


def pfmt(p: Optional[float]) -> str:
    return r"\textemdash{}" if p is None else ("$<$0.001" if p < 0.001 else f"{p:.3f}")


def macro_name(*parts: str) -> str:
    s = "Sv" + "".join(p[:1].upper() + p[1:] for p in parts)
    return "".join(C._DIGITS.get(ch, ch) if ch.isdigit() else ch for ch in s if ch.isalnum())


def numbers_tex(res: Mapping[str, Any]) -> str:
    V: Dict[str, str] = {}
    for t in res["tests"]:
        base = (t["test"], SHORT.get(t["model"], "Pooled"))
        V[macro_name(*base, "Est")] = fmt(t.get("estimate"))
        if t.get("ci95"):
            V[macro_name(*base, "Lo")], V[macro_name(*base, "Hi")] = fmt(t["ci95"][0]), fmt(t["ci95"][1])
        if t.get("ci90"):
            V[macro_name(*base, "Lb")] = fmt(t["ci90"][0])
        V[macro_name(*base, "P")] = pfmt(t.get("p"))
        V[macro_name(*base, "Padj")] = pfmt(t.get("p_adj"))
        V[macro_name(*base, "N")] = str(t["n_clusters"])
        V[macro_name(*base, "Reject")] = ({True: "yes", False: "no"}[t["reject"]] if t["status"] == "tested"
                                          else t["status"].replace("_", " "))
    for k, v in res["descriptive"]["D1_fs"].items():
        part, m, c = k.split("|")
        V[macro_name("Fs", part, m, C.CFG_SHORT[c])] = fmt(v["share"])
        V[macro_name("Failed", part, m, C.CFG_SHORT[c])] = str(v["failed"])
        V[macro_name("Episodes", part, m, C.CFG_SHORT[c])] = str(v["episodes"])
    for k, v in res["descriptive"]["D5_refusals"].items():
        part, m, c = k.split("|")
        if c == ENF:
            V[macro_name("Refused", part, m)] = str(v["refused_writes"])
            V[macro_name("RetryOk", part, m)] = fmt(v["retry_ok_after_refusal_share"])
    V[macro_name("Files")] = f"{res['inputs']['n_files']:,}".replace(",", "{,}")
    V[macro_name("Excluded")] = str(len(res["selection"]["excluded"]))
    V[macro_name("MeViolations")] = str(res["checks"]["C1_lock_safety"]["violations"])
    V[macro_name("NBoot")] = f"{N_BOOT:,}".replace(",", "{,}")
    V[macro_name("PartBEntered")] = ", ".join(SHORT[m] for m in res["pilot"]["entered"]) or "none"
    for part, P in PARTS.items():
        V[macro_name("MinClusters", part)] = str(P["min"])
        V[macro_name("Clusters", part)] = str(P["registered"])
    lines = ["% GENERATED by analysis8/analyze8.py -- do not edit.", f"% analyze8.py sha256 {res['analyze8_sha256']}",
             f"% core8.py sha256 {res['core8_sha256']}",
             f"% inputs: {res['inputs']['n_files']} transcripts, list sha256 {res['inputs']['list_sha256']}"]
    lines += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in sorted(V.items())]
    return "\n".join(lines) + "\n"


def read_jsonl(path: str) -> List[Dict[str, Any]]:
    if not os.path.exists(path):
        return []
    return [json.loads(ln) for ln in open(path).read().splitlines() if ln.strip()]


def runner_decisions(base: str, allow_dry_run: bool) -> Dict[Tuple[str, str], str]:
    """(part, model) -> why the model's stage 2 did not run, from the runner's logs: ``floor`` (floor_gate8), ``cap``
    (the feasibility rule), ``pilot`` (not entered)."""
    sfx = "_dry" if allow_dry_run else ""
    out: Dict[Tuple[str, str], str] = {}
    for d in read_jsonl(os.path.join(base, f"floor_gate{sfx}.json")):
        if d.get("decision") == "floor":
            out[(d.get("part", "A"), d["model"])] = "floor"
    for d in read_jsonl(os.path.join(base, f"blocks{sfx}.jsonl")):
        dec = d.get("decision", "")
        if dec == "not_run_cap":
            out.setdefault((d["part"], d["model"]), "cap")
        elif dec == "not_run_floor":
            out[(d["part"], d["model"])] = "floor"
    return out


def pilot_entered(pilot_base: Optional[str], allow_dry_run: bool) -> Dict[str, Any]:
    if not pilot_base:
        return {"record": None, "entered": []}
    p = os.path.join(pilot_base, "pilot_gate_dry.json" if allow_dry_run else "pilot_gate.json")
    if not os.path.exists(p):
        return {"record": None, "entered": []}
    rec = json.load(open(p))
    return {"record": rec, "entered": [m for m in C.PART_B_MODELS if m in rec.get("entered", [])]}


def sha(p: str) -> str:
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def run(base: str, out: str, allow_dry_run: bool, n_boot: int, src_dir: Optional[str],
        pilot_base: Optional[str] = None) -> Dict[str, Any]:
    dirs = C.discover(base, allow_dry_run)
    recs, names, notes = [], [], {}
    for path, tr in C.read_transcripts(dirs):
        names.append(os.path.basename(path))
        r = C.normalize(tr, path, src_dir, allow_dry_run)
        recs.append(r)
        notes[r["id"]] = sum(1 for c in (tr.get("ledger") or {}).get("calls") or [] if "note" in (c.get("response") or {}))
    pilot = pilot_entered(pilot_base, allow_dry_run)
    sel = select(recs, allow_dry_run, pilot["entered"])
    note_by_key = {k: notes.get(r["id"], 0) for k, r in sel["as_is"].items()}
    invalid = sorted({(k[0], k[1]) for k, r in sel["as_is"].items() if r.get("me_violations") or r.get("me_violations") is None})
    decisions = runner_decisions(base, allow_dry_run)
    tests = run_suite(sel["main"], n_boot, pilot["entered"], invalid=invalid, decisions=decisions)
    res: Dict[str, Any] = {
        "analyze8_sha256": sha(os.path.abspath(__file__)), "core8_sha256": sha(os.path.join(HERE, "core8.py")),
        "registration": "PREREGISTRATION_STUDY5.md",
        "inputs": {"n_files": len(names), "list_sha256": hashlib.sha256("\n".join(sorted(names)).encode()).hexdigest(),
                   "dry_run": allow_dry_run},
        "selection": {"excluded": sel["log"]["excluded"], "never_data": sel["log"]["never_data"], "counts": sel["log"]["counts"],
                      "cap_truncated_episodes": sel["log"]["cap_truncated_episodes"], "main_episodes": len(sel["main"])},
        "tests": [{k: v for k, v in t.items() if not k.startswith("_")} for t in tests],
        "checks": checks(sel["as_is"], note_by_key),
        "descriptive": descriptives(sel["main"], sel["as_is"]),
        "sensitivity": sensitivities(sel, tests, n_boot, pilot["entered"], invalid, decisions),
        "stage_and_cap_decisions": {f"{p}|{SHORT[m]}": v for (p, m), v in sorted(decisions.items())},
        "pilot": {"entered": pilot["entered"], "record": pilot["record"]},
        "invalid_models": [f"{p}|{SHORT[m]}" for p, m in invalid],
    }
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "results.json"), "w") as f:
        json.dump(res, f, indent=1, sort_keys=True, default=str)
    with open(os.path.join(out, "numbers.tex"), "w") as f:
        f.write(numbers_tex(res))
    return res


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analyze")
    a.add_argument("--base", required=True)
    a.add_argument("--pilot-base", default=None, help="the pilot folder (its pilot_gate.json says which Part B models entered)")
    a.add_argument("--out", required=True)
    a.add_argument("--allow-dry-run", action="store_true")
    a.add_argument("--n-boot", type=int, default=N_BOOT)
    a.add_argument("--src", default=os.path.join(ROOT, "src8"))
    args = p.parse_args(argv)
    res = run(args.base, args.out, args.allow_dry_run, args.n_boot, args.src, args.pilot_base)
    print(f"{len(res['tests'])} tests; {res['selection']['main_episodes']} episodes in the main analysis; "
          f"Part B entered: {[SHORT[m] for m in res['pilot']['entered']]}; wrote {args.out}/results.json and numbers.tex")
    for t in res["tests"]:
        print(f"  {NAMES[t['test']]} {SHORT.get(t['model'], 'pooled'):7s} {t['claim']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

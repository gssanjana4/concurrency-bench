"""Study 5 planner: the registered grid (Part A, Part B, pilot), its cost estimate, the caps and the lane order (src8).

    python3 plan8.py --plan plan_study5.json          # writes plan_study5.json and plan_study5.txt
    python3 plan8.py --blocks plan_study5.json        # the main runner's block list (tab-separated, one per line)
    python3 plan8.py --pilot-blocks plan_study5.json  # the pilot runner's block list

Grid (registration PREREGISTRATION_STUDY5.md, "Study design"):

* **Part A** (n = 2): Claude Haiku 4.5 and Claude Sonnet 5 (Anthropic Message Batches), Qwen3.6-27B (routed to
  Alibaba), GPT-5.5 and Gemini 4 Argon (routed to Google), all three on OpenRouter sync without provider fallbacks.
  Five configs (``design8.CONFIGS``), the eight contended families, instances 16 to 31: 640 episodes per model.
* **Part B** (n = 3): GPT-5.5, Gemini 4 Argon (OpenRouter) and Claude Fable 5 (Anthropic Message Batches). Three
  configs (``design8.PART_B_CONFIGS``), instances 32 to 39: 192 episodes per model, only for models the pilot entered.
* **Pilot** (n = 3, before registration): the three Part B models, ``locks_s2text`` only, instances 40 and 41.

Stage rule (every model, both parts): stage 1 is ``locks_s2text``; stage 2 (the other configs) runs only for a model
with at least ``FLOOR_MIN_FAILED`` (5) failed stage-1 episodes (``floor_gate8``).

Blocks and order. The Anthropic lane runs one model per block (the batch driver takes one model): Haiku and Sonnet
stage 1, Haiku and Sonnet stage 2, Fable Part B stage 1 and 2. The OpenRouter lane runs Qwen, Gemini and GPT-5.5 stage 1
(one block each, in that order; GPT-5.5's pilot and stage 1 have block caps, ``BLOCK_CAPS``), then the later stages as *joint* blocks, whose models are admitted in the order Qwen,
Gemini, GPT-5.5 (Gemini costs about a quarter of GPT-5.5 per episode): Part A stage 2 of every OpenRouter model above its
floor, then Part B stage 1 and stage 2 of the entered OpenRouter models. A joint block is visited instance-major
across its models (instance i of every family, config and model before instance i + 1), so a cap stop truncates
every model of the block evenly.

Feasibility rule (``feasible8``): a model is admitted to a block only if ``FEASIBILITY_SAFETY`` (1.10) x its cost for the
episodes its tests need (stage 1: the whole block, plus for Part B the stage-2 admission minimum that must follow it;
stage 2: ``ADMIT_FRACTION`` of the instances, above the tests' ``MIN_FRACTION``) fits, together with the
models admitted before it in the block, in what is left of the provider cap, the total cap and (single-model blocks)
the model's sub-cap; models are tried in block order. Otherwise the model is not run in that block ("not run: cap").

Cost model. Per-episode estimates at n = 2: the observed Study 2 lock-config means (Haiku, Sonnet, Qwen, GPT-5.5,
Fable) and, for Gemini on OpenRouter sync, 0.027 USD (twice Study 2's batch price); n = 3 episodes cost
``N3_FACTOR`` (1.75) times as much, and never less than the paid pilot's observed cost (``PILOT_OBSERVED_N3``).

Anthropic deadline. The Anthropic API credit must be used up by ``ANTHROPIC_DEADLINE`` (2026-11-27 16:00 PST); the runner
starts no Anthropic block within ``ANTHROPIC_LAST_START_HOURS`` (8) hours of it (``feasible8 --deadline``).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

import instances8 as I
from design8 import CONFIGS, PART_B_CONFIGS, PILOT_CONFIGS, call_cap
from model_agent8 import GEMINI_MODEL, provider_family

HERE = os.path.dirname(os.path.abspath(__file__))

QWEN = "openrouter:qwen/qwen3.6-27b-20260422"
HAIKU = "claude-haiku-4-5-20251001"
SONNET = "claude-sonnet-5"
FABLE = "claude-fable-5"
GPT = "openrouter:openai/gpt-5.5-20260423"
GEMINI = GEMINI_MODEL  # openrouter:google/gemini-4-argon-20261013 (Study 2's id), OpenRouter sync, routed to Google
MODELS: Tuple[str, ...] = (HAIKU, SONNET, QWEN, GPT, GEMINI, FABLE)
PART_A_MODELS: Tuple[str, ...] = (HAIKU, SONNET, QWEN, GPT, GEMINI)
PART_B_MODELS: Tuple[str, ...] = (GPT, GEMINI, FABLE)
SHORT = {HAIKU: "Haiku", SONNET: "Sonnet", QWEN: "Qwen", GPT: "GPT", GEMINI: "Gemini", FABLE: "Fable"}
LANES: Tuple[str, ...] = ("anthropic", "openrouter")

PART_A_INSTANCES: Tuple[int, ...] = tuple(range(16, 32))
PART_B_INSTANCES: Tuple[int, ...] = tuple(range(32, 40))
PILOT_INSTANCES: Tuple[int, ...] = (40, 41)
STUDY4_INSTANCES: Tuple[int, ...] = tuple(range(16))  # used by Study 4 (seed space src7-study4-v1); never again
N_A, N_B = 2, 3
STAGE1_CONFIG = "locks_s2text"
FLOOR_MIN_FAILED = 5       # stage 2 runs only with at least this many failed stage-1 episodes
PILOT_MIN_FAILED = 2       # a Part B model enters the registration only with at least 2 of 16 pilot failures
PILOT_EPISODES = len(I.CONTENDED) * len(PILOT_INSTANCES)  # 16
MIN_FRACTION = 0.75        # a test runs only with at least 75 % of its clusters (96 of 128, 48 of 64)
ADMIT_FRACTION = 0.85      # feasible8 admits a stage 2 only if 85 % of its instances fit (14 of 16, 7 of 8): margin for
                           # excluded episodes above the 75 % the tests need (pre-spend review S5)

COST_N2: Dict[str, float] = {HAIKU: 0.010, SONNET: 0.013, QWEN: 0.014, GPT: 0.061, GEMINI: 0.027, FABLE: 0.066}
N3_FACTOR = 1.75          # n = 3 vs n = 2 cost per episode (the harness's own dry-run ratio; pre-spend review S6)
# Observed in the paid pilot (n = 3, locks_s2text, 16 episodes): used where above the estimate (pre-spend review B3)
PILOT_OBSERVED_N3: Dict[str, float] = {GPT: 2.02 / 16}
SAFETY = 1.15              # planning margin: the pilot and every Part A stage-1 block must fit with it
FEASIBILITY_SAFETY = 1.10  # feasible8: margin on a block's minimum (stage-2 configs run a little longer than stage 1)
SUBCAP_FACTOR = 1.6
CAPS: Dict[str, float] = {"anthropic": 45.0, "openrouter": 49.0}  # OpenRouter: the account holds $49.85; no cap above
TOTAL_CAP = 94.0                                                    # the credit behind it (Study 4's planning error)
PILOT_CAPS: Dict[str, float] = {"anthropic": 3.0, "openrouter": 4.0}
PILOT_TOTAL_CAP = 7.0
BUDGET_APPROVED = 94.0
ANTHROPIC_DEADLINE = "2026-11-28T00:00:00Z"  # 2026-11-27 16:00 PST: the Anthropic API credit must be used by then
ANTHROPIC_LAST_START_HOURS = 8.0             # no Anthropic block starts later than this before the deadline

# Lane order: (models, part, stage). Single-model blocks except the OpenRouter lane's later stages, which are joint
# blocks visited instance-major across their models.
LANE_ORDER: Dict[str, Tuple[Tuple[Tuple[str, ...], str, int], ...]] = {
    "anthropic": (((HAIKU,), "A", 1), ((SONNET,), "A", 1), ((HAIKU,), "A", 2), ((SONNET,), "A", 2),
                  ((FABLE,), "B", 1), ((FABLE,), "B", 2)),
    # Qwen, Gemini, GPT-5.5 in every block (Gemini is about 4x cheaper per episode than GPT-5.5, so it gets complete
    # tests first; GPT-5.5 runs only if its tests still fit; pre-spend review B2: stage 1 too)
    "openrouter": (((QWEN,), "A", 1), ((GEMINI,), "A", 1), ((GPT,), "A", 1), ((QWEN, GEMINI, GPT), "A", 2),
                   ((GEMINI, GPT), "B", 1), ((GEMINI, GPT), "B", 2)),
}
PILOT_ORDER: Tuple[str, ...] = (FABLE, GEMINI, GPT)  # Gemini before GPT-5.5 (pre-spend review B2)
# Block caps (USD, the model's own spend in that block; pre-spend review B2): GPT-5.5 costs about 4x Gemini per episode
# and its tests are the least likely to fit, so its pilot and its Part A stage 1 cannot eat into what Gemini needs.
BLOCK_CAPS: Dict[Tuple[str, str, int], float] = {(GPT, "P", 1): 2.40, (GPT, "A", 1): 10.00}


def episode_cost(model: str, n: int) -> float:
    """Estimated USD of one Study 5 episode of ``model`` at ``n`` agents (module docstring)."""
    if n == 3:
        return max(COST_N2[model] * N3_FACTOR, PILOT_OBSERVED_N3.get(model, 0.0))
    return COST_N2[model]


def part_spec(part: str) -> Dict[str, Any]:
    if part == "A":
        return {"n": N_A, "configs": CONFIGS, "instances": PART_A_INSTANCES}
    if part == "B":
        return {"n": N_B, "configs": PART_B_CONFIGS, "instances": PART_B_INSTANCES}
    if part == "P":
        return {"n": N_B, "configs": PILOT_CONFIGS, "instances": PILOT_INSTANCES}
    raise ValueError(part)


def stage_configs(part: str, stage: int) -> Tuple[str, ...]:
    cfgs = part_spec(part)["configs"]
    return (STAGE1_CONFIG,) if stage == 1 else tuple(c for c in cfgs if c != STAGE1_CONFIG)


def instance_spec(instances: Sequence[int]) -> str:
    """The run8 --instances argument for a contiguous index range."""
    lo, hi = min(instances), max(instances)
    assert list(instances) == list(range(lo, hi + 1))
    return f"{lo}-{hi}"


def min_instances(part: str) -> int:
    return int(math.ceil(MIN_FRACTION * len(part_spec(part)["instances"]) - 1e-9))


def admit_instances(part: str) -> int:
    """Instances a stage-2 block must be able to complete to be admitted (``ADMIT_FRACTION``, above the tests' 75 %)."""
    return int(math.ceil(ADMIT_FRACTION * len(part_spec(part)["instances"]) - 1e-9))


def model_estimate(model: str) -> float:
    tot = 0.0
    for part, models in (("A", PART_A_MODELS), ("B", PART_B_MODELS), ("P", PART_B_MODELS)):
        if model in models:
            ps = part_spec(part)
            tot += len(I.CONTENDED) * len(ps["instances"]) * len(ps["configs"]) * episode_cost(model, ps["n"])
    return tot


def model_cap(model: str) -> float:
    return round(min(CAPS[provider_family(model)], SUBCAP_FACTOR * model_estimate(model)), 2)


def block(models: Sequence[str], part: str, stage: int, priority: int) -> Dict[str, Any]:
    ps = part_spec(part)
    cfgs = PILOT_CONFIGS if part == "P" else stage_configs(part, stage)
    per_model = len(I.CONTENDED) * len(ps["instances"]) * len(cfgs)
    pers = [episode_cost(m, ps["n"]) for m in models]
    if part == "P":
        mode = "pilot"
    elif part == "B" and stage == 1:
        mode = "pilot_gated"
    elif stage == 1:
        mode = "stage1"
    else:
        mode = "floor_gated"
    need_inst = len(ps["instances"]) if stage == 1 else min_instances(part)
    admit_inst = len(ps["instances"]) if stage == 1 else admit_instances(part)
    # a Part B stage-1 block is worth its cost only if the model's stage-2 tests can follow it: its admission also counts
    # the stage-2 admission minimum (85 % of the instances of the other two configs)
    extra = (len(I.CONTENDED) * len(stage_configs("B", 2)) * admit_instances("B")) if mode == "pilot_gated" else 0
    fams = {provider_family(m) for m in models}
    assert len(fams) == 1
    fam = fams.pop()
    if part == "P":
        cap = min(PILOT_CAPS[fam], model_cap(models[0]), BLOCK_CAPS.get((models[0], part, stage), float("inf")))
    else:
        cap = model_cap(models[0]) if len(models) == 1 else None
    bcap = BLOCK_CAPS.get((models[0], part, stage)) if len(models) == 1 and part != "P" else None
    return {"priority": priority, "models": list(models), "shorts": [SHORT[m] for m in models], "provider_family": fam,
            "part": part, "stage": stage, "mode": mode, "n": ps["n"], "conditions": list(cfgs),
            "families": list(I.CONTENDED), "instances": instance_spec(ps["instances"]),
            "n_instances": len(ps["instances"]), "schedules": 1, "aware": [False], "episodes_per_model": per_model,
            "episodes": per_model * len(models), "est_per_episode": [round(x, 5) for x in pers],
            "est_usd": round(per_model * sum(pers), 2), "est_usd_per_model": [round(per_model * x, 2) for x in pers],
            "min_instances_for_tests": need_inst, "admit_instances": admit_inst,
            "extra_episodes_for_tests": extra,
            "feasibility_usd_per_model": [round(FEASIBILITY_SAFETY * x * (len(I.CONTENDED) * len(cfgs) * admit_inst + extra), 2)
                                          for x in pers],
            "model_cap": cap, "block_cap": bcap}


def simulate(blocks: Sequence[Dict[str, Any]], pilot: Sequence[Dict[str, Any]], factor: float = 1.0,
             passes=lambda model, part, stage: True, model_factor: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """What each block completes when every episode costs ``factor`` x its estimate, under the caps, the lane order,
    the gates (``passes``) and the feasibility rule, with instance-major truncation of joint blocks."""
    left = dict(CAPS)
    total_left = TOTAL_CAP
    sub = {m: model_cap(m) for m in MODELS}
    def fac(m: str) -> float:
        return (model_factor or {}).get(m, factor)

    for b in pilot:
        c = min(fac(b["models"][0]) * b["est_usd"], b["model_cap"])  # a pilot block stops at its cap
        left[b["provider_family"]] -= c
        total_left -= c
        sub[b["models"][0]] -= c
    out = []
    stage1_complete = set()  # (model, part): the stage rule needs a complete stage 1 before any stage 2
    for b in blocks:
        fam = b["provider_family"]
        eligible = [i for i, m in enumerate(b["models"]) if passes(m, b["part"], b["stage"])
                    and (b["stage"] == 1 or (m, b["part"]) in stage1_complete)]
        admitted, need = [], 0.0
        for i in eligible:
            m = b["models"][i]
            room = min(left[fam], total_left, sub[m] if b["model_cap"] is not None else float("inf"),
                       b.get("block_cap") or float("inf"))
            if need + fac(m) * b["feasibility_usd_per_model"][i] <= room:
                admitted.append(i)
                need += fac(m) * b["feasibility_usd_per_model"][i]
        per_inst = sum(fac(b["models"][i]) * b["est_usd_per_model"][i] / b["n_instances"] for i in admitted)
        room = min(left[fam], total_left, *(sub[b["models"][i]] for i in admitted)) if b["model_cap"] is not None and admitted \
            else min(left[fam], total_left)
        room = min(room, b.get("block_cap") or float("inf"))
        done = min(b["n_instances"], int(room // per_inst)) if admitted else 0
        cost = done * per_inst
        left[fam] -= cost
        total_left -= cost
        for i in admitted:
            sub[b["models"][i]] -= done * fac(b["models"][i]) * b["est_usd_per_model"][i] / b["n_instances"]
        if b["stage"] == 1 and done == b["n_instances"]:
            stage1_complete.update((b["models"][i], b["part"]) for i in admitted)
        for i, m in enumerate(b["models"]):
            out.append({"block": f"{SHORT[m]} {b['part']}{b['stage']}", "model": m, "part": b["part"], "stage": b["stage"],
                        "eligible": i in eligible, "admitted": i in admitted, "instances_done": done if i in admitted else 0,
                        "of": b["n_instances"], "tests_can_run": i in admitted and done >= b["min_instances_for_tests"],
                        "usd": round(done * fac(m) * b["est_usd_per_model"][i] / b["n_instances"], 2) if i in admitted else 0.0})
    spent = {f: round(CAPS[f] - left[f], 2) for f in CAPS}
    return {"factor": factor, "blocks": out, "spent_by_family": spent, "spent_total": round(sum(spent.values()), 2)}


def make_plan() -> Dict[str, Any]:
    blocks: List[Dict[str, Any]] = []
    for lane in LANES:
        for prio, (models, part, stage) in enumerate(LANE_ORDER[lane], 1):
            blocks.append(block(models, part, stage, prio))
    pilot = [block((m,), "P", 1, prio) for prio, m in enumerate(PILOT_ORDER, 1)]
    by_family: Dict[str, float] = {f: 0.0 for f in LANES}
    for b in blocks + pilot:
        by_family[b["provider_family"]] += b["est_usd"]
    must = {f: 0.0 for f in LANES}  # the pilot and every stage-1 block of Part A must fit with the safety margin
    for b in pilot + [b for b in blocks if b["mode"] == "stage1"]:
        must[b["provider_family"]] += SAFETY * b["est_usd"]
    problems = [f"{f}: pilot + Part A stage 1 x {SAFETY} = ${must[f]:.2f} above the ${CAPS[f]:.2f} cap" for f in LANES if must[f] > CAPS[f]]
    problems += [f"pilot {b['shorts'][0]}: x{SAFETY} estimate ${SAFETY * b['est_usd']:.2f} above its pilot cap "
                 f"${PILOT_CAPS[b['provider_family']]:.2f}" for b in pilot if SAFETY * b["est_usd"] > PILOT_CAPS[b["provider_family"]]]
    if abs(sum(CAPS.values()) - TOTAL_CAP) > 1e-9 or TOTAL_CAP > BUDGET_APPROVED:
        problems.append("caps: the provider caps must sum to the total cap, within the approved budget")
    if sum(PILOT_CAPS.values()) > PILOT_TOTAL_CAP + 1e-9 or any(PILOT_CAPS[f] > CAPS[f] for f in LANES):
        problems.append("pilot caps must sum to at most the pilot total and lie inside the provider caps")
    total = sum(by_family.values())
    return {"study": 5, "blocks": blocks, "pilot_blocks": pilot, "caps": dict(CAPS), "total_cap": TOTAL_CAP,
            "pilot_caps": dict(PILOT_CAPS), "pilot_total_cap": PILOT_TOTAL_CAP, "budget_approved": BUDGET_APPROVED,
            "safety": SAFETY, "feasibility_safety": FEASIBILITY_SAFETY,
            "estimate_by_family": {k: round(v, 2) for k, v in by_family.items()}, "estimate_total": round(total, 2),
            "estimate_by_model": {SHORT[m]: round(model_estimate(m), 2) for m in MODELS},
            "worst_case": {"at_estimate": simulate(blocks, pilot, 1.0), "at_1.5x": simulate(blocks, pilot, 1.5)},
            "model_caps": {SHORT[m]: model_cap(m) for m in MODELS},
            "anthropic_deadline": ANTHROPIC_DEADLINE, "anthropic_last_start_hours": ANTHROPIC_LAST_START_HOURS,
            "instances": {"part_a": list(PART_A_INSTANCES), "part_b": list(PART_B_INSTANCES), "pilot": list(PILOT_INSTANCES),
                          "study4": list(STUDY4_INSTANCES), "seed_space": I.SPACE},
            "rules": {"floor_min_failed": FLOOR_MIN_FAILED, "pilot_min_failed": PILOT_MIN_FAILED,
                      "min_fraction": MIN_FRACTION, "stage1_config": STAGE1_CONFIG},
            "cost_model": {"per_episode_n2": COST_N2, "n3_factor": N3_FACTOR,
                           "source": "observed Study 2 lock-config means per episode at n = 2; Gemini on OpenRouter sync "
                                     "0.027 (twice Study 2's batch cost)"},
            "call_caps": {"n2": call_cap(2, "locks_s2text"), "n3": call_cap(3, "locks_s2text")}, "problems": problems}


def render(plan: Dict[str, Any]) -> str:
    L = ["Study 5 plan (src8/plan8.py)", "",
         f"{'block':34s} {'mode':12s} {'n':>2s} {'episodes':>8s} {'est $':>7s}  per model $ (feasible if left >=)"]
    for b in plan["pilot_blocks"] + plan["blocks"]:
        name = f"{'+'.join(b['shorts'])} {'pilot' if b['part'] == 'P' else 'part ' + b['part'] + ' stage ' + str(b['stage'])}"
        per = ", ".join(f"{s} {e:.2f} ({f:.2f})" for s, e, f in zip(b["shorts"], b["est_usd_per_model"], b["feasibility_usd_per_model"]))
        L.append(f"{b['provider_family'][:4]} {name:29s} {b['mode']:12s} {b['n']:2d} {b['episodes']:8d} {b['est_usd']:7.2f}  {per}")
    L += ["", "FINAL COST TABLE (every gate passing: every model above the floor, every Part B model entered)",
          f"{'provider':12s} {'estimate':>9s} {'x' + str(plan['safety']):>9s} {'cap':>7s} {'pilot cap':>9s}"]
    for f, v in plan["estimate_by_family"].items():
        L.append(f"{f:12s} {v:9.2f} {v * plan['safety']:9.2f} {plan['caps'][f]:7.2f} {plan['pilot_caps'][f]:9.2f}")
    t = plan["estimate_total"]
    L.append(f"{'total':12s} {t:9.2f} {t * plan['safety']:9.2f} {plan['total_cap']:7.2f} {plan['pilot_total_cap']:9.2f}")
    L += ["", "estimate by model (A + B + pilot): " + ", ".join(f"{k} ${v:.2f}" for k, v in plan["estimate_by_model"].items()),
          "model sub-caps (single-model blocks): " + ", ".join(f"{k} ${v:.2f}" for k, v in plan["model_caps"].items()),
          f"Anthropic deadline {plan['anthropic_deadline']} (no Anthropic block starts within "
          f"{plan['anthropic_last_start_hours']:.0f} h of it)"]
    for key, wc in plan["worst_case"].items():
        L += ["", f"WORST CASE ({key}): what each block completes under the caps (instance-major truncation)"]
        for r in wc["blocks"]:
            L.append(f"  {r['block']:12s} {'admitted' if r['admitted'] else 'NOT RUN (cap)':14s} {r['instances_done']:2d}/{r['of']:2d} "
                     f"instances  tests {'run' if r['tests_can_run'] else 'not tested'}  ${r['usd']:.2f}")
        L.append(f"  spent: {wc['spent_by_family']} total ${wc['spent_total']:.2f}")
    L += ["", f"problems: {plan['problems'] or 'none'}", ""]
    return "\n".join(L)


def _line(b: Dict[str, Any]) -> str:
    cap = "-" if b["model_cap"] is None else f"{b['model_cap']:.2f}"
    return "\t".join([str(b["priority"]), b["provider_family"], ",".join(b["models"]), str(b["n"]), ",".join(b["conditions"]),
                      ",".join(b["families"]), b["instances"], "0", "off", cap, b["mode"], b["part"],
                      str(b["stage"]), str(b["min_instances_for_tests"]), ",".join(f"{x:.5f}" for x in b["est_per_episode"]),
                      str(b["extra_episodes_for_tests"]), str(b["admit_instances"]),
                      "-" if b.get("block_cap") is None else f"{b['block_cap']:.2f}"])


def blocks_lines(plan: Dict[str, Any], pilot: bool = False) -> List[str]:
    """prio, provider, models (comma list), n, conditions, tasks, instances, seeds, aware, model cap ("-" for a joint
    block), mode, part, stage, min instances, estimates per episode (comma list, one per model), extra episodes the
    tests need beyond the block (a Part B stage 1: the stage-2 admission minimum), instances a block must be able to
    complete to be admitted (``ADMIT_FRACTION``), block cap ("-", or USD of the model's own spend in this block); contended templates
    only (run_conc_study5.sh / run_conc_s5pilot.sh)."""
    bl = plan["pilot_blocks"] if pilot else plan["blocks"]
    return [_line(b) for b in sorted(bl, key=lambda b: (LANES.index(b["provider_family"]), b["priority"]))]


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--plan", help="write the plan JSON here (and the .txt next to it)")
    p.add_argument("--blocks", help="print the main block list of this plan JSON")
    p.add_argument("--pilot-blocks", help="print the pilot block list of this plan JSON")
    a = p.parse_args(argv)
    if a.blocks or a.pilot_blocks:
        with open(a.blocks or a.pilot_blocks) as f:
            print("\n".join(blocks_lines(json.load(f), pilot=bool(a.pilot_blocks))))
        return 0
    plan = make_plan()
    txt = render(plan)
    print(txt)
    if a.plan:
        with open(a.plan, "w") as f:
            json.dump(plan, f, indent=1, sort_keys=True)
            f.write("\n")
        with open(os.path.splitext(a.plan)[0] + ".txt", "w") as f:
            f.write(txt)
    return 1 if plan["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())

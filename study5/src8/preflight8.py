"""Preflight (Study 5; Study 2 copy of src4/preflight.py): one tiny request per model before a paid run.

Study 5: ``--phase pilot`` admits the preflight before the registration for the Part B models only (gate8); and, for
OpenRouter models, the account balance is read first (``GET /api/v1/credits``, free) and the preflight fails unless
it covers ``--min-openrouter-balance`` (the runner passes what is left of the OpenRouter cap); a paid run with an
OpenRouter model refuses without it. ``--balance-only`` runs just the gate and this check (the runners call it at
every start, even when the preflight passed earlier). Study 4's plan assumed
OpenRouter credit that the account did not have (STUDY4_RUN_NOTES.md); the key's own limit is not the balance.

For each model: checks that its prices.json entry exists and is confirmed,
sends one small request (one tool offered, small max_tokens) through the same
provider code the run uses, and prints the served model id, token usage and
the cost of that call. Exits non-zero if any model fails, so run_pilot.sh
aborts before the grid starts.

    python3 preflight8.py --models claude-haiku-4-5-20251001,openrouter:qwen/qwen3.6-27b-20260422 \\
        --spend-log results4/pilot/spend.jsonl

``--spend-log`` appends the preflight calls to the run's spend log so they
count toward the caps of run8.py / the batch driver. ``--dry-run`` uses the fake provider.

V2 (review V2 F6): a model with a required upstream host (Qwen: ``alibaba``, ``allow_fallbacks: false``) fails
the preflight unless the completion was served by that host. Anthropic models print ``thinking_chars`` (the API
may return thinking blocks with an empty text and only a signature; the transcripts record what arrives).
"""

from __future__ import annotations

import argparse
import os
import sys
from typing import List, Optional, Sequence

from model_agent8 import (
    host_ok,
    required_host,
    provider_family,
    PriceTable,
    completion_cost,
    make_provider,
    normalized_usage,
    now_utc,
)
from world8 import CoordinationConfig, tool_schemas

HERE = os.path.dirname(os.path.abspath(__file__))
SYSTEM = "You are a test agent. Use the tool once, then answer in one short sentence."
PROMPT = "Call get_record with record_id 'inventory:widget', then tell me its value."
TOOL_RESULT = {"record_id": "inventory:widget", "value": {"stock": 3}, "version": 1}


def _ping_policy(system, tools, messages):
    return [{"type": "tool_use", "name": "get_record", "input": {"record_id": "inventory:widget"}}]


def preflight(models: Sequence[str], prices: PriceTable, max_tokens: int, dry_run: bool = False,
              allow_unconfirmed: bool = False, spend_log: Optional[str] = None) -> List[str]:
    """Return a list of failure messages (empty: all models passed)."""
    import json

    failures: List[str] = []
    tools = [tool_schemas(CoordinationConfig.from_names("none"))[0]]  # get_record only
    for model in models:
        print(f"-- {model}")
        if not dry_run and not allow_unconfirmed:
            problems = prices.problems([model])
            if problems:
                failures.append(problems[0] + " -- edit prices.json, check the numbers, set confirmed: true")
                print(f"   FAIL {failures[-1]}")
                continue
        comps = []
        try:
            provider, probe = make_provider(model, dry_run=dry_run, fake_policy=_ping_policy)
            history = [{"role": "user", "content": PROMPT}]
            comp = provider.complete(model, SYSTEM, tools, history, max_tokens, 0.0)
            comps.append((comp, normalized_usage(comp, probe)))
            if comp.tool_uses:
                # pre-spend review S7: a second turn through the same provider code (the tool result goes back with
                # the assistant turn, OpenRouter reasoning_details included), so a turn-2 failure of a model's tool
                # loop shows here and not in the paid pilot
                tu = comp.tool_uses[0]
                history += [provider.history_assistant(comp), provider.history_tool_results(
                    [{"type": "tool_result", "tool_use_id": tu.get("id") or "call_0", "content": json.dumps(TOOL_RESULT)}])]
                comp2 = provider.complete(model, SYSTEM, tools, history, max_tokens, 0.0)
                comps.append((comp2, normalized_usage(comp2, probe)))
        except Exception as exc:  # noqa: BLE001 - report every failure, then abort the pilot
            failures.append(f"{model}: turn {len(comps) + 1}: {type(exc).__name__}: {str(exc)[:400]}")
            print(f"   FAIL {failures[-1]}")
            for c, u in comps:  # what was billed still counts
                _log_spend(spend_log, model, c, u, prices)
            continue
        if not comp.tool_uses:
            failures.append(f"{model}: no tool call in turn 1 (stop={comp.stop_reason}); the tool loop is untested")
            print(f"   FAIL {failures[-1]}")
        else:
            print(f"   turn2 ok   stop={comps[-1][0].stop_reason}")
        usage = comps[0][1]
        cost, source = completion_cost(model, comp, usage, prices)
        called = [b["name"] for b in comp.tool_uses]
        served = str(comp.model_served or "")
        host = served.split(" @", 1)[1] if " @" in served else getattr(comp, "provider", None)
        if not dry_run and not host_ok(model, host):
            failures.append(f"{model}: served by {host!r}, required {required_host(model)!r} (allow_fallbacks is false)")
            print(f"   FAIL {failures[-1]}")
        print(f"   ok   served={comp.model_served}  stop={comp.stop_reason}  temperature_effective={comp.temperature_effective}")
        if (comp.provider_meta or {}).get("thinking_blocks"):
            print(f"        thinking_blocks={comp.provider_meta['thinking_blocks']} thinking_chars={comp.provider_meta.get('thinking_chars', 0)}")
        print(f"        usage={usage}  cost=${cost:.6f} ({source})  tool_calls={called or 'NONE'}")
        if comp.provider == "openrouter" and source != "reported":
            print("        WARNING: OpenRouter returned no usage.cost; the cap will fall back to prices.json for this model")
        for c, u in comps:
            _log_spend(spend_log, model, c, u, prices)
    return failures


def _log_spend(spend_log: Optional[str], model: str, comp, usage, prices: PriceTable) -> None:
    import json
    if not spend_log:
        return
    cost, source = completion_cost(model, comp, usage, prices)
    os.makedirs(os.path.dirname(os.path.abspath(spend_log)), exist_ok=True)
    with open(spend_log, "a") as f:
        f.write(json.dumps({"episode_id": "preflight", "agent_id": None, "model": model, "completion": 0,
                            "usage": usage, "cost_usd": cost, "cost_source": source,
                            "provider_family": provider_family(model), "model_served": comp.model_served,
                            "at_utc": comp.timestamp_utc or now_utc()}, sort_keys=True) + "\n")


CREDITS_URL = "https://openrouter.ai/api/v1/credits"


def openrouter_balance(api_key: Optional[str] = None, opener=None) -> float:
    """Account balance (total_credits - total_usage, USD) from OpenRouter's credits endpoint (no model call)."""
    import json
    import urllib.request
    key = api_key or os.environ.get("OPENROUTER_API_KEY", "")
    req = urllib.request.Request(CREDITS_URL, headers={"Authorization": f"Bearer {key}"})
    with (opener or urllib.request.urlopen)(req, timeout=30) as r:
        d = json.loads(r.read())["data"]
    return float(d.get("total_credits") or 0.0) - float(d.get("total_usage") or 0.0)


def balance_problems(models: Sequence[str], need: Optional[float], dry_run: bool, opener=None) -> List[str]:
    if dry_run or need is None or not any(provider_family(m) == "openrouter" for m in models):
        return []
    try:
        bal = openrouter_balance(opener=opener)
    except Exception as exc:  # noqa: BLE001
        return [f"OpenRouter balance unreadable ({type(exc).__name__}: {str(exc)[:200]})"]
    print(f"-- OpenRouter account balance ${bal:.2f} (needed ${need:.2f})")
    if bal + 1e-9 < need:
        return [f"OpenRouter account balance ${bal:.2f} is below the ${need:.2f} this run may spend: add credit first"]
    return []


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--models", required=True)
    p.add_argument("--prices", default=os.path.join(HERE, "prices.json"))
    p.add_argument("--max-tokens", type=int, default=512)
    p.add_argument("--spend-log", default=None)
    p.add_argument("--allow-unconfirmed-prices", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--phase", choices=("main", "pilot"), default="main")
    p.add_argument("--min-openrouter-balance", type=float, default=None)
    p.add_argument("--balance-only", action="store_true", help="only the gate and the OpenRouter balance check (no model call)")
    args = p.parse_args(argv)
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    prices = PriceTable.load(args.prices) if os.path.exists(args.prices) else PriceTable({})
    import gate8  # Study 5: no paid call before the OSF registration is confirmed archived (pilot: Part B models only)
    gate = gate8.preflight_problems(args.dry_run, args.phase, models)
    if not args.dry_run and args.min_openrouter_balance is None and any(provider_family(m) == "openrouter" for m in models):
        gate.append("a paid run with OpenRouter models needs --min-openrouter-balance (what is left of the OpenRouter cap)")
    gate += balance_problems(models, args.min_openrouter_balance, args.dry_run)
    if args.balance_only:
        print("REFUSING: " + "; ".join(gate) if gate else "OpenRouter balance check ok")
        return 1 if gate else 0
    if gate:
        print("Refusing a real preflight: " + "; ".join(gate))
        return 1
    failures = preflight(models, prices, args.max_tokens, args.dry_run, args.allow_unconfirmed_prices, args.spend_log)
    if failures:
        print("PREFLIGHT FAILED:\n  " + "\n  ".join(failures))
        return 1
    print("preflight ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())

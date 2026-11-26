"""Log the shared OpenRouter key's usage and the account balance before and after the Study 5 OpenRouter lane
(registration, Data collection). Study 4's analysis7/balance7.py plus the account balance (``GET /api/v1/credits``):
Study 4's key showed "$9.92 remaining" while the account balance was below zero. Run by run_conc_study5.sh:

    python3 analysis8/balance8.py --base results8/study5 --phase before
    python3 analysis8/balance8.py --base results8/study5 --phase after --lane-exit <the lane's exit code>

Reads ``GET https://openrouter.ai/api/v1/key`` with ``$OPENROUTER_API_KEY`` (no model call, no cost) and appends
one line to ``<base>/openrouter_balance.jsonl``: time, phase, the key's ``usage`` and ``limit_remaining`` in USD, and
the raw response. ``core8.balance_report`` (Study 3's) subtracts the OpenRouter spend logged in the window; the rest
is spend by other projects on the same key.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import urllib.request
from typing import Any, Dict, Mapping, Optional

URL = "https://openrouter.ai/api/v1/key"
CREDITS_URL = "https://openrouter.ai/api/v1/credits"


def entry(phase: str, resp: Mapping[str, Any], at_utc: str, lane_exit: Optional[int] = None) -> Dict[str, Any]:
    data = resp.get("data") or {}
    usage = data.get("usage")
    rem = data.get("limit_remaining")
    return {"at_utc": at_utc, "phase": phase, "lane": "openrouter", "usage_usd": None if usage is None else float(usage),
            "limit_remaining_usd": None if rem is None else float(rem), "lane_exit": lane_exit, "raw": dict(resp)}


def fetch(key: str, url: str = URL) -> Dict[str, Any]:  # pragma: no cover - network
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main(argv=None) -> int:  # pragma: no cover - network
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True)
    ap.add_argument("--phase", choices=("before", "after"), required=True)
    ap.add_argument("--lane-exit", type=int)
    a = ap.parse_args(argv)
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise SystemExit("OPENROUTER_API_KEY is not set")
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    e = entry(a.phase, fetch(key), now, a.lane_exit)
    try:
        cr = (fetch(key, CREDITS_URL).get("data") or {})
        e["account_balance_usd"] = float(cr.get("total_credits") or 0) - float(cr.get("total_usage") or 0)
    except Exception as exc:  # noqa: BLE001
        e["account_balance_usd"] = None
        e["credits_error"] = f"{type(exc).__name__}: {exc}"
    os.makedirs(a.base, exist_ok=True)
    with open(os.path.join(a.base, "openrouter_balance.jsonl"), "a") as f:
        f.write(json.dumps(e, sort_keys=True) + "\n")
    print(f"{a.phase}: key usage ${e['usage_usd']}, key limit remaining ${e['limit_remaining_usd']}, "
          f"account balance ${e['account_balance_usd']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

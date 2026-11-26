"""Shell tests of the two Study 5 runners (run_conc_study5.sh, run_conc_s5pilot.sh): the registration gate, the cap
refusal, the pilot refusals and the restart after an OpenRouter 402. No network, no keys, no money: every paid-mode
case must stop before the .env is read, and the 402 case runs as a dry run with a stand-in interpreter that makes
run8 exit 4 twice (with a Retry-After file) before the real run8 runs.

    cd src8 && python3 -m unittest tests_runner8 -v      (needs bash; the anthropic SDK only for the 402 case)
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
P_QWEN = "openrouter:qwen/qwen3.6-27b-20260422"
STUDY = os.path.dirname(HERE)
BASH = shutil.which("bash")


def _write(path, data) -> None:
    with open(path, "wb" if isinstance(data, bytes) else "w") as f:
        f.write(data)


def _read(path) -> str:
    with open(path) as f:
        return f.read()


def _has_sdk(py: str) -> bool:
    return subprocess.run([py, "-c", "import anthropic"], capture_output=True).returncode == 0


@unittest.skipUnless(BASH and os.path.exists(os.path.join(STUDY, "run_conc_study5.sh")), "needs bash and the study5 folder")
class Runners(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp(prefix="s5runner_")
        for d in ("src8", "src8_batch", "src8_verify", "analysis8"):
            os.symlink(os.path.join(STUDY, d), os.path.join(self.t, d))
        for f in ("run_conc_study5.sh", "run_conc_s5pilot.sh"):
            shutil.copy(os.path.join(STUDY, f), os.path.join(self.t, f))
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("STUDY5_", "S5PILOT_"))}
        self.env["PYTHON"] = sys.executable

    def tearDown(self):
        shutil.rmtree(self.t, ignore_errors=True)

    def run_sh(self, script, *args, env=None):
        e = dict(self.env, **(env or {}))
        p = subprocess.run([BASH, os.path.join(self.t, script), *args], cwd=self.t, env=e, capture_output=True, text=True,
                           timeout=600)
        return p.returncode, p.stdout + p.stderr

    def register(self):
        rec = {"data": {"id": "ab12c", "type": "registrations", "attributes": {
            "archiving": False, "withdrawn": False, "pending_registration_approval": False, "pending_embargo_approval": False,
            "pending_withdrawal": False, "date_registered": "2026-11-30T01:00:00Z",
            "title": "Do LLM agents coordinate on shared records? Study 5: more models"}}}
        raw = json.dumps(rec).encode()
        _write(os.path.join(self.t, ".study5_osf_api.json"), raw)
        _write(os.path.join(self.t, ".study5_registered"),
               f"osf: https://osf.io/ab12c\narchiving: complete\napi_sha256: {hashlib.sha256(raw).hexdigest()}\n"
               "checked_utc: 2026-11-30T01:05:00Z\n")

    def pilot_record(self):
        os.makedirs(os.path.join(self.t, "results8", "pilot"), exist_ok=True)
        _write(os.path.join(self.t, "results8", "pilot", "pilot_gate.json"), '{"entered": []}\n')

    def test_main_runner_refuses_without_the_registration(self):
        code, out = self.run_sh("run_conc_study5.sh")
        self.assertEqual(code, 3, out)
        self.assertIn(".study5_registered is missing", out)
        self.assertIn("refusing to spend", out)
        self.assertFalse(os.path.exists(os.path.join(self.t, "results8", "study5")))  # nothing started

    def test_main_runner_refuses_caps_above_the_registered_ones(self):
        self.register()
        self.pilot_record()
        for k, v in (("STUDY5_CAP_OPENROUTER", "49.01"), ("STUDY5_CAP_ANTHROPIC", "46"), ("STUDY5_CAP_TOTAL", "95")):
            code, out = self.run_sh("run_conc_study5.sh", env={k: v})
            self.assertEqual(code, 1, (k, out))
            self.assertIn("caps above the registered caps", out)
        code, out = self.run_sh("run_conc_study5.sh", "--plan", "src8/other.json")
        self.assertIn("no plan file", out)

    def test_main_runner_needs_the_pilot_decision_then_stops_at_the_env(self):
        self.register()
        code, out = self.run_sh("run_conc_study5.sh")
        self.assertEqual(code, 1, out)
        self.assertIn("no pilot decision", out)
        self.pilot_record()
        code, out = self.run_sh("run_conc_study5.sh")  # every gate passes; no .env here, so nothing is spent
        self.assertEqual(code, 1, out)
        self.assertIn(".env missing", out)

    def test_pilot_runner_refusals(self):
        for k, v in (("S5PILOT_CAP_OPENROUTER", "4.5"), ("S5PILOT_CAP_ANTHROPIC", "3.1"), ("S5PILOT_CAP_TOTAL", "8")):
            code, out = self.run_sh("run_conc_s5pilot.sh", env={k: v})
            self.assertEqual(code, 1, (k, out))
            self.assertIn("above the registered pilot caps", out)
        code, out = self.run_sh("run_conc_s5pilot.sh", "--base", "elsewhere")
        self.assertEqual(code, 1, out)
        self.assertIn("results8/pilot only", out)
        code, out = self.run_sh("run_conc_s5pilot.sh", "--configs", "locks_instr")
        self.assertEqual(code, 1, out)  # no way to ask for another config
        self.register()
        code, out = self.run_sh("run_conc_s5pilot.sh")
        self.assertEqual(code, 3, out)
        self.assertIn("the pilot runs before the filing", out)
        os.remove(os.path.join(self.t, ".study5_registered"))
        code, out = self.run_sh("run_conc_s5pilot.sh")  # the gate lets the pilot through; no .env, nothing spent
        self.assertEqual(code, 1, out)
        self.assertIn(".env missing", out)

    @unittest.skipUnless(_has_sdk(sys.executable), "the runner checks for the anthropic SDK")
    def test_402_waits_and_resumes_instead_of_stopping_the_lane(self):
        plan = json.loads(_read(os.path.join(HERE, "plan_study5.json")))
        b = next(x for x in plan["blocks"] if x["models"] == [P_QWEN] and x["stage"] == 1)
        b = dict(b, instances="16-16", n_instances=1, episodes=8, episodes_per_model=8, min_instances_for_tests=1)
        plan["blocks"], plan["pilot_blocks"] = [b], []
        _write(os.path.join(self.t, "plan_one.json"), json.dumps(plan))
        fake = os.path.join(self.t, "fakepy")
        with open(fake, "w") as f:
            f.write(f"""#!/bin/bash
REAL="{sys.executable}"
case "$1" in
  src8/validity8.py) echo "0 rows; required failures: 0"; exit 0 ;;
  src8_verify/dry_check8.py|src8/summarize8.py) exit 0 ;;
  src8/run8.py)
    n=$(cat "{self.t}/count" 2>/dev/null || echo 0); n=$((n + 1)); echo "$n" > "{self.t}/count"
    if [ "$n" -le 2 ]; then
      out=""; prev=""; for a in "$@"; do [ "$prev" = "--out" ] && out="$a"; prev="$a"; done
      mkdir -p "$out/dry_run"; echo 120 > "$out/dry_run/retry_after.txt"
      echo "OpenRouter HTTP 402: in_flight_budget_exhausted [retry-after 120] (stand-in)"; exit 4
    fi
    exec "$REAL" "$@" ;;
  *) exec "$REAL" "$@" ;;
esac
""")
        os.chmod(fake, 0o755)
        code, out = self.run_sh("run_conc_study5.sh", "--dry-run", "--plan", "plan_one.json", "--lane", "openrouter",
                                env={"PYTHON": fake})
        base = os.path.join(self.t, "results8", "study5")
        lane = _read(os.path.join(base, "lane_openrouter_dry.log"))
        self.assertEqual(lane.count("OpenRouter 402 - waiting 1s, then resuming"), 2, lane[-3000:])
        restarts = [json.loads(x) for x in _read(os.path.join(base, "restarts_dry.log")).splitlines()]
        self.assertEqual([(r["exit"], r["attempt"], r["restart"], r["retry_after"]) for r in restarts],
                         [(4, 1, True, 120), (4, 2, True, 120)])
        blocks = [json.loads(x) for x in _read(os.path.join(base, "blocks_dry.jsonl")).splitlines()]
        self.assertEqual([x["decision"] for x in blocks], ["ran"])
        tdir = os.path.join(base, "n2-openrouter", "dry_run", "transcripts")
        self.assertEqual(len(os.listdir(tdir)), 8)
        self.assertEqual(code, 0, out[-3000:])


if __name__ == "__main__":
    unittest.main()

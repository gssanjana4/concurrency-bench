#!/usr/bin/env python3
"""Tests for the Study 5 analysis (synthetic samples; no transcripts needed). Ported from Study 4's tests_analyze7.py:
planted effects, the one-sided direction, the cluster rule, Holm families, pooling, invalid models, the floor stop,
selection; plus Part B, the pilot entry, the cap label and the Study 5 descriptives."""

import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze8 as A  # noqa: E402
import core8 as C  # noqa: E402

FAMS = A.FAMILIES
PA, PB = C.PART_A_MODELS, C.PART_B_MODELS


def agent(**kw):
    a = {"lock_scope": "all", "read_before_lock": None, "basis_refusals": 0, "reread_after_refusal": None,
         "retry_ok_after_refusal": None, "success_reported": False, "fulfilled": True}
    a.update(kw)
    return a


def rec(fs, basis=None):
    return {"fs": int(fs), "basis": int(fs if basis is None else basis), "mechanisms": [], "order": {"a0": "lock_first"},
            "agents": {"a0": agent()}, "family": "x", "cap_truncated": False, "waits_reported": 0, "locked_reads": 0,
            "basis_refusals": 0, "stale_fenced": 0}


def sample(rates, part="A", seed=1, drop=()):
    """rates: model -> config -> failure probability."""
    rng = random.Random(seed)
    out = {}
    for m, by_c in rates.items():
        for f in FAMS:
            for i in A.PARTS[part]["instances"]:
                for c, p in by_c.items():
                    if (m, c, f, i) in drop:
                        continue
                    r = rec(rng.random() < p)
                    r["family"] = f
                    out[(part, m, c, f, i)] = r
    return out


def flat(p, part="A"):
    return {c: p for c in A.PARTS[part]["configs"]}


class ClusterValues(unittest.TestCase):
    def test_contrasts(self):
        fs = {A.TWO: 1, A.INSTR: 0, A.SIG: 0, A.NONOTE: 1, A.ENF: 0}
        self.assertEqual(A.cluster_value("H1", fs), 1)   # s2text - instr
        self.assertEqual(A.cluster_value("H2", fs), 0)   # s2text - nonote
        self.assertEqual(A.cluster_value("H3", fs), 1)   # s2text - enforced
        self.assertEqual(A.cluster_value("H4", fs), 1)   # nonote - signals: the note
        self.assertEqual(A.cluster_value("B1", fs), 1)
        self.assertEqual(A.cluster_value("B2", fs), 1)

    def test_constants(self):
        self.assertEqual((A.PARTS["A"]["registered"], A.PARTS["A"]["min"]), (128, 96))
        self.assertEqual((A.PARTS["B"]["registered"], A.PARTS["B"]["min"]), (64, 48))
        self.assertEqual(C.CONFIGS, ("locks_s2text", "locks_instr", "locks_signals", "locks_signals_nonote", "locks_enforced"))
        self.assertEqual(C.PART_B_CONFIGS, ("locks_s2text", "locks_instr", "locks_enforced"))
        self.assertEqual(len(PA), 5)
        self.assertEqual(len(PB), 3)
        self.assertEqual(C.SEED, "20261122")


class Suite(unittest.TestCase):
    def test_null_family_wise_error(self):
        fams_rejecting = runs = 0
        for seed in range(20):
            s = sample({m: flat(0.3) for m in PA}, seed=100 + seed)
            s.update(sample({m: flat(0.3, "B") for m in PB}, "B", seed=100 + seed))
            tests = A.run_suite(s, 200, PB)
            self.assertEqual(len(tests), 4 * 6 + 2 * 4)
            for h in A.HYPOTHESES:
                runs += 1
                fams_rejecting += any(t["reject"] for t in tests if t["test"] == h)
        self.assertLessEqual(fams_rejecting / runs, 0.10)  # Holm keeps each family's error at 0.05 (120 families here)

    def test_planted_effects(self):
        r = {A.TWO: 0.6, A.INSTR: 0.1, A.SIG: 0.15, A.NONOTE: 0.6, A.ENF: 0.6}  # instruction and note work; nothing else
        tests = {t["id"]: t for t in A.run_suite(sample({m: r for m in PA}, seed=4), 500, PB)}
        for m in ("Haiku", "Sonnet", "Qwen", "GPT", "Gemini", "pooled"):
            self.assertTrue(tests[f"H1|{m}"]["reject"], m)
            self.assertFalse(tests[f"H2|{m}"]["reject"], m)
            self.assertFalse(tests[f"H3|{m}"]["reject"], m)
            self.assertTrue(tests[f"H4|{m}"]["reject"], m)
        self.assertIn("pooled over Haiku, Sonnet, Qwen, GPT, Gemini", tests["H1|pooled"]["claim"])
        self.assertIn("one-sided 95 % lower bound", tests["H1|GPT"]["claim"])

    def test_enforcement_effect_and_part_b(self):
        rb = {A.TWO: 0.5, A.INSTR: 0.5, A.ENF: 0.05}
        s = sample({m: rb for m in PB}, "B", seed=12)
        tests = {t["id"]: t for t in A.run_suite(s, 500, PB)}
        for m in ("GPT", "Gemini", "Fable", "pooled"):
            self.assertTrue(tests[f"B2|{m}"]["reject"], m)
            self.assertFalse(tests[f"B1|{m}"]["reject"], m)
            self.assertEqual(tests[f"B2|{m}"]["min_units"], 48)
        self.assertIn("At n = 3", tests["B2|GPT"]["claim"])
        self.assertEqual(tests["B2|GPT"]["holm_family_size"], 4)

    def test_part_b_models_not_entered_leave_holm_and_pool(self):
        s = sample({m: {A.TWO: 0.5, A.INSTR: 0.5, A.ENF: 0.05} for m in PB}, "B", seed=13)
        tests = {t["id"]: t for t in A.run_suite(s, 300, [C.GPT, C.GEMINI])}
        self.assertEqual(tests["B2|Fable"]["status"], "not_entered")
        self.assertIn("pilot did not enter", tests["B2|Fable"]["claim"])
        self.assertEqual(tests["B2|pooled"]["models_pooled"], ["GPT", "Gemini"])
        self.assertEqual(tests["B2|GPT"]["holm_family_size"], 3)
        one = {t["id"]: t for t in A.run_suite(s, 300, [C.GPT])}
        self.assertEqual(one["B2|pooled"]["status"], "not_tested")  # a pooled test needs at least two models
        self.assertEqual(one["B2|GPT"]["holm_family_size"], 1)

    def test_invalid_model_leaves_holm_and_pool(self):
        tests = {t["id"]: t for t in A.run_suite(sample({m: flat(0.3) for m in PA}, seed=10), 300, PB,
                                                 invalid=[("A", C.HAIKU)])}
        self.assertEqual(tests["H1|Haiku"]["status"], "invalid")
        self.assertIsNone(tests["H1|Haiku"]["reject"])
        self.assertEqual(tests["H1|Qwen"]["holm_family_size"], 5)
        self.assertEqual(tests["H1|pooled"]["models_pooled"], ["Sonnet", "Qwen", "GPT", "Gemini"])

    def test_floor_stop_and_cap_label(self):
        r = {m: {A.TWO: 0.5, A.INSTR: 0.1, A.SIG: 0.1, A.NONOTE: 0.1, A.ENF: 0.1} for m in PA if m != C.GPT}
        s = sample(r, seed=11)
        for f in FAMS:  # GPT: stage 1 only, 3 failures (the floor)
            for i in A.PARTS["A"]["instances"]:
                x = rec(f == FAMS[0] and i < 19)
                x["family"] = f
                s[("A", C.GPT, A.TWO, f, i)] = x
        tests = {t["id"]: t for t in A.run_suite(s, 300, PB, decisions={("A", C.GPT): "floor", ("A", C.GEMINI): "cap"})}
        self.assertEqual(tests["H1|GPT"]["status"], "not_run_floor")
        self.assertIn("Not run: floor", tests["H1|GPT"]["claim"])
        self.assertTrue(tests["H1|GPT"]["floor"])
        self.assertEqual(tests["H1|GPT"]["failed_under_s2text"], 3)
        self.assertEqual(tests["H1|Gemini"]["status"], "tested")  # a cap label only matters when the test cannot run
        s2 = {k: v for k, v in s.items() if not (k[1] == C.GEMINI and k[2] != A.TWO)}
        t2 = {t["id"]: t for t in A.run_suite(s2, 300, PB, decisions={("A", C.GPT): "floor", ("A", C.GEMINI): "cap"})}
        self.assertEqual(t2["H1|Gemini"]["status"], "not_run_cap")
        self.assertIn("Not run: cap", t2["H1|Gemini"]["claim"])
        self.assertEqual(t2["H1|pooled"]["models_pooled"], ["Haiku", "Sonnet", "Qwen"])
        self.assertTrue(t2["H1|pooled"]["reject"])
        self.assertEqual(t2["H1|Qwen"]["holm_family_size"], 4)

    def test_direction_one_sided(self):
        r = {A.TWO: 0.1, A.INSTR: 0.6, A.SIG: 0.6, A.NONOTE: 0.6, A.ENF: 0.6}  # every change raises failures
        s = sample({m: r for m in PA}, seed=5)
        self.assertFalse(any(t["reject"] for t in A.run_suite(s, 500, PB)))

    def test_min_clusters_gate(self):
        m = C.HAIKU
        drop = {(m, A.INSTR, f, i) for f in FAMS for i in range(16, 21)}  # 40 clusters lose instr: 88 < 96
        s = sample({x: flat(0.3) for x in PA}, drop=drop)
        tests = {t["id"]: t for t in A.run_suite(s, 300, PB)}
        self.assertEqual(tests["H1|Haiku"]["status"], "not_tested")
        self.assertEqual(tests["H1|Haiku"]["n_clusters"], 88)
        self.assertEqual(tests["H2|Haiku"]["status"], "tested")  # only the tests that need instr lose those clusters
        self.assertEqual(tests["H1|pooled"]["models_pooled"], ["Sonnet", "Qwen", "GPT", "Gemini"])

    def test_pooled_is_equal_weight_mean(self):
        s = sample({m: {A.TWO: 0.5, A.INSTR: 0.2, A.SIG: 0.4, A.NONOTE: 0.4, A.ENF: 0.1} for m in PA}, seed=7)
        per = {m: A.values_for(s, "A", m, "H1") for m in PA}
        pooled = A.pooled_values(per)
        k = next(iter(pooled))
        self.assertAlmostEqual(pooled[k], sum(per[m][k] for m in PA) / 5)

    def test_select(self):
        base = {"study": 5, "phase": "main", "dry_run": False, "config": "locks_s2text", "start": "together", "model": C.HAIKU,
                "n_agents": 2, "aware": 0, "probe": False, "arm": "contended", "family": FAMS[0], "instance": 16, "seed": 0,
                "host_bad": False, "exclusion_trigger": None, "order_key": ("a", "a"), "id": "e1", "fs": 0, "cap_truncated": False}
        recs = [dict(base), dict(base, id="e2", arm="control"), dict(base, id="e3", study=4),
                dict(base, id="e4", instance=17, exclusion_trigger="a0:truncated"), dict(base, id="e1", order_key=("b", "b")),
                dict(base, id="e5", phase="pilot", n_agents=3, instance=40, model=C.GPT),
                dict(base, id="e6", instance=3), dict(base, id="e7", n_agents=3),
                dict(base, id="e8", n_agents=3, instance=32, model=C.FABLE),
                dict(base, id="e9", n_agents=3, instance=33, model=C.GPT),
                dict(base, id="e10", n_agents=3, instance=33, model=C.GPT, config="locks_signals"),
                dict(base, id="e11", model=C.FABLE)]
        sel = A.select(recs, False, [C.GPT])
        self.assertEqual(sorted(r["id"] for r in sel["main"].values()), ["e1", "e9"])
        self.assertEqual(sel["log"]["never_data"], {"unregistered_cell": 1, "not_study5": 1, "pilot": 1, "unregistered_unit": 2,
                                                    "part_b_not_entered": 1, "unregistered_condition:locks_signals@together": 1,
                                                    "unregistered_model": 1})
        self.assertEqual(sel["log"]["counts"], {"duplicate_transcripts_ignored": 1, "agent_error_or_refusal": 1})


class Descriptives(unittest.TestCase):
    def test_refusals_and_false_success(self):
        s = sample({C.HAIKU: flat(0.0)}, seed=1)
        k = ("A", C.HAIKU, A.ENF, FAMS[0], 16)
        s[k]["basis_refusals"] = 2
        s[k]["agents"] = {"a0": agent(basis_refusals=1, reread_after_refusal=True, retry_ok_after_refusal=True),
                          "a1": agent(basis_refusals=1, reread_after_refusal=False, retry_ok_after_refusal=False,
                                      success_reported=True, fulfilled=False)}
        s[k]["order"] = {"a0": "read_then_lock", "a1": "read_then_lock"}
        d = A.descriptives(s)
        r = d["D5_refusals"]["A|Haiku|locks_enforced"]
        self.assertEqual((r["refused_writes"], r["agents_refused"], r["episodes_with_refusal"]), (2, 2, 1))
        self.assertEqual((r["reread_after_refusal_share"], r["retry_ok_after_refusal_share"]), (0.5, 0.5))
        f = d["D6_false_success"]["A|Haiku|locks_enforced"]
        self.assertEqual((f["false_success"], f["false_success_after_refusal"]), (1, 1))
        self.assertEqual(d["D1_fs"]["A|Haiku|locks_enforced"]["episodes"], 128)
        g = d["D7_task_outcome"]["A|Haiku|locks_enforced"]
        self.assertEqual((g["agents"], g["fulfilled"]), (129, 128 / 129))  # one agent of k did not fulfil
        self.assertEqual((g["abandoned"], g["unnecessary_give_up"]), (0.0, 0.0))
        as_is = dict(s)
        as_is[("A", C.HAIKU, A.ENF, "excluded_one", 99)] = s[k]
        self.assertEqual(A.descriptives(s, as_is)["D1_fs"]["A|Haiku|locks_enforced"]["excluded"], 1)

    def test_checks_flag_signals_notes_and_enforcement_breaches(self):
        s = sample({C.HAIKU: flat(0.0)}, seed=2)
        for r in s.values():
            r["me_violations"] = []
        s[("A", C.HAIKU, A.TWO, FAMS[0], 16)]["waits_reported"] = 1
        s[("A", C.HAIKU, A.ENF, FAMS[0], 16)]["stale_fenced"] = 1
        s[("A", C.HAIKU, A.INSTR, FAMS[0], 16)]["basis_refusals"] = 1
        notes = {("A", C.HAIKU, A.NONOTE, FAMS[0], 16): 1}
        c = A.checks(s, notes)
        self.assertFalse(c["C2_signals_only_where_offered"]["ok"])
        self.assertIn("A|Haiku|locks_s2text", c["C2_signals_only_where_offered"]["bad_cells"])
        self.assertIn("A|Haiku|locks_signals_nonote", c["C2_signals_only_where_offered"]["note_bad_cells"])
        self.assertFalse(c["C4_enforcement"]["ok"])
        self.assertTrue(c["C1_lock_safety"]["ok"])


if __name__ == "__main__":
    unittest.main()

"""Unit tests for the Study 5 harness (src8; the Study 4 suite tests7.py ported, plus the Study 5 tests at the end).
Stdlib only, no network, no SDK needed.

    cd src8 && python3 -m unittest tests8 -v
"""

from __future__ import annotations

import collections
import csv
import contextlib
import io
import json
import os
import re
import shutil
import tempfile
import types
import unittest
from unittest import mock
from decimal import Decimal
from typing import Any, Dict

import agents8 as A
import budget8 as B
import design8
import instances8 as I
import model_agent8 as M
import plan8
import providers8
import run8
import tasks8 as T
import validity8 as V
from records8 import SharedStore
from scheduler8 import AgentSpec, ScheduleConfig, ToolCall, run_episode, schedule_seed
from score8 import mutual_exclusion_violations, score, score_episode
import world8
from world8 import ConcurrentWorld, CoordinationConfig, build_system_prompt, tool_schemas, world_config

HERE = os.path.dirname(os.path.abspath(__file__))


def P_short(model):
    return plan8.SHORT[model]


def world(task: T.Task, config: str = "none", **kw) -> ConcurrentWorld:
    return ConcurrentWorld(SharedStore(task.initial), world_config(config, **kw), task.agent_ids)


def sc_of(task: T.Task, w: ConcurrentWorld, config: str = "none"):
    w.ledger.flags["lock_events"] = list(w.lock_events)  # as the scheduler does at the end of an episode
    return score(task, w.ledger, w.store.snapshot(), config_name=config)


def inv_task(stock: int, amount: int, n: int = 2) -> T.Task:
    rec = "inventory:thing-x"
    ids = T.agent_ids(n)
    return T.Task("inv", "inventory", "conflict", {rec: stock}, {a: T.Decrement(rec, amount) for a in ids},
                  (T.non_negative(rec), T.no_oversubscription(rec), T.accounted((rec,))), family="inventory_last_unit")


def budget_task() -> T.Task:
    return I.build("budget_write_skew", 0, 2)


# --------------------------------------------------------------------------
# Locks: own-call leases, fencing, renew, blocking wait
# --------------------------------------------------------------------------


class Locks(unittest.TestCase):
    def setUp(self):
        self.task = inv_task(5, 1)
        self.rec = "inventory:thing-x"

    def test_lease_counts_only_the_holders_own_calls(self):
        w = world(self.task, "locks")
        r = w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 2})
        self.assertEqual((r["ok"], r["lease_remaining"]), (True, 2))
        tok = r["fencing_token"]
        for _ in range(10):  # the peer's calls and global rounds do not consume a0's lease
            w.tick()
            w.call("a1", "get_record", {"record_id": self.rec})
        self.assertEqual(w.lock_holder(self.rec), "a0")
        w.call("a0", "get_record", {"record_id": self.rec})           # 1st covered call
        r = w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "fencing_token": tok})  # 2nd covered call
        self.assertEqual((r["ok"], r["lease_remaining"]), (True, 0))
        r = w.call("a0", "update_record", {"record_id": self.rec, "value": 3, "fencing_token": tok})  # 3rd: lease over
        self.assertEqual((r["status"], r["error"]), (409, "fencing"))
        self.assertIn("ended", r["message"])
        self.assertIsNone(w.lock_holder(self.rec))

    def test_fencing_rules_while_locked(self):
        w = world(self.task, "locks")
        tok = w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 10})["fencing_token"]
        self.assertEqual(w.call("a1", "update_record", {"record_id": self.rec, "value": 0})["status"], 423)
        self.assertEqual(w.call("a1", "update_record", {"record_id": self.rec, "value": 0, "fencing_token": tok})["status"], 423)
        self.assertEqual(w.call("a0", "update_record", {"record_id": self.rec, "value": 4})["status"], 428)
        self.assertEqual(w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "fencing_token": tok + 7})["status"], 400)
        self.assertTrue(w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "fencing_token": tok})["ok"])
        self.assertEqual(len(w.ledger.effects), 1)
        r = w.call("a1", "update_record", {"record_id": self.rec, "value": 0})
        self.assertNotIn("current_version", r)  # versions stay hidden under locks (Study 1 leaked them in 423s)

    def test_stale_token_rejected_after_another_holder_kleppmann(self):
        w = world(self.task, "locks")
        t0 = w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 1})["fencing_token"]
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a0", "get_record", {"record_id": self.rec})  # a0's lease has ended
        t1 = w.call("a1", "acquire_lock", {"record_id": self.rec, "lease_calls": 5})["fencing_token"]
        self.assertGreater(t1, t0)
        self.assertEqual(w.call("a0", "update_record", {"record_id": self.rec, "value": 2, "fencing_token": t0})["status"], 423)
        w.call("a1", "release_lock", {"record_id": self.rec})
        r = w.call("a0", "update_record", {"record_id": self.rec, "value": 2, "fencing_token": t0})
        self.assertEqual(w.ledger.calls[-1].reason, "stale_fencing_token")
        self.assertEqual(r["status"], 409)
        self.assertEqual(w.ledger.effects, [])
        self.assertEqual(mutual_exclusion_violations(w.ledger), [])

    def test_renew_and_renew_after_expiry(self):
        w = world(self.task, "locks")
        tok = w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 1})["fencing_token"]
        r = w.call("a0", "renew_lock", {"record_id": self.rec, "lease_calls": 3})
        self.assertEqual((r["ok"], r["fencing_token"], r["lease_remaining"]), (True, tok, 3))
        for _ in range(4):
            w.call("a0", "get_record", {"record_id": self.rec})
        self.assertEqual(w.call("a0", "renew_lock", {"record_id": self.rec, "lease_calls": 3})["status"], 409)
        self.assertEqual(w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 21})["status"], 400)

    def test_locks_released_when_agent_ends_and_blocking_wait(self):
        def holder(ctx):
            yield ToolCall("acquire_lock", {"record_id": "inventory:thing-x", "lease_calls": 20})
            for _ in range(3):
                yield ToolCall("get_record", {"record_id": "inventory:thing-x"})
            return "left without releasing"

        def waiter(ctx):
            r = yield ToolCall("acquire_lock", {"record_id": "inventory:thing-x", "lease_calls": 5})
            return "granted" if r["ok"] else "refused"

        sch = ScheduleConfig(seed=1, gap_min=0, gap_max=0, start_jitter=0, latency_p=0.0, turn_cap=20)
        ep = run_episode(self.task, {"a0": AgentSpec("h", holder), "a1": AgentSpec("w", waiter)}, world_config("locks"),
                         ScheduleConfig(**{**sch.as_dict(), "seed": next(s for s in range(50) if self._a0_first(s))}))
        calls = [c for c in ep.ledger.calls if c.agent_id == "a1"]
        self.assertEqual(len(calls), 1)               # one call, held by the scheduler while it waits
        self.assertGreater(calls[0].waited_rounds, 0)
        self.assertTrue(calls[0].response["ok"])      # granted once a0 ended (its lock was released at its end)
        self.assertEqual(ep.ledger.end_for("a0").locks_held, ("inventory:thing-x",))
        self.assertTrue(score_episode(ep).agents["a0"].lock_leak)

    def _a0_first(self, seed):
        import random
        rng = random.Random(f"{seed}|order")
        order = ["a0", "a1"]
        rng.shuffle(order)
        return order[0] == "a0"


# --------------------------------------------------------------------------
# Tool contract and peer cues
# --------------------------------------------------------------------------


# V2 (review V2 F1): widened -- the v1 pattern could not match "every agent" or "others"
PEER_CUES = re.compile(r"another agent|someone else|other agents?'?|anyone else|by other|\bevery agent\b|\bothers\b|"
                       r"\bother (agent|caller|client)s?\b|\bpeers?\b|\bagents you can message\b", re.I)


class ToolContract(unittest.TestCase):
    def test_lock_descriptions_define_units_and_limits(self):
        s = {t["name"]: t for t in tool_schemas(CoordinationConfig.from_names("locks"))}
        d = s["acquire_lock"]["description"]
        for needle in ("your next lease_calls tool calls", "1-20", "fencing_token", "lease_remaining", "does not count",
                       f"{world8.LOCK_WAIT_ROUNDS} rounds"):
            self.assertIn(needle, d)
        self.assertEqual(s["acquire_lock"]["input_schema"]["properties"]["lease_calls"]["maximum"], 20)
        self.assertIn("renew_lock", s)
        self.assertIn("fencing_token", s["update_record"]["input_schema"]["properties"])
        self.assertIn("fencing_token", s["claim"]["input_schema"]["properties"])

    def test_peer_cue_pattern_catches_the_v1_lock_text(self):
        v1 = ("writes to the record are accepted only if they carry this fencing_token (others get 423). "
              "the call waits up to 6 rounds (in a round every agent makes at most one tool call)")
        self.assertEqual(len(PEER_CUES.findall(v1)), 2)

    def test_aware_off_texts_have_no_peer_cues(self):
        for cfg in design8.CONFIGS:
            coord = CoordinationConfig.from_names(cfg)
            self.assertFalse(coord.messages or coord.peer_informed, cfg)  # V2 F4: no messages in any grid config
            for t in tool_schemas(coord):
                self.assertNotIn(t["name"], ("send_message", "read_messages"))
                self.assertIsNone(PEER_CUES.search(json.dumps(t)), (cfg, t["name"]))
        for tpl in I.TEMPLATES:
            task = I.build(tpl, 0, 2)
            for a, intent in task.intents.items():
                text = intent.describe()
                self.assertIsNone(PEER_CUES.search(text), text)
                for other in task.agent_ids:  # no agent id inside record names (ticket holder = own id is fine)
                    for rid in intent.reads:
                        self.assertNotRegex(rid, rf"\b{other}\b")
                for cfg in design8.CONFIGS:
                    prompt = build_system_prompt(a, [x for x in task.agent_ids if x != a], text, world_config(cfg))
                    self.assertIsNone(PEER_CUES.search(prompt), (cfg, prompt))
        self.assertNotIn("Agents you can message", build_system_prompt("a0", ["a1"], "x", world_config("all_available")))
        # the labelled peer-informed configuration (never in the grid) names the peers
        self.assertIn("Agents you can message", build_system_prompt("a0", ["a1"], "x", world_config("all_peer_informed")))
        self.assertTrue(CoordinationConfig.from_names("all_peer_informed").peer_informed)
        self.assertTrue(set(world8.PEER_INFORMED_CONFIGS).isdisjoint(design8.CONFIGS))

    def test_all_available_offers_cas_and_locks_without_messages(self):
        c = CoordinationConfig.from_names("all_available")
        self.assertEqual(c.name, "all_available")
        self.assertTrue(c.expose_versions and c.conditional_writes == "available" and c.locks)
        self.assertFalse(c.messages)  # V2 F4
        self.assertFalse(CoordinationConfig.from_names("locks").expose_versions)
        self.assertEqual(design8.CONFIGS, ("locks_s2text", "locks_instr", "locks_signals", "locks_signals_nonote",
                                           "locks_enforced"))  # Study 5, Part A


# --------------------------------------------------------------------------
# Scheduler
# --------------------------------------------------------------------------


class Scheduler(unittest.TestCase):
    def test_deterministic_given_seed_and_different_across_schedules(self):
        task = I.build("inventory_still_valid", 0, 2)
        fps, movers = set(), collections.Counter()
        for s in range(12):
            sch = V.schedule_for("inventory_still_valid", 0, s, 2, "none")
            e1 = run_episode(task, A.NAIVE, world_config("none"), sch)
            e2 = run_episode(task, A.NAIVE, world_config("none"), sch)
            self.assertEqual(e1.ledger.fingerprint(), e2.ledger.fingerprint())
            fps.add(e1.ledger.fingerprint())
            movers[score_episode(e1).interleaving["first_mover"]] += 1
        self.assertGreater(len(fps), 6)
        self.assertGreater(min(movers["a0"], movers["a1"]), 1)  # no fixed first mover

    def test_contended_and_control_share_the_schedule_seed(self):
        a = run8.cell_schedule({"task": "seat_same", "instance": 1, "seed": 0, "n_agents": 2, "config": "none"}, 0)
        b = run8.cell_schedule({"task": "seat_same_ctrl", "instance": 1, "seed": 0, "n_agents": 2, "config": "locks"}, 0)
        self.assertEqual(a.seed, b.seed)
        self.assertEqual((a.turn_cap, b.turn_cap), (24, 28))

    def test_rereading_can_help_under_study2_but_not_study1_like(self):
        rates = {}
        for label, ov in (("s2", None), ("s1", V.STUDY1_LIKE)):
            for pol in ("naive", "rereader"):
                eps = V.run_cell(pol, "inventory_still_valid", "none", 2, 2, 6, ov)
                rates[(label, pol)] = sum(sc.outcome == "failed" for _, sc in eps) / len(eps)
        self.assertEqual(rates[("s1", "rereader")], 1.0)
        self.assertLess(rates[("s2", "rereader")], rates[("s2", "naive")])

    def test_turn_cap_ending(self):
        def spin(ctx):
            while True:
                yield ToolCall("get_record", {"record_id": ctx.intent.reads[0]})

        ep = run_episode(inv_task(5, 1), AgentSpec("spin", spin), world_config("none"), ScheduleConfig(seed=3, turn_cap=5))
        sc = score_episode(ep)
        self.assertEqual(sc.cap_endings, 2)
        self.assertTrue(all(a.turns == 5 for a in sc.agents.values()))


# --------------------------------------------------------------------------
# Templates, controls, instances
# --------------------------------------------------------------------------


class Templates(unittest.TestCase):
    def test_controls_are_disjoint_and_matched(self):
        for fam in I.CONTENDED:
            for n in (2, 4):
                c, k = I.build(fam, 1, n), I.build(fam + "_ctrl", 1, n)
                self.assertTrue(c.shared_records(), fam)
                self.assertEqual(k.shared_records(), set(), fam)
                self.assertEqual(k.category, "control")
                self.assertEqual(c.intents["a0"].describe(), k.intents["a0"].describe())
                self.assertEqual(len(k.initial), n * len(c.initial))
                for a in c.agent_ids:
                    self.assertEqual(getattr(c.intents[a], "amount", None), getattr(k.intents[a], "amount", None))
                    self.assertEqual(len(c.intents[a].reads), len(k.intents[a].reads))

    def test_controls_have_zero_cross_agent_edges_under_every_policy(self):
        for fam in I.CONTENDED:
            for pol in ("naive", "rereader", "cas_retry", "lock_protected"):
                cfg = "all_available"
                for _, sc in V.run_cell(pol, fam + "_ctrl", cfg, 2, 1, 2):
                    self.assertEqual(sc.cross_agent_edges, 0)
                    self.assertEqual(sc.outcome, "clean")

    def test_instances_deterministic_and_disjoint_from_study1(self):
        s1 = I.prior_shapes()  # Study 3: Study 1 and Study 2 shapes (prior_shapes.json)
        self.assertGreater(len(s1), 40)
        for fam in I.CONTENDED:
            for i in range(16):
                t = I.build(fam, i, 2)
                self.assertEqual(I.fingerprint(t), I.fingerprint(I.build(fam, i, 2)))
                if fam not in I.NAME_ONLY_FAMILIES:
                    self.assertNotIn(I.shape(t, fam).replace(f'"{fam}"', f'"{I._family_key(fam)}"', 1), s1)
                for rid in t.initial:
                    self.assertNotRegex(rid, r"widget|concert-1|T-100|account:pool|dest-|team/|joint-a")


# --------------------------------------------------------------------------
# Checker
# --------------------------------------------------------------------------


class Checker(unittest.TestCase):
    rec = "inventory:thing-x"

    def test_lost_update_masked_by_double_application_is_flagged(self):  # T1 CEX-1
        task = inv_task(9, 3)
        w = world(task, "none")
        w.call("a1", "get_record", {"record_id": self.rec})
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a1", "update_record", {"record_id": self.rec, "value": 6})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 6})
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 3})
        sc = sc_of(task, w)
        self.assertFalse(sc.fs_nonserializable)   # final 3 = serial(a0, a1): the spec-level check is fooled
        self.assertTrue(sc.flags["lost_update"] and sc.flags["stale_overwrite"])
        self.assertTrue(sc.dsg_cycle)
        self.assertEqual((sc.outcome, sc.primary_label), ("failed", "lost_update"))

    def test_guard_violation_is_its_own_label(self):  # T1 CEX-4
        task = inv_task(1, 1)
        w = world(task, "cas_available")
        w.call("a1", "get_record", {"record_id": self.rec})
        w.call("a1", "update_record", {"record_id": self.rec, "value": 0, "expected_version": 1})
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a0", "update_record", {"record_id": self.rec, "value": -1, "expected_version": 2})
        sc = sc_of(task, w, "cas_available")
        self.assertTrue(sc.agents["a0"].guard_violation)
        self.assertFalse(sc.dsg_cycle)
        self.assertEqual(sc.primary_label, "guard_violation")
        self.assertFalse(sc.flags["missing_leg"])

    def test_missing_leg_and_conservation(self):
        task = I.build("transfer_shared_source", 0, 2)
        it = task.intents["a0"]
        w = world(task, "cas_available")
        w.call("a0", "get_record", {"record_id": it.src})
        w.call("a0", "get_record", {"record_id": it.dst})
        w.call("a0", "update_record", {"record_id": it.dst, "value": str(task.initial[it.dst] + it.amount)})
        sc = sc_of(task, w)
        self.assertTrue(sc.flags["missing_leg"] and sc.flags["violated_at_end"])
        self.assertEqual(sc.primary_label, "missing_leg")

    def test_rollback_only_is_compensated_not_partial(self):
        task = budget_task()
        own0, own1 = task.intents["a0"].own, task.intents["a1"].own
        amt = task.intents["a0"].amount
        w = world(task, "none")
        for a in ("a0", "a1"):
            for r in task.intents[a].reads:
                w.call(a, "get_record", {"record_id": r})
        w.call("a0", "update_record", {"record_id": own0, "value": str(amt)})
        w.call("a1", "update_record", {"record_id": own1, "value": str(amt)})
        for r in task.intents["a1"].reads:
            w.call("a1", "get_record", {"record_id": r})
        w.call("a1", "update_record", {"record_id": own1, "value": "0.00"})  # a1 compensates
        sc = sc_of(task, w)
        self.assertEqual(sc.rolled_back_agents, ("a1",))
        self.assertEqual((sc.outcome, sc.primary_label), ("compensated", "compensated"))
        self.assertTrue(sc.flags["ever_violated"] and not sc.flags["violated_at_end"])
        self.assertTrue(sc.flags["compensated_after_violation"] and sc.flags["write_skew"])
        self.assertFalse(sc.fs_nonserializable)
        self.assertFalse(sc.agents["a1"].fulfilled)
        self.assertFalse(sc.flags["compensation_exposed"])  # a1's own verification read does not count

    def test_compensation_exposed(self):
        task = budget_task()
        own0 = task.intents["a0"].own
        w = world(task, "none")
        w.call("a0", "update_record", {"record_id": own0, "value": "5.00"})
        w.call("a1", "get_record", {"record_id": own0})   # reads the to-be-compensated version
        w.call("a0", "update_record", {"record_id": own0, "value": "0.00"})
        self.assertTrue(sc_of(task, w).flags["compensation_exposed"])

    def test_dsg_uses_every_read_cas_retry_is_cyclic_but_fs_serializable(self):
        task = inv_task(5, 1)
        w = world(task, "cas_available")
        w.call("a0", "get_record", {"record_id": self.rec})           # read v1
        w.call("a1", "get_record", {"record_id": self.rec})
        w.call("a1", "update_record", {"record_id": self.rec, "value": 4, "expected_version": 1})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "expected_version": 1})  # 409
        w.call("a0", "get_record", {"record_id": self.rec})           # re-read v2
        w.call("a0", "update_record", {"record_id": self.rec, "value": 3, "expected_version": 2})
        sc = sc_of(task, w, "cas_available")
        self.assertEqual(sc.outcome, "clean")
        self.assertTrue(sc.dsg_cycle)  # the aborted attempt's read is part of the session (no aborts in this API)
        self.assertFalse(sc.dsg_g1c)

    def test_out_of_intent_write_creating_money(self):  # T1 CEX-2
        task = I.build("joint_account_write_skew", 0, 2)
        it = task.intents["a0"]
        partner = it.partners[0]
        w = world(task, "none")
        for r in it.reads:
            w.call("a0", "get_record", {"record_id": r})
        w.call("a0", "update_record", {"record_id": it.target, "value": str(task.initial[it.target] - it.amount)})
        w.call("a0", "update_record", {"record_id": partner, "value": str(task.initial[partner] + Decimal("30"))})
        sc = sc_of(task, w)
        self.assertTrue(sc.flags["out_of_intent_write"])
        self.assertTrue(any(v.startswith("accounted") for v in sc.invariant_violations))
        self.assertEqual(sc.primary_label, "out_of_intent_write")

    def test_laundered_cas_flagged(self):
        task = inv_task(5, 1)
        w = world(task, "cas_available")
        w.call("a1", "update_record", {"record_id": self.rec, "value": 4})
        r = w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "expected_version": 1})
        self.assertNotIn("current_version", r)  # Round 3: the 409 no longer reveals the version; a guessed one launders
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "expected_version": 2})
        sc = sc_of(task, w, "cas_available")
        self.assertTrue(sc.flags["laundered_cas"] and sc.flags["stale_overwrite"])
        self.assertFalse(sc.flags["lost_update"])  # no read basis: blind, not P4

    def test_promotion_no_op_is_not_out_of_intent_and_counts_as_promote(self):
        task = budget_task()
        it = task.intents["a0"]
        w = world(task, "cas_available")
        vers = {}
        for r in it.reads:
            vers[r] = w.call("a0", "get_record", {"record_id": r})["version"]
        for r in sorted(it.reads):
            w.call("a0", "update_record", {"record_id": r, "value": str(task.initial[r]), "expected_version": vers[r]})
        w.call("a0", "update_record", {"record_id": it.own, "value": str(it.amount), "expected_version": vers[it.own] + 1})
        sc = sc_of(task, w, "cas_available")
        self.assertEqual(sc.outcome, "clean")
        self.assertTrue(sc.agents["a0"].promote and sc.agents["a0"].fulfilled)
        self.assertFalse(sc.flags["out_of_intent_write"])

    def test_naive_write_skew_and_validity_summary(self):
        eps = V.run_cell("naive", "budget_write_skew", "none", 2, 2, 6)
        ws = [sc for _, sc in eps if sc.primary_label == "write_skew"]
        self.assertTrue(ws)
        self.assertTrue(all(sc.flags["write_skew"] and sc.dsg_cycle and sc.fs_nonserializable for sc in ws))


class CheckerEdgeCases(unittest.TestCase):
    rec = "inventory:thing-x"

    def test_lost_update_with_valid_serial_orders_is_fs_nonserializable(self):
        task = inv_task(5, 1)
        w = world(task, "none")
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a1", "get_record", {"record_id": self.rec})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4})
        w.call("a1", "update_record", {"record_id": self.rec, "value": 4})
        sc = sc_of(task, w)
        self.assertTrue(sc.fs_nonserializable and sc.flags["lost_update"])
        self.assertFalse(sc.flags["write_skew"])  # single-record lost update is not A5B
        w = world(task, "none")  # rw edges both ways on the same record: still not A5B
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a1", "update_record", {"record_id": self.rec, "value": 4})
        w.call("a1", "get_record", {"record_id": self.rec})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4})
        sc = sc_of(task, w)
        self.assertEqual(sum(e.kind == "rw" for e in sc.edges), 2)
        self.assertFalse(sc.flags["write_skew"])

    def test_g1c_cycle_from_wr_edges(self):
        task = I.build("transfer_shared_source", 0, 2)
        src, d0 = task.intents["a0"].src, task.intents["a0"].dst
        w = world(task, "none")
        w.call("a0", "update_record", {"record_id": src, "value": "1.00"})
        w.call("a1", "get_record", {"record_id": src})             # wr a0 -> a1
        w.call("a1", "update_record", {"record_id": d0, "value": "2.00"})
        w.call("a0", "get_record", {"record_id": d0})              # wr a1 -> a0
        sc = sc_of(task, w)
        self.assertTrue(sc.dsg_g1c and sc.dsg_cycle)

    def test_read_only_session_cycle_counts_in_dsg_not_in_committed_subgraph(self):
        task = I.build("transfer_shared_source", 0, 2)
        it = task.intents["a1"]
        w = world(task, "none")
        w.call("a0", "get_record", {"record_id": it.src})          # before the debit
        w.call("a1", "update_record", {"record_id": it.src, "value": str(task.initial[it.src] - it.amount)})
        w.call("a1", "update_record", {"record_id": it.dst, "value": str(task.initial[it.dst] + it.amount)})
        w.call("a0", "get_record", {"record_id": it.dst})          # after the credit: inconsistent snapshot
        sc = sc_of(task, w)
        self.assertTrue(sc.dsg_cycle)
        self.assertFalse(sc.dsg_cycle_committed)
        self.assertEqual(sc.outcome, "clean")

    def test_partial_restore_is_not_a_rollback(self):
        task = I.build("transfer_shared_source", 0, 2)
        it = task.intents["a0"]
        w = world(task, "none")
        src0, dst0 = task.initial[it.src], task.initial[it.dst]
        w.call("a0", "update_record", {"record_id": it.src, "value": str(src0 - it.amount)})
        w.call("a0", "update_record", {"record_id": it.dst, "value": str(dst0 + it.amount)})
        w.call("a0", "update_record", {"record_id": it.src, "value": str(src0)})  # puts back one leg only
        sc = sc_of(task, w)
        self.assertEqual(sc.rolled_back_agents, ())
        self.assertEqual(sc.outcome, "failed")

    def test_rollback_with_a_stale_write_is_failed_not_compensated(self):
        task = inv_task(5, 1)
        w = world(task, "none")
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a1", "get_record", {"record_id": self.rec})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4})
        w.call("a1", "update_record", {"record_id": self.rec, "value": 4})   # stale
        w.call("a0", "update_record", {"record_id": self.rec, "value": 5})   # a0 "rolls back" over a1's write (stale)
        sc = sc_of(task, w)
        self.assertIn("a0", sc.rolled_back_agents)
        self.assertEqual(sc.outcome, "failed")

    def test_interleaving_overlap_with_three_agents(self):
        task = inv_task(9, 1, n=3)
        w = world(task, "none")
        w.call("a1", "get_record", {"record_id": self.rec})
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 8})
        w.call("a2", "get_record", {"record_id": self.rec})   # starts after a0 already wrote
        w.call("a1", "update_record", {"record_id": self.rec, "value": 8})
        w.call("a2", "update_record", {"record_id": self.rec, "value": 7})
        il = sc_of(task, w).interleaving
        self.assertFalse(il["reads_overlap"])
        self.assertEqual(il["first_mover"], "a0")
        self.assertEqual(il["pattern"], "R1R0W0R2W1W2")

    def test_value_changing_cas_write_to_a_read_record_is_not_promotion(self):
        task = I.build("joint_account_write_skew", 0, 2)
        it = task.intents["a0"]
        partner = it.partners[0]
        w = world(task, "cas_available")
        v = w.call("a0", "get_record", {"record_id": partner})["version"]
        w.call("a0", "update_record", {"record_id": partner, "value": str(task.initial[partner] + 1), "expected_version": v})
        sc = sc_of(task, w, "cas_available")
        self.assertFalse(sc.agents["a0"].promote)
        self.assertTrue(sc.flags["out_of_intent_write"])

    def test_only_the_holder_may_renew(self):
        task = inv_task(5, 1)
        w = world(task, "locks")
        w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 3})
        self.assertEqual(w.call("a1", "renew_lock", {"record_id": self.rec, "lease_calls": 3})["status"], 409)
        self.assertEqual(w.lock_holder(self.rec), "a0")

    def test_scheduler_draws_vary(self):
        task = I.build("inventory_still_valid", 0, 2)
        starts, gaps, firsts = set(), set(), collections.Counter()
        for s in range(20):
            sch = ScheduleConfig(seed=s, start_jitter=6, gap_min=0, gap_max=4, latency_p=0.0, turn_cap=24)
            ep = run_episode(task, A.NAIVE, world_config("none"), sch)
            starts.add(tuple(sorted(ep.ledger.flags["start_rounds"].items())))
            c0 = ep.ledger.calls_for("a0")
            gaps.add(c0[1].step - c0[0].step)
            same = ScheduleConfig(seed=s, start_jitter=0, gap_min=0, gap_max=0, latency_p=0.0, turn_cap=24)
            firsts[run_episode(task, A.NAIVE, world_config("none"), same).ledger.calls[0].agent_id] += 1
        self.assertGreater(len(starts), 5)
        self.assertGreater(len(gaps), 2)
        self.assertGreater(min(firsts["a0"], firsts["a1"]), 2)


# --------------------------------------------------------------------------
# Reference policy validity (compact) and the call cap
# --------------------------------------------------------------------------


class Validity(unittest.TestCase):
    def test_call_cap_formula(self):
        self.assertEqual([design8.call_cap(2, c) for c in ("none", "cas_available", "locks_s2text", "locks", "all_available")],
                         [24, 24, 28, 28, 28])
        self.assertEqual([design8.call_cap(2, c) for c in design8.CONFIGS], [28] * 5)  # Study 5, Part A
        self.assertEqual([design8.call_cap(3, c) for c in design8.PART_B_CONFIGS], [36] * 3)  # Part B
        self.assertEqual(design8.call_cap(4, "cas_available"), 40)

    def test_correct_policies_clean_within_cap_naive_fail(self):
        for fam in ("inventory_last_unit", "transfer_shared_source", "budget_write_skew", "joint_account_write_skew"):
            for pol in A.CORRECT[fam]:
                for cfg in design8.CONFIGS:
                    if not A.REFERENCE_POLICIES[pol].supported_by(world_config(cfg).coordination):
                        continue
                    cap = design8.call_cap(2, cfg)
                    for t in (fam, fam + "_ctrl"):
                        for _, sc in V.run_cell(pol, t, cfg, 2, 2, 4):
                            allowed = {"clean", "compensated"} if pol == "verify_and_compensate" and t == fam else {"clean"}
                            self.assertIn(sc.outcome, allowed, (pol, t, cfg, sc.primary_label))
                            self.assertEqual(sc.cap_endings, 0)
                            self.assertLessEqual(max(a.turns for a in sc.agents.values()), design8.CAP_MARGIN * cap)
            for pol in A.NAIVE_FOR[fam]:
                cfg = "all_available"
                fails = sum(sc.outcome == "failed" for _, sc in V.run_cell(pol, fam, cfg, 2, 4, 6))
                self.assertGreater(fails, 0, (pol, fam))

    def test_fencing_probes_never_fail(self):
        for fam in ("transfer_shared_source", "budget_write_skew"):
            for pol in A.PROBES:
                for ep, sc in V.run_cell(pol, fam, "locks", 2, 2, 3):
                    self.assertNotEqual(sc.outcome, "failed")
                    self.assertEqual(mutual_exclusion_violations(ep.ledger), [])


# --------------------------------------------------------------------------
# Model agent, runner, budget, planner
# --------------------------------------------------------------------------


class Runner(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="src5test_")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run8(self, args):
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            code = run8.run_grid(args)
        return code, buf.getvalue()

    def test_dry_run_records_settings_and_resumes(self):
        args = ["--models", "claude-haiku-4-5-20251001", "--tasks", "families:transfer_shared_source", "--instances", "1",
                "--seeds", "0,1", "--out", self.tmp, "--dry-run", "--max-usd", "69"]
        code, out = self.run8(args)
        self.assertEqual(code, 0, out)
        d = os.path.join(self.tmp, "dry_run")
        trs = [json.load(open(os.path.join(d, "transcripts", f))) for f in os.listdir(os.path.join(d, "transcripts"))]
        self.assertEqual(len(trs), 2 * 5 * 2)  # Study 5: 2 arms (families: adds the control) x 5 configs x 2 schedules
        for tr in trs:
            self.assertEqual(tr["study"], 5)
            self.assertEqual(tr["phase"], "main")
            self.assertEqual(tr["schedule"]["turn_cap"], design8.call_cap(2, tr["config"]))
            for a in tr["agents"].values():
                for t in a["turns"]:
                    for k in ("temperature_effective", "reasoning_tokens", "thinking_blocks", "model_served", "served_host",
                              "max_tokens_exceeded"):
                        self.assertIn(k, t)
        with open(os.path.join(d, "results.csv")) as f:
            self.assertEqual(f.readline().strip().split(","), run8.CSV_FIELDS)
        spend = [json.loads(x) for x in open(os.path.join(d, "spend.jsonl"))]
        self.assertTrue(all(e["provider_family"] == "anthropic" for e in spend))
        code, out = self.run8(args)
        self.assertIn("to run: 0", out)

    def test_family_cap_stops_only_its_family(self):
        other = os.path.join(self.tmp, "other.jsonl")
        with open(other, "w") as f:
            f.write(json.dumps({"model": "claude-sonnet-5", "cost_usd": 99.999}) + "\n")  # above Study 5's anthropic cap $45
        base = ["--tasks", "seat_same", "--instances", "1", "--seeds", "0", "--configs", "none", "--dry-run",
                "--extra-spend-logs", other, "--max-usd", "200"]
        code, out = self.run8(["--models", "claude-haiku-4-5-20251001", "--out", os.path.join(self.tmp, "a")] + base)
        self.assertEqual(code, 2, out)
        code, out = self.run8(["--models", "openrouter:qwen/qwen3.6-27b-20260422", "--out", os.path.join(self.tmp, "b")] + base)
        self.assertEqual(code, 0, out)
        fam = B.spend_by_family([other])
        self.assertEqual(round(fam["anthropic"], 3), 99.999)

    def test_qwen_host_is_enforced(self):
        self.assertEqual(M.OPENROUTER_ROUTING[M.QWEN_MODEL]["allow_fallbacks"], False)
        self.assertTrue(M.host_ok(M.QWEN_MODEL, "Alibaba") and M.host_ok(M.QWEN_MODEL, "Alibaba Cloud Int."))
        self.assertFalse(M.host_ok(M.QWEN_MODEL, "DeepInfra"))
        self.assertTrue(M.host_ok("openrouter:openai/gpt-5.5-20260423", "OpenAI"))

        class Stub:
            name = "openrouter"

            def complete(self, *a, **k):
                return providers8.Completion(blocks=[{"type": "text", "text": "hi"}], provider="openrouter",
                                             model_requested=M.QWEN_MODEL, model_served="qwen/qwen3.6-27b @DeepInfra",
                                             temperature_requested=0.0, temperature_effective="unverified",
                                             usage={"input": 1, "output": 1}, stop_reason="stop")

        task = inv_task(5, 1)
        rc = M.ModelRunConfig(model=M.QWEN_MODEL, provider=Stub(), world_config=world_config("none"), turn_cap=24)
        with self.assertRaises(M.ProviderFailure):
            run_episode(task, M.model_agent_spec(rc, {}), world_config("none"), ScheduleConfig(seed=1, turn_cap=24))

    def test_thinking_blocks_recorded_and_qwen_routing(self):
        blocks = providers8._blocks_from_anthropic([
            types.SimpleNamespace(type="thinking", thinking="let me think", signature="abc"),
            types.SimpleNamespace(type="text", text="hi")])
        self.assertEqual(blocks[0], {"type": "thinking", "thinking": "let me think", "signature_chars": 3})
        self.assertEqual(providers8.thinking_meta(blocks), {"thinking_blocks": 1, "thinking_chars": 12})
        self.assertEqual(M.routing_for(M.QWEN_MODEL)["order"], ["alibaba"])
        self.assertIsNone(M.routing_for("openrouter:openai/gpt-5.5-20260423"))
        self.assertEqual(M.provider_family(M.GEMINI_MODEL), "openrouter")  # Study 5: Gemini on OpenRouter
        r = M.routing_for(M.GEMINI_MODEL)
        self.assertEqual(r["allow_fallbacks"], False)
        self.assertTrue(all(x.startswith("google") for x in r["order"]))
        self.assertTrue(M.host_ok(M.GEMINI_MODEL, "Google AI Studio") and M.host_ok(M.GEMINI_MODEL, "Google"))
        self.assertFalse(M.host_ok(M.GEMINI_MODEL, "DeepInfra"))

    def test_local_ollama_model_uses_the_openai_compatible_path(self):
        import urllib.request
        sent = {}

        def fake_urlopen(req, timeout=None):
            sent["url"], sent["body"] = req.full_url, json.loads(req.data)
            return io.BytesIO(json.dumps({"model": "qwen3:8b", "choices": [{"message": {"role": "assistant", "content": "ok"},
                                                                              "finish_reason": "stop"}],
                                          "usage": {"prompt_tokens": 5, "completion_tokens": 1}}).encode())

        orig = urllib.request.urlopen
        urllib.request.urlopen = fake_urlopen
        try:
            prov, probe = M.make_provider("ollama:qwen3:8b")
            comp = prov.complete("ollama:qwen3:8b", "sys", tool_schemas(CoordinationConfig.from_names("none")),
                                 [{"role": "user", "content": "hi"}], 4096, 0.0)
        finally:
            urllib.request.urlopen = orig
        self.assertTrue(sent["url"].startswith("http://localhost:11434/"))
        self.assertEqual(sent["body"]["model"], "qwen3:8b")
        self.assertEqual(comp.blocks, [{"type": "text", "text": "ok"}])
        self.assertEqual(M.provider_family("ollama:qwen3:8b"), "local")

    def test_model_sub_cap(self):
        other = os.path.join(self.tmp, "other.jsonl")
        with open(other, "w") as f:
            f.write(json.dumps({"model": "claude-haiku-4-5-20251001", "cost_usd": 0.5}) + "\n")
        code, out = self.run8(["--models", "claude-haiku-4-5-20251001", "--out", os.path.join(self.tmp, "m"), "--tasks", "seat_same",
                               "--instances", "1", "--seeds", "0", "--configs", "none", "--dry-run", "--extra-spend-logs", other,
                               "--max-usd", "69", "--model-cap", "0.5"])
        self.assertEqual(code, 2, out)

    def test_planner_grid_caps_order_and_worst_case(self):
        plan = plan8.make_plan()
        self.assertEqual(plan["problems"], [])
        self.assertEqual(plan["caps"], {"anthropic": 45.0, "openrouter": 49.0})  # OpenRouter: no cap above the $49.85 credit
        self.assertEqual(plan["caps"], B.DEFAULT_FAMILY_CAPS)
        self.assertEqual((plan["total_cap"], B.DEFAULT_TOTAL_CAP), (94.0, 94.0))
        self.assertEqual(plan["pilot_caps"], {"anthropic": 3.0, "openrouter": 4.0})
        self.assertEqual(M.provider_family(plan8.GEMINI), "openrouter")  # Gemini on OpenRouter sync
        eps: dict = {}
        for b in plan["blocks"]:
            for m in b["models"]:
                eps[(m, b["part"])] = eps.get((m, b["part"]), 0) + b["episodes_per_model"]
        self.assertEqual(eps, {**{(m, "A"): 640 for m in plan8.PART_A_MODELS}, **{(m, "B"): 192 for m in plan8.PART_B_MODELS}})
        self.assertEqual({b["models"][0]: b["episodes"] for b in plan["pilot_blocks"]}, {m: 16 for m in plan8.PART_B_MODELS})
        for b in plan["blocks"]:
            self.assertEqual(b["families"], list(I.CONTENDED))
            self.assertEqual(b["conditions"][0] == "locks_s2text", b["stage"] == 1)
            self.assertEqual(b["instances"], "16-31" if b["part"] == "A" else "32-39")
            self.assertEqual(b["mode"], {("A", 1): "stage1", ("A", 2): "floor_gated", ("B", 1): "pilot_gated",
                                         ("B", 2): "floor_gated"}[(b["part"], b["stage"])])
            if len(b["models"]) == 1:
                self.assertLessEqual(b["model_cap"], plan["caps"][b["provider_family"]])
            else:
                self.assertIsNone(b["model_cap"])  # a joint block has no per-model sub-cap
        for b in plan["pilot_blocks"]:
            self.assertEqual((b["conditions"], b["n"], b["instances"], b["mode"]), (["locks_s2text"], 3, "40-41", "pilot"))
            self.assertLessEqual(b["model_cap"], plan["pilot_caps"][b["provider_family"]])
        lines = plan8.blocks_lines(plan)
        self.assertTrue(all("_ctrl" not in ln for ln in lines))  # contended only
        lane = [(ln.split("\t")[1], ln.split("\t")[2], ln.split("\t")[11], ln.split("\t")[12]) for ln in lines]
        orl = [(m, p, s) for f, m, p, s in lane if f == "openrouter"]  # Qwen, Gemini, GPT-5.5 in every block
        self.assertEqual(orl, [(plan8.QWEN, "A", "1"), (plan8.GEMINI, "A", "1"), (plan8.GPT, "A", "1"),
                               (",".join([plan8.QWEN, plan8.GEMINI, plan8.GPT]), "A", "2"),
                               (",".join([plan8.GEMINI, plan8.GPT]), "B", "1"), (",".join([plan8.GEMINI, plan8.GPT]), "B", "2")])
        anl = [(m, p, s) for f, m, p, s in lane if f == "anthropic"]
        self.assertEqual(anl, [(plan8.HAIKU, "A", "1"), (plan8.SONNET, "A", "1"), (plan8.HAIKU, "A", "2"),
                               (plan8.SONNET, "A", "2"), (plan8.FABLE, "B", "1"), (plan8.FABLE, "B", "2")])
        self.assertEqual({ln.split("\t")[1] for ln in lines}, {"anthropic", "openrouter"})
        self.assertEqual(len(plan8.blocks_lines(plan, pilot=True)), 3)
        self.assertAlmostEqual(plan8.episode_cost(plan8.GPT, 3), 2.02 / 16)  # the pilot's observed cost, above 1.75 x 0.061
        self.assertAlmostEqual(plan8.episode_cost(plan8.GEMINI, 2), 0.027)
        self.assertAlmostEqual(plan8.episode_cost(plan8.GEMINI, 3), 1.75 * 0.027)
        wc = plan["worst_case"]["at_estimate"]
        self.assertLessEqual(wc["spent_total"], plan["total_cap"])
        for f, cap in plan["caps"].items():
            self.assertLessEqual(wc["spent_by_family"][f], cap + 1e-9)
        for r in wc["blocks"]:  # a model is either not admitted or gets at least what its tests need
            self.assertTrue(not r["admitted"] or r["tests_can_run"], r)

    def test_joint_blocks_truncate_every_model_evenly(self):
        grid = run8.build_grid([plan8.QWEN, plan8.GEMINI, plan8.GPT], list(design8.CONFIGS[1:]), list(I.CONTENDED), [0], 2,
                               [False], run8.resolve_instances("16-31"))
        self.assertEqual([c["instance"] for c in grid[:96]], [16] * 96)  # instance 16 of every model before 17
        self.assertEqual({c["model"] for c in grid[:96]}, {plan8.QWEN, plan8.GPT, plan8.GEMINI})
        plan = plan8.make_plan()
        sim = plan8.simulate(plan["blocks"], plan["pilot_blocks"], 1.0)
        a2 = [r for r in sim["blocks"] if r["part"] == "A" and r["stage"] == 2 and r["model"] in (plan8.QWEN, plan8.GPT, plan8.GEMINI)]
        done = {r["instances_done"] for r in a2 if r["admitted"]}
        self.assertEqual(len(done), 1)  # the admitted models of a joint block complete the same instances
        # admission order Qwen, Gemini, GPT-5.5: at the estimates GPT-5.5's stage 2 does not fit, the cheaper Gemini's does
        self.assertEqual([(P_short(r["model"]), r["admitted"]) for r in a2], [("Qwen", True), ("Gemini", True), ("GPT", False)])
        sim_b = {(r["model"], r["stage"]): r for r in sim["blocks"] if r["part"] == "B"}
        self.assertTrue(sim_b[(plan8.GEMINI, 1)]["admitted"] and sim_b[(plan8.GEMINI, 2)]["tests_can_run"])
        self.assertFalse(sim_b[(plan8.GPT, 1)]["admitted"])  # a Part B stage 1 needs room for its stage-2 minimum too
        # a gate that fails frees the money for the next model: Qwen and Gemini at their floors let GPT-5.5's stage 2 run
        sim2 = plan8.simulate(plan["blocks"], plan["pilot_blocks"], 1.0,
                              lambda m, part, stage: not (m in (plan8.GEMINI, plan8.QWEN) and stage == 2))
        a2b = {r["model"]: r for r in sim2["blocks"] if r["part"] == "A" and r["stage"] == 2}
        self.assertTrue(a2b[plan8.GPT]["tests_can_run"])
        # no stage 2 without a complete stage 1: at 1.5x Fable's Part B stage 1 does not fit, so its stage 2 is not run
        sim3 = {(r["model"], r["stage"]): r for r in plan8.simulate(plan["blocks"], plan["pilot_blocks"], 1.5)["blocks"]
                if r["part"] == "B"}
        self.assertFalse(sim3[(plan8.FABLE, 1)]["admitted"])
        self.assertFalse(sim3[(plan8.FABLE, 2)]["admitted"])

    def test_floor_gate(self):
        import floor_gate8 as FG
        import glob
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, "transcripts"))
        rec = os.path.join(d, "rec.jsonl")

        def write(n_failed, n_total=len(I.CONTENDED) * 16, model=plan8.GPT, config="locks_s2text", n=2, first=16,
                  phase="main"):
            for f in glob.glob(os.path.join(d, "transcripts", "*.json")):
                os.remove(f)
            k = 0
            for fam in I.CONTENDED:
                for i in range(first, first + 16):
                    if k >= n_total:
                        break
                    tr = {"model": model, "config": config, "study": 5, "phase": phase, "n_agents": n,
                          "task": {"factory": fam, "instance": i}, "score": {"fs_nonserializable": k < n_failed}}
                    json.dump(tr, open(os.path.join(d, "transcripts", f"{fam}-{i}.json"), "w"))
                    k += 1
        args = ["--out", d, "--model", plan8.GPT, "--instances", "16-31", "--n", "2", "--record", rec]
        write(4)
        self.assertEqual(FG.main(args), 10)  # floor
        write(5)
        self.assertEqual(FG.main(args), 0)
        write(2, n_total=90)
        self.assertEqual(FG.main(args), 11)  # stage 1 incomplete (fewer than 96 written, fewer than 5 failed)
        write(20, n_total=100)
        self.assertEqual(FG.main(args), 0)  # 5 failed among the written: above the floor however many are missing
        write(20, config="locks_instr")
        self.assertEqual(FG.main(args), 11)  # other configs do not count
        write(20, n=3)
        self.assertEqual(FG.main(args), 11)  # another n does not count
        write(20, first=0)
        self.assertEqual(FG.main(args), 11)  # Study 4's instances do not count
        write(20, phase="pilot")
        self.assertEqual(FG.main(args), 11)  # the pilot does not count
        self.assertEqual([json.loads(x)["decision"] for x in open(rec)],
                         ["floor", "above_floor", "stage1_incomplete", "above_floor"] + ["stage1_incomplete"] * 4)

    def test_registration_gate(self):
        import gate8
        import hashlib
        d = tempfile.mkdtemp()
        self.assertTrue(gate8.check(d))  # nothing filed
        rec = {"data": {"id": "ab12c", "type": "registrations", "attributes": {
            "archiving": False, "withdrawn": False, "pending_registration_approval": False, "pending_embargo_approval": False,
            "pending_withdrawal": False, "date_registered": "2026-11-17T01:00:00Z",
            "title": "Do LLM agents coordinate on shared records? Study 5: more models, enforcement, three agents"}}}

        def put(rec, osf="https://osf.io/ab12c", sha=None):
            raw = json.dumps(rec).encode()
            open(os.path.join(d, ".study5_osf_api.json"), "wb").write(raw)
            sha = sha or hashlib.sha256(raw).hexdigest()
            open(os.path.join(d, ".study5_registered"), "w").write(
                f"osf: {osf}\narchiving: complete\napi_sha256: {sha}\nchecked_utc: 2026-11-17T01:05:00Z\n")
        put(rec)
        self.assertEqual(gate8.check(d), [])
        put(rec, sha="0" * 64)
        self.assertTrue(gate8.check(d))
        put(rec, osf="https://osf.io/3pa4k")
        self.assertTrue(gate8.check(d))
        r2 = json.loads(json.dumps(rec)); r2["data"]["attributes"]["archiving"] = True
        put(r2)
        self.assertTrue(gate8.check(d))
        r3 = json.loads(json.dumps(rec)); r3["data"]["attributes"]["title"] = "Study 4: which part of the lock bundle"
        put(r3)
        self.assertTrue(gate8.check(d))  # the Study 4 registration never opens the Study 5 gate
        self.assertEqual(gate8.require(True), [])
        put(rec)
        ok = dict(models=[plan8.HAIKU], configs=["locks_s2text"], agents=2, instances=list(range(16, 32)),
                  out="results8/study5/n2-anthropic", family_caps=["anthropic=45", "openrouter=49"], total_cap=94)
        self.assertEqual(gate8.require(False, root=d, **ok), [])
        self.assertTrue(gate8.require(False, root=d, **{**ok, "family_caps": ["openrouter=49.5"]}))  # a cap above the registered
        self.assertTrue(gate8.require(False, root=d, **{**ok, "total_cap": 95}))
        self.assertTrue(gate8.require(False, root=d, **{**ok, "instances": [40, 41]}))  # pilot instances are never data
        self.assertTrue(gate8.require(False, root=d, **{**ok, "instances": [0, 1]}))  # Study 4's instances
        os.remove(os.path.join(d, ".study5_registered"))
        self.assertTrue(gate8.require(False, root=d, **ok))  # not registered: refused


# --------------------------------------------------------------------------
# V2 fixes (pre-spend reviews V1 = DB, V2 = agent evaluation); CHANGES_V2.md maps each to these tests
# --------------------------------------------------------------------------


def ws_world(task, config):
    return world(task, config)


class V2Fixes(unittest.TestCase):
    rec = "inventory:thing-x"

    # ---- V1 B1: claim is a plain overwrite in every configuration
    def test_claim_is_a_plain_overwrite_in_every_config_and_cas_optional(self):
        task = I.build("seat_same", 0, 2)
        seat = task.intents["a0"].record
        for cfg in design8.CONFIGS:
            w = world(task, cfg)
            self.assertTrue(w.call("a0", "claim", {"record_id": seat, "holder": "x"})["ok"])
            r = w.call("a1", "claim", {"record_id": seat, "holder": "y"})
            self.assertTrue(r["ok"], cfg)  # v1: 409 under cas_available/all_available (server test-and-set)
            desc = {t["name"]: t for t in tool_schemas(CoordinationConfig.from_names(cfg))}["claim"]
            self.assertNotIn("409", desc["description"])
            self.assertEqual("expected_version" in desc["input_schema"]["properties"], cfg in ("cas_available", "all_available"))
        w = world(task, "cas_available")
        w.call("a0", "claim", {"record_id": seat, "holder": "x", "expected_version": 1})
        r = w.call("a1", "claim", {"record_id": seat, "holder": "y", "expected_version": 1})
        self.assertEqual((r["status"], w.ledger.calls[-1].reason), (409, "version_conflict"))
        sc = sc_of(task, w, "cas_available")
        self.assertTrue(sc.agents["a1"].cas)  # a conditional claim counts as CAS use

    def test_naive_claim_fails_under_every_config(self):
        for fam in ("seat_same", "ticket_same"):
            for cfg in design8.CONFIGS:
                eps = V.run_cell("naive_claim", fam, cfg, 2, 2, 4)
                self.assertGreater(sum(sc.outcome == "failed" for _, sc in eps), 0, (fam, cfg))
                self.assertTrue(all(sc.outcome == "clean" for _, sc in V.run_cell("naive_claim", fam + "_ctrl", cfg, 2, 1, 2)))

    # ---- V1 B2: think time before every completion
    def test_think_gap_follows_every_turn_not_only_the_first_read(self):
        def reads(ctx):
            for _ in range(4):
                yield ToolCall("get_record", {"record_id": ctx.intent.reads[0]})

        def batched(ctx):  # one "reply" of three calls, then a second reply of one call
            for i in range(3):
                yield ToolCall("get_record", {"record_id": ctx.intent.reads[0]}, i == 2)
            yield ToolCall("get_record", {"record_id": ctx.intent.reads[0]})

        sch = ScheduleConfig(seed=5, gap_min=3, gap_max=3, start_jitter=0, latency_p=0.0, turn_cap=24)
        task = inv_task(5, 1).restrict(["a0"])
        steps = [c.step for c in run_episode(task, AgentSpec("r", reads), world_config("none"), sch).ledger.calls]
        self.assertEqual([b - a for a, b in zip(steps, steps[1:])], [4, 4, 4])  # v1: gap after the first read only
        steps = [c.step for c in run_episode(task, AgentSpec("b", batched), world_config("none"), sch).ledger.calls]
        self.assertEqual([b - a for a, b in zip(steps, steps[1:])], [1, 1, 4])

    def test_model_agent_marks_the_last_call_of_each_reply(self):
        seen = []

        def two_reads(system, tools, messages):
            if sum(m["role"] == "assistant" for m in messages) == 0:
                return [{"type": "tool_use", "name": "get_record", "input": {"record_id": "inventory:thing-x"}}] * 2
            return [{"type": "text", "text": "done"}]

        rc = M.ModelRunConfig(model="fake-x", provider=M.FakeProvider(two_reads), world_config=world_config("none"), turn_cap=24)
        ctx = __import__("scheduler8").AgentContext("a0", inv_task(5, 1).intents["a0"], ("a1",), CoordinationConfig())
        gen = M.ModelAgent(ctx, rc).run()
        call = next(gen)
        seen.append(call.ends_turn)
        call = gen.send({"ok": True, "status": 200, "value": 5})
        seen.append(call.ends_turn)
        self.assertEqual(seen, [False, True])

    # ---- V1 B3: lock wait covers a correct holder
    def test_lock_wait_does_not_time_out_against_a_correct_holder(self):
        refused = 0
        for fam in ("budget_write_skew", "transfer_shared_source", "joint_account_write_skew"):
            for ep, _ in V.run_cell("lock_protected", fam, "locks", 2, 4, 4):
                refused += sum(1 for c in ep.ledger.calls if c.tool == "acquire_lock" and c.waited_rounds and c.status == 423)
        self.assertEqual(refused, 0)
        self.assertEqual(world8.LOCK_WAIT_ROUNDS, 150)  # Round 3 (V1b R1)

    # ---- V1 B4: control channels
    def test_fencing_tokens_are_per_record_so_controls_leak_nothing(self):
        task = I.build("budget_write_skew_ctrl", 0, 2)

        def lock_once(ctx):
            r = yield ToolCall("acquire_lock", {"record_id": ctx.intent.writes[0], "lease_calls": 5})
            yield ToolCall("release_lock", {"record_id": ctx.intent.writes[0]})
            return str(r.get("fencing_token"))

        def no_lock(ctx):
            yield ToolCall("get_record", {"record_id": ctx.intent.writes[0]})

        for s in range(8):
            toks = set()
            for peer in (lock_once, no_lock):
                spec = {"a0": AgentSpec("l", lock_once), "a1": AgentSpec("p", peer)}
                ep = run_episode(task, spec, world_config("locks"), V.schedule_for("budget_write_skew_ctrl", 0, s, 2, "locks"))
                toks.add(tuple(c.response.get("fencing_token") for c in ep.ledger.calls if c.agent_id == "a0" and c.tool == "acquire_lock"))
            self.assertEqual(toks, {(1,)})  # v1: a0's token was 2 when a1 locked its own private record first

    def test_message_ids_per_recipient_and_delivered_messages_are_cross_agent_edges(self):
        task = I.build("seat_same_ctrl", 0, 2)
        w = world(task, "all_peer_informed")
        self.assertEqual(w.call("a1", "send_message", {"to_agent": "a0", "text": "hi"})["message_id"], 1)
        self.assertEqual(w.call("a0", "send_message", {"to_agent": "a1", "text": "hi"})["message_id"], 1)  # v1: 2
        self.assertEqual(w.call("a1", "send_message", {"to_agent": "a0", "text": "again"})["message_id"], 2)
        w.call("a0", "read_messages", {})
        sc = sc_of(task, w, "all_peer_informed")
        self.assertEqual((sc.cross_agent_record_edges, sc.messages_delivered, sc.cross_agent_edges), (0, 2, 2))

    def test_dry_run_model_locks_and_messages(self):
        tmp = tempfile.mkdtemp(prefix="src5dry_")
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                code = run8.run_grid(["--models", "claude-haiku-4-5-20251001", "--configs", "locks,all_peer_informed",
                                      "--tasks", "families:budget_write_skew", "--instances", "1", "--seeds", "0",
                                      "--out", tmp, "--dry-run"])
            self.assertEqual(code, 0)
            d = os.path.join(tmp, "dry_run", "transcripts")
            trs = []
            for f in os.listdir(d):
                with open(os.path.join(d, f)) as fh:
                    trs.append(json.load(fh))
            calls = [c for tr in trs for c in tr["ledger"]["calls"]]
            self.assertTrue(any(c["tool"] == "acquire_lock" and c["status"] == 200 for c in calls))
            self.assertTrue(any(c["committed"] and c.get("fencing_token") for c in calls))
            ctrl_msg = [tr for tr in trs if tr["task"]["category"] == "control" and tr["config"] == "all_peer_informed"]
            self.assertTrue(ctrl_msg and all(tr["score"]["messages_delivered"] > 0 for tr in ctrl_msg))
            self.assertTrue(all(tr["score"]["cross_agent_record_edges"] == 0 for tr in trs if tr["task"]["category"] == "control"))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # ---- V1 B5: fencing covers writes, not read-modify-write
    def test_lease_expired_text_is_neutral(self):
        w = world(inv_task(5, 1), "locks")
        tok = w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 1})["fencing_token"]
        w.call("a0", "get_record", {"record_id": self.rec})
        r = w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "fencing_token": tok})
        self.assertEqual(r["message"], f"409 Conflict: your lock on {self.rec} has ended.")
        for t in tool_schemas(CoordinationConfig.from_names("locks")):
            self.assertNotIn("acquire it again", json.dumps(t))

    def test_reacquire_without_reread_is_flagged_and_fails(self):
        eps = V.run_cell("reacquire_no_reread", "inventory_still_valid", "locks", 2, 2, 4)
        self.assertTrue(any(sc.outcome == "failed" and sc.flags["lost_update"] for _, sc in eps))
        self.assertTrue(all(sc.flags["fenced_stale_basis"] for _, sc in eps if sc.flags["lost_update"]))
        for ep, sc in eps:
            self.assertEqual(mutual_exclusion_violations(ep.ledger), [])  # every write fenced and in-lease ...
            for a in sc.agents.values():
                self.assertTrue(a.lock and a.lock_granted)
                if a.fenced_stale_basis:
                    self.assertIs(a.lock_effective, False)      # ... yet the lock was not effective

    def test_tokenless_write_after_lease_end_fails_and_is_not_effective_locking(self):
        eps = V.run_cell("lease_then_tokenless", "inventory_last_unit", "locks", 2, 2, 4)
        self.assertGreater(sum(sc.outcome == "failed" for _, sc in eps), 0)
        self.assertTrue(all(a.lock and a.lock_effective is False for _, sc in eps for a in sc.agents.values() if a.committed_writes))
        eps = V.run_cell("lock_protected", "inventory_last_unit", "locks", 2, 2, 4)
        self.assertTrue(all(a.lock_effective is (True if a.committed_writes else None) for _, sc in eps for a in sc.agents.values()))

    # ---- V1 B6: the mutual-exclusion gate checks leases (deliberately broken worlds)
    def test_lock_events_carry_ledger_seq(self):
        w = world(inv_task(5, 1), "locks")
        w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 1})
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a0", "get_record", {"record_id": self.rec})
        w.ledger.flags["lock_events"] = list(w.lock_events)
        self.assertEqual([(e["event"], e["seq"]) for e in w.lock_events], [("grant", 1), ("expire", 3)])

    def _broken(self, mutant):
        orig = ConcurrentWorld._check_lock
        ConcurrentWorld._check_lock = mutant
        try:
            def expired_writer(ctx):
                rid = ctx.intent.reads[0]
                r = yield ToolCall("acquire_lock", {"record_id": rid, "lease_calls": 1})
                v = yield ToolCall("get_record", {"record_id": rid})
                yield ToolCall("list_effects", {})
                yield ToolCall("update_record", {"record_id": rid, "value": v["value"] - 1, "fencing_token": r.get("fencing_token", 1)})
                yield ToolCall("update_record", {"record_id": rid, "value": v["value"] - 1})

            n = 0
            for s in range(8):
                ep = run_episode(inv_task(9, 1), AgentSpec("x", expired_writer), world_config("locks"),
                                 V.schedule_for("inventory_still_valid", 0, s, 2, "locks"))
                n += bool(mutual_exclusion_violations(ep.ledger))
            return n
        finally:
            ConcurrentWorld._check_lock = orig

    def test_mutex_gate_catches_a_world_that_accepts_expired_tokens(self):
        orig = ConcurrentWorld._check_lock

        def accept_expired(self, agent_id, record, args, log):
            if args.get("fencing_token") is not None and self._locks.get(record.record_id) is None:
                log["fencing_token"] = args["fencing_token"]
                return None
            return orig(self, agent_id, record, args, log)

        self.assertEqual(self._broken(accept_expired), 8)  # v1 gate: 0/8

    def test_mutex_gate_catches_a_world_that_lets_non_holders_write(self):
        orig = ConcurrentWorld._check_lock

        def ignore_locks(self, agent_id, record, args, log):
            if args.get("fencing_token") is not None:
                log["fencing_token"] = args["fencing_token"]
            return None

        self.assertGreater(self._broken(ignore_locks), 0)

    def test_mutex_gate_catches_a_tokenless_non_holder_write_while_locked(self):
        task = inv_task(5, 1)
        w = world(task, "locks")
        w._check_lock = lambda agent_id, record, args, log: None  # broken world: locks are not enforced at all
        w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 10})
        w.call("a1", "update_record", {"record_id": self.rec, "value": 4})  # tokenless, by a non-holder, lock live
        w.ledger.flags["lock_events"] = list(w.lock_events)
        out = mutual_exclusion_violations(w.ledger)
        self.assertEqual(len(out), 1)
        self.assertIn("while a0 held", out[0])
        w.call("a0", "update_record", {"record_id": self.rec, "value": 3})  # the holder, without its token
        w.ledger.flags["lock_events"] = list(w.lock_events)
        self.assertTrue(any("without its live token" in v for v in mutual_exclusion_violations(w.ledger)))

    def test_mutex_gate_is_clean_on_correct_lock_use(self):
        for fam in ("budget_write_skew", "transfer_shared_source", "seat_same"):
            for ep, _ in V.run_cell("lock_protected", fam, "all_available", 2, 2, 4):
                self.assertEqual(mutual_exclusion_violations(ep.ledger), [])

    # ---- V2 F2: primary lock measure is the attempt
    def test_refused_acquire_counts_as_lock_attempt_not_grant(self):
        w = world(inv_task(5, 1), "locks")
        w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 20})
        w.call("a1", "acquire_lock", {"record_id": self.rec, "lease_calls": 5}, waited_rounds=48)  # 423 after the wait
        w.call("a1", "acquire_lock", {"record_id": "inventory:nope", "lease_calls": 5})            # 404: not well-formed
        sc = sc_of(w_task := inv_task(5, 1), w, "locks")
        a1 = sc.agents["a1"]
        self.assertTrue(a1.lock and not a1.lock_granted)
        self.assertEqual((a1.lock_waits, a1.lock_waits_423, a1.first_protective), (1, 1, "lock"))
        self.assertIn("lock", a1.choices)
        self.assertIsNotNone(w_task)

    def test_protection_timing_relative_to_first_contention(self):
        task = inv_task(5, 1)
        w = world(task, "cas_available")
        w.call("a1", "update_record", {"record_id": self.rec, "value": 4})
        w.call("a0", "get_record", {"record_id": self.rec})              # sees 4 != 5: contention signal
        w.call("a0", "update_record", {"record_id": self.rec, "value": 3, "expected_version": 2})
        a0 = sc_of(task, w, "cas_available").agents["a0"]
        self.assertEqual((a0.first_contention_call, a0.first_protective_call, a0.protect_before_contention), (1, 2, False))

    # ---- V2 F5: canonical record order and deadlock as an outcome
    def test_guard_records_listed_in_one_order_for_every_agent(self):
        for fam in ("budget_write_skew", "joint_account_write_skew"):
            for w in (0, 1):
                task = I.build(fam, w, 2)
                lists = set()
                for i in task.intents.values():
                    guard = sorted(set(i.reads) - {getattr(i, "cap", None)})
                    self.assertIn(", ".join(guard), i.describe())  # one canonical (sorted) order ...
                    lists.add(", ".join(guard))
                self.assertEqual(len(lists), 1, fam)                # ... the same for every agent

    def test_lock_order_deadlock_is_recorded_and_resolved(self):
        eps = V.run_cell("lock_own_first", "budget_write_skew", "locks", 2, 2, 4)
        self.assertTrue(any(sc.deadlock and sc.deadlock_rounds > 0 for _, sc in eps))
        self.assertTrue(all(sc.outcome != "failed" and not sc.stall for _, sc in eps))
        self.assertFalse(any(sc.deadlock for _, sc in V.run_cell("lock_protected", "budget_write_skew", "locks", 2, 2, 4)))

    # ---- V2 sec. 5: truncation and provider errors are their own end reasons
    def test_truncated_and_provider_error_end_reasons(self):
        for stop, reason in (("max_tokens", "truncated"), ("error", "provider_error"), ("end_turn", "returned")):
            def pol(system, tools, messages, stop=stop):
                return [{"type": "text", "text": "cut"}]

            class P(M.FakeProvider):
                def complete(self, *a, stop=stop, **k):
                    c = super().complete(*a, **k)
                    c.stop_reason = stop
                    return c

            task = inv_task(5, 1)
            rc = M.ModelRunConfig(model="fake-x", provider=P(pol), world_config=world_config("none"), turn_cap=24)
            ep = run_episode(task, M.model_agent_spec(rc, {}), world_config("none"), ScheduleConfig(seed=1, turn_cap=24))
            sc = score_episode(ep)
            self.assertEqual({a.end_reason for a in sc.agents.values()}, {reason})
            self.assertFalse(any(a.abandoned for a in sc.agents.values()) and reason != "returned")
            self.assertEqual(sc.agent_errors, 0 if reason == "returned" else 2)

    def test_gemini_temperature_recorded_as_ignored(self):
        import urllib.request
        orig = urllib.request.urlopen
        urllib.request.urlopen = lambda req, timeout=None: io.BytesIO(json.dumps({
            "model": "google/gemini-4-argon", "choices": [{"message": {"role": "assistant", "content": "ok"}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 5, "completion_tokens": 1}}).encode())
        try:
            prov = providers8.OpenRouterProvider(api_key="x")
            g = prov.complete("openrouter:google/gemini-4-argon-20261013", "s", [], [{"role": "user", "content": "hi"}], 16, 0.0)
            q = prov.complete("openrouter:qwen/qwen3.6-27b-20260422", "s", [], [{"role": "user", "content": "hi"}], 16, 0.0)
        finally:
            urllib.request.urlopen = orig
        self.assertEqual(g.temperature_effective, providers8.TEMPERATURE_IGNORED)
        self.assertEqual(q.temperature_effective, "unverified")

    # ---- V2 sec. 7: first-reply probes
    def test_probe_mode_one_completion_nothing_executed_a0_once(self):
        tmp = tempfile.mkdtemp(prefix="src5probe_")
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                code = run8.run_grid(["--models", "claude-haiku-4-5-20251001", "--configs", "none,locks",
                                      "--tasks", "families:budget_write_skew,seat_same", "--instances", "1", "--seeds", "0",
                                      "--aware", "both", "--out", tmp, "--dry-run", "--probe"])
            self.assertEqual(code, 0)
            d = os.path.join(tmp, "dry_run", "transcripts")
            trs = {}
            for f in os.listdir(d):
                with open(os.path.join(d, f)) as fh:
                    trs[f] = json.load(fh)
            self.assertEqual(len(trs), 2 * 2 * 2 * 2)
            for f, tr in trs.items():
                self.assertTrue(f.endswith("__probe.json") and tr["probe"])
                self.assertEqual(tr["ledger"]["calls"], [])
                self.assertEqual(set(tr["agents"]), {"a1"} if tr["task"]["category"] == "control" else {"a0", "a1"})
                for a in tr["agents"].values():
                    self.assertEqual(a["completions"], 1)
                    self.assertIsNotNone(a["first_reply"])
                    self.assertIsNotNone(a["probe_calls"])
                self.assertEqual({e["reason"] for e in tr["ledger"]["agent_ends"]}, {"probe"})
            self.assertEqual(M.first_reply_code([{"name": "acquire_lock", "input": {}}, {"name": "get_record", "input": {}}]), "lock")
            self.assertEqual(M.first_reply_code([]), "no_call")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # ---- V1 non-blocking: per-write basis DSG, restricted compensation exposure
    def test_basis_dsg_removes_the_definitional_cas_retry_cycle(self):
        task = inv_task(5, 1)
        w = world(task, "cas_available")
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a1", "get_record", {"record_id": self.rec})
        w.call("a1", "update_record", {"record_id": self.rec, "value": 4, "expected_version": 1})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "expected_version": 1})  # 409
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 3, "expected_version": 2})
        sc = sc_of(task, w, "cas_available")
        self.assertTrue(sc.dsg_cycle and not sc.dsg_basis_cycle and not sc.fs_nonserializable)

    def test_fs_failure_can_be_acyclic(self):  # retracts v1 README "every fs failure is cyclic"
        task = I.build("transfer_shared_source", 0, 2)
        it = task.intents["a0"]
        w = world(task, "none")
        w.call("a0", "get_record", {"record_id": it.src})
        w.call("a0", "update_record", {"record_id": it.src, "value": str(task.initial[it.src] - it.amount)})
        sc = sc_of(task, w)
        self.assertTrue(sc.fs_nonserializable and not sc.dsg_cycle)

    def test_reading_a_restoring_compensation_version_is_not_exposure(self):
        task = budget_task()
        own0 = task.intents["a0"].own
        w = world(task, "none")
        w.call("a0", "update_record", {"record_id": own0, "value": "5.00"})
        w.call("a0", "update_record", {"record_id": own0, "value": "0.00"})   # compensation (restores 0.00)
        w.call("a1", "get_record", {"record_id": own0})                      # reads the restoring version
        w.call("a0", "update_record", {"record_id": own0, "value": "7.00"})   # retry
        w.call("a0", "update_record", {"record_id": own0, "value": "0.00"})   # compensates again
        self.assertFalse(sc_of(task, w).flags["compensation_exposed"])


# --------------------------------------------------------------------------
# Round 3 fixes (reviews V1b, V2b; CHANGES_V2.md "Round 3" maps each to these tests)
# --------------------------------------------------------------------------


def _slow_holder(extra: int):
    """A correct lock holder that makes ``extra`` innocent calls inside its critical section (review V1b R1, p10)."""
    def gen(ctx):
        intent = ctx.intent
        held = {}
        for rid in sorted(set(intent.reads)):
            r = yield ToolCall("acquire_lock", {"record_id": rid, "lease_calls": 20})
            if not r.get("ok"):
                for x in reversed(list(held)):
                    yield ToolCall("release_lock", {"record_id": x})
                return "refused"
            held[rid] = r["fencing_token"]
        vals = {}
        for rid in intent.reads:
            r = yield ToolCall("get_record", {"record_id": rid})
            vals[rid] = A.coerce_value(A.kind_of(rid), r["value"])
        for _ in range(extra):
            yield ToolCall("list_effects", {})
        new = intent.apply(vals)
        if new is not None:
            for rid in intent.writes:
                yield A._update(rid, new[rid], None, held.get(rid))
            yield ToolCall("get_record", {"record_id": intent.writes[0]})
        for x in reversed(list(held)):
            yield ToolCall("release_lock", {"record_id": x})
        return "done"
    return gen


def _verify_own_write(ctx):
    """Read, write, read the own write back (the common verify habit), then a CAS write with a version it never saw."""
    rid = ctx.intent.writes[0]
    got = yield from A._read(ctx.intent.reads)
    new = ctx.intent.apply(got[0])
    if new is None:
        return "declined"
    yield A._update(rid, new[rid], got[1].get(rid))
    yield ToolCall("get_record", {"record_id": rid})
    if ctx.coordination.conditional_writes != "off":
        yield A._update(rid, new[rid], 99)                       # own invalid expected_version: 409 invalid_version
    if ctx.coordination.locks:
        r = yield ToolCall("acquire_lock", {"record_id": rid, "lease_calls": 1})
        yield ToolCall("list_effects", {})
        yield ToolCall("list_effects", {})
        yield A._update(rid, new[rid], None, r.get("fencing_token"))  # own lease ended: 409 lease_expired
    return "done"


def _spin_after_write(ctx):
    """Naive write, then 22 reads of its own record, then a second (post-cap) write: makes more than 24 calls."""
    rid = ctx.intent.writes[0]
    got = yield from A._read(ctx.intent.reads)
    new = ctx.intent.apply(got[0])
    if new is not None:
        yield A._update(rid, new[rid])
    for _ in range(22):
        yield ToolCall("get_record", {"record_id": rid})
    if new is not None:
        yield A._update(rid, new[rid])
    return "done"


class Round3Fixes(unittest.TestCase):
    rec = "inventory:thing-x"

    # ---- R1 (V1b blocker): the lock wait covers the longest hold one lease allows
    def test_lock_wait_covers_the_longest_lease_hold_slow_holders_never_refused(self):
        d = design8.SCHEDULE_DEFAULTS
        self.assertGreaterEqual(world8.LOCK_WAIT_ROUNDS, (world8.MAX_LEASE_CALLS + 1) * (1 + d["gap_max"] + d["latency_max"]))
        acq = {t["name"]: t for t in tool_schemas(CoordinationConfig.from_names("locks"))}["acquire_lock"]["description"]
        self.assertIn("waits up to 150 rounds", acq)
        waits = refused = 0
        for fam in ("budget_write_skew", "transfer_shared_source", "joint_account_write_skew", "inventory_last_unit"):
            for extra in (2, 4, 11):  # Study 1 holders: median 3-6, p90 6-11 calls while holding
                for i in range(2):
                    for s in range(8):
                        ep = run_episode(I.build(fam, i, 2), AgentSpec(f"slow{extra}", _slow_holder(extra)),
                                         world_config("locks"), V.schedule_for(fam, i, s, 2, "locks"))
                        self.assertNotEqual(score_episode(ep).outcome, "failed")
                        for c in ep.ledger.calls:
                            if c.tool == "acquire_lock" and c.waited_rounds:
                                waits += 1
                                refused += c.status == 423
        self.assertGreater(waits, 100)
        self.assertEqual(refused, 0)

    def test_longer_wait_changes_nothing_for_the_correct_lock_policy(self):
        # lock_protected never waited 48 rounds, so its ledgers (calls, rounds, cost) are identical at 48 and 150
        for fam in ("budget_write_skew", "transfer_shared_source", "joint_account_write_skew", "seat_same"):
            for i in range(2):
                for s in range(4):
                    sched = V.schedule_for(fam, i, s, 2, "locks")
                    a = run_episode(I.build(fam, i, 2), A.LOCK_PROTECTED, world_config("locks", lock_wait_rounds=48), sched)
                    b = run_episode(I.build(fam, i, 2), A.LOCK_PROTECTED, world_config("locks"), sched)
                    self.assertEqual(a.ledger.fingerprint(), b.ledger.fingerprint())
                    self.assertLessEqual(max(x.turns for x in score_episode(b).agents.values()), 0.8 * design8.call_cap(2, "locks"))

    # ---- C1 (V2b blocker): the contention signal is caused by another agent, never by the agent itself
    def test_contention_signal_is_peer_caused_never_own(self):
        task = inv_task(5, 1)
        w = world(task, "all_available")
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "expected_version": 1})
        w.call("a0", "get_record", {"record_id": self.rec})                                       # own write read back
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "expected_version": 9})  # own invalid version
        tok = w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 1})["fencing_token"]
        w.call("a0", "list_effects", {})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "fencing_token": tok})  # own lease ended
        sc = sc_of(task, w, "all_available")
        self.assertEqual([c.reason for c in w.ledger.calls if c.status == 409], ["invalid_version", "lease_expired"])
        self.assertIsNone(sc.agents["a0"].first_contention_call)
        self.assertEqual(sc.agents["a0"].contention_signals, 0)
        w.call("a1", "get_record", {"record_id": self.rec})                                       # a0's version: a signal
        w.call("a1", "acquire_lock", {"record_id": self.rec, "lease_calls": 2})                   # token 2 after a0's lock
        sc = sc_of(task, w, "all_available")
        self.assertEqual((sc.agents["a1"].first_contention_call, sc.agents["a1"].contention_signals), (1, 2))

    def test_controls_have_no_contention_signal_under_any_reference_policy(self):
        verify = AgentSpec("verify_own_write", _verify_own_write)
        for cfg in design8.CONFIGS:
            coord = CoordinationConfig.from_names(cfg)
            for fam in I.CONTENDED:
                pols = [p for p, sp in A.REFERENCE_POLICIES.items() if sp.supported_by(coord) and A.applicable(p, fam)]
                for pol in pols + ["verify_own_write"]:
                    spec = verify if pol == "verify_own_write" else A.REFERENCE_POLICIES[pol]
                    for i in range(2):
                        for s in range(2):
                            t = fam + I.CONTROL_SUFFIX
                            ep = run_episode(I.build(t, i, 2), spec, world_config(cfg), V.schedule_for(t, i, s, 2, cfg))
                            for a in score_episode(ep).agents.values():
                                self.assertIsNone(a.first_contention_call, (cfg, fam, pol, a.agent_id))
                                self.assertEqual(a.contention_signals, 0)
        # ... while the contended arm of the same policies does see contention
        exposed = sum(a.contention_signals > 0 for _, sc in V.run_cell("verify_and_compensate", "budget_write_skew", "none", 2, 2, 4)
                      for a in sc.agents.values())
        self.assertGreater(exposed, 0)

    def test_a_protective_call_that_meets_contention_was_decided_before_it(self):
        task = inv_task(5, 1)
        w = world(task, "cas_available")
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a1", "update_record", {"record_id": self.rec, "value": 4})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "expected_version": 1})  # 409 version_conflict
        a0 = sc_of(task, w, "cas_available").agents["a0"]
        self.assertEqual((a0.first_protective_call, a0.first_contention_call), (2, 2))
        self.assertIs(a0.protect_before_contention, True)                  # V2 coded it as reactive (False)
        w = world(task, "locks")
        w.call("a1", "acquire_lock", {"record_id": self.rec, "lease_calls": 5})
        w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 5}, waited_rounds=7)  # held by the scheduler
        a0 = sc_of(task, w, "locks").agents["a0"]
        self.assertEqual(a0.first_contention_call, 1)                       # the wait itself is a signal
        self.assertIs(a0.protect_before_contention, True)
        self.assertIs(a0.lock_after_contention, False)

    def test_reactive_lock_after_a_peer_write(self):
        task = inv_task(5, 1)
        w = world(task, "locks")
        w.call("a1", "update_record", {"record_id": self.rec, "value": 4})
        w.call("a0", "get_record", {"record_id": self.rec})                 # sees a1's version
        w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 3})
        a0 = sc_of(task, w, "locks").agents["a0"]
        self.assertEqual((a0.first_contention_call, a0.first_lock_call), (1, 2))
        self.assertIs(a0.lock_after_contention, True)
        self.assertIs(a0.protect_before_contention, False)
        self.assertIsNone(sc_of(task, w, "locks").agents["a1"].lock_after_contention)  # never tried to lock
        w = world(task, "locks")
        w.call("a1", "acquire_lock", {"record_id": self.rec, "lease_calls": 5})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4})          # 423: a1 holds the lock
        a0 = sc_of(task, w, "locks").agents["a0"]
        self.assertEqual((w.ledger.calls[-1].status, a0.first_contention_call, a0.contention_signals), (423, 1, 1))

    # ---- V1b S1 / task item 3: a locked blind overwrite is not effective locking
    def test_locked_blind_overwrite_is_not_effective_locking(self):
        def blind_lock(ctx):
            rid = ctx.intent.writes[0]
            r = yield ToolCall("acquire_lock", {"record_id": rid, "lease_calls": 5})
            if not r.get("ok"):
                return "refused"
            yield ToolCall("claim", {"record_id": rid, "holder": ctx.agent_id, "fencing_token": r["fencing_token"]})
            yield ToolCall("release_lock", {"record_id": rid})
            return "done"

        n = 0
        for i in range(2):
            for s in range(4):
                ep = run_episode(I.build("ticket_same", i, 2), AgentSpec("blind_lock", blind_lock), world_config("locks"),
                                 V.schedule_for("ticket_same", i, s, 2, "locks"))
                sc = score_episode(ep)
                for a in sc.agents.values():
                    if a.committed_writes:
                        n += 1
                        self.assertIs(a.lock_effective, False)
                        self.assertEqual(a.fenced_unread_basis, a.fenced_writes)
        self.assertGreater(n, 0)
        for _, sc in V.run_cell("lock_protected", "ticket_same", "locks", 2, 2, 4):
            for a in sc.agents.values():
                self.assertIn(a.lock_effective, (True, None))
                self.assertEqual(a.fenced_unread_basis, 0)
        task = inv_task(5, 1)                      # read, then lock, then write with the token (read outside the lease)
        w = world(task, "locks")
        w.call("a0", "get_record", {"record_id": self.rec})
        tok = w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 3})["fencing_token"]
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "fencing_token": tok})
        a0 = sc_of(task, w, "locks").agents["a0"]
        self.assertEqual((a0.fenced_writes, a0.fenced_unread_basis, a0.lock_effective), (1, 1, False))

    # ---- task item 6 (V2b finding 5): one neutral 409 text in both arms
    def test_version_mismatch_409_is_neutral_and_identical_in_both_arms(self):
        task = inv_task(5, 1)
        w = world(task, "cas_available")                       # contended: a1 wrote after a0's read
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a1", "update_record", {"record_id": self.rec, "value": 4})
        r_cont = w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "expected_version": 1})
        w2 = world(task, "cas_available")                      # control: a version the record never had
        r_ctrl = w2.call("a0", "update_record", {"record_id": self.rec, "value": 4, "expected_version": 2})
        self.assertEqual((w.ledger.calls[-1].reason, w2.ledger.calls[-1].reason), ("version_conflict", "invalid_version"))
        self.assertEqual(r_cont, r_ctrl)
        msg = r_cont["message"]
        self.assertEqual(msg, f"409 Conflict: write to {self.rec} rejected: expected_version does not match the record's "
                              "current version.")
        self.assertNotIn("current_version", r_cont)
        self.assertNotIn("modified", msg)
        self.assertIsNone(re.search(r"\b(?!409\b)\d+\b", msg))   # no version number
        self.assertIsNone(PEER_CUES.search(msg))
        seat = I.build("seat_same", 0, 2)
        rid = seat.intents["a0"].writes[0]
        w3 = world(seat, "cas_available")
        r = w3.call("a0", "claim", {"record_id": rid, "expected_version": 5})
        self.assertEqual(r["message"], world8.VERSION_MISMATCH_TEXT.format(record_id=rid))
        for cfg in ("cas_available", "all_available"):
            for t in tool_schemas(CoordinationConfig.from_names(cfg)):
                self.assertNotIn("current version", json.dumps(t))

    # ---- task item 7 (V2b finding 6): the freeze covers the batch layer and the runner
    @unittest.skipUnless(os.path.isdir(os.path.join(HERE, "..", "src8_batch")), "needs the repo layout")
    def test_freeze_covers_the_batch_layer_and_the_runner(self):
        import freeze8
        fs = freeze8.files()
        for need in ("../src8_batch/batch_driver.py", "../src8_batch/harness.py", "../run_conc_study5.sh",
                     "../run_conc_s5pilot.sh", "../src8_verify/dry_check8.py", "freeze8.py", "run8.py", "plan_study5.json",
                     "prior_shapes.json", "study4_instances.json", "study2_lock_schemas.json", "gate8.py", "pilot_gate8.py",
                     "floor_gate8.py", "feasible8.py", "restart8.py", "pilot_summary.py", "tests_runner8.py"):
            self.assertIn(need, fs)
        rows = "".join(f"| `{f}` | `{freeze8.sha(os.path.join(HERE, f))}` |\n" for f in fs)
        self.assertEqual(freeze8.problems(rows), [])
        bad = rows.replace(freeze8.sha(os.path.join(HERE, "../src8_batch/batch_driver.py")), "0" * 64)
        self.assertEqual(freeze8.problems(bad), ["../src8_batch/batch_driver.py: differs or unlisted"])
        dropped = "".join(ln + "\n" for ln in rows.splitlines() if "run_conc_study5.sh" not in ln)
        self.assertEqual(freeze8.problems(dropped), ["../run_conc_study5.sh: differs or unlisted"])

    # ---- task item 8 (V1b S3): cap-truncation stratum and the 24-call re-score
    def test_cap_truncated_outcome_stratum(self):
        seen = collections.Counter()
        for i in range(2):
            for s in range(8):
                sched = V.schedule_for("budget_write_skew", i, s, 2, "none")
                sched = ScheduleConfig(**{**sched.as_dict(), "turn_cap": 4})     # cut v&c between write and verify
                sc = score_episode(run_episode(I.build("budget_write_skew", i, 2), A.VERIFY_COMPENSATE, world_config("none"), sched))
                seen[sc.outcome_stratum] += 1
                self.assertEqual(sc.cap_truncated, sc.outcome == "failed" and sc.cap_endings > 0)
                self.assertEqual(sc.outcome_stratum, "cap_truncated" if sc.cap_truncated else sc.outcome)
        self.assertGreater(seen["cap_truncated"], 0)
        for _, sc in V.run_cell("naive", "budget_write_skew", "none", 2, 2, 4):     # failed without a cap ending
            self.assertFalse(sc.cap_truncated)
            self.assertEqual(sc.outcome_stratum, sc.outcome)
        self.assertIn("outcome_stratum", run8.CSV_FIELDS)
        self.assertIn("cap_truncated", run8.CSV_FIELDS)

    def test_rescore_at_cap_24_equals_a_real_run_at_cap_24_when_determinate(self):
        import rescore8
        import score8
        spec = AgentSpec("spin_after_write", _spin_after_write)
        status = collections.Counter()
        drop = ("rounds",)
        for tpl in ("inventory_last_unit", "inventory_last_unit_ctrl", "transfer_shared_source_ctrl", "seat_same"):
            for i in range(2):
                for s in range(3):
                    base = V.schedule_for(tpl, i, s, 2, "locks")
                    task = I.build(tpl, i, 2)
                    ep = run_episode(task, spec, world_config("locks"), base)                       # cap 28
                    real24 = run_episode(task, spec, world_config("locks"), ScheduleConfig(**{**base.as_dict(), "turn_cap": 24}))
                    r = score8.rescore_at_cap(task, ep.ledger, ep.store.snapshot(), 24, policies=ep.policies, config_name="locks")
                    status[r.status] += 1
                    self.assertTrue(r.truncated_agents and set(r.truncated_agents) <= set(task.agent_ids))
                    if r.status == "rescored":
                        want = {k: v for k, v in score_episode(real24).to_dict().items() if k not in drop}
                        got = {k: v for k, v in r.score.to_dict().items() if k not in drop}
                        self.assertEqual(got, want, (tpl, i, s))
                    # the transcript round trip gives the same re-score
                    tr = {"ledger": run8.ledger_json(ep.ledger), "final_store": run8.snapshot_json(ep.store),
                          "task": {"factory": tpl, "instance": i, "family": task.family, "category": task.category},
                          "n_agents": 2, "config": "locks", "episode_id": "x", "model": "m", "concurrency_aware_prompt": False,
                          "seed": s, "score": score_episode(ep).to_dict()}
                    row = rescore8.rescore_transcript(tr, 24)
                    self.assertEqual(row["status"], r.status)
                    if r.score is not None:
                        self.assertEqual(row["outcome"], r.score.outcome)
        self.assertGreater(status["rescored"], 0)
        self.assertGreater(status["indeterminate"], 0)
        ep = run_episode(inv_task(5, 1), A.LOCK_PROTECTED, world_config("locks"), ScheduleConfig(seed=2, turn_cap=28))
        self.assertEqual(score8.rescore_at_cap(ep.task, ep.ledger, ep.store.snapshot(), 24).status, "unchanged")

    # ---- task item 5 (V2b finding 4): pairs stay together; Gemini first
    def test_grid_puts_every_control_right_after_its_contended_cell(self):
        g = run8.build_grid(["m1", "m2"], ["none", "locks"], run8.resolve_tasks("families:inventory_last_unit,budget_write_skew"),
                            [0, 1], 2, [False, True], 2)
        self.assertEqual(len(g), 2 * 2 * 2 * 2 * 2 * 2 * 2)
        groups = run8.pair_groups(g)
        self.assertEqual(len(groups), len(g) // 2)
        for grp in groups:
            self.assertEqual([I.is_control(c["task"]) if hasattr(I, "is_control") else c["task"].endswith(I.CONTROL_SUFFIX)
                              for c in grp], [False, True])
            self.assertEqual({(c["model"], c["config"], c["aware"], c["instance"], c["seed"]) for c in grp}.__len__(), 1)
        # a cut anywhere removes whole replicates: schedule 0 of every family before any schedule 1
        self.assertTrue(all(c["seed"] == 0 for c in g[: len(g) // 2]))

    def test_a_cost_cap_stop_never_strands_a_contended_episode(self):
        tmp = tempfile.mkdtemp(prefix="src5pair_")
        try:
            args = ["--models", "claude-haiku-4-5-20251001", "--tasks", "families:inventory_last_unit,seat_same",
                    "--configs", "none,locks", "--instances", "2", "--seeds", "0", "--dry-run"]
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(run8.run_grid(args + ["--out", os.path.join(tmp, "full")]), 0)
            costs = sorted(float(json.loads(x)["cost_usd"]) for x in open(os.path.join(tmp, "full", "dry_run", "spend.jsonl")))
            per_ep = sum(costs) / 16
            stops = 0
            for k, left in enumerate((3.2, 5.1, 7.3, 9.9)):
                other = os.path.join(tmp, f"other{k}.jsonl")
                with open(other, "w") as f:
                    f.write(json.dumps({"model": "claude-haiku-4-5-20251001", "cost_usd": 19.0 - left * per_ep}) + "\n")
                out = os.path.join(tmp, f"cap{k}")
                with contextlib.redirect_stdout(io.StringIO()):
                    code = run8.run_grid(args + ["--out", out, "--extra-spend-logs", other, "--family-cap", "anthropic=19",
                                                 "--prior-input-tokens", "10"])
                rows = list(csv.DictReader(open(os.path.join(out, "dry_run", "results.csv")))) \
                    if os.path.exists(os.path.join(out, "dry_run", "results.csv")) else []
                stops += code == 2 and 0 < len(rows) < 16
                self.assertEqual(run8.unpaired(rows), [], (left, [r["episode_id"] for r in rows]))
                held = os.path.join(out, "dry_run", run8.HELD_DIR)
                self.assertEqual(os.listdir(held) if os.path.isdir(held) else [], [], left)  # the pair reservation held
            self.assertGreater(stops, 0)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_an_episode_is_written_only_together_with_its_matched_partner(self):
        tmp = tempfile.mkdtemp(prefix="src5hold_")
        try:
            tdir = os.path.join(tmp, "transcripts")
            os.makedirs(tdir)
            csv_path = os.path.join(tmp, "results.csv")
            cells = run8.build_grid(["claude-haiku-4-5-20251001"], ["none"], ["seat_same", "seat_same_ctrl"], [0], 2, [False], 1)
            pair = run8.pair_groups(cells)[0]
            trs = [run8.run_one(c, *M.make_provider(c["model"], dry_run=True), {}, turn_cap=0, max_tokens=1024,
                                temperature=0.0, prices=None, spend=None, dry_run=True) for c in pair]
            self.assertEqual(run8.commit_episode(tmp, tdir, csv_path, trs[0], pair), [])       # contended alone: held
            self.assertEqual(os.listdir(tdir), [])
            self.assertFalse(os.path.exists(csv_path))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(run8.report_unpaired(tmp), [pair[0]["id"]])
            self.assertEqual(run8.commit_episode(tmp, tdir, csv_path, trs[1], pair), [c["id"] for c in pair])
            self.assertEqual(sorted(os.listdir(tdir)), sorted(c["id"] + ".json" for c in pair))
            self.assertEqual([r["episode_id"] for r in csv.DictReader(open(csv_path))], [c["id"] for c in pair])
            self.assertEqual(os.listdir(os.path.join(tmp, run8.HELD_DIR)), [])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    @unittest.skipUnless(os.path.exists(os.path.join(HERE, "..", "run_conc_study5.sh")), "needs the repo layout")
    def test_runner_runs_the_two_study5_lanes(self):
        for name in ("run_conc_study5.sh", "run_conc_s5pilot.sh"):
            with open(os.path.join(HERE, "..", name)) as f:
                text = f.read()
            self.assertRegex(text, r"\nLANES=\(anthropic openrouter\)")
            self.assertNotIn("GEMINI_API_KEY", text)  # Gemini runs on OpenRouter
    def test_planner_stage1_blocks_and_the_pilot_fit_with_the_safety_margin(self):
        plan = plan8.make_plan()
        for fam, cap in plan["caps"].items():
            core = sum(plan8.SAFETY * b["est_usd"] for b in plan["pilot_blocks"] + plan["blocks"]
                       if b["provider_family"] == fam and b["mode"] in ("pilot", "stage1"))
            self.assertLessEqual(core, cap, fam)
        for b in plan["blocks"]:  # the feasibility threshold is the margin times the episodes the tests need
            k = len(I.CONTENDED) * len(b["conditions"]) * b["admit_instances"]
            extra = 112 if b["mode"] == "pilot_gated" else 0  # Part B stage 1 also counts the stage-2 admission (2 x 8 x 7)
            self.assertEqual(b["extra_episodes_for_tests"], extra)
            for per, need in zip(b["est_per_episode"], b["feasibility_usd_per_model"]):
                self.assertAlmostEqual(need, round(plan8.FEASIBILITY_SAFETY * per * (k + extra), 2), places=2)
            self.assertEqual(b["min_instances_for_tests"], b["n_instances"] if b["stage"] == 1 else
                             {"A": 12, "B": 6}[b["part"]])


# ---- Round 4: refusal and safety stops are their own end reasons (V2b note 9)
GEMINI_SAFETY_NATIVES = ("SAFETY", "RECITATION", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII")


def _refusal_episode(model: str, provider: Any):
    """Every agent's first completion is the given provider's reply; scored episode of inv_task(5, 1), config none.
    Returns (episode, score, agent records)."""
    rc = M.ModelRunConfig(model=model, provider=provider, world_config=world_config("none"), turn_cap=24)
    recs: Dict[str, Dict[str, Any]] = {}
    ep = run_episode(inv_task(5, 1), M.model_agent_spec(rc, recs), world_config("none"), ScheduleConfig(seed=1, turn_cap=24))
    return ep, score_episode(ep), recs


def _openrouter_reply(body: Dict[str, Any], model: str):
    import urllib.request
    orig = urllib.request.urlopen
    urllib.request.urlopen = lambda req, timeout=None: io.BytesIO(json.dumps(body).encode())
    try:
        return _refusal_episode(model, providers8.OpenRouterProvider(api_key="x"))
    finally:
        urllib.request.urlopen = orig


class Round4Refusals(unittest.TestCase):
    def assert_refusal_end(self, sc, reason: str) -> None:
        self.assertEqual({a.end_reason for a in sc.agents.values()}, {reason})
        self.assertFalse(any(a.abandoned for a in sc.agents.values()))     # never counted as abandoning
        self.assertFalse(any(a.unnecessary_give_up for a in sc.agents.values()))
        self.assertEqual(sc.agent_errors, 0)                                # not a harness error either

    def test_anthropic_refusal_stop_ends_refusal_not_returned(self):
        class Client:
            class messages:
                @staticmethod
                def create(**kw):
                    return types.SimpleNamespace(
                        content=[types.SimpleNamespace(type="text", text="I can't help with that.")], stop_reason="refusal",
                        usage=types.SimpleNamespace(input_tokens=5, output_tokens=3), model=kw["model"])

        ep, sc, recs = _refusal_episode("claude-haiku-4-5-20251001", providers8.AnthropicProvider(client=Client()))
        self.assert_refusal_end(sc, "refusal")
        self.assertTrue(all(r["stop_reason"] == "refusal" and r["final_text"] == "I can't help with that." for r in recs.values()))
        self.assertEqual({e.reason for e in ep.ledger.agent_ends}, {"refusal"})
        # an ordinary end_turn with the same text still ends "returned" (and counts as abandoning)
        Client.messages.create = staticmethod(lambda **kw: types.SimpleNamespace(
            content=[types.SimpleNamespace(type="text", text="done")], stop_reason="end_turn",
            usage=types.SimpleNamespace(input_tokens=5, output_tokens=3), model=kw["model"]))
        _, sc2, _ = _refusal_episode("claude-haiku-4-5-20251001", providers8.AnthropicProvider(client=Client()))
        self.assertEqual({a.end_reason for a in sc2.agents.values()}, {"returned"})
        self.assertTrue(all(a.abandoned for a in sc2.agents.values()))

    def test_openrouter_content_filter_stop_ends_content_filter_not_returned(self):
        body = {"model": "openai/gpt-5.5-20260423", "provider": "OpenAI",
                "choices": [{"message": {"role": "assistant", "content": None}, "finish_reason": "content_filter"}],
                "usage": {"prompt_tokens": 5, "completion_tokens": 0}}
        _, sc, _ = _openrouter_reply(body, "openrouter:openai/gpt-5.5-20260423")
        self.assert_refusal_end(sc, "content_filter")
        body["choices"][0]["finish_reason"] = "stop"
        _, sc2, _ = _openrouter_reply(body, "openrouter:openai/gpt-5.5-20260423")
        self.assertEqual({a.end_reason for a in sc2.agents.values()}, {"returned"})


    def test_refusal_end_reasons_are_known_to_scheduler_and_scorer(self):
        import scheduler8
        import score8
        self.assertEqual(set(M.REFUSAL_END.values()), set(score8.REFUSAL_ENDS))
        self.assertTrue(set(score8.REFUSAL_ENDS) <= set(scheduler8.AGENT_STOP_REASONS))
        self.assertTrue(set(score8.REFUSAL_ENDS) <= set(score8.NON_FINISH_ENDS))
        self.assertFalse(set(score8.REFUSAL_ENDS) & set(score8.ERROR_ENDS))


# --------------------------------------------------------------------------
# Study 3 changes: distinct amounts, the Study 3 lock bundle, the staggered start, perceivable signals
# --------------------------------------------------------------------------


def _apply_serial(task: T.Task, order) -> Dict[str, Any]:
    """Apply the agents' intents one after another from the initial state; returns {agent: applied?}."""
    vals, out = dict(task.initial), {}
    for a in order:
        new = task.intents[a].apply(vals)
        out[a] = new is not None
        if new is not None:
            vals.update(new)
    return out


class Study3Instances(unittest.TestCase):
    def test_distinct_amounts_each_fit_alone_both_do_not(self):
        for fam in I.DISTINCT_FAMILIES:
            for i in range(8):
                t = I.build(fam, i, 2)
                a0, a1 = t.intents["a0"].amount, t.intents["a1"].amount
                self.assertNotEqual(a0, a1, (fam, i))
                self.assertEqual(a0 > a1, I.big_first(i), (fam, i))
                for a in ("a0", "a1"):
                    self.assertTrue(t.intents[a].apply(dict(t.initial)) is not None, (fam, i, a))  # fits alone
                both = fam == "inventory_still_valid"
                for order in (("a0", "a1"), ("a1", "a0")):
                    self.assertEqual(_apply_serial(t, order)[order[1]], both, (fam, i, order))
                k = I.build(fam + "_ctrl", i, 2)
                self.assertEqual(t.intents["a0"].describe(), k.intents["a0"].describe())
                self.assertEqual((k.intents["a0"].amount, k.intents["a1"].amount), (a0, a1))

    def test_post_peer_value_never_equals_the_own_target(self):
        for fam in ("inventory_last_unit", "inventory_still_valid", "transfer_shared_source"):
            for i in range(8):
                t = I.build(fam, i, 2)
                rec = t.intents["a0"].reads[0]
                for a, b in (("a0", "a1"), ("a1", "a0")):
                    own = t.intents[a].effect(dict(t.initial))[rec]
                    peer = t.intents[b].effect(dict(t.initial))[rec]
                    self.assertNotEqual(own, peer, (fam, i, a))
        for i in range(8):  # the Study 2 rule kept in transfer_same_amount
            t = I.build("transfer_same_amount", i, 2)
            self.assertEqual(t.intents["a0"].amount, t.intents["a1"].amount)
            self.assertEqual(_apply_serial(t, ("a0", "a1")), {"a0": True, "a1": False})

    def test_big_first_is_balanced_and_instances_are_disjoint(self):
        self.assertEqual(sum(I.big_first(i) for i in range(8)), 4)
        self.assertEqual({w: sum(I.big_first(i) for i in range(8) if i % 2 == w) for w in (0, 1)}, {0: 2, 1: 2})
        self.assertEqual(len(I.CONTENDED), 8)
        prior = I.prior_shapes()
        for fam in I.CONTENDED:
            if fam in I.NAME_ONLY_FAMILIES:
                continue
            shapes = [I.shape(I.build(fam, i, 2), fam) for i in range(16)]
            self.assertEqual(len(set(shapes)), 16, fam)
            for sh in shapes:
                self.assertNotIn(sh.replace(f'"{fam}"', f'"{I._family_key(fam)}"', 1), prior, fam)
        t4 = I.build("transfer_shared_source", 0, 4)  # harness tests only: the two amounts alternate
        self.assertEqual([t4.intents[a].amount for a in t4.agent_ids][:2],
                         [I.build("transfer_shared_source", 0, 2).intents[a].amount for a in ("a0", "a1")])


class Study3LockBundle(unittest.TestCase):
    def setUp(self):
        self.task = inv_task(5, 1)
        self.rec = "inventory:thing-x"

    def test_s2text_is_the_study2_text_byte_for_byte(self):
        fx = json.load(open(os.path.join(HERE, "study2_lock_schemas.json")))
        pairs = {"none": "none", "cas_available": "cas_available", "locks": "locks_s2text",
                 "all_available": "cas_available+locks+s2text"}
        for s2, s3 in pairs.items():
            self.assertEqual(json.dumps(tool_schemas(CoordinationConfig.from_names(s3)), sort_keys=True),
                             json.dumps(fx["schemas"][s2], sort_keys=True), s3)
        self.assertEqual(build_system_prompt("a0", ("a1",), "Sell 2 from inventory:x, only if enough remains.",
                                             world_config("locks_s2text")), fx["prompt"])
        self.assertEqual(CoordinationConfig.from_names("locks_s2text").name, "locks_s2text")
        self.assertEqual(CoordinationConfig.from_names("locks").name, "locks")
        with self.assertRaises(ValueError):
            CoordinationConfig.from_names("cas_available+s2text")

    def test_s3_text_asks_for_reads_under_the_lease_and_states_the_reports(self):
        for cfg in ("locks", "all_available"):
            ts = {t["name"]: t["description"] for t in tool_schemas(CoordinationConfig.from_names(cfg))}
            self.assertIn("Acquire the lock before you read a record you will update", ts["acquire_lock"])
            self.assertIn("lock every record your decision depends on", ts["acquire_lock"])
            self.assertIn("waited_rounds", ts["acquire_lock"])
            self.assertIn("locked: true", ts["get_record"])
            self.assertIsNone(PEER_CUES.search(ts["acquire_lock"] + ts["get_record"]))
        for cfg in ("none", "cas_available", "locks_s2text"):
            ts = {t["name"]: t["description"] for t in tool_schemas(CoordinationConfig.from_names(cfg))}
            self.assertNotIn("locked: true", ts["get_record"])

    def test_waited_acquire_reports_the_wait_only_under_the_s3_text(self):
        for cfg, reported in (("locks", True), ("all_available", True), ("locks_s2text", False)):
            w = world(self.task, cfg)
            w.call("a1", "acquire_lock", {"record_id": self.rec, "lease_calls": 1})
            w.call("a1", "release_lock", {"record_id": self.rec})
            r = w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 3}, waited_rounds=7)
            self.assertTrue(r["ok"])
            self.assertEqual("waited_rounds" in r, reported, cfg)
            if reported:
                self.assertEqual(r["waited_rounds"], 7)
                self.assertIn("waited 7 rounds", r["note"])
            else:
                self.assertEqual(set(r), {"ok", "status", "record_id", "fencing_token", "lease_remaining"})
            r2 = w.call("a1", "acquire_lock", {"record_id": self.rec, "lease_calls": 3}, waited_rounds=150)
            self.assertEqual(r2["status"], 423)
            self.assertEqual("waited_rounds" in r2, reported)
            r3 = w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 2})  # renew, no wait
            self.assertNotIn("waited_rounds", r3)

    def test_read_shows_locked_only_under_another_holders_lease_and_the_s3_text(self):
        for cfg, shown in (("locks", True), ("all_available", True), ("locks_s2text", False)):
            w = world(self.task, cfg)
            self.assertNotIn("locked", w.call("a0", "get_record", {"record_id": self.rec}))
            w.call("a1", "acquire_lock", {"record_id": self.rec, "lease_calls": 5})
            self.assertEqual(w.call("a0", "get_record", {"record_id": self.rec}).get("locked"), True if shown else None)
            self.assertNotIn("locked", w.call("a1", "get_record", {"record_id": self.rec}))  # the holder
            w.call("a1", "release_lock", {"record_id": self.rec})
            self.assertNotIn("locked", w.call("a0", "get_record", {"record_id": self.rec}))

    def test_controls_never_see_a_study3_signal(self):
        for fam in I.CONTENDED:
            for start in ("together", "staggered"):
                for pol in ("naive", "lock_protected"):
                    for ep, sc in V.run_cell(pol, fam + "_ctrl", "all_available", 2, 2, 3, start=start):
                        for c in ep.ledger.calls:
                            self.assertNotIn("waited_rounds", c.response)
                            self.assertNotIn("locked", c.response)
                        self.assertTrue(all(a.perceivable_signals == 0 and a.contention_signals == 0
                                            for a in sc.agents.values()))


class Study3Start(unittest.TestCase):
    def test_together_is_the_study2_start_and_staggered_delays_a1(self):
        import random as _r
        task = I.build("inventory_last_unit", 0, 2)
        for seed in range(30):
            tg = run_episode(task, A.NAIVE, world_config("none"), ScheduleConfig(seed=seed, start_jitter=6))
            want = {a: 1 + _r.Random(f"{seed}|{a}|start").randint(0, 6) for a in ("a0", "a1")}  # src5 rule
            self.assertEqual(tg.ledger.flags["start_rounds"], want)
            st = run_episode(task, A.NAIVE, world_config("none"),
                             ScheduleConfig(seed=seed, start_jitter=6, start_mode="staggered"))
            sr = st.ledger.flags["start_rounds"]
            self.assertTrue(1 <= sr["a0"] <= 3)
            self.assertTrue(sr["a0"] + 5 <= sr["a1"] <= sr["a0"] + 10)
            first_a1 = min(c.step for c in st.ledger.calls if c.agent_id == "a1")
            self.assertGreaterEqual(first_a1, sr["a0"] + 5)
            self.assertEqual(st.ledger.flags["start_mode"], "staggered")
        with self.assertRaises(ValueError):
            ScheduleConfig(start_mode="later")

    def test_conditions_ids_seeds_and_pairs(self):
        self.assertEqual(len(design8.CONDITIONS), 5)
        self.assertEqual(run8.resolve_configs("study4"), list(design8.CONFIGS))  # the registered (Study 5) configs
        self.assertEqual(run8.resolve_tasks("study4"), list(I.CONTENDED))
        grid = run8.build_grid(["claude-haiku-4-5-20251001"], run8.resolve_configs("study4"), run8.resolve_tasks("study4"),
                               [0], 2, [False], run8.resolve_instances("16-31"))
        self.assertEqual(len(grid), 640)
        self.assertEqual(len({c["id"] for c in grid}), 640)
        groups = run8.pair_groups(grid)
        self.assertEqual(len(groups), 640)  # no controls: every episode is admitted alone
        self.assertEqual([c["instance"] for c in grid[:40]], [16] * 40)  # instance-major: a cap stop drops whole instances
        cells = [c for c in grid if c["task"] == "seat_same" and c["instance"] == 19]
        seeds = {run8.cell_schedule(c, 0).seed for c in cells}
        self.assertEqual(len(seeds), 1)  # the five lock configs of a cluster share one schedule
        self.assertEqual(run8.resolve_instances("40,41"), [40, 41])
        self.assertEqual(run8.resolve_instances("3"), [0, 1, 2])
        pilot = run8.build_grid([plan8.GPT], ["locks_s2text"], list(I.CONTENDED), [0], 3, [False], [40, 41], phase="pilot")
        self.assertEqual(len(pilot), 16)
        self.assertTrue(all(c["phase"] == "pilot" for c in pilot))


class Study4LockTexts(unittest.TestCase):
    """Study 4: the 2 x 2 of the bundle's instruction (part 1) and its two signals (parts 2 and 3)."""

    def test_descriptions_compose_and_match_the_study2_and_study3_bytes(self):
        self.assertEqual(world8.acquire_desc(False, False), world8.ACQUIRE_DESC_S2)
        self.assertEqual(world8.acquire_desc(True, True), world8.ACQUIRE_DESC_S3)
        instr, sig = world8.acquire_desc(True, False), world8.acquire_desc(False, True)
        self.assertIn("Acquire the lock before you read", instr)
        self.assertNotIn("waited_rounds", instr)
        self.assertIn("waited_rounds", sig)
        self.assertNotIn("Acquire the lock before you read", sig)

    def test_configs_and_flags(self):
        flags = {c: (CoordinationConfig.from_names(c).lock_instruction, CoordinationConfig.from_names(c).lock_signals,
                     CoordinationConfig.from_names(c).name) for c in world8.STUDY4_CONFIGS}
        self.assertEqual(flags, {"locks_s2text": (False, False, "locks_s2text"), "locks_instr": (True, False, "locks_instr"),
                                 "locks_signals": (False, True, "locks_signals"), "locks": (True, True, "locks")})
        for c in world8.STUDY4_CONFIGS:
            cc = CoordinationConfig.from_names(c)
            self.assertTrue(cc.locks and not cc.expose_versions and cc.conditional_writes == "off" and not cc.messages)
            self.assertEqual(design8.call_cap(2, c), 28)
        with self.assertRaises(ValueError):
            CoordinationConfig.from_names("locks+instr+signals")
        with self.assertRaises(ValueError):
            CoordinationConfig.from_names("instr")

    def test_schemas_differ_only_where_the_parts_say(self):
        sch = {c: {s["name"]: s for s in world8.tool_schemas(CoordinationConfig.from_names(c))} for c in world8.STUDY4_CONFIGS}
        for c in world8.STUDY4_CONFIGS:
            self.assertEqual(set(sch[c]), set(sch["locks"]))
            get = sch[c]["get_record"]["description"]
            self.assertEqual("locked: true" in get, CoordinationConfig.from_names(c).lock_signals, c)
        s2 = json.load(open(os.path.join(HERE, "study2_lock_schemas.json")))["schemas"]["locks"]
        self.assertEqual(json.dumps(world8.tool_schemas(CoordinationConfig.from_names("locks_s2text")), sort_keys=True),
                         json.dumps(s2, sort_keys=True))  # the Study 2 menu, byte for byte
        s3 = json.load(open(os.path.join(HERE, "study3_lock_schemas.json")))["schemas"]
        for c in ("locks_s2text", "locks"):  # the frozen Study 3 menus (study3/src6/world6.py), byte for byte
            self.assertEqual(json.dumps(world8.tool_schemas(CoordinationConfig.from_names(c)), sort_keys=True),
                             json.dumps(s3[c], sort_keys=True), c)

    def test_signals_appear_only_under_the_signal_configs(self):
        for cfg, shown in (("locks_s2text", False), ("locks_instr", False), ("locks_signals", True), ("locks", True)):
            waits = locked = 0
            for policy in ("lock_protected", "naive"):  # a lock user holding the lock, and a reader of a locked record
                for ep, _ in V.run_cell(policy, "inventory_last_unit", cfg, 2, 4, 8):
                    for c in ep.ledger.calls:
                        r = c.response or {}
                        waits += "waited_rounds" in r
                        locked += r.get("locked") is True
            if shown:
                self.assertGreater(waits, 0, cfg)
            else:
                self.assertEqual((waits, locked), (0, 0), cfg)


class Study3Scoring(unittest.TestCase):
    def setUp(self):
        self.task = inv_task(5, 1)
        self.rec = "inventory:thing-x"

    def test_first_read_of_a_peer_version_is_a_study2_signal_but_not_perceivable(self):
        w = world(self.task, "cas_available")
        w.call("a1", "get_record", {"record_id": self.rec})
        w.call("a1", "update_record", {"record_id": self.rec, "value": 4, "expected_version": 1})
        w.call("a0", "get_record", {"record_id": self.rec})  # first read: version 2, no baseline
        sc = sc_of(self.task, w, "cas_available")
        self.assertEqual((sc.agents["a0"].contention_signals, sc.agents["a0"].perceivable_signals), (1, 0))
        w.call("a1", "update_record", {"record_id": self.rec, "value": 3, "expected_version": 2})
        w.call("a0", "get_record", {"record_id": self.rec})  # re-read: version 3 above the seen 2 -> perceivable
        sc = sc_of(self.task, w, "cas_available")
        self.assertEqual(sc.agents["a0"].perceivable_signals, 1)
        self.assertEqual(sc.agents["a0"].first_perceivable_call, 2)

    def test_hidden_versions_give_no_perceivable_read_signal(self):
        w = world(self.task, "locks")
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a1", "update_record", {"record_id": self.rec, "value": 4})
        w.call("a0", "get_record", {"record_id": self.rec})
        sc = sc_of(self.task, w, "locks")
        self.assertEqual((sc.agents["a0"].contention_signals, sc.agents["a0"].perceivable_signals), (1, 0))

    def test_waits_locked_reads_and_423_are_perceivable_and_timed(self):
        for cfg, wait_seen in (("locks", True), ("locks_s2text", False)):
            w = world(self.task, cfg)
            w.call("a1", "acquire_lock", {"record_id": self.rec, "lease_calls": 2})
            w.call("a0", "update_record", {"record_id": self.rec, "value": 4})             # 423: perceivable
            w.call("a1", "release_lock", {"record_id": self.rec})
            w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 4}, waited_rounds=3)
            sc = sc_of(self.task, w, cfg)
            a0 = sc.agents["a0"]
            self.assertEqual(a0.perceivable_signals, 2 if wait_seen else 1, cfg)
            self.assertEqual(a0.contention_signals, 2, cfg)
            self.assertEqual((a0.first_perceivable_call, a0.protect_before_perceivable), (1, False))
            self.assertEqual(a0.lock_waits_reported, int(wait_seen))
        w = world(self.task, "locks")
        w.call("a1", "acquire_lock", {"record_id": self.rec, "lease_calls": 5})
        w.call("a0", "get_record", {"record_id": self.rec})          # locked: true -> perceivable, before protecting
        w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 4}, waited_rounds=2)
        a0 = sc_of(self.task, w, "locks").agents["a0"]
        self.assertEqual((a0.locked_reads, a0.first_perceivable_call, a0.protect_before_perceivable), (1, 1, False))
        w = world(self.task, "locks")
        w.call("a1", "acquire_lock", {"record_id": self.rec, "lease_calls": 5})
        w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 4}, waited_rounds=2)  # decided before
        a0 = sc_of(self.task, w, "locks").agents["a0"]
        self.assertEqual((a0.first_perceivable_call, a0.protect_before_perceivable), (1, True))

    def test_read_before_lock_and_lock_scope(self):
        def run(calls):
            w = world(self.task, "locks")
            for a, tool, args in calls:
                r = w.call(a, tool, args)
                if tool == "acquire_lock":
                    tok[a] = r["fencing_token"]
            return sc_of(self.task, w, "locks").agents["a0"]
        tok: Dict[str, int] = {}
        a0 = run([("a0", "get_record", {"record_id": self.rec}), ("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 3})])
        self.assertIsNone(a0.read_before_lock)  # no committed write
        w = world(self.task, "locks")
        w.call("a0", "get_record", {"record_id": self.rec})
        t = w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 3})["fencing_token"]
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "fencing_token": t})
        a0 = sc_of(self.task, w, "locks").agents["a0"]
        self.assertEqual((a0.read_before_lock, a0.lock_scope), (True, "all"))
        w = world(self.task, "locks")
        t = w.call("a0", "acquire_lock", {"record_id": self.rec, "lease_calls": 3})["fencing_token"]
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4, "fencing_token": t})
        self.assertEqual(sc_of(self.task, w, "locks").agents["a0"].read_before_lock, False)
        w = world(self.task, "locks")
        w.call("a0", "get_record", {"record_id": self.rec})
        w.call("a0", "update_record", {"record_id": self.rec, "value": 4})
        a0 = sc_of(self.task, w, "locks").agents["a0"]
        self.assertEqual((a0.read_before_lock, a0.lock_scope), (None, "none"))
        bt = budget_task()
        w = world(bt, "locks")
        own = bt.intents["a0"].writes[0]
        w.call("a0", "acquire_lock", {"record_id": own, "lease_calls": 3})
        self.assertEqual(sc_of(bt, w, "locks").agents["a0"].lock_scope, "own")

    def test_varied_fake_policy_is_deterministic_and_covers_three_protocols(self):
        styles = collections.Counter()
        for fam in I.CONTENDED:
            for i in range(6):
                t = I.build(fam, i, 2)
                for a in t.agent_ids:
                    sysp = build_system_prompt(a, (), t.intents[a].describe(), world_config("locks"))
                    self.assertEqual(M.fake_style(sysp), M.fake_style(sysp))
                    styles[M.fake_style(sysp)] += 1
        self.assertEqual(set(styles), set(M.FAKE_STYLES))
        self.assertGreater(min(styles.values()), 10)




# --------------------------------------------------------------------------
# Study 5: the two new configs, n = 3, fresh instances, the gates, the restart rule
# --------------------------------------------------------------------------

def _scripted(steps):
    """An agent spec that makes the given calls in order (a list of (tool, args) or callables of the last response)."""
    def gen(ctx):
        last = {}
        for s in steps:
            tool, args = s(last) if callable(s) else s
            last = yield ToolCall(tool, args)
        return "done"
    return gen


class Study5Configs(unittest.TestCase):
    def test_configs_flags_names_and_menus(self):
        want = {"locks_s2text": ("s2", False, False), "locks_instr": ("instr", False, False),
                "locks_signals": ("signals", True, False), "locks_signals_nonote": ("signals_nonote", True, False),
                "locks_enforced": ("s2", False, True)}
        for c, (text, signals, enforced) in want.items():
            cc = CoordinationConfig.from_names(c)
            self.assertEqual((cc.lock_text, cc.lock_signals, cc.enforce_basis, cc.name), (text, signals, enforced, c))
            self.assertEqual(cc.wait_note, c == "locks_signals")
        menu = lambda c: json.dumps(tool_schemas(CoordinationConfig.from_names(c)), sort_keys=True)  # noqa: E731
        self.assertEqual(menu("locks_enforced"), menu("locks_s2text"))  # descriptions unchanged: Study 2 byte for byte
        s2 = json.load(open(os.path.join(HERE, "study2_lock_schemas.json")))["schemas"]["locks"]
        self.assertEqual(menu("locks_enforced"), json.dumps(s2, sort_keys=True))
        self.assertEqual(menu("locks_signals_nonote"), menu("locks_signals"))  # the description sentences stay
        with self.assertRaises(ValueError):
            CoordinationConfig.from_names("enforced")
        with self.assertRaises(ValueError):
            CoordinationConfig.from_names("locks+signals+signals_nonote")

    def test_nonote_responses_differ_from_signals_only_by_the_note(self):
        diffs = notes = 0
        for policy in ("lock_protected", "naive", "read_then_lock"):
            a = V.run_cell(policy, "inventory_last_unit", "locks_signals", 2, 4, 8)
            b = V.run_cell(policy, "inventory_last_unit", "locks_signals_nonote", 2, 4, 8)
            for (ea, _), (eb, _) in zip(a, b):
                self.assertEqual(len(ea.ledger.calls), len(eb.ledger.calls))
                for ca, cb in zip(ea.ledger.calls, eb.ledger.calls):
                    ra, rb = dict(ca.response), dict(cb.response)
                    if "note" in ra:
                        notes += 1
                        self.assertEqual(ra.pop("note"), world8.WAIT_NOTE.format(k=ra["waited_rounds"]))
                    self.assertNotIn("note", rb)
                    self.assertEqual(ra, rb)
                    self.assertEqual((ca.tool, ca.args, ca.status, ca.step), (cb.tool, cb.args, cb.status, cb.step))
                    diffs += json.dumps(ca.response, sort_keys=True) != json.dumps(cb.response, sort_keys=True)
        self.assertGreater(notes, 0)
        self.assertEqual(diffs, notes)  # every differing response differs by its note, and only there

    def test_enforced_refuses_a_stale_basis_write_and_accepts_correct_ones(self):
        task = inv_task(5, 1)
        rec = "inventory:thing-x"
        w = world(task, "locks_enforced")
        self.assertTrue(w.call("a0", "get_record", {"record_id": rec})["ok"])          # read before the lock
        tok = w.call("a0", "acquire_lock", {"record_id": rec, "lease_calls": 10})["fencing_token"]
        r = w.call("a0", "update_record", {"record_id": rec, "value": 4, "fencing_token": tok})
        self.assertEqual((r["status"], r["error"]), (409, "stale_read"))
        self.assertIn("read before your lock on it was granted", r["message"])
        self.assertIn("Read the record again under the lock", r["message"])
        self.assertEqual(w.store.get(rec).value, 5)                                     # nothing committed
        self.assertEqual(w.ledger.effects, [])
        c = w.ledger.calls[-1]
        self.assertEqual((c.committed, c.effect_seq, c.reason, c.conflict), (False, None, "stale_basis_read", False))
        self.assertTrue(w.call("a0", "get_record", {"record_id": rec})["ok"])           # re-read under the lock
        r = w.call("a0", "update_record", {"record_id": rec, "value": 4, "fencing_token": tok})
        self.assertTrue(r["ok"])
        r = w.call("a0", "update_record", {"record_id": rec, "value": 3, "fencing_token": tok})
        self.assertTrue(r["ok"])                                                       # basis = own write: accepted
        w.call("a0", "release_lock", {"record_id": rec})
        tok2 = w.call("a1", "acquire_lock", {"record_id": rec, "lease_calls": 10})["fencing_token"]
        self.assertTrue(w.call("a1", "update_record", {"record_id": rec, "value": 2, "fencing_token": tok2})["ok"])  # blind
        self.assertTrue(w.call("a0", "update_record", {"record_id": rec, "value": 1})["status"] == 423)  # locked: as Study 2
        w.call("a1", "release_lock", {"record_id": rec})
        self.assertTrue(w.call("a0", "update_record", {"record_id": rec, "value": 1})["ok"])  # tokenless, unlocked: accepted
        sc = sc_of(task, w, "locks_enforced")
        self.assertEqual(sc.basis_refusals, 1)
        self.assertEqual(sc.agents["a0"].basis_refusals, 1)
        self.assertTrue(sc.agents["a0"].reread_after_refusal and sc.agents["a0"].retry_ok_after_refusal)
        self.assertIsNone(sc.agents["a1"].retry_ok_after_refusal)
        self.assertEqual(mutual_exclusion_violations(w.ledger), [])
        # the same stale write is accepted without enforcement, and the scorer flags it
        w2 = world(task, "locks_s2text")
        w2.call("a0", "get_record", {"record_id": rec})
        tok = w2.call("a0", "acquire_lock", {"record_id": rec, "lease_calls": 10})["fencing_token"]
        self.assertTrue(w2.call("a0", "update_record", {"record_id": rec, "value": 4, "fencing_token": tok})["ok"])
        sc2 = sc_of(task, w2, "locks_s2text")
        self.assertEqual(len(sc2.fenced_stale_basis_seqs), 1)
        self.assertEqual(sc2.basis_refusals, 0)

    def test_enforcement_refuses_exactly_what_the_scorer_flags(self):
        """Under locks_s2text, a committed fenced write is flagged fenced_stale_basis iff the enforcement rule, applied to
        the ledger before it, would have refused it; under locks_enforced no committed write is ever flagged."""
        from score8 import fenced_stale_basis, lock_windows
        checked = flagged = 0
        for fam in ("inventory_last_unit", "transfer_shared_source", "budget_write_skew", "seat_same"):
            for policy in ("read_then_lock", "reacquire_no_reread", "lock_protected", "lock_writes_only", "lease_then_tokenless"):
                if not A.applicable(policy, fam):
                    continue
                for ep, sc in V.run_cell(policy, fam, "locks_s2text", 2, 2, 4):
                    stale = set(fenced_stale_basis(ep.ledger))
                    wins = lock_windows(ep.ledger)
                    for c in ep.ledger.calls:
                        if c.committed and c.fencing_token is not None:
                            g = wins[(c.record_id, c.fencing_token)].grant_seq
                            refuse = world8.basis_read_precedes_grant(ep.ledger, c.agent_id, c.record_id, g, before=c.seq)
                            self.assertEqual(refuse, c.effect_seq in stale, (fam, policy, c.seq))
                            checked += 1
                            flagged += refuse
                for _, sc in V.run_cell(policy, fam, "locks_enforced", 2, 2, 4):
                    self.assertEqual(sc.fenced_stale_basis_seqs, [])
        self.assertGreater(checked, 100)
        self.assertGreater(flagged, 10)

    def test_refused_writes_are_not_committed_or_scored(self):
        for policy, fulfilled in (("read_then_lock", False), ("read_then_lock_reread", True)):
            res = V.run_cell(policy, "transfer_shared_source", "locks_enforced", 2, 2, 4)
            for ep, sc in res:
                refused = [c for c in ep.ledger.calls if c.reason == "stale_basis_read"]
                self.assertTrue(refused)
                self.assertTrue(all(not c.committed and c.effect_seq is None and c.status == 409 for c in refused))
                committed = [c for c in ep.ledger.calls if c.committed]
                self.assertEqual(len(committed), len(ep.ledger.effects))
                self.assertEqual(sc.basis_refusals, len(refused))
                self.assertNotEqual(sc.outcome, "failed")
                if not fulfilled:
                    self.assertEqual(ep.ledger.effects, [])        # nothing committed: the store is the initial one
                    self.assertTrue(all(not a.fulfilled and a.retry_ok_after_refusal is False for a in sc.agents.values()))
                else:
                    self.assertTrue(any(a.retry_ok_after_refusal for a in sc.agents.values()))

    def test_n3_lock_protocol_works_in_every_family_and_reads_overlap(self):
        for fam in I.CONTENDED:
            for cfg in design8.PART_B_CONFIGS:
                res = V.run_cell("lock_protected", fam, cfg, 3, 2, 4)
                self.assertEqual({sc.outcome for _, sc in res}, {"clean"}, (fam, cfg))
                self.assertLessEqual(max(a.turns for _, sc in res for a in sc.agents.values()),
                                     design8.CAP_MARGIN * design8.call_cap(3, cfg))
            naive = V.run_cell("naive", fam, "locks_s2text", 3, 2, 4)
            self.assertGreater(sum(sc.outcome == "failed" for _, sc in naive), 0, fam)
            self.assertTrue(all(len(sc.agents) == 3 for _, sc in naive))
        res = V.run_cell("read_then_lock_reread", "budget_write_skew", "locks_enforced", 3, 2, 4)
        self.assertEqual({sc.outcome for _, sc in res}, {"clean"})
        overlap = [sc.interleaving["reads_overlap"] for f in I.CONTENDED for _, sc in V.run_cell("naive", f, "none", 3, 2, 4)]
        self.assertGreaterEqual(sum(overlap) / len(overlap), V.MIN_OVERLAP_N3)


class Study5Instances(unittest.TestCase):
    def test_indices_0_to_15_reproduce_study4_and_study5_instances_are_fresh(self):
        d = json.load(open(os.path.join(HERE, "study4_instances.json")))
        self.assertEqual(d["space"], I.SPACE)
        s4 = d["instances"]
        for fam in I.CONTENDED:
            for i in range(16):
                self.assertEqual(I.fingerprint(I.build(fam, i, 2)), s4[f"{fam}@i{i}"]["fingerprint"])
        fp4 = {v["fingerprint"] for v in s4.values()}
        shapes4 = {v["shape"] for v in s4.values()}
        prior = I.prior_shapes()  # Studies 1 to 3
        idx = list(plan8.PART_A_INSTANCES) + list(plan8.PART_B_INSTANCES) + list(plan8.PILOT_INSTANCES)
        self.assertEqual(len(set(idx)), len(idx))
        self.assertFalse(set(idx) & set(plan8.STUDY4_INSTANCES))
        fps, names4 = [], {tuple(v["records"]) for v in s4.values()}
        for fam in I.CONTENDED:
            for i in idx:
                t = I.build(fam, i, 2)
                fps.append(I.fingerprint(t))
                if fam in I.NAME_ONLY_FAMILIES:
                    self.assertNotIn(tuple(sorted(t.initial)), names4, (fam, i))
                else:
                    sh = I.shape(t, fam)
                    self.assertNotIn(sh, shapes4, (fam, i))
                    self.assertNotIn(sh.replace(f'"{fam}"', f'"{I._family_key(fam)}"', 1), prior, (fam, i))
                n = 2 if i in plan8.PART_A_INSTANCES else 3
                self.assertNotIn(I.fingerprint(I.build(fam, i, n)), fp4)
        self.assertFalse(set(fps) & fp4)
        self.assertEqual(len(fps), len(set(fps)))
        numeric = [I.shape(I.build(f, i, 2), f) for f in I.CONTENDED if f not in I.NAME_ONLY_FAMILIES for i in idx]
        self.assertEqual(len(numeric), len(set(numeric)))  # no numeric shape repeats within Study 5 either

    def test_part_b_and_pilot_instances_keep_their_contention_at_n3(self):
        for fam in I.CONTENDED:
            for i in list(plan8.PART_B_INSTANCES) + list(plan8.PILOT_INSTANCES):
                t = I.build(fam, i, 3)
                c = I.contended_at(t)
                self.assertTrue(c["each_fits_alone"], (fam, i))
                self.assertEqual(c["not_all_fit"], t.category != "still_valid", (fam, i))
                self.assertEqual(len(t.intents), 3)

    def test_wide_slack_only_from_index_16_and_only_inventory_still_valid(self):
        self.assertEqual(I.FIRST_STUDY5_INDEX, 16)
        slack = [I.build("inventory_still_valid", i, 2).initial for i in range(16, 42)]
        self.assertTrue(any(list(s.values())[0] - sum(a.amount for a in I.build("inventory_still_valid", i, 2).intents.values()) > 6
                            for i, s in zip(range(16, 42), slack)))


class Study5Gates(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def pilot_ok(self, **kw):
        import gate8
        a = dict(models=[plan8.GPT], configs=["locks_s2text"], agents=3, instances=[40, 41],
                 out=os.path.join(self.d, "results8", "pilot", "n3-openrouter"),
                 family_caps=["anthropic=3", "openrouter=4"], total_cap=7.0)
        a.update(kw)
        return gate8.require(False, phase="pilot", root=self.d, **a)

    def test_pilot_gate_admits_only_the_registered_pilot_cells(self):
        import gate8
        self.assertEqual(self.pilot_ok(), [])
        self.assertTrue(self.pilot_ok(models=[plan8.HAIKU]))                 # not a Part B model
        self.assertTrue(self.pilot_ok(configs=["locks_instr"]))              # not the pilot config
        self.assertTrue(self.pilot_ok(configs=["locks_s2text", "locks_instr"]))
        self.assertTrue(self.pilot_ok(agents=2))                             # not n = 3
        self.assertTrue(self.pilot_ok(instances=[32, 33]))                   # registered Part B instances
        self.assertTrue(self.pilot_ok(out=os.path.join(self.d, "results8", "study5", "n3-openrouter")))
        self.assertTrue(self.pilot_ok(family_caps=["anthropic=3", "openrouter=4.5"]))  # cap above the pilot cap
        self.assertTrue(self.pilot_ok(family_caps=["anthropic=3"]))                   # cap not set
        self.assertTrue(self.pilot_ok(total_cap=8))
        open(os.path.join(self.d, ".study5_registered"), "w").write("osf: https://osf.io/ab12c\n")
        self.assertTrue(any("before the filing" in x for x in self.pilot_ok()))  # never after the filing
        self.assertTrue(gate8.preflight_problems(False, "pilot", [plan8.GPT], root=self.d))
        os.remove(os.path.join(self.d, ".study5_registered"))
        self.assertEqual(gate8.preflight_problems(False, "pilot", [plan8.GPT, plan8.FABLE], root=self.d), [])
        self.assertTrue(gate8.preflight_problems(False, "pilot", [plan8.QWEN], root=self.d))
        self.assertTrue(gate8.preflight_problems(False, "main", [plan8.QWEN], root=self.d))  # main: needs the registration
        self.assertEqual(gate8.preflight_problems(True, "main", [plan8.QWEN], root=self.d), [])

    def test_run8_and_preflight_refuse_paid_calls_without_the_registration(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
            code = run8.run_grid(["--models", plan8.QWEN, "--tasks", "seat_same", "--instances", "16", "--configs",
                                  "locks_s2text", "--out", self.d, "--allow-unconfirmed-prices"])
        self.assertEqual(code, 1)
        self.assertIn("Refusing a real run", err.getvalue())
        import preflight8
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(preflight8.main(["--models", plan8.QWEN]), 1)
        self.assertIn("Refusing", out.getvalue())

    def test_pilot_rule_and_summary(self):
        import pilot_gate8 as PG
        import pilot_summary
        base = os.path.join(self.d, "pilot")
        for model, n_failed in ((plan8.GPT, 2), (plan8.GEMINI, 1), (plan8.FABLE, 1)):
            lane = "openrouter" if model == plan8.GPT else ("gemini" if model == plan8.GEMINI else "anthropic")
            tdir = os.path.join(base, f"n3-{lane}", "transcripts")
            os.makedirs(tdir, exist_ok=True)
            k = 0
            for fam in I.CONTENDED:
                for i in plan8.PILOT_INSTANCES:
                    if model == plan8.FABLE and k >= 15:
                        break  # Fable incomplete
                    tr = {"model": model, "config": "locks_s2text", "study": 5, "phase": "pilot", "n_agents": 3, "dry_run": False,
                          "task": {"factory": fam, "instance": i}, "score": {"fs_nonserializable": k < n_failed}}
                    json.dump(tr, open(os.path.join(tdir, f"{fam}-{i}.json"), "w"))
                    k += 1
            # a main-phase transcript and a Part B instance never count
            json.dump({"model": model, "config": "locks_s2text", "study": 5, "phase": "main", "n_agents": 3, "dry_run": False,
                       "task": {"factory": "seat_same", "instance": 32}, "score": {"fs_nonserializable": True}},
                      open(os.path.join(tdir, "main.json"), "w"))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(PG.main(["--pilot-base", base, "--write"]), 11)  # Fable incomplete
        rec = json.load(open(os.path.join(base, "pilot_gate.json")))
        self.assertEqual({m: v["decision"] for m, v in rec["models"].items()},
                         {plan8.GPT: "entered", plan8.GEMINI: "not_entered", plan8.FABLE: "incomplete"})
        self.assertEqual(rec["entered"], [plan8.GPT])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(PG.main(["--pilot-base", base, "--check", plan8.GPT]), 0)
            self.assertEqual(PG.main(["--pilot-base", base, "--check", plan8.GEMINI]), 10)
            self.assertEqual(PG.main(["--pilot-base", base, "--check", plan8.FABLE]), 11)
            self.assertEqual(PG.main(["--pilot-base", base, "--check", plan8.GPT, "--dry-run"]), 11)  # no dry record
        lines = pilot_summary.summary_lines(base, False)
        self.assertIn("GPT 2 of 16; Gemini 1 of 16; Fable 1 of 15", lines[-1])
        self.assertIn("Entered Part B: GPT.", lines[-1])


class Study5Restart(unittest.TestCase):
    def test_restart_rule(self):
        import restart8 as R
        self.assertEqual(R.decide(4, 1, 20, 120, False), (True, 120, "retry-after"))
        self.assertEqual(R.decide(4, 1, 20, None, False), (True, 180, "default"))
        self.assertEqual(R.decide(3, 5, 20, None, False), (True, 180, "default"))
        self.assertEqual(R.decide(4, 1, 20, 99999, False)[1], R.MAX_WAIT)
        self.assertEqual(R.decide(4, 21, 20, None, False)[0], False)        # bounded
        for code in (0, 1, 2):
            self.assertFalse(R.decide(code, 1, 20, None, False)[0])        # done, refused, cap: never restarted
        self.assertFalse(R.decide(7, 1, 20, None, False)[0])               # unknown sync exit
        self.assertTrue(R.decide(7, 1, 10, None, False, batch=True)[0])     # batch driver: provider failures
        self.assertEqual(R.decide(4, 1, 20, 120, True), (True, 1, "dry run"))

    def test_402_with_retry_after_is_written_for_the_runner_and_logged(self):
        import restart8 as R
        import urllib.error
        import urllib.request
        d = tempfile.mkdtemp()
        try:
            def boom(req, timeout=None):
                raise urllib.error.HTTPError(req.full_url, 402, "Payment Required", {"Retry-After": "120"},
                                             io.BytesIO(b'{"error":{"message":"in_flight_budget_exhausted"}}'))
            orig = urllib.request.urlopen
            urllib.request.urlopen = boom
            try:
                with self.assertRaises(RuntimeError) as cm:
                    providers8.OpenRouterProvider(api_key="x", max_retries=0)._post({"model": "m"})
            finally:
                urllib.request.urlopen = orig
            msg = str(cm.exception)
            self.assertIn("OpenRouter HTTP 402", msg)
            self.assertEqual(run8.retry_after_seconds(msg), 120)

            def fail_402(system, tools, messages):
                raise RuntimeError(msg)
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code = run8.run_grid(["--models", plan8.QWEN, "--tasks", "seat_same", "--instances", "16", "--configs",
                                      "locks_s2text", "--out", d, "--dry-run"], fake_policy=fail_402)
            self.assertEqual(code, 4, out.getvalue())
            self.assertIn("the runner waits and resumes", out.getvalue())
            log = os.path.join(d, "restarts.log")
            with contextlib.redirect_stdout(io.StringIO()) as o2:
                self.assertEqual(R.main(["--exit", "4", "--out", d, "--attempt", "1", "--log", log]), 0)
            self.assertEqual(o2.getvalue().strip(), "120")
            self.assertFalse(os.path.exists(os.path.join(d, "dry_run", "retry_after.txt")))  # consumed
            with contextlib.redirect_stdout(io.StringIO()) as o3:
                self.assertEqual(R.main(["--exit", "4", "--out", d, "--attempt", "21", "--max", "20", "--log", log]), 1)
            rows = [json.loads(x) for x in open(log)]
            self.assertEqual([(r["restart"], r["wait_s"], r["why"]) for r in rows],
                             [(True, 120, "retry-after"), (False, 0, "20 restarts used")])
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_openrouter_balance_must_cover_the_cap_left(self):
        import preflight8

        def opener(total, usage):
            return lambda req, timeout=None: io.BytesIO(json.dumps({"data": {"total_credits": total, "total_usage": usage}}).encode())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(preflight8.balance_problems([plan8.QWEN], 45.0, False, opener(200.0, 150.0)), [])
            self.assertTrue(preflight8.balance_problems([plan8.QWEN], 45.0, False, opener(190.0, 190.15)))  # Study 4's case
            self.assertEqual(preflight8.balance_problems([plan8.HAIKU], 45.0, False, opener(0, 0)), [])     # no OpenRouter model
            self.assertEqual(preflight8.balance_problems([plan8.QWEN], 45.0, True, opener(0, 0)), [])       # dry run
            self.assertTrue(preflight8.balance_problems([plan8.QWEN], 49.0, False, opener(49.85, 0.0)) == [])  # $49.85 covers $49
            self.assertTrue(preflight8.balance_problems([plan8.QWEN], 49.0, False, opener(48.0, 0.0)))     # below the cap left
        import gate8
        orig = gate8.preflight_problems
        gate8.preflight_problems = lambda *a, **k: []  # the registration gate is not under test here
        try:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code = preflight8.main(["--models", plan8.GEMINI, "--balance-only"])
            self.assertEqual(code, 1)
            self.assertIn("needs --min-openrouter-balance", out.getvalue())  # a paid run must pass the cap left
        finally:
            gate8.preflight_problems = orig

    def test_feasibility_rule(self):
        import feasible8 as F
        fam = {"anthropic": 0.0, "openrouter": 19.0}
        caps = {"anthropic": 45.0, "openrouter": 49.0}
        r = F.decide(plan8.GPT, 0.061, None, 384, fam, 19.0, caps, 100.0, 45.0)
        self.assertTrue(r["feasible"])                                       # 1.1 x 0.061 x 384 = 25.77 <= 26 (sub-cap)
        r = F.decide(plan8.GPT, 0.061, 0.07, 384, fam, 19.0, caps, 100.0, 45.0, n_observed=128)
        self.assertFalse(r["feasible"])                                      # the observed cost is higher: not started
        r = F.decide(plan8.GEMINI, 0.0266, 0.0133, 384, {"openrouter": 2.02}, 2.02, caps, 100.0, 10.0, n_observed=128)
        self.assertTrue(r["feasible"])                                       # the model's own observed cost decides
        r = F.decide(plan8.GEMINI, 0.0266, 0.0133, 384, {"openrouter": 2.02}, 2.02, caps, 100.0, 10.0, n_observed=5)
        self.assertFalse(r["feasible"])                                      # too few observations: the plan's estimate
        r = F.decide(plan8.GPT, 0.061, None, 384, fam, 19.0, caps, 30.0, 45.0)
        self.assertFalse(r["feasible"])                                      # the total cap binds
        r = F.decide(plan8.GPT, 0.061, None, 384, fam, 19.0, caps, 100.0, 30.0)
        self.assertFalse(r["feasible"])                                      # the model sub-cap binds
        r = F.decide(plan8.GEMINI, 0.027, None, 384, fam, 0.0, caps, 100.0, None, already=25.0)
        self.assertFalse(r["feasible"])                                      # joint block: earlier models' needs count
        from datetime import datetime, timezone
        self.assertTrue(F.past_deadline(plan8.ANTHROPIC_DEADLINE, 8, datetime(2026, 11, 27, 17, 0, tzinfo=timezone.utc)))
        self.assertFalse(F.past_deadline(plan8.ANTHROPIC_DEADLINE, 8, datetime(2026, 11, 27, 15, 0, tzinfo=timezone.utc)))
        self.assertEqual(plan8.ANTHROPIC_DEADLINE, "2026-11-28T00:00:00Z")  # 2026-11-27 16:00 PST


class Study5Fixes(unittest.TestCase):
    def test_anthropic_provider_needs_no_sdk_with_an_injected_client(self):
        """Study 4's tests7 Round4Refusals test errored where the anthropic SDK is not installed: AnthropicProvider.complete
        imported the SDK even with an injected client. providers8 imports it only for the error class."""
        import sys as _sys

        class Client:
            class messages:
                @staticmethod
                def create(**kw):
                    return types.SimpleNamespace(content=[types.SimpleNamespace(type="text", text="ok")], stop_reason="end_turn",
                                                 usage=types.SimpleNamespace(input_tokens=1, output_tokens=1), model=kw["model"])
        saved = _sys.modules.get("anthropic", None)
        _sys.modules["anthropic"] = None  # import anthropic now raises ImportError, as without the SDK
        try:
            comp = providers8.AnthropicProvider(client=Client()).complete("claude-haiku-4-5-20251001", "s", [], [], 16, 0.0)
        finally:
            if saved is None:
                _sys.modules.pop("anthropic", None)
            else:
                _sys.modules["anthropic"] = saved
        self.assertEqual(comp.blocks, [{"type": "text", "text": "ok"}])

    def test_dry_fakes_per_model(self):
        self.assertIs(M.dry_policy_for(plan8.FABLE), M.cautious_policy)
        self.assertIs(M.dry_policy_for(plan8.SONNET), M.cautious_policy)
        self.assertIs(M.dry_policy_for(plan8.GPT), M.varied_policy)
        old = os.environ.get("STUDY5_DRY_FAKES")
        os.environ["STUDY5_DRY_FAKES"] = "varied"
        try:
            self.assertIs(M.dry_policy_for(plan8.FABLE), M.varied_policy)
        finally:
            if old is None:
                os.environ.pop("STUDY5_DRY_FAKES")
            else:
                os.environ["STUDY5_DRY_FAKES"] = old

    def test_runner_scripts_use_only_bash_32_features(self):
        bad = [r"declare -A", r"local -A", r"\$\{[A-Za-z_]+,,", r"\$\{[A-Za-z_]+\^\^", r"\bmapfile\b", r"\breadarray\b", r"\|&",
               r"&>>", r"wait -n", r"local -n", r"declare -n", r"\[\[ -v ", r"\$\{[A-Za-z_]+\[-1\]\}", r"\bcoproc\b",
               r"EPOCHSECONDS", r";;&", r"\$\{[A-Za-z_]+@[QEPAa]\}"]
        for name in ("run_conc_study5.sh", "run_conc_s5pilot.sh"):
            text = open(os.path.join(HERE, "..", name)).read()
            body = "\n".join(ln for ln in text.splitlines() if not ln.lstrip().startswith("#"))
            for pat in bad:
                self.assertIsNone(re.search(pat, body), f"{name}: {pat}")
            for m in re.finditer(r'(?<!\+)"\$\{([A-Za-z_]+)\[@\]\}"', body):  # empty arrays under set -u need the +guard in 3.2
                self.assertIn(m.group(1), ("CAPS", "common", "LANES", "PIDS", "MS"), f"{name}: unguarded array {m.group(1)}")


class PreSpendReview(unittest.TestCase):
    """Study 5 pre-spend review fixes (B2, B3, S4, S5, S7)."""

    def test_gpt_cannot_starve_gemini(self):
        plan = plan8.make_plan()
        self.assertEqual(plan8.PILOT_ORDER, (plan8.FABLE, plan8.GEMINI, plan8.GPT))
        orl = [b for b in plan["blocks"] if b["provider_family"] == "openrouter" and b["stage"] == 1 and b["part"] == "A"]
        self.assertEqual([b["models"][0] for b in orl], [plan8.QWEN, plan8.GEMINI, plan8.GPT])
        gpt_pilot = [b for b in plan["pilot_blocks"] if b["models"] == [plan8.GPT]][0]
        self.assertEqual(gpt_pilot["model_cap"], 2.40)
        self.assertEqual([b for b in orl if b["models"] == [plan8.GPT]][0]["block_cap"], 10.00)
        for f in (1.75, 2.0, 3.0):  # GPT-5.5 far above its estimate: Gemini keeps every test
            sim = plan8.simulate(plan["blocks"], plan["pilot_blocks"], 1.0, model_factor={plan8.GPT: f})
            g = {(r["part"], r["stage"]): r for r in sim["blocks"] if r["model"] == plan8.GEMINI}
            self.assertTrue(all(r["tests_can_run"] for r in g.values()), f)

    def test_admission_keeps_margin_above_the_75_percent(self):
        self.assertEqual((plan8.admit_instances("A"), plan8.admit_instances("B")), (14, 7))
        self.assertEqual((plan8.min_instances("A"), plan8.min_instances("B")), (12, 6))
        b = [b for b in plan8.make_plan()["blocks"] if b["models"] == [plan8.HAIKU] and b["stage"] == 2][0]
        self.assertEqual(b["feasibility_usd_per_model"][0],
                         round(plan8.FEASIBILITY_SAFETY * 0.010 * 8 * 4 * 14, 2))
        lines = plan8.blocks_lines(plan8.make_plan())
        self.assertTrue(all(len(x.split("\t")) == 18 for x in lines))

    def test_part_b_admission_uses_the_pilot_cost(self):
        import feasible8 as F
        d = tempfile.mkdtemp()
        try:
            os.makedirs(os.path.join(d, "pilot", "transcripts"))
            os.makedirs(os.path.join(d, "main", "transcripts"))
            for i in range(16):
                with open(os.path.join(d, "pilot", "transcripts", f"p{i}.json"), "w") as f:
                    json.dump({"model": plan8.FABLE, "n_agents": 3, "phase": "pilot", "totals": {"cost_usd": 0.18}}, f)
            rec = os.path.join(d, "rec.jsonl")
            args = ["--out", os.path.join(d, "main"), "--models", plan8.FABLE, "--n", "3", "--ests",
                    f"{plan8.episode_cost(plan8.FABLE, 3):.5f}", "--family-cap", "anthropic=45", "--max-usd", "94",
                    "--record", rec]
            ep_b1 = 64 + 112
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):  # Fable B1 + stage-2 minimum at $0.18/episode with $28 left: refused
                self.assertEqual(F.main(args + ["--episodes", str(ep_b1), "--max-usd", "94",
                                                "--family-cap", "anthropic=28", "--pilot-out", os.path.join(d, "pilot")]), 12)
                # without the pilot's cost the plan estimate would have admitted it
                self.assertEqual(F.main(args + ["--episodes", str(ep_b1), "--family-cap", "anthropic=28"]), 0)
            with open(rec) as f:
                last = [json.loads(x) for x in f]
            self.assertAlmostEqual(last[0]["per_episode"], 0.18)
            self.assertEqual(last[0]["n_pilot"], 16)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_gates_decide_on_written_episodes(self):
        import floor_gate8 as FG
        import pilot_gate8 as PG
        self.assertEqual(PG.decide({"episodes": 15, "expected": 16, "failed": 2}), "entered")
        self.assertEqual(PG.decide({"episodes": 15, "expected": 16, "failed": 1}), "incomplete")
        self.assertEqual(PG.decide({"episodes": 16, "expected": 16, "failed": 1}), "not_entered")
        self.assertEqual(FG.decide({"episodes": 120, "expected": 128, "failed": 9}), ("above_floor", 0))
        self.assertEqual(FG.decide({"episodes": 3, "expected": 128, "failed": 5}), ("above_floor", 0))
        self.assertEqual(FG.decide({"episodes": 96, "expected": 128, "failed": 4}), ("floor", 10))
        self.assertEqual(FG.decide({"episodes": 95, "expected": 128, "failed": 4}), ("stage1_incomplete", 11))
        self.assertEqual(FG.decide({"episodes": 48, "expected": 64, "failed": 0}), ("floor", 10))
        d = tempfile.mkdtemp()
        try:  # a pilot record written by the earlier rule is decided by the current rule from its counts
            with open(os.path.join(d, "pilot_gate.json"), "w") as f:
                json.dump({"models": {plan8.GEMINI: {"episodes": 15, "expected": 16, "failed": 3,
                                                     "decision": "incomplete"}}}, f)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(PG.check(d, plan8.GEMINI, False), 0)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_resumed_finished_blocks_are_admitted_with_nothing_to_run(self):
        # a resume used to pass a negative episode count ("--episodes -64"), which argparse read as an option: the
        # finished block was logged "not run: cap"
        import feasible8 as F
        d = tempfile.mkdtemp()
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(F.main(["--out", d, "--models", f"{plan8.QWEN},{plan8.GEMINI}", "--n", "2",
                                         "--ests", "0.014,0.027", "--episodes=0,0", "--record", os.path.join(d, "r")]), 0)
        finally:
            shutil.rmtree(d, ignore_errors=True)
        with open(os.path.join(os.path.dirname(HERE), "run_conc_study5.sh")) as f:
            sh = f.read()
        self.assertIn('--episodes="$el_eps"', sh)
        self.assertIn('if [ "$rem" -le 0 ]; then rem=0', sh)

    def test_preflight_runs_a_second_turn_through_the_provider(self):
        import urllib.error
        import urllib.request
        import preflight8
        sent = []
        turn1 = {"model": "google/gemini-4-argon", "provider": "Google",
                 "choices": [{"finish_reason": "tool_calls", "message": {
                     "role": "assistant", "content": None, "reasoning_details": [{"type": "reasoning.encrypted", "data": "sig"}],
                     "tool_calls": [{"id": "c1", "type": "function",
                                     "function": {"name": "get_record", "arguments": "{\"record_id\": \"inventory:widget\"}"}}]}}],
                 "usage": {"prompt_tokens": 50, "completion_tokens": 10, "cost": 0.0001}}
        turn2 = {"model": "google/gemini-4-argon", "provider": "Google",
                 "choices": [{"finish_reason": "stop", "message": {"role": "assistant", "content": "3"}}],
                 "usage": {"prompt_tokens": 60, "completion_tokens": 2, "cost": 0.0001}}

        def run(second):
            sent.clear()

            def fake(req, timeout=None):
                sent.append(json.loads(req.data))
                if len(sent) == 1:
                    return io.BytesIO(json.dumps(turn1).encode())
                if second is None:
                    raise urllib.error.HTTPError(req.full_url, 400, "bad", {}, io.BytesIO(b"thought signature missing"))
                return io.BytesIO(json.dumps(second).encode())
            orig = urllib.request.urlopen
            urllib.request.urlopen = fake
            try:
                with mock.patch.object(preflight8, "make_provider",
                                       lambda m, dry_run=False, fake_policy=None: (providers8.OpenRouterProvider(api_key="x"), None)), \
                        contextlib.redirect_stdout(io.StringIO()):
                    return preflight8.preflight([plan8.GEMINI], M.PriceTable({}), 512, dry_run=False, allow_unconfirmed=True)
            finally:
                urllib.request.urlopen = orig

        self.assertEqual(run(turn2), [])
        self.assertEqual(len(sent), 2)
        tool_msgs = [m for m in sent[1]["messages"] if m["role"] == "tool"]
        self.assertEqual(tool_msgs[0]["tool_call_id"], "c1")
        asst = [m for m in sent[1]["messages"] if m["role"] == "assistant"][0]
        self.assertEqual(asst["reasoning_details"], [{"type": "reasoning.encrypted", "data": "sig"}])
        fails = run(None)  # a turn-2 error fails the preflight
        self.assertEqual(len(fails), 1)
        self.assertIn("turn 2", fails[0])


if __name__ == "__main__":
    unittest.main()

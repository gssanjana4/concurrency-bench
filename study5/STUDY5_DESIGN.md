# Study 5 design notes and decisions

This file records how Study 5 was built from Study 4 and every decision the brief left open. The registration
(`PREREGISTRATION_STUDY5.md`) is the governing text; this file explains the choices behind it.

## Why Study 5

A hard review of Study 4 found five gaps:

1. The confirmatory tests rest on two Claude models (Haiku 4.5, Sonnet 5).
2. Claude Fable 5 never failed under the Study 2 lock text (0 of 128), so it gave no test.
3. Qwen stopped after 82 of 512 episodes because the OpenRouter balance the plan assumed did not exist.
4. The `locks_signals` arm carried a wait note ("Values you read before this grant may be out of date") that
   repeats the instruction, so the signals contrast was confounded with instruction content.
5. No server-side enforcement was tested, and frontier models may not fail at n = 2.

Study 5 answers them with three non-Claude models in Part A (Qwen, GPT-5.5, Gemini 4 Argon), Fable, GPT-5.5 and Gemini
at n = 3 in Part B, a signals arm without the note, an enforcement arm, and a pilot that decides which models are
worth testing at n = 3.

## What was ported, and how

| Study 4 | Study 5 | change |
|---|---|---|
| `src7` | `src8` | module names `*7` -> `*8`; the changes below |
| `src7_batch` | `src8_batch` | Study 4's Anthropic-only driver; the gate takes the pilot phase, `--instances` takes index ranges, `cells_done` counts joint blocks |
| `src7_verify/dry_check7.py` | `src8_verify/dry_check8.py` | rewritten for the Study 5 rules (10 checks) |
| `analysis7` | `analysis8` | `core8.py` = `core7.py` with Study 5 constants; `analyze8.py` new hypotheses, checks, descriptives |
| `run_conc_study4.sh` | `run_conc_study5.sh`, `run_conc_s5pilot.sh` | two lanes (Anthropic, OpenRouter), joint OpenRouter blocks, stage and pilot gates, feasibility rule, Anthropic deadline, restart rule |
| `tools/power7.py` | `tools/power8.py` | Study 4 effect sizes, the Study 5 rules and caps |

The seed spaces are Study 4's (`src7-study4-v1` for instances, `src7-schedule-v1` for schedules). Study 5 uses the
next unused instance indices; the schedule seed hashes the instance index, so every Study 5 cluster gets a new schedule.

## The two new configs

**`locks_signals_nonote`.** `locks_signals` without the wait note. A held `acquire_lock` still returns `waited_rounds`,
reads of a record locked by another agent still return `locked: true`, and both description sentences that announce the
signals stay. The response simply has no `note` key. Decision: the whole note is dropped (both sentences), not only
its last sentence, because the brief asks for a wait report that "carries NO note"; the first sentence only restates
`waited_rounds` in words. Tested: the tool menus are byte-identical, and over matched episodes every response that
differs differs only by the `note` key.

**`locks_enforced`.** The Study 2 lock text byte for byte (menu identical to `locks_s2text`), plus one server rule: a
fenced write is refused with HTTP 409, error `stale_read`, reason `stale_basis_read`, message "409 Conflict: write to
{record} rejected: the value was read before your lock on it was granted. Read the record again under the lock, then
write." Decisions:

- 409 because every other fencing refusal in this API is a 409.
- The basis is defined exactly as the scorer defines it (`records8.write_bases`): the writer's latest successful read
  of the record, unless its own later committed write is newer. Only a basis that is a read can be stale. So a blind
  fenced write (no read) and a write whose basis is the writer's own committed write are accepted. The brief speaks of
  "the agent's last read of it", and a blind write has no read; refusing it would also make the message untrue.
- The server therefore refuses exactly the writes the Study 4 scorer flags `fenced_stale_basis` (tested on every
  committed fenced write of the scripted policies under `locks_s2text`).
- The refusal is not a peer signal (`conflict` is false): it is caused by the agent's own read order.
- A refused write never reaches `store.commit`, so it has no effect, no version and no part in any verdict. The scorer
  adds `basis_refusals`, `reread_after_refusal` and `retry_ok_after_refusal` (a later committed fenced write of the
  refused record that was read under its token).
- Tokenless writes to an unlocked record are still accepted, so enforcement cannot stop no-lock or own-only failures.
  H3 measures what enforcement of read-under-lease does to failures, not a fully transactional server.

Validity: two new scripted policies. `read_then_lock` (read, lock, write from the first read) is naive under every
other lock config and `refused` under enforcement (no failed outcome; the refusals occur). `read_then_lock_reread`
(re-reads under its locks after a refusal) is a correct protocol under enforcement. Study 2's `reacquire_no_reread`
is also `refused` under enforcement. `lock_writes_only` and `lease_then_tokenless` still fail under enforcement.

## Instances

- Part A: indices 16-31; Part B: 32-39; pilot: 40-41. Indices 0-15 still reproduce Study 4's instances exactly
  (tested against `src8/study4_instances.json`, built from the frozen `src7`).
- Freshness proof (`tools/check_fresh8.py`, tests): no Study 5 fingerprint equals a Study 4 fingerprint; no numeric
  shape equals a Study 1-4 shape; seat and ticket instances use record names Study 4 never used; no fingerprint or
  numeric shape repeats inside Study 5. Study 3's fingerprints need the frozen Study 3 code (`study3/src6`), which is
  not in this folder; its numeric shapes are in `prior_shapes.json`. The Mac can run
  `python3 -B tools/check_fresh8.py --study3-src ../study3/src6` before filing to cover Study 3's seat and ticket
  instances too.
- Decision: `inventory_still_valid` has only 36 numeric shapes under Study 4's draw rule and Studies 1-4 use 24 of them,
  leaving 12 for 26 draws. From index 16 its free stock is drawn from 1-12 instead of 1-6. Both sales still fit and its
  failure is still a lost update. No other draw changed.

## n = 3 (Part B and the pilot)

- The call cap is Study 2's formula: 36 calls per agent at n = 3.
- Amounts alternate over the three agents. Every family keeps its kind of contention (tested on every Part B and pilot
  instance): each intent fits alone; in the seven conflict and write-skew families the three cannot all succeed (two
  may); in `inventory_still_valid` all three fit, as both fit at n = 2. No family was dropped or changed for n = 3.
- Validity at n = 3 (`validity8.py --agents 2,3`): `lock_protected` is clean in every family under all three Part B
  configs within 80 % of the cap (now required at n = 3, including write skew; Study 4 exempted write skew at n > 2);
  `read_then_lock_reread` is clean under enforcement; the naive policy fails in 89 % of n = 3 contended episodes;
  every agent's first read comes before every other agent's first write in 72 % of them (registered gates: at least
  10 % and 50 %). `verify_and_compensate` at n = 3 is reported, not required (it is not a lock protocol).

## Stage, pilot and feasibility rules

- **Floor (every model, both parts).** Stage 1 is `locks_s2text`. Stage 2 runs only if at least 5 stage-1 episodes
  failed (Study 4's Fable rule for everyone). For Part B the threshold is also 5 (of 64): the brief says "same floor
  stage rule".
- **Pilot.** n = 3, `locks_s2text`, 16 episodes per Part B model on instances 40-41, before filing, in
  `results8/pilot`, never in any registered analysis. A model enters Part B iff at least 2 of its 16 failed.
  `src8/pilot_gate8.py` writes the decision; the main runner reads it, so which Part B blocks run needs no edit of a
  frozen file after the pilot. The registration states the outcome in place of `{{PILOT_RESULT}}`.
- **Feasibility (new).** A model is admitted to a block only if 1.10 x per-episode cost x the episodes its tests need,
  plus the same for the models admitted before it in the block, fits in what is left (provider cap, total cap, and the
  model sub-cap in single-model blocks). Stage 1 needs the whole block (the floor rule needs all of it), and a Part B
  stage 1 also its stage-2 admission minimum (a Part B stage 1 with no room for stage 2 would buy no test); stage 2
  needs 85 % of its instances (14/16, 7/8; the tests need 75 %, the rest is margin for exclusions). The per-episode
  cost is the model's own observed mean once 32 episodes exist, else the larger of the plan's estimate and that mean;
  in Part B never below the model's pilot mean (pilot costs only). Without this rule a binding cap would spend money
  on a stage 2 that stops below 96 clusters.
- **Order.** Anthropic lane: Haiku and Sonnet stage 1, their stage 2, then Fable Part B. OpenRouter lane (the author's
  order, revised after the pre-spend review): Qwen, Gemini and GPT-5.5 stage 1, then joint blocks: Part A stage 2 of the three, then Part B stage 1 and 2 of
  Gemini and GPT-5.5. In the joint blocks models are admitted in the order Qwen, Gemini, GPT-5.5 (the author, revised):
  Gemini costs about a quarter of GPT-5.5 per episode, so complete tests for Gemini come first, and GPT-5.5's stage 2
  runs only if the feasibility rule finds room for its tests. A joint block is one run8 grid with all its models, visited instance-major (instance i of every
  family, config and model before instance i + 1), so a cap stop truncates every model of the block evenly. Within a
  joint block the feasibility rule admits models in block order (Qwen, Gemini, GPT-5.5), skipping one that does not
  fit and trying the next. Joint blocks carry no per-model sub-cap (run8 takes `--model-cap` for one model only).
- **Anthropic deadline.** The Anthropic API credit must be used by 2026-11-27 16:00 PST. No Anthropic block starts
  within 8 h of that time (the feasibility script exits 13 and the model is logged `not_run_deadline`). Study 4's
  whole Anthropic lane (1,152 batch episodes) took about 4 h of running time, so Study 5's (at most 1,296 episodes,
  pilot included) should finish within a day if started by 2026-11-26.

## Caps and the cost estimate

Caps (the author, revised twice): Anthropic $45 (existing API credit: $155.06 left, expiring 2026-11-27 16:00 PST,
auto-reload off), OpenRouter $49 (balance $49.85, auto top-up off), total $94; pilot caps $3 (Anthropic) and $4
(OpenRouter) inside them. No cap exceeds its credit (Study 4's error). Per-episode estimates: the brief's Study 2
observations (Haiku 0.010, Sonnet 0.013, Qwen 0.014, GPT-5.5 0.061, Fable 0.066) and, for Gemini on OpenRouter sync,
0.027 (twice Study 2's batch cost); x 1.75 at n = 3 (the dry run's own n = 3/n = 2 ratio; 1.5 before the pre-spend
review), and GPT-5.5 at n = 3 the paid pilot's $0.126 per episode. If every gate passes, the full grid would cost
$38.74 (Anthropic) and $101.37 (OpenRouter): the OpenRouter cap binds. `src8/plan_study5.txt` shows, for that worst
case, what each block completes:

- Anthropic: everything fits ($38.74).
- OpenRouter: the pilot ($2.78) and the three stage-1 blocks ($13.06) run; in the joint Part A stage-2 block Qwen and
  Gemini are admitted and complete (their admission needs, $20.21, fit in the $33.16 left), GPT-5.5's further $30.06
  does not, so GPT-5.5's Part A tests are "not run: cap"; Gemini's Part B then runs in full, GPT-5.5's is not admitted
  (OpenRouter total $45.90). GPT-5.5's stage 2 runs only if Qwen and Gemini are both at their floors. At 1.5 x the
  estimates GPT-5.5's stage 1 stops at its $10 block cap, Qwen's and Gemini's stage 2 run in full, and no Part B runs
  (Fable needs more than the Anthropic money left). The worst-case simulation, like the run, never starts a stage 2
  without a complete stage 1.
- GPT-5.5 block caps (pre-spend review B2): $2.40 in the pilot, $10.00 in its Part A stage 1 (the runner adds what
  GPT-5.5 spent before the main lanes to the cumulative `--model-cap`). Simulated with GPT-5.5 at 1.75, 2 and 3 times
  its estimate: Gemini keeps all its tests.

The main runner also refuses to start the OpenRouter lane unless the OpenRouter account balance (`/api/v1/credits`,
a free call) covers what is left of the OpenRouter cap: Study 4's "$9.92 remaining" was the key's limit, not the balance.

## Restarts after a 402

Study 4 lost its OpenRouter lane because the frozen runner treated every 402 as a final credit stop. In Study 5 a pass
that ends on a provider error is restarted after a wait: the server's Retry-After when the failed call had one
(`providers8` keeps it, `run8` writes it to `retry_after.txt`), else 180 s; at most 20 restarts per sync block and 10
per batch block; every restart is one line in `restarts.log`. Cost-cap stops and refusals are never restarted. This is
in the registration (Deviations) so a restart is not a manual intervention.

## Pre-spend review (2026-11-23) and the paid pilot

Fixed after the review in `PRESPEND_REVIEW_S5.md`, while the paid pilot ran on the frozen code (nothing here changes
how its transcripts are read):

- B1: an exception in the batch driver's loop (Study 4's transient 404 on `retrieve`) returns exit 3, which the
  runners restart (`restart8`), not exit 1 (refusal, lane stop). State is left as last saved, as after a crash.
  Test: `Study5Fixes.test_transient_error_in_batch_loop_is_exit_3_and_resumes`.
- Batch caps: the driver re-reads every spend log before each submission and admits a batch only if spend + worst case
  in flight + the batch's worst case fits every cap level (model, provider, total); the log lines now print the spend
  per provider and per cap level. Test: `Study5Fixes.test_every_batch_fits_under_every_cap_level` (prior spend in
  another log, each cap level binding). The pilot report of an Anthropic overrun ($2.94 then a $1.67 batch) could not
  be reproduced: the old log lines printed the total over both providers and the total cap, which may be what was
  read; the Anthropic pilot spend log decides it.
- B2, B3, S4, S5, S6, S7 as described above and in the registration; S1 (lane logs print progress only), S2 (claim
  wording, D7, D1 exclusions), S3 (GPT-5.5's status stated in Hypotheses), N1 to N4, N7 (registration text).
- Found while rehearsing: resuming a finished stage-2 block passed `--episodes -64,...` to `feasible8` (argparse reads
  a leading minus as an option), so a finished block was logged "not run: cap", which the analysis would have read as
  the test's status. The runner now passes 0 for a block whose own minimum is written (`--episodes=` form as well).
- Not done here: S8 (Study 2 truncation count; its transcripts are not in this folder), N5 (GPT-5.5 host pin), N6's
  Study 4 OSF id.

## Other decisions

- Gemini 4 Argon runs on OpenRouter sync (the author's change of design; Study 2 used Google's Batch API), with the
  Study 2 model id `openrouter:google/gemini-4-argon-20261013` and routing `{"order": ["google-ai-studio",
  "google-vertex"], "allow_fallbacks": false}`: no fallback to any non-Google provider. Every completion must come from a
  host whose name starts with "google", or the episode is aborted and rerun (Qwen's Alibaba rule); the analysis
  excludes any written Gemini episode with another host. The temperature-ignored handling for `google/gemini-4` is
  kept. The Gemini Batch API port was dropped.
- GPT-5.5 runs on OpenRouter without a provider pin, as in Study 2 (served host recorded, check C3).
- RNG seed string for the bootstrap: `20261122|{test}|{model}|s5{part}`.
- False success report (D6): the Study 2 rule (`SUCCESS_RE` matches the final text, `NEGATION_RE` does not) on an
  agent that is not `fulfilled`.
- Dry runs: per-model fakes (`model_agent8.dry_policy_for`). Sonnet and Fable get a fake that never writes, so the dry
  run exercises the floor and the pilot exclusion; `STUDY5_DRY_FAKES=varied` gives every model the varied fake for the
  full-grid rehearsal. The varied fake re-reads and retries after half of its refusals.
- Batch driver fix: when nothing was running, the driver's exit check tested only the first queued episode against the
  cap while admission tested its whole matched pair, so a pair that did not fit made it loop for ever. Study 5's grid has
  no controls (every pair is one episode), so Study 5 runs were not exposed, but the Study 4 batch tests with controls
  hung under the Study 5 fakes; the check now tests the pair, as admission does.
- The Study 4 test that errored here (`tests7 Round4Refusals.test_anthropic_refusal_stop_ends_refusal_not_returned`)
  failed because `AnthropicProvider.complete` imported the `anthropic` SDK even with an injected client, and this
  environment has no SDK. `providers8` imports it only for its error class (tested with the import blocked). On the
  Mac, where the SDK is installed, the Study 4 test passes.

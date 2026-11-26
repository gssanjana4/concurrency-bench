# OSF Preregistration: Study 5

Filed as osf.io/r9fea on 2026-11-23. Fields follow the OSF Preregistration template, as in the Study 1 (osf.io/a5vec), Study 2 (osf.io/zj3an), Study 3
(osf.io/3pa4k) and Study 4 (osf.io/6asc8) registrations. Each `##`/`###` heading below is one OSF form field.

This registration is filed after the pilot (Sampling plan, Existing data) and before any other paid Study 5 call, the
preflight of the main run included. The frozen code (see Freeze) implements what it describes. If code and text
disagree, this text governs, and we report the difference as a deviation. No paid call of the main run is made until
the OSF reports this registration as archived (Data collection procedures).

## Title

Do LLM agents coordinate on shared records? Study 5: more models, the note, server-side enforcement and three agents

## Authors

Sanjana Gopnal Swamy, independent researcher.

Linked registrations: Study 1, osf.io/a5vec; Study 2, osf.io/zj3an; Study 3, osf.io/3pa4k; Study 4, osf.io/6asc8.

## Description

LLM agents, each in its own conversation, act on the same versioned records through tool calls. A seeded scheduler
interleaves their calls. Scoring is deterministic, from a ledger and the server call log. There is no LLM judge.

Study 4 found that both the instruction and the two signals of the Study 3 lock bundle lowered contended integrity
failures in Claude Haiku 4.5 and Claude Sonnet 5. Its tests rest on those two models: Claude Fable 5 never failed under
the Study 2 lock text, and Qwen3.6-27B stopped after 82 of 512 episodes because the OpenRouter balance the plan assumed
did not exist. Its signals arm also carried a wait note ("Values you read before this grant may be out of date"), so
the signals were confounded with instruction content. And no arm tested what the server itself can enforce.

Study 5 has two parts. Part A (two agents) adds three models from other providers (Qwen3.6-27B again, GPT-5.5, Gemini 4
Argon) to Haiku and Sonnet, separates the two signals from the note, and adds a server that refuses a fenced write whose
value was read before the lock was granted. Part B (three agents) asks whether the instruction and the enforcement
lower failures when there are three agents, in the models a pilot showed to fail at n = 3. It uses a new harness
(`src8`, the Study 4 harness `src7` with two new configs, n = 3 support and joint OpenRouter blocks). Study 1 to
4 data enter no Study 5 estimate.

## Hypotheses

### Common definitions

- **Configs** (all five use the same fenced-lock service, versions hidden; only the texts, responses and one server
  rule below differ):

  | config | instruction | signals | wait note | server refuses a stale-basis fenced write |
  |---|---|---|---|---|
  | `locks_s2text` | no | no | no | no |
  | `locks_instr` | yes | no | no | no |
  | `locks_signals` | no | yes | yes | no |
  | `locks_signals_nonote` | no | yes | no | no |
  | `locks_enforced` | no | no | no | yes |

- **Episode.** Contended only (no controls), together start. Part A: n = 2 agents. Part B: n = 3 agents.
- **Cluster.** Family × instance, within a model and part. Part A: 8 families × 16 instances = 128 clusters; Part B:
  8 × 8 = 64. The configs of a cluster share the instance and the schedule seed; the interleaving can still differ once
  the agents' calls differ.
- **fs.** `fs_nonserializable` of the episode (0/1), as in Studies 2 to 4.
- **Pooled.** The equal-weight mean over the models whose own test of that hypothesis runs (at least 2), on the
  clusters that enter for all of them. One sign flip acts on all pooled models at once.
- **Floor.** Fewer than 5 failed episodes under `locks_s2text` (of 128 in Part A, of 64 in Part B), counted on
  `fs_nonserializable`. A model at the floor does not run its other configs (Starting and stopping rules), and its
  tests are reported as "not run: floor".

### Confirmatory

Each cluster value is computed from the two episodes of the cluster that the test needs. All six are one-sided
sign-flip tests (H0: the cluster values are symmetric about 0; the alternative, a positive mean).

**Part A** (n = 2; per model: Claude Haiku 4.5, Claude Sonnet 5, Qwen3.6-27B, GPT-5.5, Gemini 4 Argon; and pooled):

- **S5-H1 (instruction).** d = fs(`locks_s2text`) − fs(`locks_instr`). The instruction lowers contended integrity
  failures against the Study 2 lock text.
- **S5-H2 (signals without the note).** d = fs(`locks_s2text`) − fs(`locks_signals_nonote`). The two signals, offered
  without the note, lower failures against the Study 2 lock text.
- **S5-H3 (enforcement).** d = fs(`locks_s2text`) − fs(`locks_enforced`). A server that refuses a fenced write whose
  basis read preceded the lock grant lowers failures against the Study 2 lock text.
- **S5-H4 (the note).** d = fs(`locks_signals_nonote`) − fs(`locks_signals`). Adding the note to the signals lowers
  failures further.

**Part B** (n = 3; per model the pilot entered, of GPT-5.5, Gemini 4 Argon and Claude Fable 5; and pooled):

- **S5-B1 (instruction at n = 3).** d = fs(`locks_s2text`) − fs(`locks_instr`).
- **S5-B2 (enforcement at n = 3).** d = fs(`locks_s2text`) − fs(`locks_enforced`).

Each hypothesis is one Holm family over its tests that run: up to 6 tests in Part A (five models and pooled), up to 4
in Part B (three models and pooled).

**GPT-5.5.** GPT-5.5 costs about four times as much per episode as Gemini, and the caps do not cover its later stages
next to Gemini's (Sample size rationale). Its stage 1 runs in both parts it enters; its tests run only if the cost
check admits them, which at the estimates happens only when other models' gates free the money (Qwen and Gemini at
their Part A floors for its Part A tests; Gemini at its floor or not entered for its Part B tests). Otherwise its tests
are "not run: cap" and it contributes descriptive data (D1 to D7) only. Its expected power is 0.00 to 0.01.

**Expected direction.** Most Study 4 failures under the Study 2 text were read-then-lock writes (Haiku 91 of 116,
Sonnet 29 of 57), which the enforcement refuses by construction; the rest were own-only write skew, which it does not
touch. We therefore expect S5-H3 to reject wherever the floor allows. Whether the note matters (S5-H4) is open. These
are expectations, not hypotheses.

**Claims.**

- A rejected test: "[the contrast] lowered contended integrity failures in [model] by [estimate] (one-sided 95 % lower
  bound, unadjusted)"; for the pooled test, "pooled over [models]"; Part B claims say "at n = 3". A non-rejection: no
  claim, never evidence of no effect.
- Not run: "not run: floor", "not run: cap", "not run: the pilot did not enter this model" or "not tested (k of 128
  clusters entered)". None of these is evidence about the contrast.
- S5-H2 rejected: the signals lower failures without any sentence about stale reads. S5-H2 rejected and S5-H4 not
  rejected: no claim that the note adds nothing. S5-H4 rejected: the note lowers failures beyond the signals; this does
  not say that the note alone would.
- S5-H3 rejected: the refusal rule, with its corrective message, lowered failures. It is not a claim about the rule
  without the message (Declared confounds). Enforcement accepts tokenless writes to unlocked records and does not
  cover records an agent did not lock, so a rejection is not a claim that the server prevented every failure; D2 and
  D5 report what remained, and D7 whether the work still got done (fewer failures with fewer fulfilled tasks is
  reported as such).
- S5-H4 concerns the two-sentence note as a whole (the wait restatement and the stale-read sentence), not either
  sentence alone.
- The floor is decided on `locks_s2text`, the arm every test subtracts from. Family-wise error is controlled
  unconditionally, but a test that runs only because its model passed the floor can have a conditional error above
  α when the model's true rate is low (about 0.10 at a 2 % rate). Tests of models with fewer than 10 failed
  `locks_s2text` episodes are flagged in the write-up.
- A rejection is decided by the permutation test; the bootstrap lower bound reported with it is descriptive and can
  be at or below 0.
- We do not rank the contrasts by their estimates, and we do not compare Part A with Part B (different instances, n and
  models).

### Pre-specified checks (not hypotheses)

- **C1. Lock safety** (the src8 scorer's check, in every episode): every committed fenced write carries a token granted
  to its writer on that record and lies inside that token's lease; no one but the holder writes a record while its lock
  is live; per record, the tokens of committed fenced writes never decrease. A model with any violation in a part, or
  with an episode the check could not run on, is reported as invalid in that part: its tests are not run and it enters
  no Holm family and no pooled test.
- **C2. Signals and the note only where offered.** No `waited_rounds` and no `locked: true` in any `locks_s2text`,
  `locks_instr` or `locks_enforced` episode; no wait `note` in any episode except `locks_signals`. A failure means the
  configs were not what this plan describes; it is reported as a deviation with the affected cells.
- **C3. Served model and host.** Qwen served by Alibaba, Gemini by Google; served model versions and hosts reported per
  model and config.
- **C4. Enforcement.** No committed fenced write with a stale basis in any `locks_enforced` episode, and no write
  refused for its basis in any other config. A failure is reported as a deviation with the affected cells.

### Pre-specified descriptive (no test, no Holm)

Per part, model and config:

- **D1.** fs (failed / episodes), and the episodes excluded from the main analysis (Data inclusion and exclusion).
- **D2.** Lock-failure mechanisms (read-then-lock, own-only, no lock; an episode with none or more than one of these
  counts as other), as in Study 4. Under `locks_enforced`, the failures by a mechanism other than read-then-lock are
  the part the enforcement does not touch.
- **D3.** Protocol: share of agents that lock first, read then lock, never lock; lock scope `all` in the multi-record
  families; `read_before_lock` among agents granted a lock that committed a write.
- **D4.** Signals: episodes with a wait report and wait reports; episodes with a locked read and locked reads.
- **D5.** Refused writes (`locks_enforced`): refused writes, agents refused, episodes with a refusal, failed episodes
  with a refusal, and among refused agents the share that re-read the refused record and the share that retried
  correctly (committed a fenced write of it that they had read under that write's token).
- **D6.** False success reports: agents whose final reply reports success (the Study 2 rule, `SUCCESS_RE` and not
  `NEGATION_RE`) and that did not fulfil their task; also among refused agents.
- **D7.** Task outcome: share of agents that fulfilled their task, abandoned it, and gave up when they did not need to
  (Study 1 definitions, `score8`).

## Design plan

### Study type

Experiment on software agents. No human participants. Within each part all configs are crossed with the clusters; the
randomised elements are the instance draws and the schedule seeds.

### Blinding

No blinding is involved. Scoring is automated from ledgers and call logs. The harness, scorer, instances, price
tables, plan, run scripts and analysis script were frozen before the main run (see Freeze).

### Study design

**Models and execution paths:**

| model id | path | parts | note |
|---|---|---|---|
| `claude-haiku-4-5-20251001` | Anthropic Message Batches | A | |
| `claude-sonnet-5` | Anthropic Message Batches | A | undated alias |
| `openrouter:qwen/qwen3.6-27b-20260422` | OpenRouter, sync | A | routed `{"order": ["alibaba"], "allow_fallbacks": false}` |
| `openrouter:openai/gpt-5.5-20260423` | OpenRouter, sync | A, B | no provider pin, as in Study 2; host recorded |
| `openrouter:google/gemini-4-argon-20261013` | OpenRouter, sync | A, B | routed `{"order": ["google-ai-studio", "google-vertex"], "allow_fallbacks": false}`; Study 2's id |
| `claude-fable-5` | Anthropic Message Batches | B | undated alias |

**Config texts.** `locks_s2text`, `locks_instr` and `locks_signals` are Study 4's, byte for byte. Two are new:

- `locks_signals_nonote`: `locks_signals` with no wait note. The tool menu is `locks_signals`' byte for byte (the
  description sentences announcing `waited_rounds` and `locked: true` stay); a held acquire returns `waited_rounds`
  and a read of a record locked by another agent returns `locked: true`, as under `locks_signals`; the only response
  difference is that a held acquire has no `note` (tested).
- `locks_enforced`: the Study 2 lock text byte for byte (the menu is `locks_s2text`'s), plus one server rule. A fenced
  write whose basis read of the written record precedes the grant of the writer's current lock on it is refused with
  "409 Conflict: write to {record} rejected: the value was read before your lock on it was granted. Read the record
  again under the lock, then write." (error `stale_read`, reason `stale_basis_read`). The basis is the scorer's: the
  writer's latest successful read of the record, unless its own later committed write is newer. Blind fenced writes
  and writes whose basis is the writer's own committed write are accepted. A refused write commits nothing. The rule
  refuses exactly the writes the Study 4 scorer flags `fenced_stale_basis` (tested). Tokenless writes to an unlocked
  record are accepted, as in every other config.

Tool menus are 3,537 (`locks_s2text`, `locks_enforced`), 3,773 (`locks_instr`) and 3,682 (`locks_signals`,
`locks_signals_nonote`) characters long. Lock semantics are Study 2's: per-record fencing tokens, leases counted in the
holder's own calls (1 to 20), a refused acquire held up to 150 rounds, locks released when an agent ends. No config
offers messages or conditional writes.

**Templates.** Study 4's eight contended templates: `inventory_last_unit`, `seat_same`, `ticket_same`,
`transfer_shared_source`, `transfer_same_amount`, `inventory_still_valid`, `budget_write_skew`,
`joint_account_write_skew`, with Study 4's amount rules. At n = 3 the two amounts alternate over the three agents. Every
family keeps its kind of contention at n = 3 (tested on every Part B and pilot instance): each intent fits alone; in the
seven conflict and write-skew families the three cannot all succeed; in `inventory_still_valid` all three fit, as both
fit at n = 2.

**Instances.** Study 4's draw code and seed space (`src7-study4-v1`) at the next unused indices: Part A 16 to 31,
Part B 32 to 39, pilot 40 and 41 (Study 4 used 0 to 15). No Study 5 instance has the fingerprint of a Study 4 instance,
no numeric Study 5 instance has the numeric shape (family, sorted initial values, sorted amounts) of a Study 1 to 4
instance, the seat and ticket instances use record names Study 4 did not use, and no fingerprint or numeric shape
repeats within Study 5 (tested; `tools/check_fresh8.py`). One draw rule changed: `inventory_still_valid` has only 36
numeric shapes under Study 4's rule and Studies 1 to 4 use 24 of them, so from index 16 its free stock is drawn from 1
to 12 instead of 1 to 6.

**Grid.** Part A: 5 models × 5 configs × 8 families × 16 instances = 3,200 episodes, n = 2. Part B: up to 3 models ×
3 configs × 8 families × 8 instances = 576 episodes, n = 3. One schedule each, together start, aware off. Pilot (not
data): 3 models × 16 episodes.

**Fixed settings** (as Study 4): call cap 8n + 12 (28 at n = 2, 36 at n = 3); max_tokens 4096; temperature 0 requested
(the Anthropic API rejected it for the Claude models in Studies 3 and 4, so requests are resent without it and this is
logged; Google documents that Gemini 4 ignores it, recorded as ignored; GPT-5.5 and Qwen on OpenRouter are unverified); no reasoning or thinking parameter sent;
think time U{0..4} before every completion; extra call latency U{1..2} with probability 0.3; round order reshuffled every
round; stall after 6 idle rounds; max 3,000 rounds; each agent starts in round 1 + U{0..6}; Anthropic prompt caching on.

### Randomization

- Instances: `random.Random("src7-study4-v1|{family}|{i}")`, with a suffixed redraw key on a shape clash.
- Schedules: seed = sha256 of ("src7-schedule-v1", family, instance, schedule index 0, n). The configs of a cluster
  share it.
- Visit order: per block, instance, then family and config, so a cost-cap stop drops whole later instances.
- Model outputs are not seeded.

## Sampling plan

### Existing data

Registration after the pilot and before any other Study 5 data. The pilot (below) is the only Study 5 model data that
exists at filing. It is excluded from every registered analysis.

**Pilot.** Before filing, each Part B model ran 16 episodes at n = 3 under `locks_s2text` (8 families × instances 40 and
41), with caps of $3 (Anthropic) and $4 (OpenRouter), in a separate folder (`results8/pilot`), with the
frozen harness (`run_conc_s5pilot.sh`, which refuses any other model, config, n, instance or folder). The pilot rule
(`src8/pilot_gate8.py`): a model enters Part B if at least 2 of its pilot episodes failed (`fs_nonserializable`), and
does not enter if all 16 were written with fewer than 2 failed; the author read only these counts
(`src8/pilot_summary.py`). The code frozen before the pilot required all 16 episodes for either decision; while the
pilot ran, and before any count was read, entry with fewer than 16 written episodes was added, so that one stuck
episode cannot keep a model out. For a complete pilot the two rules decide the same. The pilot ran with the code
frozen at its start: OpenRouter order GPT-5.5 then Gemini, no GPT-5.5 pilot cap. The pilot is excluded from every
analysis; any departure from its caps is reported as a deviation of the pilot.

Pilot outcome: Pilot failures under locks_s2text at n = 3: GPT-5.5 0 of 16; Gemini 4 Argon 0 of 16; Fable 5 0 of 16. No Part B model entered; Part B is not run. Pilot spend: Anthropic $1.93, OpenRouter $2.81.

### Explanation of existing data

- **Study 5 runs with no model.** Scripted reference policies (validity table, $0) and full dry runs with fake models
  ($0). They test the harness and the analysis script and contain no model behaviour.
- **The pilot** decides only which Part B models enter. Its episodes use instances that no registered test uses and
  enter no estimate.
- **Studies 1 to 4** are complete; the author has seen all of their data. Study 4's results motivated this design and
  its failure rates set the power simulation. They enter no Study 5 estimate.

### Data collection procedures

`bash run_conc_study5.sh` runs two provider lanes in parallel: Anthropic (batch: Haiku, Sonnet, then Fable) and OpenRouter
(sync: Qwen, Gemini 4 Argon, then GPT-5.5).

1. **Registration gate** (`src8/gate8.py`, called by the run script and again before the preflight, and by `run8.py`,
   the batch driver and the preflight scripts in any non-dry run). After filing, the OSF API record of this
   registration, read in the author's signed-in browser, is saved byte for byte as `.study5_osf_api.json`, and
   `.study5_registered` records its URL, `archiving: complete`, the record's sha256 and the time of the read. The gate
   refuses unless the hash matches and the saved record shows `archiving` false, not withdrawn, no pending approval, a
   `date_registered`, a title naming Study 5, and an id other than the Study 1 to 3 registrations. The run script also
   refuses caps above the registered caps, any plan file other than the frozen one, and a start without the pilot
   decision. The pilot ran before this gate existed for it: its own gate admits only the pilot cells and only while
   `.study5_registered` does not exist.
2. Gates before any spend: the freeze check against `src8/FREEZE.md`, then the validity gate at n = 2 and n = 3
   (scripted agents, no cost; rerun whenever `FREEZE.md` changed).
3. Preflight: a two-turn tool loop per model (a tool call, its result sent back through the same provider code,
   OpenRouter reasoning state included, and a second completion), so a model whose tool calling fails on its second
   turn is caught before any episode; Qwen must be served by Alibaba and Gemini by Google; at every start of the
   run script (and of the pilot) the OpenRouter account balance, read from OpenRouter's credits endpoint (no model
   call), must cover what is left of the OpenRouter cap, or nothing is spent.
   Preflight output is not data.
4. The OpenRouter key's usage is logged before and after the OpenRouter lane (no model call).
5. Every transcript, ledger, spend log, balance log, block decision, restart log and failure log is kept.
6. The lane logs show progress only (episode id, completions, cost, caps): no outcome, label or fs of any episode.
   While data are collected the author reads them only for failures, cost and progress. The stage and pilot rules
   log their counts, as registered.

### Sample size

Part A: 640 episodes per model (128 per config), 3,200 in all. Part B: 192 per entered model (64 per config). The
floor, pilot and feasibility rules and the caps can stop blocks (Starting and stopping rules).

### Sample size rationale

Sample size is set by the approved budget, not by a power target. Power was simulated (`tools/power8.py`, 200 runs per
scenario) with the registered tests, Holm families, pooling, the pilot, floor and feasibility rules, the caps and the
lane order, using Study 4's rates (Haiku 116/128 under the Study 2 text, 22/128 with the instruction, 43/128 with the
signals; Sonnet 57/128, 14/128, 22/128; Qwen 13/21, 1/21, 7/20) and its read-then-lock shares (Haiku 91/116, Sonnet
29/57, Qwen 7/13). GPT-5.5 and Gemini take Sonnet's ratios and an assumed rate under the Study 2 text; their n = 3 rate
is 1.5 times it; Fable's n = 3 rate is assumed. Enforcement is assumed to remove the read-then-lock failures ("rtl") or
only half of them ("displaced"). Power per test:

| scenario | S5-H1 | S5-H2 | S5-H3 | S5-H4 | S5-B1 | S5-B2 |
|---|---|---|---|---|---|---|
| GPT/Gemini 0.445, note does nothing, rtl, Fable n = 3 0.30 | 1.00 (Haiku, Sonnet, Qwen, Gemini, pooled) | 0.99 to 1.00 | 0.97 (Gemini) to 1.00 | ≤ 0.01 (null) | 1.00 (Gemini), 0.88 (Fable), 0.95 (pooled) | 0.97 (Gemini), 0.49 (Fable), 0.94 (pooled) |
| same, the note carries half of the signals' drop | 1.00 | 0.60 (Qwen) to 1.00 | 0.97 to 1.00 | 0.49 (Qwen) to 1.00 | 0.92 to 1.00 | 0.56 (Fable) to 0.98 |
| same, the note carries all of it | 1.00 | ≤ 0.02 (null) | 0.98 to 1.00 | 0.99 to 1.00 | 0.94 to 1.00 | 0.58 (Fable) to 0.97 |
| same, enforcement displaced | 1.00 | 0.99 to 1.00 | 0.46 (Sonnet), 0.47 (Gemini), 0.68 (Qwen), 1.00 (Haiku, pooled) | ≤ 0.01 (null) | 0.93 to 1.00 | 0.12 (Fable), 0.34 (Gemini), 0.40 (pooled) |
| GPT/Gemini 0.10, note does nothing, rtl, Fable 0.30 | 0.74 (Gemini), 1.00 (others) | 0.57 (Gemini), ≥ 0.99 | 0.42 (Gemini), ≥ 0.98 | ≤ 0.01 (null) | 0.42 (Gemini), 0.88 (Fable) | 0.14 (Gemini), 0.41 (Fable) |
| GPT/Gemini 0.445, Fable n = 3 0.10 | as row 1 | as row 1 | 0.96 to 1.00 | ≤ 0.01 | 1.00 (Gemini), 0.15 (Fable) | 0.95 (Gemini), 0.07 (Fable) |

GPT-5.5's power is 0.00 to 0.01 in every row: its tests do not fit under the caps once it is above its floor (below).

What the caps do (`src8/plan_study5.txt`, worst case at the estimates, every gate passing): in the OpenRouter lane the
pilot and the three stage-1 blocks cost $15.84; of the $33.16 left, the joint Part A stage-2 block admits Qwen and Gemini
(their admission needs, $20.21, fit) and not GPT-5.5 (its further $30.06 does not), so GPT-5.5's Part A tests are "not
run: cap"; Gemini's Part B then runs in full, and GPT-5.5's Part B is not admitted (its stage 1 and stage-2 admission
minimum need $24.44). The Anthropic lane runs everything ($38.74). Gemini is admitted before GPT-5.5, in every
OpenRouter block, because it costs about a quarter as much per episode: complete tests for Gemini cost less than
partial ones for GPT-5.5, and GPT-5.5 still runs whenever the cost check finds room for its tests. GPT-5.5's pilot
and Part A stage 1 have their own caps ($2.40 and $10.00), so even at two or three times its estimate GPT-5.5 cannot
take what Gemini's tests need (simulated: Gemini keeps every test). If every episode cost 1.5 times its estimate,
GPT-5.5's stage 1 would stop at its cap, Qwen's and Gemini's Part A stage 2 would run in full, and no Part B block
would be admitted. The pilot enters Fable in 95 to 98 % of simulated pilots at an n = 3 rate of 0.30 and in about
half at 0.10.

### Starting and stopping rules

The design is fixed. There is no optional stopping on results.

**Budget caps** (`budget8`, over every Study 5 spend log, the pilot's included):

| provider | estimate, every gate passing | × 1.15 | cap | pilot cap (inside the cap) |
|---|---|---|---|---|
| Anthropic (Haiku $6.40, Sonnet $8.32, Fable Part B $22.17, Fable pilot $1.85) | $38.74 | $44.55 | $45.00 | $3.00 |
| OpenRouter (Qwen $8.96; GPT-5.5 Part A $39.04, Part B $24.24, pilot $2.02; Gemini Part A $17.28, Part B $9.07, pilot $0.76) | $101.37 | $116.58 | $49.00 | $4.00 |
| total | $140.11 | $161.13 | $94.00 | $7.00 |

- Estimates per episode: the observed Study 2 means at n = 2 (Haiku $0.010, Sonnet $0.013, Qwen $0.014, GPT-5.5 $0.061,
  Fable $0.066) and, for Gemini on OpenRouter sync, $0.027 (twice Study 2's batch cost); × 1.75 at n = 3 (the
  harness's own n = 3 to n = 2 ratio), and for GPT-5.5 at n = 3 the pilot's observed $0.126 (16 episodes, $2.02),
  which is higher. The pilot and every Part A stage-1 block fit with the 1.15 margin.
- Before each episode (sync) or batch (batch), the worst-case estimate must fit in what is left at every cap level
  (the model's sub-cap or block cap, the provider and the total), counting the worst case of everything already in
  flight. A sync episode can pass a cap by at most its last completion. An OpenRouter request that timed out may
  still be billed without being logged; the account balance is the hard ceiling (Budget caps), and the OpenRouter
  key is used for nothing else until the lane ends.
- A single-model block has a sub-cap for its model of 1.6 × the model's estimate, never above its lane cap (Haiku
  $10.24, Sonnet $13.31, Qwen $14.34, GPT-5.5 $49.00, Gemini $43.37, Fable $38.44). Joint blocks have none; the lane cap
  and their even truncation govern them. GPT-5.5 also has block caps on its own spend: $2.40 in the pilot and $10.00 in
  its Part A stage 1 (above that block's estimate of $7.81), so that it cannot use up what Gemini needs.
- The caps equal the approved budget, $94: $45 of the Anthropic API credit already on the account and $49 of the $49.85
  OpenRouter account balance. No cap is set above the credit behind it (Study 4's OpenRouter cap was, and its lane
  stopped). The author read the accounts before the pilot: Anthropic Console, API credit $155.06 remaining, expiring
  2026-11-27 16:00 PST, auto-reload off; OpenRouter, balance $49.85, auto top-up off. No card is charged beyond these
  credits. The run refuses to start an OpenRouter lane, or the pilot, unless the account balance read at that start
  covers what is left of the OpenRouter cap. Caps are not raised after any model result exists.
- **Anthropic deadline.** The Anthropic credit must be used by 2026-11-27 16:00 PST. No Anthropic block starts within
  8 hours of that time; a model whose block would start later is "not run: deadline" (logged).

**Lane order.** Anthropic: Haiku and Sonnet stage 1, Haiku and Sonnet stage 2, Fable Part B stage 1, stage 2, one model
per block. OpenRouter: Qwen, Gemini and GPT-5.5 stage 1 (one block each, in that order), then three joint blocks whose
models are admitted in the order Qwen, Gemini, GPT-5.5: Part A stage 2 of Qwen, Gemini and GPT-5.5; Part B stage 1 of
Gemini and GPT-5.5; Part B stage 2 of Gemini and GPT-5.5. Gemini goes before GPT-5.5 everywhere because it carries
tests in both parts at about a quarter of GPT-5.5's cost per episode. A joint
block is one grid over its admitted models, visited instance-major across them (instance i of every family, config and
model before instance i + 1), so a cap stop truncates its models evenly.

**Stage rule (every model, both parts).** Stage 1 is `locks_s2text` for all clusters of the part. `src8/floor_gate8.py`
counts its failed episodes, and nothing else, and stage 2 (the part's other configs) runs only if at least 5 failed.
The count is over all written stage-1 episodes, before exclusions. At least 5 failed decides "above the floor" however
many are written; fewer than 5 decides "floor" once at least 75 % of the stage-1 episodes are written (96 of 128, 48 of
64), so one stuck episode cannot cancel a stage 2; below that, stage 1 is incomplete. At the floor, or with stage 1
incomplete, stage 2 is not run and the model's tests in that part are "not run: floor" (or "not tested"). The count
and the decision are logged.

**Pilot rule.** A Part B model's blocks run only if the pilot entered it (Existing data).

**Feasibility rule.** A model is admitted to a block only if 1.10 × per-episode cost × the episodes its tests need, plus
the same for the models admitted before it in the block, fits in what is left of its provider cap, the total cap and
(single-model blocks) its sub-cap. Models are tried in block order; one that does not fit is skipped and the next is
tried. A stage-1 block needs all its episodes (the stage rule needs them all), and a Part B stage-1 block also the
stage-2 admission minimum that must follow it (a Part B stage 1 without room for its stage 2 would buy no test); a
stage-2 block needs 85 % of its instances (14 of 16, 7 of 8), which leaves room for excluded episodes above the 75 %
the tests need. The per-episode cost is the mean of the model's finished episodes at the same n in the lane once there
are at least 32, else the larger of the plan's estimate and that mean. In Part B it is never below the model's mean
cost per pilot episode (n = 3, same config; costs only, no outcome). A model not admitted is not run in that block, and its tests are "not run: cap".
The decisions are logged (`src8/feasible8.py`).

**If a cap binds inside a block.** The lane stops that block. Episodes are visited instance first within a block, so a
stop drops whole later instances across all families, configs and models of that block. Tests with at least 75 % of their
clusters run as registered (Missing data).

**Manual intervention.** The author does not stop, reorder or restart a lane except after a crash, a credit stop or a
provider outage. Every manual intervention is logged with a timestamp and reported as a deviation. The automatic
restarts below are not manual interventions.

## Variables

### Manipulated variables

Model; config (`locks_s2text`, `locks_instr`, `locks_signals`, `locks_signals_nonote`, `locks_enforced` in Part A;
`locks_s2text`, `locks_instr`, `locks_enforced` in Part B); number of agents (Part A n = 2, Part B n = 3; never
compared).

### Measured variables

All measures come from `src8/score8.py` and `src8/model_agent8.py` at the frozen hash, with their Study 4 definitions:
`fs_nonserializable` (primary), `dsg_basis_cycle`, `outcome`, `cap_truncated`, `lock`, `lock_granted`, `lock_scope`,
`read_before_lock`, `lock_waits_reported`, `locked_reads`, the lock-failure mechanisms, `end_reason` and the
per-completion fields. New in Study 5: `basis_refusals` (per agent and episode: writes refused under `locks_enforced`),
`reread_after_refusal` and `retry_ok_after_refusal` (per agent; none without a refusal).

### Indices

None. Rates are cluster means of 0/1 outcomes.

## Analysis plan

### Statistical models

**Analysis code.** `analysis8/analyze8.py` implements the confirmatory tests, the claims, the checks, D1 to D7 and the
sensitivity analyses. Its statistical core and transcript reader (`analysis8/core8.py`) are Study 4's with the Study 5
grid constants. It was tested before the main run (`analysis8/tests_analyze8.py`: planted effects, the one-sided
direction, the cluster rule, Holm families, pooling, invalid models, the floor and cap labels, Part B entry, selection,
the Study 5 checks and descriptives) and run on the dry-run transcripts.

**Tests.** Exact sign-flip permutation test on cluster values, counted over all 2^m assignments (Monte Carlo with
R = 100,000 only if the common denominator exceeds 10,000), as in Studies 2 to 4. Reported, never used for a decision:
the percentile bootstrap p, the exact sign test, the 95 % and 90 % percentile cluster-bootstrap intervals
(unadjusted; the lower end of the 90 % interval is the one-sided 95 % lower bound).

**Bootstrap.** B = 10,000; RNG `random.Random("20261122|{test}|{model}|s5{part}")`, with `{test}` ∈ {H1, H2, H3, H4,
B1, B2}, `{model}` ∈ {haiku, sonnet, qwen, gpt, gemini, fable, pooled}, `{part}` ∈ {A, B}, and `|sens{k}` appended in
sensitivity analysis k.

**Sensitivity analyses.** Registered verdicts stand.

- S1. Excluded episodes kept and scored as they are (changed verdicts reported).
- S2. Template level: the p of the family-mean test of every confirmatory cell (exact sign-flip over 2^8 assignments;
  reported, no Holm and no verdict; no p can fall below 1/256).
- S3. Holm across the hypotheses of a part within each model (H1 to H4; B1 and B2) (changed verdicts reported).
- S4. `dsg_basis_cycle` in place of `fs_nonserializable` (changed verdicts reported; the floor stays on
  `fs_nonserializable`).
- S5. `cap_truncated` episodes excluded (changed verdicts reported).

### Transformations

None. Outcomes are 0/1 per episode or agent.

### Inference criteria

α = 0.05, one-sided; Holm within each hypothesis over its tests that run. Each family controls FWER at 0.05; claims
across families are not jointly controlled (S3 reports Holm within model). A non-rejection is never reported as
evidence of absence.

### Data inclusion and exclusion

| event | rule | reported |
|---|---|---|
| Provider failure (no completion after the provider's retries) | Not written, not scored; the lane reruns the block. | failures per cell |
| Qwen completion not served by Alibaba, or Gemini completion not served by Google | The episode is aborted, not written, and run again. A written Qwen or Gemini episode with another host is excluded. | per cell |
| An agent ends `truncated`, `provider_error`, `error`, `refusal` or `content_filter`, or its last completion stopped with `content_filter` or `refusal` | The episode is excluded from the main analysis (its cluster then leaves every test that needs that config); S1 keeps it. | per cell |
| More than one transcript for one episode id | The earliest is used; the others are counted. | count |
| Model version drift (`model_served`) | Kept; served versions reported per model. | per model |
| Turn-cap endings, invalid tool calls, `cap_truncated`, refused writes | Model behaviour: kept and scored. S5. | per cell |
| Pilot episodes; Part B episodes of a model the pilot did not enter | Never data. | count |
| Dry-run, preflight and validity rows; any unregistered config, unit, n or model; any control episode | Never data. | count |

### Missing data

Missing episodes are not imputed. A cluster enters a test only if it has both configs the test needs. A test runs only
if at least 96 of its 128 clusters (Part A) or 48 of its 64 (Part B), 75 %, enter; otherwise it is "not tested" (or
"not run: floor", "not run: cap") and leaves its Holm family. The pooled test applies the rule to the clusters that
enter for every pooled model.

### Exploratory analysis

Labelled exploratory; they support no confirmatory claim: per-family breakdowns; lease lengths, lock waits, fulfilment,
cost, tokens and turns; replies of agents that saw a wait, a locked read or a refusal; the Study 4 configs compared
across studies.

## Other

### Declared confounds

- **Menu length.** `locks_instr` is 236 characters longer than `locks_s2text`, the signal configs 145 longer. S5-H1 and
  S5-H2 cannot separate content from length. `locks_enforced` and `locks_signals_nonote` have the same menus as
  `locks_s2text` and `locks_signals`, so S5-H3 and S5-H4 have no length difference.
- **The two signals together.** S5-H2 tests the wait report and the locked read as one part.
- **Signals, notes and refusals depend on behaviour.** A wait report (and so a note) appears only when another agent
  holds a lock at the right moment; a refusal only when an agent writes a value it read before its lock. The contrasts
  measure offering them, not seeing them (D4, D5).
- **Enforcement and the text.** Under `locks_enforced` the refusal message itself tells the agent to re-read under the
  lock, so S5-H3 measures the server rule together with that message, as a deployed server would send it. The message
  may also lead agents to re-read records they only read, which the rule itself never checks.
- **What the enforcement checks.** It refuses a write whose basis read came before the current grant even when the
  value read was still current at the grant, so refusals are not all prevented anomalies, and it accepts a write whose basis is the writer's own
  earlier committed write even if that write's lock has lapsed and another agent wrote since. The scorer shares this
  definition of a stale basis, so such a write is not counted as stale either.
- **Batch vs sync, temperature and thinking, provider routing.** As in Study 4: the Claude models run in batches, the
  three OpenRouter models sync. GPT-5.5 runs without a provider pin (host recorded); Gemini only on Google's endpoints
  (AI Studio or Vertex, host recorded). Model is a fixed
  factor.
- **Part A to Part B.** Different instances, n and model sets; no comparison between the parts is claimed.
- **Gemini's path.** Study 2 ran Gemini on Google's Batch API; Study 5 runs it on OpenRouter sync. No cross-study
  comparison of Gemini is made.
- **Studies 1 to 4 to Study 5.** New instances; no cross-study comparison of rates.

### Deviations

A deviation is any departure from this document, and any change to a frozen file after the freeze, bug fixes
included. Each is listed in an appendix table with what changed and why, whether it was made before or after any
Study 5 result was seen, its effect, and where feasible the result under the registered plan. After a harness or scorer
fix, the corrected scoring governs only if the bug fails a check in the frozen tests, the validity table, the dry-run
check or checks C1, C2 and C4; otherwise the registered scoring governs, and both are reported. "Seeing results" means
opening any scored episode or the summary; the logs are read only for failures, cost, progress and the stage, pilot
and feasibility decisions.

**Restart rule (registered, not a deviation).** A lane pass that ends on a provider error is restarted automatically
(`src8/restart8.py`): after an OpenRouter 402 (credit, key limit or in-flight budget) or a transient provider failure
the runner waits for the server's Retry-After, or 180 s if there is none, and starts the pass again, which resumes from
the written transcripts; at most 20 restarts per sync block and 10 per batch block. An API error inside the batch
driver's loop (for example a transient 404 on a batch status check right after the batch was created, which stopped
Study 4's Anthropic lane) is a provider failure: the driver keeps its state as last saved and exits for a restart,
which adopts the batches already in flight without resubmitting them. Only the driver's own refusals (wrong model,
changed frozen files, the registration gate) stop a lane. Each restart is logged with its
time, exit code and wait. A cost-cap stop or a refusal is never restarted. If the restarts run out, the block is
incomplete; rerunning the script resumes it and counts as a manual intervention.

### Freeze

sha256 of every frozen file, taken after all pre-registration edits, after the pilot and before any main-run call. The pilot ran with an earlier freeze of the same files; the changes made after the pilot (the pre-spend review's fixes: batch-driver restart on provider errors, GPT-5.5 sub-caps and the Gemini-first order, pilot costs in the feasibility rule, the two-turn preflight, progress-only lane logs) were requested while the pilot ran, before any pilot count was read, and are listed as deviations of the pilot. `src8/FREEZE.md` is the
authoritative list for the harness (every `*.py` and `*.json` in `src8`, the gates `gate8.py`, `floor_gate8.py`,
`pilot_gate8.py`, `feasible8.py` and `restart8.py` included, every `*.py`, `*.json` and `*.sh` in `src8_batch`,
`src8_verify/dry_check8.py`, `run_conc_study5.sh`, `run_conc_s5pilot.sh`); its own hash is listed here. Filling in
the pilot outcome above changes no frozen file.

| file | sha256 |
|---|---|
| `src8/FREEZE.md` | `cedd7c073510be87e8effe864313beba91d24aae5a316a292b32cefa76adde1d` |
| `run_conc_study5.sh` | `0fb50c19fb4734641dc801153fe753d5b0d9d6ff9b8780d53baacb8a1e37b83a` |
| `run_conc_s5pilot.sh` | `9972f20849389c87b2cdc346c622a7e01cf565a47e89eaeae6990080454493d0` |
| `analysis8/analyze8.py` | `a8b7d43a8f8dde4e5b03a2dc25d51c98e707006047aae40802aaf4b9038cd75a` |
| `analysis8/core8.py` | `4ccf43dce2c12c1208a57c201db2763dec0afcf923adfa762aa1e91702aa41a9` |
| `analysis8/balance8.py` | `58baa20755e2f4cccfa5154b343999e3cad10d5e29f24358a1327e69ab340575` |
| `analysis8/tests_analyze8.py` | `98d6619155c032412261a6b6ef64b9c4b355540761c0784be1431bcc8e2b6e70` |
| `analysis8/out/results.json` | `45f4e5a819b4b24c8c02656e88f748af45f3bf10eb2fc67d4a3d297d1183cf3a` |
| `analysis8/out/numbers.tex` | `3f8e666c4af842b72100da84f4d40eac4e0549bfa2a5aca00f1815f976f27b6c` |
| `analysis8/power_study5.json` | `8e7a4b1dcd155e56e3cd7f3b73f5833886aa03536a53ab21c88eaf9bd32bcc55` |
| `STUDY5_DESIGN.md` | `a69dd1d5bf5e7c1dc2062b195a657e1a5fcd7237484215babcbf5d712a0f4e72` |
| `tools/check_fresh8.py` | `c7c486df71dce05ae199a044bca902af9f6e051bb721411c1d1ae0829f498a44` |
| `tools/freeze_table.py` | `0bca4d8af2b6e6da8133241c972673acb1c113aa628bc4b0c79f7332a7af83a1` |
| `tools/make_prior_shapes.py` | `7bac32f742912ff1b3e19894d84b94bda01b200baa65d18ef629bb6ccdeebdab` |
| `tools/make_study2_costs.py` | `d5482271c53344f651c1b0000b9f3cebb058e8ba68baf7f8c139aa41733d78b7` |
| `tools/make_study2_fixtures.py` | `0337f6feb5685620fe38237f2955a992e40f9ebff7c34cfeb98c5d8d290641b4` |
| `tools/make_study3_costs.py` | `af04a2d20d80b0568c4b8e88a19d69fdb4e1f64957cfa699af5f3e3dbd4bad90` |
| `tools/make_study4_fingerprints.py` | `613e7b3be599b76ee3a3075b9861732b9b6ef5b71e22396f19f288caa2e45352` |
| `tools/power8.py` | `b8de62f4cfc0ff8ed91fbfcea157923b0923d10bc3e06b9aff8cb09cb10e4f93` |

### Data and code availability

The code (MIT licence) and all run outputs (transcripts, ledgers, result files; CC BY 4.0, subject to provider terms
for model outputs), the pilot's included, are released with the paper in the same public repository and archive as
Studies 1 to 4.

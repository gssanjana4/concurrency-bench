#!/bin/bash
# Study 5 runner (harness src8) for the author's Mac (macOS /bin/bash 3.2: no associative arrays, no ${x,,}).
# Derived from run_conc_study4.sh (Study 4): same autorun pattern (refuses to run twice, keeps the Mac awake, logs
# everything, resumes where it stopped) and the same cap mechanism (budget8: one cap per provider plus a total,
# checked before every episode or batch wave; the pilot's spend counts inside these caps):
#
#     Anthropic  $45   (Claude Haiku 4.5, Claude Sonnet 5, Claude Fable 5: Message Batches; existing API credit,
#                       all Anthropic work before 2026-11-27 16:00 PST)
#     OpenRouter $49   (Qwen3.6-27B routed to Alibaba, GPT-5.5, Gemini 4 Argon routed to Google; sync, no fallbacks)
#     total      $94    (OpenRouter: the account holds $49.85; no cap above the credit behind it)
#   (override: STUDY5_CAP_ANTHROPIC=.. STUDY5_CAP_OPENROUTER=.. STUDY5_CAP_TOTAL=..; a paid run refuses any cap above
#    the registered ones. Dry runs only: STUDY5_DRY_NO_SUBCAPS=1 and STUDY5_DRY_FAKES=varied with large caps rehearse
#    the full grid, every gate passing)
#
# Run from your own Terminal, in this folder (study5), after the pilot (run_conc_s5pilot.sh) and the OSF filing:
#     bash run_conc_study5.sh --dry-run            # fake models, no keys, no money (rehearsal of the whole grid)
#     bash run_conc_study5.sh                      # paid run: refuses unless .study5_registered says the OSF
#                                                  # registration finished archiving, and the pilot decision exists
#     bash run_conc_study5.sh --lane anthropic     # only one provider lane (anthropic | openrouter)
#     bash run_conc_study5.sh --sequential         # lanes one after another instead of in parallel
#
# What it does
#   0. Paid run only: refuses unless src8/gate8.py confirms the OSF registration is archived (the saved OSF API record
#      and the marker .study5_registered), the caps are at most the registered caps, the plan is the frozen
#      src8/plan_study5.json, and the pilot decision (results8/pilot/pilot_gate.json) exists. Then reads .env
#      (ANTHROPIC_API_KEY, OPENROUTER_API_KEY) and uses the project's .venv.
#   1. Checks src8/FREEZE.md and runs the reference-policy validity gate at n = 2 and n = 3 (scripted agents, no cost).
#   2. Preflight (once): one tiny request per model; Qwen must be served by Alibaba and Gemini by Google; the OpenRouter
#      account balance must cover what is left of the OpenRouter cap.
#   3. Runs the blocks of src8/plan_study5.json in two provider lanes (parallel by default). Anthropic: Haiku and Sonnet
#      stage 1 (locks_s2text), their stage 2 (the other four configs) only above the floor (src8/floor_gate8.py: at
#      least 5 of 128 failed), then Fable Part B (n = 3) if the pilot entered it (src8/pilot_gate8.py), stage 2 only
#      above its floor (5 of 64); no Anthropic block starts within 8 h of 2026-11-27 16:00 PST. OpenRouter: Qwen,
#      GPT-5.5 and Gemini stage 1, then joint blocks admitting Qwen, Gemini, GPT-5.5 in that order (Part A stage 2 of the models above their floor; Part B stage 1
#      and 2 of the entered models), each visited instance-major across its models, so a cost-cap stop drops whole
#      later instances of every model evenly. Before every block the feasibility rule (src8/feasible8.py) admits, in
#      block order, the models whose tests' needs fit in what is left; the others are not run.
#   4. A pass that ends on a provider error is restarted after a wait (src8/restart8.py: the server's Retry-After or
#      180 s; at most 20 restarts per sync block, 10 per batch block), every restart logged in restarts.log. A 402 never
#      stops a lane (Study 4 lost its OpenRouter lane to that).
#   5. Writes results8/study5/summary.md (descriptive) at the end; --dry-run also runs src8_verify/dry_check8.py over
#      the main and pilot dry runs.
# Resumable: run the same line again. Logs: results8/study5/run_study5.log, lane_<provider>.log, restarts.log,
# blocks.jsonl (one line per model and block decision), feasibility.json, floor_gate.json.
set -uo pipefail

DRY=0; BASE_ARG=""; ONLY_LANE=""; SEQUENTIAL=0; PLAN_ARG=""; PILOT_ARG=""
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --base) shift; BASE_ARG="${1:-}" ;;
    --pilot-base) shift; PILOT_ARG="${1:-}" ;;
    --lane) shift; ONLY_LANE="${1:-}" ;;
    --sequential) SEQUENTIAL=1 ;;
    --plan) shift; PLAN_ARG="${1:-}" ;;
    *) echo "unknown argument $1 (use --dry-run, --base DIR, --pilot-base DIR, --lane NAME, --sequential, --plan FILE)"; exit 1 ;;
  esac
  shift
done
case "$ONLY_LANE" in ""|anthropic|openrouter) ;; *) echo "unknown lane $ONLY_LANE (anthropic | openrouter)"; exit 1 ;; esac

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
for f in src8/run8.py src8_batch/batch_driver.py src8/plan8.py src8/restart8.py src8/feasible8.py; do
  [ -f "$f" ] || { echo "cannot find $f under $ROOT"; exit 1; }
done
PLAN="${PLAN_ARG:-src8/plan_study5.json}"
[ -f "$PLAN" ] || { echo "no plan file $PLAN (make one: python3 src8/plan8.py --plan $PLAN)"; exit 1; }
BASE="${BASE_ARG:-results8/study5}"
PILOT_BASE="${PILOT_ARG:-results8/pilot}"
CAP_ANTHROPIC="${STUDY5_CAP_ANTHROPIC:-45}"; CAP_OPENROUTER="${STUDY5_CAP_OPENROUTER:-49}"; CAP_TOTAL="${STUDY5_CAP_TOTAL:-94}"
ANTHROPIC_DEADLINE="2026-11-28T00:00:00Z"; ANTHROPIC_LAST_START_HOURS=8   # 2026-11-27 16:00 PST
PY0="${PYTHON:-python3}"
if [ $DRY = 0 ]; then
  $PY0 src8/gate8.py || { echo "refusing to spend (src8/gate8.py)"; exit 3; }
  [ "$PLAN" = "src8/plan_study5.json" ] || { echo "a paid run uses the frozen plan src8/plan_study5.json only"; exit 1; }
  awk -v a="$CAP_ANTHROPIC" -v o="$CAP_OPENROUTER" -v t="$CAP_TOTAL" \
    'BEGIN { exit !(a <= 45 && o <= 49 && t <= 94) }' || { echo "caps above the registered caps: refusing"; exit 1; }
  [ -f "$PILOT_BASE/pilot_gate.json" ] || { echo "no pilot decision ($PILOT_BASE/pilot_gate.json): run run_conc_s5pilot.sh first"; exit 1; }
fi

# Never run alongside another runner or driver (ancestors of this script excluded).
ANCESTORS=" $$ "; p=$$
while [ -n "$p" ] && [ "$p" != "1" ] && [ "$p" != "0" ]; do
  p="$(ps -o ppid= -p "$p" 2>/dev/null | tr -d ' ')"; ANCESTORS="$ANCESTORS$p "
done
PIDS_TMP="$(mktemp)"
for pat in 'run_conc_study5\.sh' 'run_conc_s5pilot\.sh' 'src8/run8\.py' 'src8_batch/batch_driver\.py' 'run_conc_study4\.sh' 'src7/run7\.py' 'src7_batch/batch_driver\.py'; do
  pgrep -f "$pat" > "$PIDS_TMP" 2>/dev/null
  while read -r pid; do
    if [ -n "$pid" ] && [[ "$ANCESTORS" != *" $pid "* ]]; then
      echo "Refusing to start: a process matching $pat is running (pid $pid). Stop it first."; rm -f "$PIDS_TMP"; exit 1
    fi
  done < "$PIDS_TMP"
done
rm -f "$PIDS_TMP"

mkdir -p "$BASE"
LOCK="$BASE/.run_study5.lock"
mkdir "$LOCK" 2>/dev/null || { echo "Refusing to start: $LOCK exists (another run? remove it if not)"; exit 1; }
trap 'rmdir "$LOCK" 2>/dev/null' EXIT
DSFX=""; [ $DRY = 1 ] && DSFX="_dry"
LOG="$BASE/run_study5$DSFX.log"
exec > >(tee -a "$LOG") 2>&1
echo "=== start $(date)  dry_run=$DRY  lane=${ONLY_LANE:-all}  base=$BASE  pilot=$PILOT_BASE  plan=$PLAN"
CAPS=(--max-usd "$CAP_TOTAL" --family-cap "anthropic=$CAP_ANTHROPIC" --family-cap "openrouter=$CAP_OPENROUTER")
echo "   caps: anthropic \$$CAP_ANTHROPIC, openrouter \$$CAP_OPENROUTER, total \$$CAP_TOTAL; Anthropic deadline $ANTHROPIC_DEADLINE"

if [ $DRY = 1 ]; then
  PY="$PY0"; SUB="/dry_run"; DRYFLAG="--dry-run"
else
  ENVF=".env"; [ -f "$ENVF" ] || ENVF="../../.env"
  [ -f "$ENVF" ] || { echo ".env missing (ANTHROPIC_API_KEY, OPENROUTER_API_KEY), here or two levels up"; exit 1; }
  set -a; source "$ENVF"; set +a
  for K in ANTHROPIC_API_KEY OPENROUTER_API_KEY; do
    if [ -z "${!K:-}" ]; then echo "$K missing in $ENVF"; exit 1; fi
  done
  PY="${PYTHON:-}"
  if [ -z "$PY" ]; then
    if [ -x .venv/bin/python ]; then PY=.venv/bin/python; elif [ -x ../../.venv/bin/python ]; then PY=../../.venv/bin/python
    else echo "no .venv/bin/python here or two levels up (set PYTHON=...)"; exit 1; fi
  fi
  SUB=""; DRYFLAG=""
  command -v caffeinate >/dev/null && caffeinate -dimsu -w $$ &
fi
export PYTHONDONTWRITEBYTECODE=1
$PY -c "import anthropic" 2>/dev/null || { echo "the batch driver needs the anthropic SDK in $PY"; exit 1; }

echo "== harness check (src8/FREEZE.md: src8, src8_batch, src8_verify/dry_check8.py, the two runners)"
$PY src8/freeze8.py --check || { echo "!! a frozen file differs from src8/FREEZE.md - not starting"; exit 1; }
echo "== reference-policy validity gate (scripted agents, n = 2 and n = 3, no cost)"
FREEZE_SHA="$($PY -c 'import hashlib;print(hashlib.sha256(open("src8/FREEZE.md","rb").read()).hexdigest())')"
if [ -f "$BASE/validity$SUB/ok" ] && grep -q "$FREEZE_SHA" "$BASE/validity$SUB/ok"; then
  echo "   passed earlier under this freeze ($(head -1 "$BASE/validity$SUB/ok"))"
else
  $PY src8/validity8.py --agents 2,3 --out "$BASE/validity$SUB" > "$BASE/validity_run$DSFX.log" 2>&1 \
    || { echo "!! validity gate failed - see $BASE/validity_run$DSFX.log; nothing was spent"; exit 1; }
  tail -1 "$BASE/validity_run$DSFX.log"; mkdir -p "$BASE/validity$SUB"; { date; echo "freeze $FREEZE_SHA"; } > "$BASE/validity$SUB/ok"
fi

PREF="$BASE/preflight$SUB"; mkdir -p "$PREF"
ALL_SPEND="$PREF/spend.jsonl,$PILOT_BASE/preflight$SUB/spend.jsonl"
for n in 2 3; do for fm in anthropic openrouter; do ALL_SPEND="$ALL_SPEND,$BASE/n$n-$fm$SUB/spend.jsonl"; done; done
for fm in anthropic openrouter; do ALL_SPEND="$ALL_SPEND,$PILOT_BASE/n3-$fm$SUB/spend.jsonl"; done
RESTARTS="$BASE/restarts$DSFX.log"; BLOCKS="$BASE/blocks$DSFX.jsonl"; FEAS="$BASE/feasibility$DSFX.jsonl"
FLOOR="$BASE/floor_gate$DSFX.json"
if [ $DRY = 0 ]; then $PY src8/gate8.py || { echo "refusing to spend (src8/gate8.py)"; exit 3; }; fi

spent_family() {  # spent_family <family>: USD spent so far by that provider over every Study 5 log (pilot included)
  $PY - "$ALL_SPEND" "$1" <<'PYEOF'
import sys
sys.path.insert(0, "src8")
import budget8
print(round(budget8.spend_by_family(sys.argv[1].split(",")).get(sys.argv[2], 0.0), 6))
PYEOF
}

echo "== preflight"
LANES_RUN="anthropic openrouter"; [ -n "$ONLY_LANE" ] && LANES_RUN="$ONLY_LANE"
PF_MODELS=""
for l in $LANES_RUN; do
  case "$l" in
    anthropic) PF_MODELS="$PF_MODELS,claude-haiku-4-5-20251001,claude-sonnet-5,claude-fable-5" ;;
    openrouter) PF_MODELS="$PF_MODELS,openrouter:qwen/qwen3.6-27b-20260422,openrouter:openai/gpt-5.5-20260423,openrouter:google/gemini-4-argon-20261013" ;;
  esac
done
PF_MODELS="${PF_MODELS#,}"
PFK="$(echo "$PF_MODELS" | tr ',:/' '___')"
OR_LEFT="$(awk -v c="$CAP_OPENROUTER" -v s="$(spent_family openrouter)" 'BEGIN { printf "%.2f", c - s }')"
if [ -f "$PREF/ok_$PFK" ]; then
  echo "   passed earlier ($(cat "$PREF/ok_$PFK")); OpenRouter balance checked again"
  $PY src8/preflight8.py --balance-only --models "$PF_MODELS" --min-openrouter-balance "$OR_LEFT" $DRYFLAG \
    || { echo "!! OpenRouter balance below what is left of the OpenRouter cap - not started"; exit 1; }
else
  $PY src8/preflight8.py --models "$PF_MODELS" --spend-log "$PREF/spend.jsonl" --min-openrouter-balance "$OR_LEFT" $DRYFLAG \
    || { echo "!! preflight failed - not started"; exit 1; }
  date > "$PREF/ok_$PFK"
fi

is_batch_model() { case "$1" in claude-*) return 0 ;; esac; return 1; }
short_of() {
  case "$1" in
    claude-haiku-*) echo Haiku ;; claude-sonnet-*) echo Sonnet ;; claude-fable-*) echo Fable ;;
    *qwen*) echo Qwen ;; *gpt-5.5*) echo GPT ;; *gemini*) echo Gemini ;; *) echo "$1" ;;
  esac
}
record_block() {  # record_block lane model part stage decision exit
  printf '{"utc":"%s","lane":"%s","model":"%s","part":"%s","stage":%s,"decision":"%s","exit":%s}\n' \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$1" "$2" "$3" "$4" "$5" "$6" >> "$BLOCKS"
}
cells() {  # cells <models> <configs> <tasks> <instances> <n>: "done total" of these cells under $CELLS_OUT
  $PY src8_batch/cells_done.py --model "$1" --out "$CELLS_OUT" --configs "$2" --aware off --tasks "$3" --instances "$4" \
    --seeds 0 --agents "$5"
}

# block runner: lane models(comma) n configs tasks instances seeds aware model_cap label
run_block() {
  local lane=$1 models=$2 n=$3 configs=$4 tasks=$5 inst=$6 seeds=$7 aware=$8 mcap=$9 label=${10}
  local out="$BASE/n$n-$lane" status attempt=0 restarts=0 wsec before after total idle=0
  local common=(--models "$models" --configs "$configs" --tasks "$tasks" --instances "$inst" --seeds "$seeds"
                --agents "$n" --aware "$aware")
  local mc=(); [ "$mcap" != "-" ] && mc=(--model-cap "$mcap")
  echo "== [$lane] $label  $models  n=$n  inst=$inst  configs=$configs  model cap ${mcap}  $(date)"
  if is_batch_model "$models"; then
    while :; do
      attempt=$((attempt + 1))
      $PY src8_batch/batch_driver.py "${common[@]}" "${CAPS[@]}" ${mc[@]+"${mc[@]}"} --extra-spend-logs "$ALL_SPEND" --out "$out" $DRYFLAG
      status=$?
      case $status in
        0) return 0 ;;
        2) echo "   [$lane] cost cap reached for this block (provider, total or model sub-cap); moving on"; return 2 ;;
        1) echo "!! [$lane] batch driver refused (see above)"; return 1 ;;
      esac
      restarts=$((restarts + 1))
      wsec="$($PY src8/restart8.py --exit "$status" --out "$out" --attempt "$restarts" --max 10 --batch --log "$RESTARTS" \
              --lane "$lane" --model "$models" $DRYFLAG)" || { echo "!! [$lane] $label: $wsec; rerun this script to resume"; return 3; }
      echo "   [$lane] provider failures (exit $status), restart $restarts in ${wsec}s (logged in $RESTARTS)"; sleep "$wsec"
    done
  fi
  CELLS_OUT="$out$SUB"; read -r before total < <(cells "$models" "$configs" "$tasks" "$inst" "$n")
  while :; do
    attempt=$((attempt + 1))
    $PY src8/run8.py "${common[@]}" "${CAPS[@]}" ${mc[@]+"${mc[@]}"} --extra-spend-logs "$ALL_SPEND" --out "$out" $DRYFLAG
    status=$?
    CELLS_OUT="$out$SUB"; read -r after total < <(cells "$models" "$configs" "$tasks" "$inst" "$n")
    echo "   [$lane] pass $attempt: run8 exit $status; done $before -> $after of $total"
    case $status in
      2) echo "   [$lane] cost cap reached for this block; moving on"; return 2 ;;
      1) echo "!! [$lane] run8 refused (see above)"; return 1 ;;
    esac
    [ "$after" -ge "$total" ] && return 0
    if [ "$status" = 0 ]; then  # a clean exit with cells left (should not happen): count it as a transient failure
      if [ "$after" -gt "$before" ]; then idle=0; else idle=$((idle + 1)); fi
      [ "$idle" -ge 3 ] && { echo "!! [$lane] 3 clean passes without progress; rerun to continue"; return 3; }
      status=3
    fi
    before=$after
    restarts=$((restarts + 1))
    wsec="$($PY src8/restart8.py --exit "$status" --out "$out" --attempt "$restarts" --max 20 --log "$RESTARTS" \
            --lane "$lane" --model "$models" $DRYFLAG)" || { echo "!! [$lane] $label: $wsec; rerun this script to resume"; return 3; }
    if [ "$status" = 4 ]; then
      echo "   [$lane] OpenRouter 402 - waiting ${wsec}s, then resuming (restart $restarts, logged in $RESTARTS)"
    else
      echo "   [$lane] provider failures - waiting ${wsec}s, then resuming (restart $restarts, logged in $RESTARTS)"
    fi
    sleep "$wsec"
  done
}

run_lane() {
  local lane=$1 st worst=0 out label nconf lo hi ninst k m i rc admitted done_ total_ el_models el_ests el_eps
  local MS ES fmc dl pil rem
  if [ "$lane" = openrouter ] && [ $DRY = 0 ]; then
    $PY analysis8/balance8.py --base "$BASE" --phase before || echo "   (balance log before failed; the lane runs anyway)"
  fi
  while IFS=$'\t' read -r prio fam models n configs tasks inst seeds aware mcap mode part stage mininst ests extra admit bcap; do
    [ "$fam" = "$lane" ] || continue
    out="$BASE/n$n-$fam"; label="part $part stage $stage"
    # dry-run rehearsal of the full grid only: STUDY5_DRY_NO_SUBCAPS=1 drops the per-model sub-caps (never in a paid run)
    if [ $DRY = 1 ] && [ "${STUDY5_DRY_NO_SUBCAPS:-0}" = 1 ]; then mcap="-"; fi
    nconf=$(echo "$configs" | awk -F, '{print NF}')
    lo="${inst%-*}"; hi="${inst#*-}"; ninst=$((hi - lo + 1))
    if [ "$stage" = 1 ]; then k=$ninst; else k=$admit; fi  # stage 2: admitted only if 85 % of its instances fit
    # block cap (GPT-5.5 Part A stage 1): the model's own spend in this block, on top of what it spent before the main
    # lanes (pilot and preflights; fixed while the main lanes run), so the cumulative --model-cap below enforces it
    if [ "$bcap" != "-" ] && [ -n "$bcap" ] && [ "$mcap" != "-" ]; then
      mcap="$($PY - "$models" "$bcap" "$mcap" "$PREF/spend.jsonl,$PILOT_BASE/preflight$SUB/spend.jsonl,$PILOT_BASE/n3-anthropic$SUB/spend.jsonl,$PILOT_BASE/n3-openrouter$SUB/spend.jsonl" <<'PYEOF'
import sys
sys.path.insert(0, "src8")
import budget8 as B
m, bcap, mcap, logs = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), [x for x in sys.argv[4].split(",") if x]
print(f"{min(mcap, B.spend_by_model(logs).get(m, 0.0) + bcap):.4f}")
PYEOF
)"
    fi
    IFS=, read -r -a MS <<< "$models"
    IFS=, read -r -a ES <<< "$ests"
    el_models=""; el_ests=""; el_eps=""
    i=0
    while [ $i -lt ${#MS[@]} ]; do  # the registered gates, model by model
      m="${MS[$i]}"; i=$((i + 1))
      if [ "$part" = B ]; then  # pilot rule: Part B (both stages) runs only for models the pilot entered
        $PY src8/pilot_gate8.py --pilot-base "$PILOT_BASE" --check "$m" $DRYFLAG < /dev/null
        rc=$?
        if [ $rc = 10 ]; then echo "   [$lane] $(short_of "$m") $label: not entered by the pilot (registered rule)"; record_block "$lane" "$m" "$part" "$stage" not_run_pilot 0; continue; fi
        if [ $rc != 0 ]; then echo "   [$lane] $(short_of "$m") $label: no pilot decision; not run"; record_block "$lane" "$m" "$part" "$stage" not_run_no_pilot 0; continue; fi
      fi
      if [ "$mode" = floor_gated ]; then  # stage rule: stage 2 runs only above the floor
        $PY src8/floor_gate8.py --out "$out$SUB" --model "$m" --instances "$inst" --n "$n" --part "$part" --record "$FLOOR" < /dev/null
        rc=$?
        if [ $rc = 10 ]; then echo "   [$lane] $(short_of "$m") $label: at the floor - not run (registered rule)"; record_block "$lane" "$m" "$part" "$stage" not_run_floor 0; continue; fi
        if [ $rc != 0 ]; then echo "   [$lane] $(short_of "$m") $label: stage 1 incomplete - not run"; record_block "$lane" "$m" "$part" "$stage" not_run_stage1_incomplete 0; continue; fi
      fi
      CELLS_OUT="$out$SUB"; read -r done_ total_ < <(cells "$m" "$configs" "$tasks" "$inst" "$n" < /dev/null)
      # episodes this model's tests still need here: none once the block's own minimum is written (a resumed, finished
      # block is admitted with nothing to run; a negative count was read as an option by feasible8 and logged the
      # block "not run: cap"); else what is missing plus, for a Part B stage 1, the stage-2 admission minimum
      rem=$((8 * nconf * k - done_)); if [ "$rem" -le 0 ]; then rem=0; else rem=$((rem + extra)); fi
      el_models="$el_models,$m"; el_ests="$el_ests,${ES[$((i - 1))]}"; el_eps="$el_eps,$rem"
    done
    el_models="${el_models#,}"; el_ests="${el_ests#,}"; el_eps="${el_eps#,}"
    [ -n "$el_models" ] || continue
    mkdir -p "$out$SUB"
    fmc=(); [ "$mcap" != "-" ] && fmc=(--model-cap "$mcap")
    dl=(); [ "$lane" = anthropic ] && dl=(--deadline "$ANTHROPIC_DEADLINE" --last-start-hours "$ANTHROPIC_LAST_START_HOURS")
    pil=(); [ "$part" = B ] && pil=(--pilot-out "$PILOT_BASE/n3-$fam$SUB")  # B3: never below the pilot's cost per episode
    $PY src8/feasible8.py --out "$out$SUB" --models "$el_models" --n "$n" --ests "$el_ests" --episodes="$el_eps" ${pil[@]+"${pil[@]}"} \
      "${CAPS[@]}" ${fmc[@]+"${fmc[@]}"} ${dl[@]+"${dl[@]}"} --spend-logs "$ALL_SPEND" --record "$FEAS" \
      --label "$label" < /dev/null > "$BASE/.feas_$lane"
    rc=$?
    sed '$d' "$BASE/.feas_$lane"                  # the decisions; the last line is the admitted models
    admitted="$(tail -1 "$BASE/.feas_$lane")"; rm -f "$BASE/.feas_$lane"
    IFS=, read -r -a MS <<< "$el_models"
    for m in "${MS[@]}"; do
      case ",$admitted," in *",$m,"*) ;; *)
        if [ "$rc" = 13 ]; then
          echo "   [$lane] $(short_of "$m") $label: not run (Anthropic deadline)"; record_block "$lane" "$m" "$part" "$stage" not_run_deadline 0
        else
          echo "   [$lane] $(short_of "$m") $label: not run (cap: what its tests need does not fit)"; record_block "$lane" "$m" "$part" "$stage" not_run_cap 0
        fi ;;
      esac
    done
    [ -n "$admitted" ] || continue
    run_block "$lane" "$admitted" "$n" "$configs" "$tasks" "$inst" "$seeds" "$aware" "$mcap" "$label" < /dev/null
    st=$?
    IFS=, read -r -a MS <<< "$admitted"
    for m in "${MS[@]}"; do
      case $st in
        0) record_block "$lane" "$m" "$part" "$stage" ran 0 ;;
        2) record_block "$lane" "$m" "$part" "$stage" cap_stop 2 ;;
        1) record_block "$lane" "$m" "$part" "$stage" refused 1 ;;
        *) record_block "$lane" "$m" "$part" "$stage" incomplete "$st" ;;
      esac
    done
    case $st in
      0|2) ;;
      1) echo "!! lane $lane stops (exit 1)"; worst=1; break ;;
      *) worst=$st ;;
    esac
  done < <($PY src8/plan8.py --blocks "$PLAN")
  if [ "$lane" = openrouter ] && [ $DRY = 0 ]; then
    $PY analysis8/balance8.py --base "$BASE" --phase after --lane-exit "$worst" || echo "   (balance log after failed)"
  fi
  echo "=== lane $lane finished $(date) (exit $worst)"
  return $worst
}

LANES=(anthropic openrouter)
[ -n "$ONLY_LANE" ] && LANES=("$ONLY_LANE")
declare_status=""
if [ $SEQUENTIAL = 1 ] || [ ${#LANES[@]} = 1 ]; then
  for l in "${LANES[@]}"; do run_lane "$l" > >(tee -a "$BASE/lane_$l$DSFX.log") 2>&1; declare_status="$declare_status $l:$?"; done
else
  PIDS=()
  for l in "${LANES[@]}"; do
    ( run_lane "$l" ) >> "$BASE/lane_$l$DSFX.log" 2>&1 &
    PIDS+=("$!")
    echo "   lane $l started (pid $!); follow it with: tail -f $BASE/lane_$l$DSFX.log"
  done
  i=0
  for pid in "${PIDS[@]}"; do wait "$pid"; declare_status="$declare_status ${LANES[$i]}:$?"; i=$((i + 1)); done
fi
echo "=== lanes done:$declare_status  $(date)"
if [ $DRY = 1 ]; then
  $PY src8_verify/dry_check8.py "$BASE" "$PILOT_BASE" || declare_status="$declare_status dry_check:3"
fi
CSVS=$(ls "$BASE"/n*"$SUB"/results.csv 2>/dev/null | tr '\n' ' ')
if [ -n "$CSVS" ]; then
  $PY src8/summarize8.py $CSVS --out "$BASE/summary$DSFX.md" > /dev/null && echo "   summary: $BASE/summary$DSFX.md"
fi
$PY - "$ALL_SPEND" <<'PYEOF'
import sys
sys.path.insert(0, "src8")
import budget8
paths = sys.argv[1].split(",")
print("   spend by provider (pilot included):", {k: round(v, 4) for k, v in budget8.spend_by_family(paths).items()})
PYEOF
case "$declare_status" in *:1*|*:3*|*:4*) exit 3 ;; esac
exit 0

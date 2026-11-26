#!/bin/bash
# Study 5 PILOT runner (harness src8), run once BEFORE the OSF filing (macOS /bin/bash 3.2 compatible).
# Same safety as run_conc_study5.sh (refuses to run twice or beside another runner, keeps the Mac awake, logs
# everything, resumes, freeze check, validity gate, preflight, per-provider caps, restart after a 402 or a transient
# provider error) except the registration gate: the pilot runs before the filing, so instead it refuses unless
# src8/gate8.py finds NO .study5_registered marker, and it can run nothing but the registered pilot cells:
#
#     models   GPT-5.5 and Gemini 4 Argon (OpenRouter sync, no fallbacks), Claude Fable 5 (Anthropic batch)
#     config   locks_s2text only;  n = 3;  8 families x instances 40 and 41 = 16 episodes per model
#     caps     Anthropic $3, OpenRouter $4, total $7 (inside the Study 5 caps; the main runner counts them)
#     output   results8/pilot (excluded from every registered analysis)
#   (override, lower only: S5PILOT_CAP_ANTHROPIC=.. S5PILOT_CAP_OPENROUTER=.. S5PILOT_CAP_TOTAL=..)
#
#     bash run_conc_s5pilot.sh --dry-run     # fake models, no keys, no money
#     bash run_conc_s5pilot.sh               # the paid pilot (about $3.70 at the estimates)
#     bash run_conc_s5pilot.sh --lane openrouter  # one lane only (anthropic | openrouter)
#
# At the end it writes results8/pilot/pilot_gate.json (src8/pilot_gate8.py: a Part B model enters iff at least 2 of
# its 16 episodes failed) and prints src8/pilot_summary.py (failures per model, and the sentence for {{PILOT_RESULT}}).
# The cells are fixed by src8/plan_study5.json (plan8.py --pilot-blocks); the python gate (gate8.pilot_problems)
# refuses any other model, config, n, instance, output folder or cap in run8, the batch driver and the preflight.
set -uo pipefail

DRY=0; ONLY_LANE=""; BASE_ARG=""; SEQUENTIAL=0
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --lane) shift; ONLY_LANE="${1:-}" ;;
    --base) shift; BASE_ARG="${1:-}" ;;
    --sequential) SEQUENTIAL=1 ;;
    *) echo "unknown argument $1 (the pilot takes only --dry-run, --lane NAME, --sequential, --base DIR with --dry-run)"; exit 1 ;;
  esac
  shift
done
case "$ONLY_LANE" in ""|anthropic|openrouter) ;; *) echo "unknown lane $ONLY_LANE"; exit 1 ;; esac

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
PLAN="src8/plan_study5.json"
for f in src8/run8.py src8_batch/batch_driver.py src8/plan8.py src8/pilot_gate8.py src8/pilot_summary.py "$PLAN"; do
  [ -f "$f" ] || { echo "cannot find $f under $ROOT"; exit 1; }
done
BASE="${BASE_ARG:-results8/pilot}"
CAP_ANTHROPIC="${S5PILOT_CAP_ANTHROPIC:-3}"; CAP_OPENROUTER="${S5PILOT_CAP_OPENROUTER:-4}"; CAP_TOTAL="${S5PILOT_CAP_TOTAL:-7}"
PY0="${PYTHON:-python3}"
awk -v a="$CAP_ANTHROPIC" -v o="$CAP_OPENROUTER" -v t="$CAP_TOTAL" \
  'BEGIN { exit !(a <= 3 && o <= 4 && t <= 7) }' || { echo "pilot caps above the registered pilot caps: refusing"; exit 1; }
if [ $DRY = 0 ]; then
  [ -z "$BASE_ARG" ] || { echo "a paid pilot writes to results8/pilot only (no --base)"; exit 1; }
  $PY0 src8/gate8.py --pilot || { echo "refusing the pilot (src8/gate8.py --pilot)"; exit 3; }
fi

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
LOCK="$BASE/.run_s5pilot.lock"
mkdir "$LOCK" 2>/dev/null || { echo "Refusing to start: $LOCK exists (another run? remove it if not)"; exit 1; }
trap 'rmdir "$LOCK" 2>/dev/null' EXIT
DSFX=""; [ $DRY = 1 ] && DSFX="_dry"
LOG="$BASE/run_pilot$DSFX.log"
exec > >(tee -a "$LOG") 2>&1
echo "=== pilot start $(date)  dry_run=$DRY  lane=${ONLY_LANE:-all}  base=$BASE"
CAPS=(--max-usd "$CAP_TOTAL" --family-cap "anthropic=$CAP_ANTHROPIC" --family-cap "openrouter=$CAP_OPENROUTER")
echo "   pilot caps: anthropic \$$CAP_ANTHROPIC, openrouter \$$CAP_OPENROUTER, total \$$CAP_TOTAL"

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

echo "== harness check (src8/FREEZE.md)"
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
ALL_SPEND="$PREF/spend.jsonl"
for fm in anthropic openrouter; do ALL_SPEND="$ALL_SPEND,$BASE/n3-$fm$SUB/spend.jsonl"; done
RESTARTS="$BASE/restarts$DSFX.log"; BLOCKS="$BASE/blocks$DSFX.jsonl"
LANES_RUN="anthropic openrouter"; [ -n "$ONLY_LANE" ] && LANES_RUN="$ONLY_LANE"

echo "== preflight (pilot phase: Part B models only)"
PF_MODELS=""
for l in $LANES_RUN; do
  case "$l" in anthropic) PF_MODELS="$PF_MODELS,claude-fable-5" ;;
               openrouter) PF_MODELS="$PF_MODELS,openrouter:openai/gpt-5.5-20260423,openrouter:google/gemini-4-argon-20261013" ;; esac
done
PF_MODELS="${PF_MODELS#,}"
if [ -n "$PF_MODELS" ]; then
  PFK="$(echo "$PF_MODELS" | tr ',:/' '___')"
  if [ -f "$PREF/ok_$PFK" ]; then
    echo "   passed earlier ($(cat "$PREF/ok_$PFK")); OpenRouter balance checked again"
    $PY src8/preflight8.py --balance-only --phase pilot --models "$PF_MODELS" --min-openrouter-balance "$CAP_OPENROUTER" $DRYFLAG \
      || { echo "!! OpenRouter balance below the pilot's OpenRouter cap - not started"; exit 1; }
  else
    $PY src8/preflight8.py --phase pilot --models "$PF_MODELS" --spend-log "$PREF/spend.jsonl" \
      --min-openrouter-balance "$CAP_OPENROUTER" $DRYFLAG || { echo "!! preflight failed - not started"; exit 1; }
    date > "$PREF/ok_$PFK"
  fi
fi

is_batch_model() { case "$1" in claude-*) return 0 ;; esac; return 1; }
record_block() {
  printf '{"utc":"%s","lane":"%s","model":"%s","part":"P","stage":1,"decision":"%s","exit":%s}\n' \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$1" "$2" "$3" "$4" >> "$BLOCKS"
}

run_pilot_block() {  # lane model n configs tasks instances seeds aware model_cap
  local lane=$1 model=$2 n=$3 configs=$4 tasks=$5 inst=$6 seeds=$7 aware=$8 mcap=$9
  local out="$BASE/n$n-$lane" status attempt=0 restarts=0 wsec before after total idle=0
  if [ "$configs" != "locks_s2text" ] || [ "$n" != 3 ] || [ "$inst" != "40-41" ]; then
    echo "!! not a registered pilot block ($configs, n=$n, instances $inst): refusing"; return 1
  fi
  local common=(--phase pilot --models "$model" --configs "$configs" --tasks "$tasks" --instances "$inst" --seeds "$seeds"
                --agents "$n" --aware "$aware" --model-cap "$mcap")
  echo "== [$lane] pilot  $model  n=$n  inst=$inst  $configs  model cap $mcap  $(date)"
  if is_batch_model "$model"; then
    while :; do
      $PY src8_batch/batch_driver.py "${common[@]}" "${CAPS[@]}" --extra-spend-logs "$ALL_SPEND" --out "$out" $DRYFLAG
      status=$?
      case $status in 0) return 0 ;; 2) echo "   [$lane] pilot cap reached"; return 2 ;; 1) echo "!! [$lane] refused"; return 1 ;; esac
      restarts=$((restarts + 1))
      wsec="$($PY src8/restart8.py --exit "$status" --out "$out" --attempt "$restarts" --max 10 --batch --log "$RESTARTS" \
              --lane "$lane" --model "$model" $DRYFLAG)" || { echo "!! [$lane] pilot: $wsec; rerun to resume"; return 3; }
      echo "   [$lane] provider failures (exit $status), restart $restarts in ${wsec}s"; sleep "$wsec"
    done
  fi
  read -r before total < <($PY src8_batch/cells_done.py --model "$model" --out "$out$SUB" --configs "$configs" --aware "$aware" \
                             --tasks "$tasks" --instances "$inst" --seeds "$seeds" --agents "$n")
  while :; do
    attempt=$((attempt + 1))
    $PY src8/run8.py "${common[@]}" "${CAPS[@]}" --extra-spend-logs "$ALL_SPEND" --out "$out" $DRYFLAG
    status=$?
    read -r after total < <($PY src8_batch/cells_done.py --model "$model" --out "$out$SUB" --configs "$configs" --aware "$aware" \
                              --tasks "$tasks" --instances "$inst" --seeds "$seeds" --agents "$n")
    echo "   [$lane] pass $attempt: run8 exit $status; done $before -> $after of $total"
    case $status in 2) echo "   [$lane] pilot cap reached"; return 2 ;; 1) echo "!! [$lane] run8 refused"; return 1 ;; esac
    [ "$after" -ge "$total" ] && return 0
    if [ "$status" = 0 ]; then
      if [ "$after" -gt "$before" ]; then idle=0; else idle=$((idle + 1)); fi
      [ "$idle" -ge 3 ] && { echo "!! [$lane] 3 clean passes without progress"; return 3; }
      status=3
    fi
    before=$after
    restarts=$((restarts + 1))
    wsec="$($PY src8/restart8.py --exit "$status" --out "$out" --attempt "$restarts" --max 20 --log "$RESTARTS" \
            --lane "$lane" --model "$model" $DRYFLAG)" || { echo "!! [$lane] pilot: $wsec; rerun to resume"; return 3; }
    echo "   [$lane] provider error (exit $status) - waiting ${wsec}s, then resuming (restart $restarts)"; sleep "$wsec"
  done
}

run_lane() {
  local lane=$1 st worst=0
  while IFS=$'\t' read -r prio fam model n configs tasks inst seeds aware mcap mode part stage mininst ests extra admit bcap; do
    [ "$fam" = "$lane" ] || continue
    [ "$mode" = pilot ] || { echo "!! plan line is not a pilot block: refusing"; worst=1; break; }
    run_pilot_block "$lane" "$model" "$n" "$configs" "$tasks" "$inst" "$seeds" "$aware" "$mcap" < /dev/null
    st=$?
    case $st in 0) record_block "$lane" "$model" ran 0 ;; 2) record_block "$lane" "$model" cap_stop 2 ;;
                *) record_block "$lane" "$model" incomplete "$st"; worst=$st ;; esac
  done < <($PY src8/plan8.py --pilot-blocks "$PLAN")
  echo "=== pilot lane $lane finished $(date) (exit $worst)"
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
    echo "   pilot lane $l started (pid $!); follow it with: tail -f $BASE/lane_$l$DSFX.log"
  done
  i=0
  for pid in "${PIDS[@]}"; do wait "$pid"; declare_status="$declare_status ${LANES[$i]}:$?"; i=$((i + 1)); done
fi
echo "=== pilot lanes done:$declare_status  $(date)"
$PY src8/pilot_gate8.py --pilot-base "$BASE" --write $DRYFLAG || declare_status="$declare_status pilot_gate:3"
$PY src8/pilot_summary.py --pilot-base "$BASE" $DRYFLAG
$PY - "$ALL_SPEND" <<'PYEOF'
import sys
sys.path.insert(0, "src8")
import budget8
print("   pilot spend by provider:", {k: round(v, 4) for k, v in budget8.spend_by_family(sys.argv[1].split(",")).items()})
PYEOF
case "$declare_status" in *:1*|*:3*|*:4*) exit 3 ;; esac
exit 0

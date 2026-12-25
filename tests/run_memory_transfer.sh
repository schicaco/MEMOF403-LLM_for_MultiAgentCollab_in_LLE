#!/usr/bin/env bash
# Transfer experiment, configuration Act+Com (1,0,1):
#   0. copy the cooperative memory (trained on 2A1L1G_cooperative world0-4) to a new file,
#      so the memory used by the first experiment's evaluation is never changed
#   1. keep training the copy on 2A1L1G_cooperative world5-9 (it has then seen all 10 cooperative maps)
#   2. evaluate it, frozen, on 2A2L1G_interdependent (a map family it never saw)
#   3. no-memory control on 2A2L1G_interdependent
#   4. rules-only control on 2A2L1G_interdependent (as many lessons as the trained memory)
# Each step starts when the previous one has finished; the script stops if a step crashes.
# Comment out a step that has already been run.
#
# Launch:   ./tests/run_memory_transfer.sh
#   It restarts itself in the background (keeps running after the terminal is closed, and the
#   computer does not go to sleep) and writes everything to memory_transfer.log in the repo root.
#   Use --foreground to run it in the terminal instead.
# Follow the progress:  tail -f memory_transfer.log
# Stop it:              pkill -f run_memory_transfer.sh; pkill -f tests_runs.py

set -euo pipefail
export PYTHONUNBUFFERED=1  # Python prints reach the log immediately
SCRIPT="$(realpath "$0")"
cd "$(dirname "$0")/.."

if [[ "${1:-}" != "--foreground" ]]; then
    nohup systemd-inhibit --what=sleep:idle --why="LLE memory transfer experiment" \
        bash "$SCRIPT" --foreground > memory_transfer.log 2>&1 &
    echo "Started in the background (pid $!). Log: $(pwd)/memory_transfer.log"
    echo "Follow it with: tail -f memory_transfer.log"
    exit 0
fi

MODEL="gpt-oss:120b-cloud"
CONFIG="1,0,1"
TRAIN_DIR="maps/generated_maps/2A1L1G_cooperative/"
TRAIN_MAPS=(world5 world6 world7 world8 world9)
TEST_DIR="maps/generated_maps/2A2L1G_interdependent/"
TEST_MAPS=(world0 world1 world2 world3 world4 world5 world6 world7 world8 world9)
SOURCE="learned_2A1L1G_coop"            # tests/memories/learned_2A1L1G_coop.json (v19, not modified)
LEARNED="learned_2A1L1G_coop_all"       # tests/memories/learned_2A1L1G_coop_all.json (the copy that keeps learning)
LEARNED_ID="learned-coop-all"
RULES_ONLY="rules_only_coop_all"        # tests/memories/rules_only_coop_all.json
RULES_ONLY_ID="rules-only-coop-all"
N_RUNS=4                                # repetitions per map; keep it the same for the eval and both controls

run() { PYTHONPATH=src .env/bin/python tests/tests_runs.py "$@" --model "$MODEL" --config "$CONFIG"; }
step() { echo; echo "=== $(date '+%F %T') $* ==="; }

step "0/4 copy $SOURCE to $LEARNED"
if [[ -e "tests/memories/$LEARNED.json" ]]; then
    echo "tests/memories/$LEARNED.json already exists: not overwritten, training continues from it."
else
    cp "tests/memories/$SOURCE.json" "tests/memories/$LEARNED.json"
fi

step "1/4 training on 2A1L1G_cooperative ${TRAIN_MAPS[*]}"
run "$TRAIN_DIR" --maps "${TRAIN_MAPS[@]}" --n-runs "$N_RUNS" --memory-id "$LEARNED_ID" --memory "$LEARNED" --learn

step "2/4 learned memory (frozen) on 2A2L1G_interdependent ${TEST_MAPS[*]}"
run "$TEST_DIR" --maps "${TEST_MAPS[@]}" --n-runs "$N_RUNS" --memory-id "$LEARNED_ID" --memory "$LEARNED"

step "3/4 no memory on 2A2L1G_interdependent ${TEST_MAPS[*]}"
run "$TEST_DIR" --maps "${TEST_MAPS[@]}" --n-runs "$N_RUNS" --memory-id none

step "4/4 rules-only memory on 2A2L1G_interdependent ${TEST_MAPS[*]}"
.env/bin/python -m src.memory rules-only "$RULES_ONLY" --model "$MODEL" --match "$LEARNED"
run "$TEST_DIR" --maps "${TEST_MAPS[@]}" --n-runs "$N_RUNS" --memory-id "$RULES_ONLY_ID" --memory "$RULES_ONLY"

step "done"

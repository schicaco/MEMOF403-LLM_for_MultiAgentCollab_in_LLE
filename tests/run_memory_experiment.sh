#!/usr/bin/env bash
# Memory experiment on 2A1L1G_cooperative, configuration Act+Com (1,0,1):
#   1. train the memory on world0-4      2. evaluate it (frozen) on world5-9
#   3. no-memory control on world5-9     4. rules-only control on world5-9
# Each step starts when the previous one has finished. If a step crashes, the script stops
# (the steps after it depend on it or would make an unbalanced comparison).
# Comment out a step that has already been run.
#
# Launch:   ./tests/run_memory_experiment.sh
#   It restarts itself in the background (keeps running after the terminal is closed, and the
#   computer does not go to sleep) and writes everything to memory_experiment.log in the repo root.
#   Use --foreground to run it in the terminal instead.
# Follow the progress:  tail -f memory_experiment.log
# Stop it:              pkill -f run_memory_experiment.sh; pkill -f tests_runs.py

set -euo pipefail
SCRIPT="$(realpath "$0")"
cd "$(dirname "$0")/.."

if [[ "${1:-}" != "--foreground" ]]; then
    nohup systemd-inhibit --what=sleep:idle --why="LLE memory experiment" \
        bash "$SCRIPT" --foreground > memory_experiment.log 2>&1 &
    echo "Started in the background (pid $!). Log: $(pwd)/memory_experiment.log"
    echo "Follow it with: tail -f memory_experiment.log"
    exit 0
fi

MODEL="gpt-oss:120b-cloud"
MAPS_DIR="maps/generated_maps/2A1L1G_cooperative/"
CONFIG="1,0,1"
TRAIN_MAPS=(world0 world1 world2 world3 world4)
TEST_MAPS=(world5 world6 world7 world8 world9)
LEARNED="learned_2A1L1G_coop"   # tests/memories/learned_2A1L1G_coop.json
RULES_ONLY="rules_only_2A1L1G"  # tests/memories/rules_only_2A1L1G.json
N_RUNS=4                        # repetitions per map; keep it the same for the eval and both controls

run() { PYTHONPATH=src .env/bin/python tests/tests_runs.py "$MAPS_DIR" --model "$MODEL" --config "$CONFIG" "$@"; }
step() { echo; echo "=== $(date '+%F %T') $* ==="; }

step "1/4 training on ${TRAIN_MAPS[*]}"
run --maps "${TRAIN_MAPS[@]}" --memory-id learned --memory "$LEARNED" --learn

step "2/4 learned memory (frozen) on ${TEST_MAPS[*]}"
run --maps "${TEST_MAPS[@]}" --n-runs "$N_RUNS" --memory-id learned --memory "$LEARNED"

step "3/4 no memory on ${TEST_MAPS[*]}"
run --maps "${TEST_MAPS[@]}" --n-runs "$N_RUNS" --memory-id none

step "4/4 rules-only memory on ${TEST_MAPS[*]}"
.env/bin/python -m src.memory rules-only "$RULES_ONLY" --model "$MODEL" --match "$LEARNED"
run --maps "${TEST_MAPS[@]}" --n-runs "$N_RUNS" --memory-id rules-only --memory "$RULES_ONLY"

step "done"

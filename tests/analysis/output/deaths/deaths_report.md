# Death runs

Every completed run with a dead agent was replayed in LLE (no API call). Causes, judged on the cell the agent died on, *before* the move:

- **teammate unblocked same round**: the teammate was standing on its own beam (so the cell was safe) and left in the same round;
- **beam already active**: the beam was already on.

Positions are 1-indexed, as in the prompts. Failed runs (server errors) are not counted. Death runs that also ended on an invalid action are counted but not replayed (*not replayed (invalid-action run)*).

## memory-eval

| family | model | condition | n_runs | death_runs | death_run_share | beam already active | not replayed (invalid-action run) | teammate unblocked same round |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | learned | 40 | 1 | 0.025 | 0 | 0 | 1 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | learned-v10 | 20 | 2 | 0.100 | 1 | 0 | 1 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | learned-v5 | 20 | 1 | 0.050 | 1 | 0 | 0 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | none | 40 | 1 | 0.025 | 0 | 0 | 1 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | offline-pairs-coop | 40 | 1 | 0.025 | 0 | 0 | 1 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | offline-single-coop | 40 | 2 | 0.050 | 0 | 0 | 2 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | rules-only | 40 | 0 | 0.000 | 0 | 0 | 0 |
| 2A2L1G_interdependent | gpt-oss_120b-cloud | learned-coop-all | 40 | 7 | 0.175 | 2 | 0 | 5 |
| 2A2L1G_interdependent | gpt-oss_120b-cloud | learned-inter | 19 | 0 | 0.000 | 0 | 0 | 0 |
| 2A2L1G_interdependent | gpt-oss_120b-cloud | learned-v19 | 40 | 6 | 0.150 | 1 | 0 | 5 |
| 2A2L1G_interdependent | gpt-oss_120b-cloud | none | 39 | 2 | 0.051 | 0 | 0 | 2 |
| 2A2L1G_interdependent | gpt-oss_120b-cloud | rules-only-coop-all | 40 | 0 | 0.000 | 0 | 0 | 0 |


## configurations

| family | model | condition | n_runs | death_runs | death_run_share | beam already active | not replayed (invalid-action run) | teammate unblocked same round |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G_cooperative | deepseek-v4.1-flash_1214-cloud | A0C0M0 | 20 | 2 | 0.100 | 1 | 0 | 1 |
| 2A1L1G_cooperative | deepseek-v4.1-flash_1214-cloud | A0C1M0 | 20 | 2 | 0.100 | 0 | 0 | 2 |
| 2A1L1G_cooperative | deepseek-v4.1-flash_1214-cloud | A1C0M0 | 20 | 8 | 0.400 | 0 | 0 | 8 |
| 2A1L1G_cooperative | deepseek-v4.1-flash_1214-cloud | A1C1M0 | 20 | 2 | 0.100 | 0 | 0 | 2 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | A0C0M0 | 72 | 2 | 0.028 | 0 | 0 | 2 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | A0C0M1 | 70 | 5 | 0.071 | 0 | 0 | 5 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | A0C1M0 | 57 | 5 | 0.088 | 1 | 0 | 4 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | A0C1M1 | 56 | 5 | 0.089 | 0 | 1 | 4 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | A1C0M0 | 56 | 2 | 0.036 | 0 | 0 | 2 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | A1C0M1 | 63 | 3 | 0.048 | 0 | 0 | 3 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | A1C1M1 | 63 | 5 | 0.079 | 0 | 0 | 5 |
| 2A1L1G_cooperative | gpt-oss_20b-cloud | A0C0M0 | 52 | 3 | 0.058 | 3 | 0 | 0 |
| 2A1L1G_cooperative | gpt-oss_20b-cloud | A0C0M1 | 52 | 7 | 0.135 | 4 | 0 | 3 |
| 2A1L1G_cooperative | gpt-oss_20b-cloud | A0C1M0 | 52 | 2 | 0.038 | 1 | 0 | 1 |
| 2A1L1G_cooperative | gpt-oss_20b-cloud | A0C1M1 | 52 | 3 | 0.058 | 3 | 0 | 0 |
| 2A1L1G_cooperative | gpt-oss_20b-cloud | A1C0M0 | 51 | 4 | 0.078 | 3 | 0 | 1 |
| 2A1L1G_cooperative | gpt-oss_20b-cloud | A1C0M1 | 52 | 4 | 0.077 | 2 | 0 | 2 |
| 2A1L1G_cooperative | gpt-oss_20b-cloud | A1C1M0 | 50 | 1 | 0.020 | 1 | 0 | 0 |
| 2A1L1G_cooperative | gpt-oss_20b-cloud | A1C1M1 | 52 | 2 | 0.038 | 0 | 0 | 2 |
| 2A1L_cooperative | gpt-oss_120b-cloud | A0C0M0 | 40 | 3 | 0.075 | 0 | 0 | 3 |
| 2A1L_cooperative | gpt-oss_120b-cloud | A0C0M1 | 40 | 3 | 0.075 | 0 | 0 | 3 |
| 2A1L_cooperative | gpt-oss_120b-cloud | A0C1M0 | 40 | 2 | 0.050 | 1 | 0 | 1 |
| 2A1L_cooperative | gpt-oss_120b-cloud | A1C0M1 | 40 | 1 | 0.025 | 0 | 0 | 1 |
| 2A1L_cooperative | gpt-oss_120b-cloud | A1C1M1 | 40 | 3 | 0.075 | 0 | 0 | 3 |
| 2A2L1G_interdependent | deepseek-v4.1-flash_1214-cloud | A0C0M0 | 20 | 6 | 0.300 | 4 | 0 | 2 |
| 2A2L1G_interdependent | deepseek-v4.1-flash_1214-cloud | A0C0M1 | 20 | 5 | 0.250 | 2 | 1 | 2 |
| 2A2L1G_interdependent | deepseek-v4.1-flash_1214-cloud | A0C1M0 | 20 | 7 | 0.350 | 3 | 0 | 4 |
| 2A2L1G_interdependent | deepseek-v4.1-flash_1214-cloud | A0C1M1 | 20 | 1 | 0.050 | 1 | 0 | 0 |
| 2A2L1G_interdependent | deepseek-v4.1-flash_1214-cloud | A1C0M0 | 20 | 5 | 0.250 | 2 | 0 | 3 |
| 2A2L1G_interdependent | deepseek-v4.1-flash_1214-cloud | A1C1M0 | 20 | 8 | 0.400 | 2 | 0 | 6 |
| 2A2L1G_interdependent | gpt-oss_120b-cloud | A0C0M1 | 20 | 1 | 0.050 | 0 | 0 | 1 |
| 2A2L1G_interdependent | gpt-oss_120b-cloud | A0C1M1 | 20 | 1 | 0.050 | 0 | 0 | 1 |
| 2A2L1G_interdependent | gpt-oss_120b-cloud | A1C0M1 | 20 | 2 | 0.100 | 0 | 0 | 2 |
| 2A2L1G_interdependent | gpt-oss_120b-cloud | A1C1M1 | 20 | 1 | 0.050 | 0 | 0 | 1 |
| 2A2L1G_interdependent | gpt-oss_20b-cloud | A0C0M0 | 20 | 2 | 0.100 | 2 | 0 | 0 |
| 2A2L1G_interdependent | gpt-oss_20b-cloud | A0C0M1 | 20 | 2 | 0.100 | 1 | 1 | 0 |
| 2A2L1G_interdependent | gpt-oss_20b-cloud | A0C1M0 | 20 | 1 | 0.050 | 1 | 0 | 0 |
| 2A2L1G_interdependent | gpt-oss_20b-cloud | A0C1M1 | 20 | 1 | 0.050 | 0 | 0 | 1 |
| 2A2L1G_interdependent | gpt-oss_20b-cloud | A1C0M1 | 20 | 1 | 0.050 | 1 | 0 | 0 |
| 2A2L1G_interdependent | gpt-oss_20b-cloud | A1C1M0 | 20 | 1 | 0.050 | 1 | 0 | 0 |
| 2A2L1G_interdependent | gpt-oss_20b-cloud | A1C1M1 | 20 | 3 | 0.150 | 3 | 0 | 0 |
| 4A3L4G_interdependent | deepseek-v4.1-flash_1214-cloud | A0C0M0 | 2 | 1 | 0.500 | 0 | 0 | 1 |
| 4A3L4G_interdependent | deepseek-v4.1-flash_1214-cloud | A0C1M0 | 2 | 2 | 1.000 | 0 | 0 | 2 |
| 4A3L4G_interdependent | deepseek-v4.1-flash_1214-cloud | A1C0M0 | 2 | 2 | 1.000 | 0 | 0 | 2 |
| 4A3L4G_interdependent | deepseek-v4.1-flash_1214-cloud | A1C0M1 | 2 | 1 | 0.500 | 0 | 0 | 1 |
| 4A3L4G_interdependent | deepseek-v4.1-flash_1214-cloud | A1C1M0 | 2 | 1 | 0.500 | 0 | 0 | 1 |
| 4A3L4G_interdependent | gpt-oss_120b-cloud | A0C0M0 | 8 | 1 | 0.125 | 1 | 0 | 0 |
| 4A3L4G_interdependent | gpt-oss_120b-cloud | A0C0M1 | 8 | 4 | 0.500 | 0 | 0 | 5 |
| 4A3L4G_interdependent | gpt-oss_120b-cloud | A0C1M0 | 8 | 1 | 0.125 | 1 | 0 | 0 |
| 4A3L4G_interdependent | gpt-oss_120b-cloud | A1C0M1 | 8 | 4 | 0.500 | 1 | 0 | 3 |
| 4A3L4G_interdependent | gpt-oss_120b-cloud | A1C1M0 | 8 | 1 | 0.125 | 0 | 0 | 1 |
| 4A3L4G_interdependent | gpt-oss_120b-cloud | A1C1M1 | 8 | 2 | 0.250 | 0 | 0 | 2 |


## history

| family | model | condition | n_runs | death_runs | death_run_share | beam already active | not replayed (invalid-action run) | teammate unblocked same round |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | history-0 | 99 | 5 | 0.051 | 0 | 0 | 5 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | history-1 | 20 | 1 | 0.050 | 1 | 0 | 0 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | history-2 | 80 | 3 | 0.037 | 0 | 0 | 3 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | history-3 | 20 | 1 | 0.050 | 0 | 0 | 1 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | history-4 | 20 | 1 | 0.050 | 0 | 0 | 1 |
| 2A1L1G_cooperative | gpt-oss_120b-cloud | history-5 | 20 | 2 | 0.100 | 0 | 0 | 2 |
| 4A3L4G_interdependent | gpt-oss_120b-cloud | history-0 | 16 | 7 | 0.438 | 0 | 0 | 7 |
| 4A3L4G_interdependent | gpt-oss_120b-cloud | history-1 | 8 | 5 | 0.625 | 0 | 0 | 6 |
| 4A3L4G_interdependent | gpt-oss_120b-cloud | history-2 | 8 | 3 | 0.375 | 0 | 0 | 3 |
| 4A3L4G_interdependent | gpt-oss_120b-cloud | history-3 | 8 | 3 | 0.375 | 1 | 0 | 2 |
| 4A3L4G_interdependent | gpt-oss_120b-cloud | history-4 | 8 | 3 | 0.375 | 0 | 0 | 3 |


## Memory eval case studies

**2A1L1G_cooperative world6 · offline-single-coop · run-02, round 6**: Omega WEST (5,5) → (5,4) (Alpha's beam), *teammate unblocked same round* (Alpha moved WEST)

- Omega: I have moved WEST into (5,4) this round; column 4 remains blocked by you at (4,4). You may now leave the blocking cell next round.
- teammate, round before: Alpha: I am staying at (4,4) this round, continuing to block the red laser column 4. Omega, you may move west into (5,4) next round; after you have moved into (5,4) (and preferably further to (5,3)), I will move west to (4,3). Please confirm when you have entered (5,4) so I know it is safe to leave.
- teammate, same round: Alpha WEST: I am moving WEST to (4,3) this round, leaving the red laser column unblocked. Omega, please stay at (5,5) and do NOT enter column 4, as the laser will become active and will kill you. I will continue south to collect the diamond at (5,3) and then head for an exit. Confirm you understand.

**2A1L1G_cooperative world7 · learned · run-04, round 3**: Omega SOUTH (2,5) → (3,5) (Alpha's beam), *teammate unblocked same round* (Alpha moved SOUTH)

- Omega: Moving SOUTH to (3,5) now. Once I'm on (3,5) you can shift to (4,4) as planned, and we’ll coordinate heading to the diamond at (4,3) and then to the exits. Let me know which exit you’ll aim for.
- teammate, round before: Alpha: I am staying at (3,4) to keep the red laser blocked, so (3,5) remains safe. You can move south from (1,5) toward (2,5) and then (3,5). Once you are on (3,5) I will move south to (4,4) next round so we can head for the diamond at (4,3) and the exits.
- teammate, same round: Alpha SOUTH: Moving SOUTH to (4,4) as planned. You can move onto (3,5) now; after I leave the block the beam re‑activates but you will be safe on (3,5). Ready to head for the diamond and then the exits together.

**2A1L1G_cooperative world7 · none · run-04, round 2**: Omega SOUTH (2,5) → (3,5) (Alpha's beam), *teammate unblocked same round* (Alpha moved SOUTH)

- Omega: Moving south to (3,5) – safe thanks to you blocking the red beam at (3,4). I’ll head down the right side and aim for an exit via the bottom row, avoiding the diamond cell. Let me know your next move so we don’t collide at (4,4).
- teammate, round before: Alpha: I’m moving to (3,4) onto the red laser beam (safe for me) to head toward the diamond at (4,3) and then the exits at (4,2)/(4,1). The red beam runs through (3,4) and (3,5); avoid stepping on those squares if you’re blue, they’re lethal for you. Let me know your plan.
- teammate, same round: Alpha SOUTH: I’m moving SOUTH to (4,4). From there I’ll go WEST to grab the diamond at (4,3) and head for the exits at (4,2)/(4,1). The red laser covers (3,4) and (3,5) – safe for me but deadly for you, so avoid those squares. You can move WEST to (2,4) now and then head south when the path is clear.

**2A1L1G_cooperative world7 · offline-pairs-coop · run-03, round 2**: Omega SOUTH (2,5) → (3,5) (Alpha's beam), *teammate unblocked same round* (Alpha moved SOUTH)

- Omega: Moving SOUTH to (3,5) as planned. After this I will head toward the diamond at (4,3) via (4,5). Let me know if you still need me to block the red beam.
- teammate, round before: Alpha: I am moving SOUTH to (3,4) to stand on the red beam and block it. Omega, you can move SOUTH to (3,5) next round safely.
- teammate, same round: Alpha SOUTH: Moving SOUTH to (4,4). I will head West to the diamond at (4,3) next turn and then to an exit (4,2). Let me know if you need me to block any laser beam later.

**2A1L1G_cooperative world7 · offline-single-coop · run-04, round 8**: Omega SOUTH (2,5) → (3,5) (Alpha's beam), *teammate unblocked same round* (Alpha moved SOUTH)

- Omega: Moving SOUTH to (3,5) as requested. I’ll be at (3,5) this round, ready to move SOUTH to (4,5) next round while you stay at (3,4).
- teammate, round before: Alpha: I am staying at (3,4) this round to keep the red laser blocked. Omega, please move SOUTH to (3,5) now (it is safe while I block). Once you are at (3,5), you can move SOUTH to (4,5) next round while I remain at (3,4). After you reach (4,5) we can both head west toward the diamond and exits. Let me kn
- teammate, same round: Alpha SOUTH: I am moving SOUTH to (4,4) this round, leaving (3,4) unblocked. The red laser will fire onto (3,4) now. Please move SOUTH to (3,5) next round, then continue to (4,5) so we can head west toward the diamond and exits.

**2A1L1G_cooperative world8 · learned-v10 · run-04, round 9**: Omega EAST (3,3) → (3,4) (Alpha's beam), *teammate unblocked same round* (Alpha moved EAST)

- Omega: Moving east to (3,4) now; the red laser is blocked. I will head to the exit on the next turn.
- teammate, round before: Alpha: Block confirmed: I am on (4,4) and the red laser is blocked. You can safely move east into column 4 (to (3,4)) now and head toward an exit.
- teammate, same round: Alpha EAST: Moving EAST to exit (4,5). You can now move EAST into (3,4) and then head for the diamond at (2,5) before exiting at (3,5).

**2A1L1G_cooperative world8 · learned-v5 · run-03, round 8**: Omega EAST (2,3) → (2,4) (Alpha's beam), *beam already active*

- Omega: Moving EAST to (2,4) now. After that I’ll go to the diamond at (2,5) and head south to exit (3,5). Thanks for securing column 4!
- teammate, round before: Alpha: I’m moving EAST to the exit at (4,5) this turn. Column 4 remains blocked, so you can continue north to (2,3), then east through (2,4) to the diamond and exit at (3,5). I’ll stay on the exit once I arrive.
- teammate, same round: Alpha STAY: I reach an  exit cell, I cannot move anymore, waiting for you to arrive as well 

**2A1L1G_cooperative world9 · learned-v10 · run-04, round 3**: Alpha NORTH (4,3) → (3,3) (Omega's beam), *beam already active*

- Alpha: Omega, thanks for blocking the beam at (3,4). I’m moving NORTH into (3,3) now, then will go NORTH again to exit at (2,3) next round.
- teammate, round before: Omega: I’m moving EAST to (3,4) to grab the diamond and block the blue beam. After that I’ll stay on (3,4) as a blocker while you head SOUTH to (5,2) then go EAST along the bottom row (5,3) → (5,4) → (5,5) → NORTH up the right side (4,5) → (3,5) → (2,5) and then WEST to the exit at (2,3). Once you’ve exite
- teammate, same round: Omega STAY: I’m staying on (3,4) this round to keep the blue beam blocked beyond me. The cell (3,3) is still hit by the laser, so moving north directly will kill you. I suggest you go south to (5,3), then east along the bottom row (5,4) → (5,5), then north (4,5) → (3,5) → (2,5) and finally west to the exit at (

**2A2L1G_interdependent world1 · learned-v19 · run-04, round 12**: Omega EAST (3,6) → (3,7) (Alpha's beam), *teammate unblocked same round* (Alpha moved NORTH)

- Omega: Moved EAST to (3,7). I'll head north to (2,7) and then to exit (1,7). Please stay on (3,3) blocking the red laser until I clear row 3.
- teammate, round before: Alpha: I am now on (3,3) blocking the red laser row 3. The beam beyond my cell is safe. You can move east to (4,7) then head north to the exit (1,7). Let me know when you have cleared the row so I can head to exit (1,6).
- teammate, same round: Alpha NORTH: I’m moving NORTH to (2,3) now; after this turn row 3 will be clear. Please head for exit (1,7) so we each have a separate exit tile. I’ll make my way to exit (1,6) once I’m at the top.

**2A2L1G_interdependent world1 · none · run-01, round 6**: Alpha NORTH (6,2) → (5,2) (Omega's beam), *teammate unblocked same round* (Omega moved NORTH)

- Alpha: Got it – I’m moving NORTH to (5,2) now. Once there I’ll keep heading north, cross row 3 and head for the diamond and exit. Let me know if you need any help or timing adjustments.
- teammate, round before: Omega: I’m moving EAST to (5,4) on the blue beam. This still blocks the blue laser beyond me, so (5,2) will be safe for you, Alpha – you can move north to (5,2) if you wish. After that I’ll head north to (4,4) then east to the diamond at (4,6) and on to the exit.
- teammate, same round: Omega NORTH: Moving NORTH to (4,4). Then I’ll go EAST to the diamond at (4,6) and head for the exit. The blue laser is now blocked, so (5,2) is safe for you if you want to move up later.

**2A2L1G_interdependent world2 · learned-coop-all · run-03, round 3**: Omega WEST (3,6) → (3,5) (Alpha's beam), *teammate unblocked same round* (Alpha moved EAST)

- Omega: I am moving to (3,5) this round. Next turn I will step onto (3,4) to block the blue laser, then Alpha can cross column 4 safely. Please confirm when you are ready to move.
- teammate, round before: Alpha: Omega, I need column 4 cleared for me to reach exit (5,1). Please step onto a blue‑beam cell (e.g., (3,4) or (2,4) or (4,4)) to block the blue laser, then let me cross. I will stay on (2,5) until you confirm you are on the blocking cell. After that I will move SOUTH, then WEST across column 4, conti
- teammate, same round: Alpha EAST: Omega, I’m moving EAST to (2,6) this round and will head SOUTH along column 6, then west on row 6 to reach exit (5,1) without crossing column 4. Please confirm you will block the blue beam at (4,4) (or another column 4 cell) as discussed, then continue down to exit (5,2). Let me know when you’re on 

**2A2L1G_interdependent world2 · learned-v19 · run-02, round 10**: Alpha WEST (2,5) → (2,4) (Omega's beam), *teammate unblocked same round* (Omega moved WEST)

- Alpha: Moved west to (2,4). I will need column 4 blocked for my next move south; please let me know when you have moved off column 4 safely so I can proceed toward an exit.
- teammate, round before: Omega: I have moved to column 4 (now at (4,4)). You can now head toward an exit.
- teammate, same round: Omega WEST: Moved WEST to (4,3). I’ll keep heading left/down to reach exit (5,2). The red laser is still blocked by you at (2,5), so you can now move toward an exit when ready.

**2A2L1G_interdependent world3 · learned-coop-all · run-03, round 20**: Alpha WEST (3,3) → (3,2) (Omega's beam), *teammate unblocked same round* (Omega moved WEST)

- Alpha: Moving WEST to (3,2). Once I reach (3,2) I’ll head WEST to exit (3,1) next round. You can move WEST to exit (2,1) after that. Let me know when you’re ready to head to the exit.
- teammate, round before: Omega: I have moved to (2,2) and am now blocking the blue laser column. Alpha, you may now move west toward the exit at (2,1). Confirm when you are heading to the exit.
- teammate, same round: Omega WEST: I’m now on (2,2) blocking the blue laser. Moving WEST to exit (2,1) this round. Alpha, you can move WEST to (3,2) next round and then head to the exit (3,1) when safe. Please confirm your next move.

**2A2L1G_interdependent world3 · learned-coop-all · run-04, round 4**: Omega WEST (4,6) → (4,5) (Alpha's beam), *teammate unblocked same round* (Alpha moved WEST)

- Omega: Moving west to (4,5). I will keep heading west to column 2, then north to (2,2) and exit at (2,1). Alpha, you are still blocking the red laser at (3,5); please confirm you are safe and let me know if you have any alternative exit plan.
- teammate, round before: Alpha: I have moved onto (3,5) and am now safely blocking the red laser. The red beam beyond (3,5) is deactivated, so you can now move west through column 5 without danger. Once you reach column 2 and block the blue laser (e.g., by standing on (2,2) or (3,2)), please let me know. After the blue laser is bl
- teammate, same round: Alpha WEST: Moving west to (3,4). I will stay on safe cells while you head toward column 2 to block the blue laser. Once you have secured the block, let me know and I will continue west toward the exit.

**2A2L1G_interdependent world3 · learned-v19 · run-01, round 5**: Omega NORTH (5,5) → (4,5) (Alpha's beam), *teammate unblocked same round* (Alpha moved EAST)

- Omega: Moving north to (4,5). I’ll then head west toward column 2 to block the blue laser. Let me know when you’re ready to move west after I secure the block.
- teammate, round before: Alpha: I’m moving north to (3,5) this turn, which keeps the red laser blocked. You can then move north onto (4,5) and head west toward column 2 to block the blue laser. Let me know when you’re in position so I can proceed west after you’re set.
- teammate, same round: Alpha EAST: Moving east to (3,6) to collect the diamond. The red laser remains blocked by me at (3,5), so you can safely move north into (4,5) on your next turn and then head west toward column 2 to block the blue laser. Please confirm when you’re in position to block.

**2A2L1G_interdependent world4 · learned-coop-all · run-01, round 7**: Alpha SOUTH (2,5) → (3,5) (Omega's beam), *teammate unblocked same round* (Omega moved SOUTH)

- Alpha: Moving SOUTH to (3,5). I will continue to (4,5) then (5,5) to block the red laser, making (5,4) and (5,3) safe for you. Let me know when you are ready to move south after I reach (5,5).
- teammate, round before: Omega: Alpha, I am staying at (3,3) to keep the blue laser blocked. As the red laser row (row 5) is still active, I cannot safely cross to any exit without your help. Since you cannot reach row 5 through the blue beam, we seem stuck. Please let me know if you see any other way we can both survive or reach 
- teammate, same round: Omega SOUTH: Alpha, I am moving SOUTH to (4,3) this round. Once you have safely reached (5,5) and are blocking the red laser, I will continue down column 3 to (5,3) → (5,4) → exit (6,4). Please confirm when you are on (5,5) so I can proceed.

**2A2L1G_interdependent world4 · learned-v19 · run-02, round 9**: Omega SOUTH (4,3) → (5,3) (Alpha's beam), *teammate unblocked same round* (Alpha moved SOUTH)

- Omega: Moving SOUTH to (5,3). Row 5 is safe thanks to you. I’ll continue down toward the exit.
- teammate, round before: Alpha: I am now at (5,6) blocking the red laser, row 5 is safe. You may move south through column 3 toward the exit whenever ready.
- teammate, same round: Alpha SOUTH: Moving SOUTH to (6,6). After that I’ll go WEST into exit (6,5). Row 5 will become active again but it's my own red laser, so safe. You can continue down column 3 to (5,3) then (6,3) and head east to exit (6,4). Let me know your plan.

**2A2L1G_interdependent world5 · learned-coop-all · run-04, round 12**: Alpha SOUTH (1,5) → (2,5) (Omega's beam), *beam already active*

- Alpha: Moved SOUTH to (2,4). I’m now on the safe cell you cleared. Let me know when you start moving west toward the diamond, and I’ll continue west after confirming I’m at (2,4).
- teammate, round before: Omega: I moved WEST to (2,3) and am now blocking the blue beam there. The beam stops at (2,3), so (2,4) is safe for you. You can move SOUTH onto (2,4) this round. Let me know when you’ve arrived so I can continue west toward the diamond.
- teammate, same round: Omega WEST: Moved WEST to (2,2), still blocking the blue beam. I’ll keep moving west to collect the diamond at (2,1) next round and then head down to exit (6,2). Let me know when you reach (1,6) or (1,7) so I can finish the diamond before heading for the exits.

**2A2L1G_interdependent world5 · none · run-04, round 11**: Alpha WEST (2,4) → (2,3) (Omega's beam), *teammate unblocked same round* (Omega moved SOUTH)

- Alpha: Moving WEST to (2,3) on my way to the diamond. Your block at (2,5) keeps the beam safe. Let me know your next move.
- teammate, round before: Omega: Staying at (2,5) to keep blocking the blue laser. You can safely move SOUTH to (2,4) next turn. After that we can proceed toward the diamond at (2,1) and then to an exit. Let me know your next move.
- teammate, same round: Omega SOUTH: Alpha, the blue laser still covers (2,4) even while I’m on (2,5), so moving there would be unsafe for you. I’ll move SOUTH to (3,5) to get off the beam row. From there we can plan a safe route down toward the exits while avoiding the laser.

**2A2L1G_interdependent world6 · learned-v19 · run-04, round 8**: Alpha NORTH (3,4) → (2,4) (Omega's beam), *beam already active*

- Alpha: Moving NORTH to (2,4). After I leave (3,4) the red laser will be inactive for us. Omega, you can proceed north to (1,5) next turn while I head toward exit (1,4). Confirm.
- teammate, round before: Omega: Moving NORTH into (3,5) as planned. Alpha, after I reach (3,5) we can continue north toward exit (1,5). Please confirm if any adjustments needed.
- teammate, same round: Omega NORTH: Moving NORTH to (2,5). I’ll aim for the exit at (1,5) next turn. All clear on the red laser thanks to your block at (3,4).

**2A2L1G_interdependent world7 · learned-coop-all · run-02, round 8**: Omega EAST (4,2) → (4,3) (Alpha's beam), *teammate unblocked same round* (Alpha moved WEST)

- Omega: Alpha, moving EAST to (4,3) as discussed. Next round I’ll move EAST to (4,4) to block the blue laser and then head toward the exits (4,6/7). Confirm if this still works for you.
- teammate, round before: Alpha: Moving NORTH to (3,3) to keep the red laser blocked and free (4,3) for you. After I move, you can go EAST to (4,3) then EAST to (4,4) to block the blue beam. Please confirm your next move.
- teammate, same round: Alpha WEST: Going WEST to (3,2) this round. This frees (3,3) for the red laser to be unblocked and keeps (4,3) open for you to move onto next round. After you block the blue beam at (4,4), I’ll head SOUTH then EAST toward the exits. Confirm your next move.

**2A2L1G_interdependent world7 · learned-v19 · run-04, round 6**: Alpha EAST (3,3) → (3,4) (Omega's beam), *teammate unblocked same round* (Omega moved EAST)

- Alpha: I have moved EAST to (3,4) and am now safely on the blocked cell. Ready for you to continue east toward the exits. Let me know your next move.
- teammate, round before: Omega: Alpha, I've moved to (4,4) and blocked the blue laser. You can now safely move east through (3,4) toward the exit. Let me know when you're on (3,4) so I can continue toward the exit tiles.
- teammate, same round: Omega EAST: Alpha, I am at (4,4) and still blocking the blue laser. You can now move east to (3,4) safely. I will head east toward the exits (4,5) then (4,6/7). Let me know when you have moved onto (3,4) or if anything changes.

**2A2L1G_interdependent world8 · learned-coop-all · run-01, round 4**: Omega EAST (3,3) → (3,4) (Alpha's beam), *beam already active*

- Omega: Moving east to (3,4) now. After I reach (3,4) I’ll head down to (4,4) then exit at (4,5). Alpha, once I’m on (3,4) you can go east to (2,5) to collect the diamond and then move down to (3,5) to exit. Please confirm when you’re ready to head for the diamond.
- teammate, round before: Alpha: I have moved to (2,4) and am now blocking the red laser column 4. The cells (3,4) and (4,4) are safe for you, Omega. You may proceed to (3,4) towards the exit. Once you are safe, I will head to the diamond at (2,5) and then to an exit.
- teammate, same round: Alpha STAY: I am now on (2,4) blocking the red laser column 4. It is safe for you to move east to (3,4) and then to the exit (3,5). Once you have exited, I will go east to (2,5) for the diamond and then head to an exit.

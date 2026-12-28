# Session: the buzz wire game, its first trainings, and arm B's delay

**Date:** 2026-12-28 (started on 2026-12-27)
**Session ID:** dd1ed374-fd7a-4520-b043-21d24805d335
**Agent:** Claude Code (claude-opus-5-6), VS Code extension
**Starting commit:** a87871b Build a corrected myCobot 280 M5 URDF for simulation, with build and check scripts (D-013)
**Ending commit:** uncommitted: see Commit section

## Starting state and objective

- `/catchup` on 2026-12-27, on a clean `main` at `a87871b`. Next task at that point: the user's import of the corrected URDF into Isaac Lab.
- Objective as it developed: decide the task, build it in simulation, train and score it, and measure what the real arm does differently.

## Work completed

1. The user imported the URDF. The agent checked the USD, and wrote a joint range test that the user ran.
2. Brainstorm: the user found pointing around a box not exciting enough and chose a buzz wire game with a curved, 3D-printed track (D-014).
3. The Arduino touch counter was written, and tested by the user with loose wires and a buzzer.
4. Track design and a fixed-plan test: the simulated arm followed the track both ways without a touch (run by the user).
5. Our own Isaac Lab tasks: a warm-up (bring the ring to a point) and the game with 800 random tracks (600 training, 100 validation, 100 test).
   Smoke tests EXP-008 and EXP-009, then the first full training, EXP-010, all run by the user and scored on the validation tracks.
6. All project code got plain-language documentation, at the user's request.
7. Simulated real-arm errors, and the experiment D-015: does practising with them reduce touches?
8. Four problems found and fixed on the way to EXP-015 (see Bugs).
9. EXP-012 to EXP-015. The user scored EXP-014 and EXP-015 with and without errors.
10. Two tests of arm B's delay, written by the agent and run by the user at the arm.
11. `/wrap`.

## Files changed

New:

- `sim/arm_model.py`, `buzz_track.py`, `route_check.py`: the arm's geometry, the track's design, a collision check of a route
- `sim/joint_range_test.py`, `follow_track_test.py`: simulator tests without a policy
- `sim/make_goals.py`, `make_tracks.py`: make the practice goals and tracks (`ring_goals.npz` and `random_tracks.npz` are ignored by Git)
- `sim/ring_task/`: `__init__.py`, `agent_cfg.py`, `arm_errors.py`, `env_cfg.py`, `parts.py`, `track_cfg.py`, `track_parts.py`
- `sim/check_ring_task.py`, `check_track_game.py`: checks without physics; `sim/score_track_game.py`: scores policies
- `hardware/buzz_wire/buzz_wire.ino`: touch counter
- `hardware/mycobot/read_speed_test.py`, `delay_test.py`, and `measurements/delay_test_2026-12-28_00-42-20.csv`
- this log

Changed:

- `assets/mycobot_280_m5/build_urdf.py`, `check_urdf.py`, `hardware/mycobot/mount_reach_test.py`, `nudge_j6.py`, `read_arm_state.py`:
  documentation only
- `PROJECT_STATUS.md`, `TODO.md`, `README.md`, `CLAUDE.md`, `PROJECT_BACKGROUND.md`, `DECISIONS.md`, `cad/README.md`,
  `assets/mycobot_280_m5/README.md`, `docs/training_protocol.md`, `docs/environment_setup.md`, `docs/experiment_log.md`
- `docs/sessions/SESSION_LOG.md`, and `docs/sessions/2026-12-26-mycobot-urdf.md` (**Ending commit** backfilled, the only change)

Not the agent's: four `WhatsApp Image 2026-12-27 at 17.58.04*.jpeg` files in the repository root are the user's. They were left alone.

## Code and configuration changes

All of `sim/` is new. Changes made between runs:

- **After EXP-009:** points for reaching an end 3 to 1, and a new `too_fast` penalty, because rushing would have paid (calculated).
- **After EXP-010:** joint speeds come from the last two readings instead of the simulator; `too_fast` and `not_square` −0.5 to −2.0; simulated
  errors added.
- **After EXP-012:** those two penalties start at −0.5 and move to −2.0 between iterations 150 and 300 (`StricterCfg`).
- **After EXP-014:** with errors, a try begins from the ordered angles instead of the reported ones; perfect arms no longer rewrite their motor
  strength at a restart.
- **After EXP-015:** only the labels in the scoring program's table.

## Training and evaluation commands executed

From `C:\dev\IsaacLab`, with `PYTHONPATH` set to this repo's `sim` folder. The exact commands are in the entries EXP-008 to EXP-015 of
[experiment_log.md](../experiment_log.md).

- **By the user:** EXP-008 to EXP-012, EXP-015, all scoring runs, `play`, the URDF import, the joint range test and the track-following test.
- **By the agent, with the user's permission for those runs:** EXP-013, EXP-014, and short physics runs to find the cause of EXP-011's crash.
- The user later said they will do the short tests themselves.

At the arm, by the user, from the repository root:

- `C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\read_speed_test.py COM5` (once)
- `C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\delay_test.py COM5` (twice; the program was improved in between)

## Tests, training runs and outcomes

- **Trained:** EXP-008 and EXP-009 (smoke tests), EXP-010, EXP-012 (did not learn the game well), EXP-013, EXP-014, EXP-015. **Failed:** EXP-011.
- **Evaluated in simulation, validation tracks:**
  - EXP-010: 100% clean tries on a perfect arm, for four checkpoints.
  - EXP-014 (practised on a perfect arm): 98.0% on a perfect arm, 61.3% on arms with errors.
  - EXP-015 (practised with errors): 100% and 99.8%.
- **Which error matters** (no physics, one error at a time): almost only the delay.
- **Real arm B, joint 6:** answers in 13.0 ms; 140 to 225 ms from an order to visible movement (median 146 ms); stops 0.59 to 0.62° short;
  one silence of 3.0 s. No policy ran on the arm.
- **Checks at the wrap:** `check_ring_task.py` 16 checks and `check_track_game.py` 44 checks, 0 failures (CPU, no physics steps). `py_compile` on all
  Python files in `sim/`, `sim/ring_task/`, `assets/mycobot_280_m5/` and `hardware/mycobot/`: passed. The five older scripts were compared
  with `a87871b`: same code, only documentation changed. `git_sync.sh --check-only`: `up-to-date`. `check_docs.sh` and `audit_project.sh`:
  0 failures; the audit's 4 warnings are the user's photos.
- **Not run:** a smoke test at the wrap (the user runs those; the task code has not changed since EXP-015 and its scoring), the test tracks, a
  policy on the real arm, the touch counter with a real ring, the mount test in the mount's new place.

## Checkpoints and artifacts

Outside Git, in `C:\dev\IsaacLab\logs\rsl_rl\`:

- `mycobot_ring_reach\2026-12-27_20-29-06_smoke`
- `mycobot_buzz_wire\`: `2026-12-27_20-45-31_smoke`, `2026-12-27_20-51-18_exp010_full`, `2026-12-27_22-21-21_exp011_perfect` (no checkpoint),
  `2026-12-27_22-38-28_exp012_perfect`, `2026-12-27_23-10-18_exp013_gentle`, `2026-12-27_23-17-13_exp014_stricter`,
  `2026-12-27_23-56-36_exp015_errors_short`

The imported robot is at `C:\dev\mycobot-usd`. The delay readings are in the repository (149 KB).

## Bugs, failed approaches and troubleshooting

- **Scoring crashed** (`The size of tensor a (4) must match the size of tensor b (1000)`): the errors of all arms were used when only some restarted.
  Fixed, with a check for a partial restart.
- **Good policies scored 0%:** the meaning of the joint speeds had changed, so the policies from EXP-010 got numbers about 8 times larger than in
  training. The scoring program now refuses them. The score files of `model_200` and `model_1499` were overwritten with these invalid zeros;
  the valid numbers are in EXP-010's entry. The agent's first test of this was itself wrong and was withdrawn.
- **EXP-011 stopped with NaN:** the training command switches on TF32, and `quat_from_matrix` returns NaN for slightly inexact rotations. Fixed with
  quaternions. Rewriting the motor strength was suspected first, and ruled out by a test.
- **EXP-012 hardly learned:** strict penalties from the start made ending a try cheaper than playing. Fixed by raising them gradually.
- **A jump at the start of a try with errors,** up to 8.6 mm: the motor's miss counted twice. Fixed.
- **The first delay test gave late times:** a question sent right after an order often gets no answer, and `pymycobot` waits about 215 ms before
  asking again. The second version works the start out from the curve and saves every reading.
- **A wrong idea:** that the arm refreshes its angles in steps. The saved readings show new angles every 13 ms.
- `joint_range_test.py` first failed with "No articulations matching pattern": with Newton, the scene must be declared in a scene config.

## Decisions

- D-014 (Accepted): the buzz wire game. It supersedes D-012. The sizes are Tentative.
- D-015 (Accepted): the experiment, training with against without real-arm errors.
- D-013: Accepted, because the model imported and moved.
- D-010: follow-up, the mount's new place on the table.

## Unresolved issues and blockers

- The simulated delay (0 to 67 ms) is shorter than arm B's. The 99.8% result does not hold for the real arm.
- How arm B follows 30 orders a second is unknown, and so is the cause of the 3.0 s silence.
- EXP-014 touches on validation tracks 7 and 24 in every try. The ring is not kept square. One seed per policy.
- The mount has not been tested in its new place, and the 55 mm from the table edge to the arm's centre is not measured.
- All open items are in [PROJECT_STATUS.md](../../PROJECT_STATUS.md) section 11.

## Remaining tasks

See [TODO.md](../../TODO.md) P3 and P0-hardware.

## Recommended first task for the next agent

Write "test 3" and walk the user through it at arm B: joint 6 follows a slow, small wave with 30 orders a second. Done when the lag, the share
of lost questions and the command are in environment_setup.md section 9, and the readings are in `hardware/mycobot/measurements/` (TODO P3).

## Commit

Uncommitted when this log was written, and nothing was staged. The files for the user's manual commit are listed under "Files changed", without
the user's four photos. Suggested message:

`Build, train and score a buzz wire game for the myCobot (EXP-008 to EXP-015, D-014, D-015) and measure arm B's delay`

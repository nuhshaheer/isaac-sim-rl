# Session: the first real buzz wire games

**Date:** 2026-12-30
**Session ID:** 00531b62-e26c-4360-89bb-025b035b04a8
**Agent:** Claude Code (claude-opus-5-6), VS Code extension
**Starting commit:** e7c921f Tighten the leg slot and rod channel after the fit test, and make the final print plates (D-019)
**Ending commit:** `f6229df`, plus a follow-up on the commit numbers, uncommitted at the time of writing (see Commit section)

## Starting state and objective

- `/catchup` on `main` at `e7c921f`, up to date with GitHub. EXP-022's policy had moved arm B twice in the air. The user had printed the rings, the legs and the Hard track.
- Objective: let the policy play the real game, with the printed ring and tracks and the touch counter. The user was at the arm and ran everything; the agent explained the steps and changed the program.

## Work completed

1. **Height check.** The user had printed the legs before the ruler test. With the arm at the start of Easy (`play_policy.py`, then back upright) they measured 186.7 mm from the table to the
   end plate's underside; our model says 187.4 to 188.1 mm. The legs are right.
2. **Table width.** The user had already given the longer side (762 mm). `TABLE_HALF_W` went from 190.5 to 381 mm, which also lets Brutal through.
3. **Wiring.** The user fitted the new bottom half, taped the ring and the rods in copper, and wired them to the Arduino. The touch test worked. They made the buzzer quieter by changing its pitch.
4. **Practice.** A lap on Hard at a quarter of the speed without the ring (62.3 s), then full speed. The rod was first in the posts with its ends swapped; the user turned it round.
5. **`--stay`.** At the user's wish the program can go straight to the start of the track and play lap after lap there, without going upright.
6. **Hard, first games (EXP-025).** Six laps, 4 to 7 touches in each of the four counts. The user said from the start that the ring was oriented wrong. A camera fit to a video showed it about 45 degrees turned
   about its own stick. The end plate's holes only allow quarter turns.
7. **Correction (EXP-026).** Joint 6 now turns 45 degrees further. Seven laps on Hard, no beeps.
8. **Extra hard (EXP-027).** Seven laps, no beeps. After the first one the user tested the buzzer by hand: it beeped, so the lap was clean.
9. **Brutal (EXP-028, EXP-029).** Three laps with one long touch near each start, and about five more while the arm moved back. The first came from the planned start pose, the others from the agent's
   too loose rule for moving back. After both were fixed: eight laps, no beeps.
10. **`/wrap`.** The user committed and pushed the result as `0531138`.
11. **Full update of the current state**, at the user's request ("This project was a big sucess"). The README and the top of PROJECT_STATUS now lead with the result and compare it with the original brief.
    PROJECT_STATUS section 11 has open and solved problems in separate tables; the text of the rows was not changed.
12. **Claude taken out of the commit messages**, at the user's request (D-021). The last 8 commits were rewritten on this computer after a backup; the user pushes them with one force push. The commit numbers in the
    documents, older session logs included, were updated. The agent's notes said that the GitHub repository is private; it is public, and the notes now say so.

## Files changed

- `hardware/mycobot/play_policy.py` (agent): `--stay`, the joint 6 correction, the choice of the start pose, new texts for playing with a rod
- `hardware/mycobot/pretend_arm.py` (agent): can start in a given pose, for rehearsing `--stay`
- `hardware/mycobot/mount_reach_test.py` (agent): the table's real width; turns 45 degrees to the right too
- `hardware/buzz_wire/buzz_wire.ino` (**the user's own edit**, after a tip from the agent): `BUZZ_HZ` 4000 to 1000
- `hardware/mycobot/measurements/play_policy_2026-12-30_*.csv`: 41 recordings, made by the user's runs
- Documents: `PROJECT_STATUS.md`, `TODO.md`, `DECISIONS.md` (D-018, D-019, new D-020), `docs/experiment_log.md` (EXP-025 to EXP-029), `docs/training_protocol.md` (sections 12 and 17),
  `docs/environment_setup.md` (section 9), `PROJECT_BACKGROUND.md` (two lessons), `cad/README.md`, `CLAUDE.md`, `README.md`, this log, the index, and the Ending commit of the 2026-12-29 log

## Code and configuration changes

- `play_policy.py`, new constants: `RING_TURN_DEG = 45`, `STAY_MM = 30`, `STAY_SPACE_MM = 4`, `STAY_SWING_DEG = 45`
  - `turned()` adds the 45 degrees to joint 6's frame, the planned poses, the normal pose and the limits, so all angles in the program are the ones the real arm reports
  - `choose_start()` plays two laps in the program's own sums, and begins in the pose in which a lap ends if the planned one leaves a 30 mm ring less than 4 mm. It does so for Extra hard and Brutal
  - `back_to_start()` and `play_laps()` for `--stay`; `get_upright()` ignores joint 6 when it decides whether the arm is near the track
- `mount_reach_test.py`: `SWING` (45, −25) to (45, −45), `TABLE_HALF_W` 190.5 to 381
- `buzz_wire.ino`: `BUZZ_HZ` 4000 to 1000
- No change to the tasks, rewards, training settings or the policy

## Training and evaluation commands executed

No training. On the real arm, run by the user from the repository's main folder (speeds and tracks per run are in the experiment log):

- `C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\play_policy.py`, with `full`, `full --stay` and `--home`: EXP-025 to EXP-029
- `sim/pack_policy.py <EXP-022 model_999.pt> --show <track>`, with Isaac Lab's Python: `hardware/mycobot/policy_pack.npz` now holds Brutal

## Tests, training runs and outcomes

- **Policy evaluated on the real arm** (30 mm ring, full speed): Hard 4 to 7 touches a lap before the correction, none heard in 7 laps after it; Extra hard none heard in 7 laps; Brutal one long touch per lap in 3 laps,
  none heard in 8 laps after the change of start pose. "None heard" is by the user's ears; two of these laps were filmed, and their sound has no buzz
- **Correction checked by calculation:** on 1885 recorded readings the policy decides the same with and without it (differences up to 1e-14)
- **Rehearsals with the pretend arm** of the final program: normal mode and `--stay` from several poses, half and full speed, Extra hard and Brutal: all completed. The stuck joint, the refusal when folded and typing `q` were
  tested with earlier versions of this session's code, not with the final one
- **3D shape checks** (scratch scripts): 150 ways from the five tracks and from upright to the planned start poses, and 60 ways to the new ones: no hits
- **`/wrap`:** `py_compile` of the three changed Python files: OK. `mount_reach_test.py --plan`: `PLAN OK`. `audit_project.sh` and `check_docs.sh`: 0 failures, 0 warnings
- **Not run:** `sim/check_policy_brain.py` (`policy_brain.py` was not changed), `sim/check_ring_task.py`, `sim/check_track_game.py` and a training smoke test (nothing in `sim/` was changed), `cad/track/check_stand.py` (no part was changed)

## Checkpoints and artifacts

- No new checkpoints. The policy is `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-28_20-56-53_ring20mm_smooth\model_999.pt` (EXP-022), outside Git
- 41 recordings in `hardware/mycobot/measurements/` (1.5 MB together), to be committed
- The user's photos and videos are not in the repository

## Bugs, failed approaches and troubleshooting

- **The ring sat 45 degrees turned.** The agent's first instructions for mounting it were wrong, and the user's doubt was right. The policy's sums could not show it: by the arm's readings the ring was 1.2 mm from the middle
- **The agent had not said how to tell a rod's ends apart**, so Hard went in turned over once
- **`--stay` refused to work** when the ring stood at a slant near the rod. The agent then loosened its rule too far ("never tighter than now"). On Brutal that let the arm swing back by up to 84 degrees with the rod in:
  about five touches after each lap. Now at most 45 degrees per joint
- **A rule to "play on from here"** instead of moving back made the policy lose its way on Extra hard (28 mm off). Found in a rehearsal and removed
- **First clearance numbers for the legs were wrong** (their files were loaded without being put in their place). Corrected: at least 12.0 mm on Extra hard and 10.2 mm on Brutal for the 30 mm ring
- The rehearsal had predicted the touch at Brutal's start, at the same place

## Decisions

- **D-020** (new, Accepted): the ring's 45 degree turn is corrected in software, and the program chooses the start pose
- **D-019**: Tentative to Accepted, because the printed parts work
- **D-018**: extended, now also with a real ring and track

## Unresolved issues and blockers

- Why the end plate is 45 degrees off is not known. The correction depends on the holes in which the ring sits, and they are not marked yet
- `play_policy.py` does not read the touch counter. Most laps were judged by ear, and few counts were written down
- The output of the repeated mount test was not seen. The printed ring's size and mass are not measured
- Little room on Extra hard: as little as 0.3 mm for a 30 mm ring by the arm's readings
- Not a blocker for the game: the 10 mm height difference between firmware and model when upright

## Remaining tasks

- From this session: mark the ring's position; play Easy and Medium; the 40 mm ring (TODO P0-hardware, P3)
- Next stage: the experiment D-015 (TODO P3 and P4)

## Recommended first task for the next agent

Finish the design of the experiment D-015 with the user: which track and ring, how many laps per policy, a pass mark and a stopping rule, now that touches can be counted on the real arm. **Done when:** a design section
exists in `docs/experiment_log.md`, and D-015 points to it. Useful alongside: let `play_policy.py` read the touch counter.

## Commit

The main work is `0531138` and `f6229df`, committed by the user, and pushed under their old numbers `915547e` and `c3a25a7`. The follow-up (point 12) is uncommitted at the time of writing. Suggested message:
"Update commit numbers after removing the co-author lines, and keep them out from now on (D-021)".

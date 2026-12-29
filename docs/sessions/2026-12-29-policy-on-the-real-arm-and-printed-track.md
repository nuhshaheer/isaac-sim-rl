# Session: a policy on the real arm, smaller rings, and the printed track

**Date:** 2026-12-29 (started on 2026-12-28)
**Session ID:** 835b055d-3130-45e9-ad99-0f8c8ddda59d
**Agent:** Claude Code (claude-opus-5-6), VS Code extension
**Starting commit:** 026154d Build, train and score a buzz wire game for the myCobot (EXP-008 to EXP-015, D-014, D-015) and measure arm B's delay
**Ending commit:** `ddeb060`, plus a follow-up on the fit of the printed parts, uncommitted at the time of writing (see Commit section). Commits on the way: `f740577`, `c9639ba` and `476504a`

## Starting state and objective

- `/catchup` on 2026-12-28, on `main` at `026154d`. The policies of EXP-014 and EXP-015 had practised with a delay that was too short for arm B.
- Objective as it developed: find a pace that arm B can follow, train for it, find out how small the ring can be, run a policy on the real arm, and
  design the ring and the track for printing.

## Work completed

1. **Pace of the real arm.** `stream_test.py` was written; the user ran it at 30, then 10 to 24 orders a second. 20 a second loses nothing (D-016). A test
   with faster waves followed: joint 6 keeps up with 47 degrees a second.
2. **EXP-016:** the game at 20 decisions a second, with the measured delay. Trained and scored by the user.
3. **Ring size as a setting** (the user's idea), then EXP-017 to EXP-020 with holes of 40, 30, 20 and 10 mm. The two middle ones shook on perfect arms.
4. **Against the shaking** (D-017): practise on tight arms too, and make shaking expensive. EXP-021 (30 mm) and EXP-022 (20 mm). EXP-022 also played with a 30 and
   a 40 mm ring.
5. **Program for the real arm** (D-018): `pack_policy.py`, `policy_brain.py`, `play_policy.py`, a pretend arm for rehearsals and `check_policy_brain.py`.
6. **First policy on arm B** (EXP-023), at full speed in the air. An earlier start had stopped with error 19; see Bugs.
7. **Five tracks to print** (`show_tracks.py`): Easy, Medium, Hard, Extra hard and Brutal. The design was discussed with an artifact, "Buzz wire track design"
   (private to the user, https://claude.ai/artifact/XVHG4Gifvz26YupT592vKK).
8. **CAD in SolidCraft** (D-019): a new bottom half with slots (the user's idea), two legs with posts, five rods, the ring on its stick, and four fit-test pieces.
9. **Bambu Studio project** with nine plates for the user's P1S.
10. **The Extra hard track on arm B** (EXP-024), at full speed in the air.
11. The user started printing plate 1, the fit tests. `/wrap`, and commit `ddeb060`.
12. **After the wrap:** the user tried the fit tests (three photos) and asked for a tighter rod end and a slightly tighter leg end. The slot for the leg went from 18.4 to 18.2 mm and the
    rod channel from 8.6 to 8.4 mm. In the first photo the rod end was rolled a quarter turn, which caused most of its play.
13. The user decided not to test the new sizes. The print project now has eight plates, without the fit tests, and the user started printing plate 1, the bottom half.

## Files changed

In `f740577`, `c9639ba` and `476504a`: `hardware/mycobot/stream_test.py` and five of its recordings, `sim/ring_task/`, `sim/score_track_game.py`,
`sim/check_track_game.py`, `sim/buzz_track.py`, `sim/ring_task/track_env.py` (new), and the notes.

After `476504a`, new:

- `hardware/mycobot/play_policy.py`, `policy_brain.py`, `pretend_arm.py`; two recordings `measurements/play_policy_2026-12-28_22-52-19.csv` and
  `play_policy_2026-12-29_00-16-10.csv`
- `sim/pack_policy.py`, `check_policy_brain.py`, `show_tracks.py`
- `cad/ring/`: `ring-and-stick.sc`, `ring-40mm.stl`, `ring-30mm.stl`
- `cad/track/`: `buzz-wire-stand.sc`, `build_rods.py`, `check_stand.py`, `buzz-wire_P1S.3mf` and 12 STL files
- this log

After `476504a`, changed: `CLAUDE.md`, `README.md`, `DECISIONS.md`, `PROJECT_STATUS.md`, `PROJECT_BACKGROUND.md`, `TODO.md`, `cad/README.md`, `docs/environment_setup.md`,
`docs/experiment_log.md`, `docs/training_protocol.md`, `docs/sessions/SESSION_LOG.md`, and `docs/sessions/2026-12-28-buzz-wire-game-and-arm-delay.md`
(**Ending commit** backfilled, the only change).

Not the agent's: the user's four `WhatsApp Image 2026-12-27 at 17.58.04*.jpeg` files. After the first `/wrap` the agent moved them, unchanged and at the user's request, from the
repository root to `hardware/mycobot/photos/` (ignored by Git). They hold no location or other EXIF data.

## Code and configuration changes

- **After the stream tests (D-016):** 30 to 20 decisions a second (`decimation` 4 to 6); simulated delay 0 to 2 decisions of 33 ms, now 1 to 3 of 50 ms; joints stop
  0.5 to 0.9 degrees short. The weights of the one-off points changed from 30 and −150 to 20 and −100, for the same points.
- **After EXP-016:** `commands.track.ring_hole_mm` sets the ring's hole.
- **After EXP-020 (D-017):** `tight_arms = 0.25`; the jerky penalty rises from −0.01 to −0.2 between iterations 150 and 300; the scoring table has a `shaky` column.
- **After EXP-022:** nothing in the training code.

## Training and evaluation commands executed

All by the user. The exact commands are in the entries EXP-016 to EXP-024 of [experiment_log.md](../experiment_log.md).

- Training and scoring, from `C:\dev\IsaacLab`: EXP-016 to EXP-022.
- At the arm, from the repository root, with `C:\dev\mycobot-venv\Scripts\python.exe -I`: `hardware\mycobot\stream_test.py` (five recordings), and
  `hardware\mycobot\play_policy.py full` (EXP-023, EXP-024, and the start that stopped with error 19).

## Tests, training runs and outcomes

- **Trained and evaluated in simulation** (100 validation tracks, 1000 tries each; clean tries on arms with errors / on perfect arms):

  | Run | Ring's hole | With errors | Perfect arm |
  |---|---|---|---|
  | EXP-016 | 50 mm | 99.8% | 100% |
  | EXP-017 | 40 mm | 99.9% | 100% |
  | EXP-018 | 30 mm | 94.0% | 74.0% |
  | EXP-019 | 20 mm | 87.0% | 0.0% |
  | EXP-020 | 10 mm | 0.0% | 0.0% |
  | EXP-021 | 30 mm | 95.6% | 98.0% |
  | EXP-022 | 20 mm | 84.0% | 100% |
  | EXP-022, playing with a 30 or 40 mm ring | 30, 40 mm | 100% | not scored |

- **Real arm, in the air, no ring and no track, one try each, by the arm's own readings:**

  | Run | Track | Time | Ring's middle off the track (median / worst) | Space left, 40 mm ring | 30 mm ring |
  |---|---|---|---|---|---|
  | EXP-023 | 385 mm design | 16.6 s | 1.3 / 3.6 mm | 11.0 mm | 7.2 mm |
  | EXP-024 | Extra hard, 425 mm | 19.4 s | 1.8 / 5.6 mm | 3.8 mm | 0.5 mm |

- **Rehearsed only** (pretend arm, full speed): Easy, Medium, Hard and Extra hard went there and back. Brutal is refused by the program's table limit.
- **CAD, by calculation only:** no overlaps in SolidCraft; `check_stand.py`: everything fits on all five tracks, at least 8.1 mm between ring and stand (7.9 mm after the
  channel was made tighter). All plates slice without warnings, and the shapes in the project are identical to the STL files.
- **Checks at the wrap** (Isaac Lab's Python, CPU, no physics steps): `check_ring_task.py` 16 checks, `check_track_game.py` 69, `check_policy_brain.py` with EXP-022's
  `model_999.pt` 5, all without a failure. `check_stand.py`: "Everything fits." All 34 Python files in `sim/`, `assets/`, `hardware/mycobot/` and `cad/track/` compile.
  `git_sync.sh --check-only`: `up-to-date`. `check_docs.sh` and `audit_project.sh`: 0 failures. The audit's 4 warnings were the user's photos, which were moved afterwards.
- **Not run:** a smoke test at the wrap (the training code has not changed since EXP-021 and EXP-022 ran on it), the 100 test tracks, anything with a real ring or track,
  the mount test in the mount's new place, and any strength test of the printed parts.

## Checkpoints and artifacts

Outside Git, in `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\`, each with its `score_validation_*.json` files:

- `2026-12-28_17-43-27_exp016_errors_20hz`, `2026-12-28_18-34-20_ring40mm`, `2026-12-28_18-41-17_ring30mm`, `2026-12-28_18-50-31_ring20mm`,
  `2026-12-28_19-03-39_ring10mm` (400 iterations each)
- `2026-12-28_20-38-21_ring30mm_smooth`, `2026-12-28_20-56-53_ring20mm_smooth` (1000 iterations each). **`model_999.pt` in the last one (EXP-022) is the policy for the real arm.**
- `hardware/mycobot/policy_pack.npz` (ignored by Git) holds EXP-022 with the Extra hard track. `pack_policy.py` makes it again in seconds.

## Bugs, failed approaches and troubleshooting

- **30 orders a second were too many for arm B:** 41 to 43% of the orders got no receipt. Fixed with D-016.
- **The 30 and 20 mm policies shook,** and the scores on arms with errors hid it, because joints that stay behind swallow small movements. The exam on perfect arms showed
  it. Fixed with D-017.
- **A 10 mm ring did not learn at all** (EXP-020): every try ended in a touch.
- **Error 19 on arm B:** the first start of `play_policy.py` stopped while the arm was unfolding. In the model the folded end plate touches the upper arm in that pose, so the arm
  probably refused to turn joint 2. The program now opens joint 4 first; that worked on 2026-12-29.
- **A track called Impossible** was dropped: 0 of 2000 tries were clean. Brutal replaced it (38 of 200 with a 40 mm ring).
- **Posts on a one-piece bottom half** would not have fitted the 256 mm bed. The user's slots solved it.
- **The ring passed only 6.2 mm from a rod holder** on Brutal. The holder was moved back; it is 8.1 mm now.
- **Bambu Studio printed tall supports into the ring's pin holes.** A brace in the CAD and a marked box for the supports fixed that. The box first had no effect: from the command
  line, Bambu Studio stores the support setting with the part, and it only counts on the whole object.
- **A commit command was run in the wrong folder** (`C:\dev\IsaacLab`) and its push was refused by GitHub. No harm: that checkout is still at `0e073af84`.

## Decisions

- D-016 (Accepted): 20 decisions a second.
- D-017 (Accepted): practise on tight arms too, and make shaking expensive.
- D-018 (Accepted): how a policy runs on the real arm.
- D-019 (Tentative): the printed track, with legs that slide into the mount and five rods that lift out.
- The user retired arm A for good.

## Unresolved issues and blockers

- **The legs must not be printed before the ruler test.** Our model and the firmware disagree by about 10 mm on the end plate's height.
- Brutal needs the length of the table's longer side.
- On Extra hard only 3.8 mm were left for a 40 mm ring, by the arm's own readings. A track a few millimetres out of place could cause touches.
- `play_policy.py` cannot stop at a touch yet, and `mount_reach_test.py` still unfolds joint 2 first.
- The size of the real arm's reading offset and of the track's misplacement are guesses. The strength of the posts is not checked.

## Remaining tasks

See [TODO.md](../../TODO.md) P0-hardware and P3.

## Recommended first task for the next agent

Ask how the new bottom half fits the mount's old top half, and for the two measurements: table to the middle of the end plate with the arm
upright, and the length of the table's longer side. Change the sizes if needed. **Done when** the fits are recorded in `cad/README.md`, the height is in
environment_setup.md section 9, and the user knows whether plate 3 (the legs) can be printed.

## Commit

The main work is `ddeb060`, pushed by the user (`git_sync.sh`: ahead 0, behind 0). The follow-up (points 12 and 13) is uncommitted at the time of writing. Message of `ddeb060`: "Run a policy on the real arm (D-018, EXP-023, EXP-024), score
EXP-021 and EXP-022, and design the printed track (D-019)".

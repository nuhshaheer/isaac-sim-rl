# TODO: isaac-sim-rl

**Last updated:** 2026-12-30

Prioritized task list. Keep it consistent with [PROJECT_STATUS.md](PROJECT_STATUS.md). `/wrap` updates it at the end of every session.
Each task has a **Done when** line: the evidence that proves it is finished. Tasks marked **(user)** need the user's own action.

**Where the project stands (2026-12-30):** the main goal is reached. The trained policy plays the real buzz wire game, 22 of 22 recorded laps without a beep on three tracks (EXP-026, EXP-027, EXP-029).
Of the original brief only the final comparison about training is open (P4, and the perfect-arm run in P3). Everything else below is optional or improves the setup.

The plan follows D-008 (2026-11-17): a 6-DOF arm, the user's myCobot 280, instead of legged locomotion. D-014
(2026-12-27) sets the task: a buzz wire game, carrying a ring along a track and back without touching it. D-015 sets the
experiment: does training with real-arm errors reduce touches? **Rough effort estimate** (the agent's
guess on 2026-11-17, not measured): about 50–110 hours of the user's time in total. The breakdown is in the
[2026-11-17 session log](docs/sessions/2026-11-17-catchup-and-mycobot-arm-pivot.md).

**How tests are run (the user, 2026-12-18):** the user types the commands for tests and training runs in their own
PowerShell. The agent walks them through each one: what each part does, what output to expect and how to read it.
The agent then records the result. The user wants to learn every step.

## P0: Housekeeping (user, a few minutes)

Nothing open.

## P0-hardware: Get the myCobot 280 ready (user; can run alongside P1 and P2)

The project has one real arm: **arm B**, a myCobot 280 M5 (PROJECT_STATUS section 4). Arm A is out of the project for good (the user,
2026-12-28: broken and not repairable), and its tasks were removed.

- [ ] **Add weights low on the table (user, optional).** It stands on carpet and shook very slightly on one move (2026-12-26). Do it
  before measuring accuracy.
  - Done when: the table does not visibly move during a slow full-reach route.
- [x] 2026-12-30: **slow mount test in the mount's new place (user), by the user's word only.** They said that it had already been done. Its output was not pasted, and whether the new bottom half was
  on is not recorded. The full-speed games of that night ran on this mount without a reported problem. `mount_reach_test.py` now turns 45 degrees to both sides.
- [ ] **Mark how the ring sits (user, one minute).** Draw a line with a pen across the ring's plate and the arm's end plate, before the ring comes off. The 45 degree correction in
  `play_policy.py` is right only for these holes, or half a turn away (D-020). Also mark the right end of each rod, seen from the arm: a rod goes in turned over too.
  - Done when: the marks are there, and the ring has been taken off and put back once and stands straight across the rod at the start.
- [x] 2026-12-30: **printed, taped, wired and fitted the ring and the track (user), D-019.** Both rings, the bottom half, both legs, and the rods Hard, Extra hard and Brutal. Evidence: the user's
  photos and videos, and the games EXP-025 to EXP-029.
- [ ] **Measure the printed ring and rods (user, a few minutes).** With the tape on: the ring's hole (planned: 30 and 40 mm), the thickness of a rod (planned: 6 mm), and the mass of a ring with its
  stick on a kitchen scale. The simulation gives the ring no weight yet. Also the distance from the clamped table edge to the arm's centre (55 mm by calculation).
  - Done when: the numbers are in environment_setup.md section 9.
- [ ] **Print the rods Easy and Medium (user, optional).** Plates 4 and 5 of `cad/track/buzz-wire_P1S.3mf`. The three harder tracks already work.
  - Done when: both have been played and have an EXP entry.
- [x] 2026-12-30: **tested the touch counter with the real ring and track (user).** It counted scrapes and a hold of 2.5 s sensibly, and beeped in a test by hand after a silent lap
  (EXP-025, EXP-027, EXP-028; training_protocol.md section 17).
- [ ] **Record arm B's serial number (user).** Read it from the base label.
  - Done when: it is in environment_setup.md section 9.

## P1: Isaac Lab (installed 2026-12-18; see Done)

- [ ] **(Optional, low priority) Verify Isaac Sim 6.2 starts on this GPU.** D-005 leaves Isaac Sim out unless a need
  appears; it lists 16 GB VRAM as its minimum.
  - Done when: the result (works or fails, with the error) is recorded in environment_setup.md section 7.

## P2: Stock Franka reach test (build step 2, a one-time pipeline test; D-008)

The user runs these; the agent walks them through each command and its output.

- [ ] **Read through the Franka reach task's design with the agent (user).** The agent recorded it in training_protocol.md
  sections 3 to 6 on 2026-12-18. It is the template for the myCobot task.
  - Done when: the user has gone through the observations, actions, rewards and terminations, and any questions are answered.
- [ ] **Measure the trained Franka policy (user, optional).** The user watched it on 2026-12-26 (EXP-007); no evaluation numbers
  exist. Find out first how `play` can report success and error with fixed seeds and episodes.
  - Done when: the EXP-007 entry has an evaluation command, its conditions and the metrics with their source.

## P3: The buzz wire game and the real arm (build steps 3 and 4)

- [x] 2026-12-28: **trained the version with errors again and scored it (user; D-015).** EXP-016: 99.8% clean tries on arms with errors, 100% on perfect
  arms. If the real arm does much worse: tell the policy more of its own last orders, so that it can allow for the delay.
- [x] 2026-12-28: **tested faster moves on arm B (user).** Joint 6 followed waves of up to 47 degrees/s with nothing lost and no longer delay, so EXP-016 stays
  valid. Evidence: environment_setup.md section 9. Joints 1 to 5 are not covered: they move weight, so they wait for the mount test.
- [x] 2026-12-28: **found out how small the ring can get (the user's idea).** One policy per ring size, holes of 40, 30, 20 and 10 mm (the user asked for 10), on the
  same tracks and with the same errors as EXP-016 (50 mm).
  - Trained and scored by the user on 2026-12-28 (EXP-017 to EXP-020), clean tries on arms with errors: 40 mm 99.9%, 30 mm 94.0%, 20 mm 87.0%, 10 mm 0%.
  - 30 and 20 mm were trained again by the user on 2026-12-28 (EXP-021, EXP-022; 1000 iterations each) with the training changed so that shaking does not pay (D-017).
    Neither shakes any more in a test without physics. In training, 1.6% and 21.4% of tries ended in a touch.
  - Scored by the user on 2026-12-28, clean tries with errors / on perfect arms: 30 mm 95.6 / 98.0%, 20 mm 84.0 / 100%. Shaky on perfect arms: 0.8 and 2.2%. **The 20 mm
    policy with a 30 mm ring: 100% with errors.**
  - The ring to print: 40 mm first, then 30 mm, both with the 20 mm policy (EXP-022), which played 100% of tries clean with either (exams of 2026-12-28; D-019). Both are on
    plate 2. After EXP-024 the 30 mm ring looked too small for Extra hard on the real arm, but it played seven laps there without a beep (EXP-027).
  - More training is not expected to help at 20 mm: the arm's errors limit it now, above all the reading offset and the track's misplacement, both guesses (EXP-022).
  - The size is a setting now (agent, 2026-12-28): `env.commands.track.ring_hole_mm=30` at the end of the training command (training_protocol.md section 3).
  - What to expect (calculated without physics, 100 validation tracks, 10 random sets of errors each, posts left out; scratch script, 2026-12-28): an arm that
    follows its own readings perfectly still ends up off centre by 3.2 mm (median of the worst moment per try; 95% within 5.4 mm), because it cannot
    know its reading offset or the track's misplacement. It would play 100% of tries clean with a 30 mm hole, 99.8% with 20, 91.6% with 16 and
    15.5% with 10 mm. With errors half as large, 76% with 10 mm. The sizes of these errors are guesses, so the smallest ring depends on measuring them.
- [ ] **A perfect-arm run at 20 decisions a second (user; D-015).** Only for the comparison. EXP-014 cannot be scored any more, because the pace changed
  (D-016). In the end several seeds of each (P4).
  - Done when: it is scored on the validation tracks, with and without errors, like EXP-016.
- [ ] **Look at the weak spots of the current policies (agent).** EXP-014 touches on validation tracks 7 and 24 in every try; the ring is not kept
  square; the arm's own parts are not checked against the track during training.
  - Done when: each is fixed, or has a reason in training_protocol.md for leaving it.
- [ ] **Replace the model's estimated masses, speed, torque limits and motor strength with measured or better-sourced values.** The motors use the
  importer's defaults. Add the weight of the ring and stick.
  - Done when: each value in `build_urdf.py` or the Isaac Lab config names its source, or is covered by a randomization range.
- [ ] **Measure the rest of the real arm** (arm B, `pymycobot` 4.0.8 in `C:\dev\mycobot-venv`, D-011). Joint 6 is measured (2026-12-28).
  Still open: the delay and miss of joints 1 to 5, the noise of the readings, and the 10 mm height difference between the firmware
  and the model. The slow moves in front of the arm are allowed since the mount test, once it is repeated in the new place.
  - Done when: the measurements and the commands used are in environment_setup.md section 9.
- [x] **Let the policy move the real arm in the air (user at the arm).** Done at full speed, 2026-12-28 (EXP-023). Program: `hardware/mycobot/play_policy.py` (D-018). No ring and
  no track. First repeat the slow mount test in its new place. Then `--pretend`, then `quarter`, `half` and `full`, each only if the one before looked good.
  - Done when: an EXP entry records the real-arm test with its conditions.
- [ ] **Run Easy and Medium in the air (user at the arm, optional).** Pack one with `pack_policy.py <model> --show easy` (then medium, hard, extra-hard, brutal), rehearse with
  `--pretend`, then play it. Nothing has to be printed for this. Rehearsed at full speed with the pretend arm (agent, 2026-12-28): Easy, Medium, Hard and Extra hard went there
  and back, with 6.2 to 13.6 mm of space for a 40 mm ring.
  - Extra hard ran on the real arm at full speed on 2026-12-29 (EXP-024): 3.8 mm of space for a 40 mm ring.
  - Hard, Extra hard and Brutal were played with a real ring and rod on 2026-12-30 (EXP-025 to EXP-029), so they no longer need a run in the air. Left: Easy and Medium, if they are wanted
    before their rods are printed. Brutal is no longer refused.
  - Done when: an EXP entry has the space that a 40 mm ring would have had on each track.
- [x] 2026-12-30: **played the first real track (user at the arm): Hard, with the 30 mm ring.** 4 to 7 touches a lap with the ring about 45° off, none heard in the filmed lap after joint 6 was corrected
  (EXP-025, EXP-026). Extra hard: seven laps without a beep, and the buzzer was tested by hand (EXP-027). Brutal: one touch at the start of each lap,
  and none after the start pose was changed (EXP-028, EXP-029).
- [ ] **Let `play_policy.py` read the touch counter (agent).** It has to read the Arduino (ring to pin 2, track to GND) while the policy plays: count the touches of each lap, save them
  with the readings, and stop if a touch lasts too long. The experiment needs this: on 2026-12-30 most laps were judged by ear.
  - Done when: touches made by hand are in the saved file of a lap, and a long one stops the pretend arm and then the real arm in the air.
- [ ] **Find out why the end plate is 45 degrees off (agent and user).** Compare the real end plate with the 3D model when the arm reports 0 degrees on joint 6: a photo from the front, and
  the maker's drawings. Until then `RING_TURN_DEG` in `play_policy.py` corrects it (D-020).
  - Done when: the cause is in environment_setup.md section 9, and it is decided whether the correction moves into the arm's model or a new ring plate.
- [ ] **A better start between laps on Brutal (agent, optional).** After the move back the ring is about 9 mm off the middle (EXP-029).
  - Done when: a 30 mm ring keeps at least 4 mm at the start in a rehearsal and by the real arm's readings.
- [x] 2026-12-30: **checked the end plate's height with a ruler (user at the arm).** At the start of the Easy track: 186.7 mm measured, 187.4 to 188.1 mm by our model. The legs, which the
  user had already printed, have the right height. Evidence: environment_setup.md section 9. Why the firmware says 10 mm more when upright is still not known.

## P4: Research question (build step 5)

- [ ] **Finish the experiment design for D-015.** The question is decided: does training with real-arm errors reduce touches? Still to fix before the
  final runs: the hypothesis, the number of seeds and iterations, how many real-arm tries per policy, and a stopping rule.
  - Since 2026-12-30 the real game works with EXP-022's policy, 22 laps on three tracks without a beep. So touches can be counted on the real arm. Choose a track and a ring on which the
    policies can differ: probably Brutal, or a smaller ring (inference).
  - Done when: a design section exists in [docs/experiment_log.md](docs/experiment_log.md), and D-015 points to it.
- [ ] **Score the final policies once on the 100 test tracks (user).** Only at the very end: `--track_set test` in `sim/score_track_game.py`.
  - Done when: the numbers are in the experiment log, and nothing is chosen by them.
- [ ] **Run, analyze and write up the measured finding.**

## Backlog / later

- [ ] Set up a Linux dual boot only if a D-009 trigger occurs, and before the first baseline training run.
- [ ] Decide whether to use Weights & Biases (needs an API key kept in an ignored `.env`) or TensorBoard only.
- [ ] Decide whether to move this repo out of OneDrive.
- [ ] Decide how to publish the final policy (Git LFS for one small exported policy, or a GitHub Release asset).
- [ ] Later tasks on the arm, such as grasping or lifting. These would need a gripper, which the user does not have and
  considers too expensive for now (2026-12-07).
  - Idea (the user, 2026-12-18): a 3D-printed gripper driven by joint 6. The flange spins a gear that opens and closes
    the fingers. Notes from the discussion (untested):
    - The gripper body must be fixed to the part that does not spin, the wrist housing behind the flange. Otherwise
      the whole gripper just turns with the flange.
    - The arm loses wrist rotation.
    - Holding a grip pushes the small wrist servo against a stall, which heats it. Use springy fingers and watch
      `get_servo_temps`.
    - In simulation the fingers would need joints tied to joint 6 by the gear ratio (mimic joints; support in
      Isaac Lab 3.0 is untested here).
    - Grasping is much harder RL than reaching (contacts and objects), so it comes after the reach task works on the real arm.
- [ ] Optional: a hobby servo for a future gripper, driven by the user's **Arduino Mega 2560**, so that joint 6 keeps its wrist rotation. The user has
  an SM-S2309S servo. Power it from its own supply, not the Arduino's 5 V pin. The Mega is now the game's touch counter (D-014).
  - Do not wire it to the arm's M5Stack bus header (SCK, MI, MO, SCL, SDA, G, 3V3, 5V): the Mega's pins are 5 V
    logic, and M5Stack (ESP32) pins are 3.3 V and not 5 V tolerant (general knowledge, untested here).
- [ ] Optional: a full training of the warm-up task `MyCobot-Ring-Reach` (only smoke-tested, EXP-008). The game learned without it.
- [ ] Optional: sim-to-real on the mecanum robot (Project 1). Building a physical legged robot (the brief's original
  Phase 2) is dropped under D-008.

## Done

- [x] 2026-12-30: **the first real games committed and pushed (user):** `915547e`. Evidence: `git_sync.sh` reported ahead 0 and behind 0.
- [x] 2026-12-30: **the work of 2026-12-28 and 2026-12-29 committed and pushed (user):** `ddeb060` and `96cf1e8`. Evidence: `git_sync.sh` reported ahead 0 and behind 0.
- [x] 2026-12-29: **the work of 2026-12-27 and 2026-12-28 committed and pushed (user):** `026154d`, `f740577`, `c9639ba`, `476504a`. Evidence: `git_sync.sh` reported ahead 0 and behind 0.
- [x] 2026-12-29: **moved the four WhatsApp photos to `hardware/mycobot/photos/` (agent, at the user's request).** Git ignores that folder. They hold no location or other EXIF data
  (checked before the move).
- [x] 2026-12-29: **designed the ring, the stand and five tracks, and made the print plates (agent, at the user's request), D-019.** Evidence: `cad/track/check_stand.py`: "Everything
  fits."; Bambu Studio slices all nine plates without warnings.

- [x] 2026-10-29: Git repo initialized; private GitHub repo `isaac-sim-rl` created and set as `origin`.
- [x] 2026-10-29: handoff documentation created from verified machine facts and the original brief.
- [x] 2026-10-29: `/catchup` and `/wrap` skills and their helper scripts implemented and tested (see the session log).
- [x] 2026-10-29: initial setup committed (`f23eb58`) and pushed by the user. Evidence: `git_sync.sh` on 2026-11-17
  reported ahead 0 and behind 0, and `gh repo view` reported pushedAt 2026-10-29T15:16:31Z.
- [x] 2026-11-17: docs updated for the GitHub account rename (`nuhshaheer-2007` → `nuhshaheer`).
- [x] 2026-11-17: project switched from legged locomotion to the myCobot 280 arm (D-008).
- [x] 2026-11-17: the 2026-11-17 session committed (`4f59560`) and pushed by the user. Evidence: `git_sync.sh` on
  2026-12-07 reported ahead 0 and behind 0, and `git branch -r --contains 4f59560` lists `origin/main`.
- [x] 2026-12-07: **identified the myCobot 280 variant and checked for a gripper (user).** It is the 280 M5; the base
  label reads "12V 60W"; there is no gripper and no other kit accessory. Evidence: the user's statements, recorded in
  [docs/environment_setup.md](docs/environment_setup.md) section 9.
- [x] 2026-12-07: chose the arm's power supply: a 12 V 5 A wall adapter rather than the Talentcell battery pack the
  user had found (D-010). The user ordered an adapter.
- [x] 2026-12-12: the 12 V adapter arrived: SANSUN brand, 12V 5A (the user's statement). Its model number, polarity
  and plug size are not recorded yet (see the P0-hardware tasks).
- [x] 2026-12-16: **found why arm A's servo capacitor burst (user + agent).** Classified as **most likely a fault
  inside arm A's joint 3 servo**, not the adapter. Evidence, in environment_setup.md section 9 and PROJECT_STATUS
  section 11: the adapter measured +12.24 V unloaded; arm B, the same model, runs normally on it; the failed joint 3
  is a 12 V servo on arm B. The capacitor's printed voltage is still unread (optional task above).
- [x] 2026-12-16: **powered a myCobot up safely and got a USB-C data cable (user).** Done on arm B, a second
  280 M5 given to the user. Evidence: no heat and a steady adapter light (the user); it appears as COM5 (CH9102,
  `Get-CimInstance Win32_PnPEntity`); with a USB-C cable the user already had, `hardware/mycobot/read_arm_state.py`
  read all six joint angles, servo temperatures and voltages, and error information 0. Recorded in
  environment_setup.md section 9.
- [x] 2026-12-18: **organized the repo for GitHub (user's request).** Added `cad/` with a README; moved the user's
  STLs to `cad/lego/` with descriptive names; moved the three photos to `hardware/mycobot/photos/`, which `.gitignore`
  now excludes. Evidence: `ls`, `git status`, and the audit's ARTIFACTS section after the move.
- [x] 2026-12-18: **NVIDIA driver: no update needed.** Isaac Lab 3.0.0 asks for 580.88 or newer on Windows (its
  installation docs at the tag), and EXP-001 trained on 592.15. Evidence: `audit_project.sh` "PASS: NVIDIA driver
  592.15 meets the documented minimum 580.88", and EXP-001. Update only on a CUDA or driver error; 592.15 is the
  rollback version.
- [x] 2026-12-18: **chose the task (user): D-012.** Point a tip at a target while avoiding a box, with the positions
  given as numbers. Grasping, a wrist camera and an Arduino contact sensor were deferred.
- [x] 2026-12-18: **Cartpole smoke test passed (EXP-001).** 10 of 10 iterations, exit code 0, 111 s, with
  checkpoints, TensorBoard events and the config written to
  `C:\dev\IsaacLab\logs\rsl_rl\cartpole_direct\2026-12-18_19-44-22_exp001_smoke`. Peak whole-GPU VRAM was 1286 MiB.
  Attempt 1 failed on a text-encoding error (output redirected to a file); setting `PYTHONUTF8=1` fixed it.
  Recorded in docs/experiment_log.md.
- [x] 2026-12-18: **cloned Isaac Lab (user)** at `C:\dev\IsaacLab`, `release/3.0.0` at `0e073af84d22`
  (`v3.0.0-10-g0e073af84`), set `ISAACLAB_PATH`, and ran `uv run --locked isaaclab train --help` (156 packages,
  `.venv` 4.4 GB). Evidence: the user's terminal output, and `audit_project.sh` ENV with `ISAACLAB_PATH` set.
- [x] 2026-12-18: **installed uv 0.14.0 (user)**, with the official installer. Evidence: `uv --version` in a new
  terminal (the user), and `%USERPROFILE%\.local\bin\uv.exe --version` run by the agent. Recorded in
  environment_setup.md section 1.
- [x] 2026-12-18: **decided D-005, D-006, D-008's build order and D-009 (user).** Isaac Lab `release/3.0.0` pinned
  at a recorded commit, with Newton and no Isaac Sim; installed at `C:\dev\IsaacLab`; Windows 11 first; the stock
  Franka reach task trained once as a pipeline test. All four are `Accepted` in DECISIONS.md.
- [x] 2026-12-18: **re-checked the current Isaac Lab release and requirements** (read-only, `gh api`). The release
  to install is 3.0.0, still the newest. Its Windows driver minimum is 580.88, not 595.97. The `importers` extra
  converts URDFs without Isaac Sim, and `Isaac-Reach-Franka` exists with a Newton default. The official 280 M5 URDF
  was found and read. Recorded in environment_setup.md sections 2 and 9.
- [x] 2026-12-16: **first commanded motion of a real arm.** `hardware/mycobot/nudge_j6.py` turned arm B's joint 6 by
  10° and back at speed 15; the arm's readings and the user's eyes agree. Recorded in training_protocol.md section 17.
- [x] 2026-12-18: **Franka reach speed and memory test (user).** 512, 1024, 2048 and 4096 environments, 20 iterations
  each (EXP-002 to EXP-005). 4096 gave 122,990 steps/s at a peak of 792 MiB. Estimated full run: about 13.4 minutes.
  Evidence: the table in training_protocol.md section 5 and the experiment entries.
- [x] 2026-12-18: **restarted VS Code (user).** Evidence: `ISAACLAB_PATH` was set in the agent's shell, and the audit found the
  checkout without it being passed by hand.
- [x] 2026-12-18: **took the two downloaded LEGO STLs off GitHub (user).** Evidence: after a fetch, `git ls-tree -r
  origin/main cad` and GitHub's API list only `cad/README.md`, and no commit on `origin/main` touches `cad/lego`.
- [x] 2026-12-18: **recorded the Franka reach task's design (agent)** in training_protocol.md sections 3 to 6, from the config
  files at `0e073af84`. The user still has to read through it (P2).
- [x] 2026-12-25: **designed the desk mount (agent, at the user's request).** Two identical halves, 150 × 110 × 32 mm assembled,
  with a 5 × 5 pin grid at 8 mm. Evidence: the CAD checks and slicing results in the 2026-12-25 session log. On 2026-12-26 the
  user chose 5.0 mm pin holes.
- [x] 2026-12-26: **assembled and tested the desk mount for arm B (user).** Slow full reach forward, left (45°) and right (25°).
  Evidence: the user's output of `mount_reach_test.py` and their observations, in environment_setup.md section 9.
- [x] 2026-12-26: **trained the Franka reach once in full (user), EXP-007.** 1000 of 1000 iterations; the curves and checkpoint paths
  are in docs/experiment_log.md.
- [x] 2026-12-26: **watched the trained Franka policy with `play` (user).** Evidence: the user's statement, in EXP-007.
- [x] 2026-12-26: **the URDF session committed (`a87871b`) and pushed by the user.** Evidence: `git_sync.sh` on 2026-12-28 reported ahead 0 and behind 0.
- [x] 2026-12-27: **imported the corrected myCobot URDF and moved every joint in simulation (user).** Evidence: the import and joint range results in
  environment_setup.md section 8. The 10 mm height difference is still open (P3).
- [x] 2026-12-27: **changed the task to a buzz wire game (user), D-014.** The box environment and the pointer tip are dropped.
- [x] 2026-12-27: **scaffolded our own task package, `sim/ring_task/` (agent).** The tasks register with `--external_callback ring_task.register`, and logs go to
  `C:\dev\IsaacLab\logs`. Evidence: the smoke tests EXP-008 and EXP-009, run by the user.
- [x] 2026-12-27: **wrote the game and its reward, trained and evaluated it in simulation.** Evidence: EXP-010, status `evaluated`.
- [x] 2026-12-27: **defined the evaluation metric:** the share of tries without a touch on 100 validation tracks (training_protocol.md section 12). A pass
  mark for the real arm is part of the D-015 design (P4).
- [x] 2026-12-27: **chose the experiment (user), D-015,** and added simulated real-arm errors.
- [x] 2026-12-28: **first comparison with and without practice on errors (user), EXP-014 and EXP-015.** 61.3% against 99.8% clean tries on arms with errors, with
  a delay that turned out to be too short.
- [x] 2026-12-28: **measured arm B's reading speed and its delay for single orders (user).** 13.0 ms per answer; 140 to 225 ms from order to visible movement.
  Evidence: environment_setup.md section 9 and `hardware/mycobot/measurements/delay_test_2026-12-28_00-42-20.csv`.
- [x] 2026-12-28: **test 3, how far arm B lags behind a stream of orders (user).** 20 orders a second work, with a delay of 107 ms; the limit is between 23 and 24.
  Evidence: environment_setup.md section 9 and four `stream_test_*.csv` files in `hardware/mycobot/measurements/`.
- [x] 2026-12-28: **chose 20 decisions a second (D-016), and put the measured delay and the staying behind into the simulation (agent).** Evidence:
  training_protocol.md section 3; `check_track_game.py`, 46 checks, 0 failures.

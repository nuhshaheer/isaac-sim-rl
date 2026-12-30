# Project Status: isaac-sim-rl

> This is the authoritative snapshot of the project's current state. `/wrap` updates it at the end of every session.
> History lives in [docs/sessions/SESSION_LOG.md](docs/sessions/SESSION_LOG.md) and runs in
> [docs/experiment_log.md](docs/experiment_log.md).

**Last updated:** 2026-12-30, by session [2026-12-30-first-real-buzz-wire-games](docs/sessions/2026-12-30-first-real-buzz-wire-games.md)
**Code revision:** `0531138` on `main`, which is on GitHub (`git_sync.sh`, 2026-12-30: ahead 0, behind 0). `play_policy.py` in it is the version that played EXP-029.
**Stage:** build steps 1 to 4 are done. Step 5, the experiment, has first results.

**The project is a success: the trained policy plays the real buzz wire game.** The user, 2026-12-30: "This project was a big sucess".

- **On the real arm (Evaluated, 2026-12-30):** with a printed 30 mm ring, 22 of 22 recorded laps there and back at full speed without a beep: 7 on Hard, 7 on Extra hard and 8 on Brutal (EXP-026, EXP-027,
  EXP-029). The user played more laps than were recorded, about ten on Hard. The policy had never practised on these tracks.
- **In simulation (Evaluated):** the same policy, EXP-022, played 1000 of 1000 tries clean with a 30 mm ring, and 1000 of 1000 with a 40 mm ring, on 100 validation tracks with real-arm errors. One seed.
- **What it took on the real arm (D-020):** two corrections in `play_policy.py`, and none in the policy. The ring sat about 45 degrees turned, which the user noticed first (EXP-025), and on Brutal the arm
  began in a bad pose (EXP-028).

| Goal (the brief, and D-008) | Status |
|---|---|
| 1. Isaac Lab installed, stock task trained | Done (EXP-001 to EXP-007) |
| 2. Our own environment and reward | Done (D-014, `sim/ring_task/`) |
| 3. Trained with PPO and scored on tracks never practised on | Done (EXP-010, EXP-014 to EXP-022) |
| 4. The policy on the real arm | Done (EXP-023 to EXP-029) |
| 5. A measured finding about training | First results in simulation, one seed each: practising with a smaller ring (EXP-021, EXP-022), and practising with arm errors (EXP-014, EXP-015; older game, delay too short). **Still open:** the comparison of D-015 with the present game, several seeds, and the real arm |

- **The robot:** arm B, on its clamped mount with the printed stand (D-010, D-019). Arm A is out of the project (the user, 2026-12-28: broken and not repairable).
- **How the user wants to work (2026-12-18, repeated 2026-12-28):** they run tests and training themselves, and the agent walks them
  through each command and its output (CLAUDE.md, "Compute and long-running jobs").

## Status labels used in this project

| Label | Meaning |
|---|---|
| **Verified** | Supported by an actual test, check or evaluation recorded in the docs |
| **Implemented, unverified** | Present in code or config but not adequately tested |
| **Training in progress** | A run is underway or was interrupted before finishing |
| **Trained, not evaluated** | A checkpoint exists but no documented evaluation has been run |
| **Evaluated** | A policy was tested under documented conditions (see the experiment log) |
| **Planned** | Not implemented |
| **Blocked** | Cannot proceed until a named issue is resolved |
| **Tentative** | A proposed approach that has not been finalized |

## 1. Objective and development stage

- **Objective:** learn RL and Isaac Lab by owning an RL training loop end to end (the original brief is in
  [PROJECT_BACKGROUND.md](PROJECT_BACKGROUND.md)). The deliverable is still a trained PPO policy plus a measured finding
  about how it was trained.
- **Robot and task:** the user's Elephant Robotics myCobot 280, a 6-DOF desktop arm (D-008, Accepted 2026-11-17).
  It is to play a buzz wire game: carry a ring along a track and back without touching (D-014, Accepted 2026-12-27; it replaced
  D-012). The build order is Accepted (2026-12-18): a stock Franka reach run as a one-time pipeline test, then a myCobot
  environment written in this repo, then the real arm, then the experiment.
- **Experiment (D-015, Accepted 2026-12-27):** does training with real-arm errors reduce touches?
- **Stage:** the pipeline test, our own game and the real arm are done; the experiment has first results (the table at the top of this file).

## 2. Task the robot is intended to learn

- **Buzz wire game (Evaluated in simulation, and played on the real arm; D-014, 2026-12-27):** a closed ring (50 mm wide inside at first; the real games used 30 mm) sits on a stick with its centre
  80 mm from the joint 6 flange. The arm carries it along a track held in the air by two posts, to one end and back, for 20 s. The
  track is given to the policy as numbers; there is no camera. In simulation each try uses one of 600 random training tracks. The real
  tracks are 3D-printed and wrapped in copper tape, and an Arduino beeps and counts the touches.
- **Pointing around a box (D-012):** Superseded by the game. Grasping is deferred.
- **Stock pipeline test (Trained, not evaluated):** `Isaac-Reach-Franka` moves the hand to a target position and orientation. The
  full run is EXP-007. Its design is recorded in
  [docs/training_protocol.md](docs/training_protocol.md) sections 3 to 6. Its defaults are 4096 environments and 1000
  iterations of 24 steps each. It is a one-time check (D-008), not a phase of its own.
- **Metric:** the share of tries without any touch ("clean tries") on tracks never practised on. Also reported: trips, speed, smallest gap
  and arm hits ([docs/training_protocol.md](docs/training_protocol.md) section 12). A pass mark for the real arm is **not defined yet**.

## 3. Simulation environment and scene

- **Isaac Lab installed (Verified, 2026-12-18):** `release/3.0.0` at `0e073af84d22` (`v3.0.0-10-g0e073af84`) in
  `C:\dev\IsaacLab`, with its uv environment `.venv` (4.4 GB). The physics is Newton (`physics=newton_mjwarp`),
  without Isaac Sim (D-005, Accepted). EXP-001 to EXP-022 ran on it.
- **Our own scene (Verified):** the table, the printed desk mount, the arm with its ring, and a track per arm, in `sim/ring_task/`. The ring
  and the track do not collide in the simulator: touches are calculated from the distance between them, 20 times a second (30 until EXP-015).
- Windows 11 first, with a Linux dual boot only if a trigger occurs (D-009, Accepted 2026-12-18).

## 4. Robot, assets, observations, actions, rewards

- **Real robots:** the user has two Elephant Robotics **myCobot 280 M5** arms (M5Stack variant). Neither came with
  kit accessories, and **no gripper is needed** for the game. Serial numbers are not recorded for either.
  - **Arm A** (the user's first, 2026-11-17): base label **"12V 60W"** (the user, 2026-12-07). **Out of the
    project** since 2026-12-28 (the user: broken and not repairable). Its joint 3 servo failed on the first power-up (2026-12-12, section 11).
  - **Arm B** (given to the user on 2026-12-16; the user: "they said i could have it"): base label
    **"my cobot 280 m5, DC 12 V 60 W"** (the user). **Verified working** on 2026-12-16: it powers on with no heat,
    appears as **COM5** (CH9102 USB-serial chip), and reports joint angles, servo temperatures and voltages and
    firmware versions (Atom 7.2, base 2.4) through `pymycobot` 4.0.8. Joint 6 moved 10° and back on command.
    The user wants to avoid damaging it. It is the project's real arm from now on.
  - The SANSUN 12V 5A adapter measured **+12.24 V** unloaded (the user's multimeter, 2026-12-16) and runs arm B
    normally. A USB-C cable the user already had carries data.
  - **Desk mount:** a 3D-printed base in two bolted halves with 8 LEGO Technic pins, clamped to the edge of a 762 × 381 mm table, in the middle of its longer side since
    2026-12-27. It raises the arm 32 mm above the table. Tested slowly on 2026-12-26 in its first place, on the short side (environment_setup.md section 9). On 2026-12-30 it got its
    new bottom half and held through the full-speed games. The user said that the slow test had been done again, but its output was not seen.
  - **Ring and track (printed and in use since 2026-12-30; D-019):** the ring, its stick and a holder plate are one part, held on the joint 6 flange by
    LEGO Technic pins. The track is a rod that lifts out of two posts, whose legs slide into the new bottom half of the mount. Printed so far: both rings, the bottom half, both legs, and the rods
    Hard, Extra hard and Brutal. Files, plates and assembly: [cad/README.md](cad/README.md). The printed sizes and masses are not measured.
    Four optional screw holes fit the flange's brass inserts, whose thread (M2 or M2.5) is still not confirmed.
  - **Touch counter (used in the real game, 2026-12-30):** `hardware/buzz_wire/buzz_wire.ino` on the user's Arduino Mega 2560 with a buzzer. It counted scrapes and long touches of
    46 to 2481 ms (EXP-025, EXP-028).

  Details are in [docs/environment_setup.md](docs/environment_setup.md) section 9.
- **Simulation asset (Verified; imported 2026-12-27):** [assets/mycobot_280_m5/](assets/mycobot_280_m5/README.md) (D-013, Accepted). The
  imported copy is at `C:\dev\mycobot-usd`, outside Git. All six joints moved through most of their range in simulation. Its masses,
  speed and torque limits are estimates, and its motor strength (100 N·m/rad, damping 1) is the importer's default.
- **Its source:** Elephant Robotics' official `mycobot_280_m5.urdf`, in
  `elephantrobotics/mycobot_ros2`, branch `humble`, commit `98fe056bdb9c`. It was read on 2026-12-18.
  - Its joint limits match arm B's firmware except joint 5: the URDF allows −155°/+160°, the firmware ±165°.
  - It has **no masses or inertias**, placeholder `velocity="0"` limits, and the G Base mesh on its root link.
  - Details are in environment_setup.md section 9. The firmware reports J1 ±168°, J2 ±140°, J3 ±150°, J4 ±150°,
    J5 ±165°, J6 ±180° (`get_joint_min_angle` / `get_joint_max_angle`, 2026-12-16).
- **Observations** (36 numbers): joint angles, joint speeds, the track ahead as seen from the ring, the direction to go in, and the last
  action. **Actions** (6): a small step of at most 0.05 rad per joint, 20 times a second. A try ends at the first touch.
- **Reward:** pays for moving forward at up to 40 mm/s and for reaching an end; takes points for a touch, going too fast, being off
  centre, not square, leaning, jerky or straining. All weights, and the simulated errors, are in
  [docs/training_protocol.md](docs/training_protocol.md) section 3.

## 5. RL algorithm and training framework

- PPO in Isaac Lab (D-008, Accepted, carried over from D-001).
- The library is RSL-RL (D-007, Accepted 2026-12-26), `rsl-rl-lib` 5.5.1. It trained Cartpole
  (EXP-001), the Franka reach (EXP-002 to EXP-007) and our own tasks (EXP-008 to EXP-022).
- The training CLI flags are confirmed in [docs/training_protocol.md](docs/training_protocol.md) section 2.

## 6. Environment configuration and key hyperparameters

- **Our game:** Isaac Lab's PPO settings for the Franka reach, with three changes: rescaled inputs, less reward for random movement (0.005
  instead of 0.01), and two hidden layers of 128 instead of 64 (`sim/ring_task/agent_cfg.py`, `track_cfg.py`). Learning rate 0.001
  adaptive, gamma 0.99, 24 decisions per arm per iteration, seed 42.
- **4096 environments** for every real training run. The physics step is 1/120 s, and the policy acts 20 times a second (D-016; 30 until EXP-015).
- **Gentle, then strict:** the penalties for going too fast and for not being square start at −0.5 and move to −2.0 between iterations 150
  and 300. Strict from the start, the arm did not learn the game (EXP-012).
- Each run's settings are in the experiment log.

## 7. Simulation, physics, rendering and compute

Machine facts, **Verified** on 2026-10-29 by command output (details in [docs/environment_setup.md](docs/environment_setup.md)).
The OS, driver, uv and Isaac Lab rows were re-checked by `audit_project.sh` at each session, last on 2026-12-30.

| Item | Value |
|---|---|
| OS | Windows 11 Home 10.0.26300 (audit, 2026-12-07 to 2026-12-30); it was 10.0.26200 on 2026-10-29 |
| CPU / RAM | Intel Core i9-14900HX (24 cores, 32 threads) / 31.7 GB |
| GPU | NVIDIA GeForce RTX 5070 Laptop GPU, 8151 MiB VRAM, compute capability 12.0 (Blackwell); Intel UHD integrated GPU also present |
| NVIDIA driver | 592.15 (`nvidia-smi` reports CUDA 13.1 driver API), unchanged since 2026-10-29. It meets Isaac Lab 3.0.0's Windows minimum of 580.88 (audit PASS, 2026-12-18) |
| Isaac Lab | **installed 2026-12-18:** `C:\dev\IsaacLab`, `release/3.0.0` at `0e073af84` (`v3.0.0-10-g0e073af84`); Python 3.12.16 (uv-managed); `isaaclab` 28.0.2, `isaaclab_rl` 1.5.1, `isaaclab_tasks` 25.2.0, `newton` 1.6.1, `warp-lang` 1.17.0, `rsl-rl-lib` 5.5.1, `tensorboard` 2.21.0. **Isaac Sim not installed.** `ISAACLAB_PATH` is set for the user, and VS Code's shells see it (audit ENV, 2026-12-18) |
| uv | **0.14.0**, installed 2026-12-18 in `%USERPROFILE%\.local\bin` (on the user PATH) |
| PyTorch | in the Isaac Lab environment: **`2.11.0+cu130`**, `torch.cuda.is_available()` True, sees the RTX 5070 Laptop GPU at capability (12, 0); a GPU matrix multiply ran (2026-12-18). Elsewhere only `2.13.0+cpu` in Python 3.11 |
| Real-arm control environment | `C:\dev\mycobot-venv`: a venv from Python 3.12.2 (`py -3.12`) with `pymycobot` 4.0.8, `pyserial` 3.5, `numpy` 2.5.5 and `bleak` 3.1.0 (pip output, 2026-12-16; D-011, Tentative) |
| myCobot USB-serial driver | already present: arm B enumerates as "USB-Enhanced-SERIAL CH9102 (COM5)", manufacturer wch.cn, status OK (`Get-CimInstance Win32_PnPEntity`, 2026-12-16) |

Physics: Newton with the MuJoCo-Warp solver (`newton_mjwarp`), training without a window (D-005). No renderer or
camera is used. The viewer, `--viz newton_gl`, works (EXP-006); it cut the speed by about 40%, so keep it
closed for real training.

## 8. Implemented features and completed milestones

| Item | Status | Evidence |
|---|---|---|
| Git repository (`main`) with `.gitignore` and `.gitattributes` | Verified | `git status`; audit shows no large or secret files would be published |
| GitHub repo `nuhshaheer/isaac-sim-rl`, set as `origin`. Created private, **public** when checked on 2026-12-30 (`gh api`) | Verified | created 2026-10-29 as `nuhshaheer-2007/isaac-sim-rl`; the user renamed the account to `nuhshaheer` (stated 2026-11-17). On 2026-11-17 `gh repo view` resolved both names to `nuhshaheer/isaac-sim-rl`, PRIVATE |
| Initial setup committed and pushed | Verified | commit `f23eb58` (2026-10-29 11:16 -0400); `git_sync.sh` on 2026-11-17: ahead 0, behind 0; `gh repo view` pushedAt 2026-10-29T15:16:31Z |
| 2026-11-17 session (D-008 arm switch) committed and pushed | Verified | commit `4f59560` (2026-11-17 12:08 -0500); `git branch -r --contains 4f59560` lists `origin/main`; `git_sync.sh` on 2026-12-07: ahead 0, behind 0 |
| Both 2026-12-12 sessions committed and pushed | Verified | commits `3c435a0` (2026-12-12 18:43 -0500) and `b78e4ff` (2026-12-13 08:29 -0500); `git branch -r --contains b78e4ff` lists `origin/main`; `git_sync.sh` on 2026-12-16: ahead 0, behind 0 |
| 2026-12-16 session (second arm) committed and pushed | Verified | commit `227d6f2` (2026-12-16 23:19 -0500); `git branch -r --contains 227d6f2` lists `origin/main`; `git_sync.sh` on 2026-12-18: `RESULT: up-to-date`, ahead 0, behind 0 |
| 2026-12-18 install session committed and pushed | Verified | commit `dc93c96` (2026-12-18 20:39 -0500); on `origin/main` by `git log origin/main`, 2026-12-18 |
| Downloaded LEGO STLs removed from GitHub | Verified | the user erased commit `a00f256` and pushed `7b6df14` (2026-12-18 20:46 -0500). `git ls-tree` and GitHub's API show only `cad/README.md` in `cad/`, and no commit on `origin/main` contains them |
| Handoff documents (this file, TODO, decisions, background, setup, protocol, experiment log, session logs) | Verified | `check_docs.sh` reports 0 failures. It checks structure and links, not whether statements are current |
| `/catchup` skill and `git_sync.sh` | Verified | tested 2026-10-29 (see that session log); used for real on 2026-11-17: `RESULT: up-to-date`, no files changed |
| `/wrap` skill, `check_docs.sh` and `audit_project.sh` | Verified | tested 2026-10-29 (see that session log); run again for the 2026-11-17 session. On 2026-12-16 the audit's ARTIFACTS check was extended to flag photos and videos (`jpg`, `jpeg`, `png`, `heic`, `webp`, `mov`) after it missed an untracked JPEG. On 2026-12-18 its driver threshold changed from 595.97 to 580.88 (D-005), and with `ISAACLAB_PATH` set it reported the checkout, its revision, the package versions and the EXP-001 run folder |
| `git push` / `git clean` / `git reset --hard` deny rules in `.claude/settings.json` | Implemented, unverified | the JSON is valid; enforcement deliberately not tested, because that would mean running `git push` |
| uv 0.14.0 | Verified | installed by the user 2026-12-18; `uv --version` (the user) and `uv.exe --version` (the agent) |
| Isaac Lab 3.0 installation (`release/3.0.0` `0e073af84`, Newton, no Isaac Sim) at `C:\dev\IsaacLab` | Verified | cloned and `uv run --locked isaaclab train --help` run by the user (156 packages, lock file unchanged: `git status` clean); PyTorch CUDA and Warp GPU checks; EXP-001 trained |
| Cartpole smoke test (EXP-001) | Verified (pipeline only) | 10 of 10 iterations, exit code 0, checkpoints `model_0.pt` and `model_9.pt`; attempt 1 failed on a text-encoding error (section 11) |
| Franka reach speed and memory test, 512 to 4096 environments (EXP-002 to EXP-005) | Verified | run by the user; table in training_protocol.md section 5 |
| Newton 3D viewer (`--viz newton_gl`) | Verified | EXP-006; the user's screenshot, 2026-12-18 |
| Training CLI flags for RSL-RL in Isaac Lab 3.0 | Verified | `uv run --locked isaaclab train --rl_library rsl_rl --help`; recorded in training_protocol.md section 2 |
| Official myCobot 280 M5 URDF located and reviewed | Verified (read only) | `gh api`, `mycobot_ros2` `humble` `98fe056bdb9c`; review in environment_setup.md section 9. The corrected copy was imported (rows below) |
| Task choice: the buzz wire game (D-014), replacing pointing around a box (D-012) | Accepted decision | the user, 2026-12-27 |
| myCobot 280 M5 identified (variant, power rating, accessories) | Verified | the user's statements and the base label "12V 60W" (2026-12-07); see environment_setup.md section 9 |
| 12 V power adapter received and checked | Verified | SANSUN brand, label 12V 5A (the user, 2026-12-12 and 2026-12-16). Measured +12.24 V unloaded with the user's multimeter (the user, 2026-12-16), and it runs arm B with its 12 V servos reading 12.2–12.3 V. Model number and polarity symbol still not read |
| Arm A bring-up | Abandoned | Joint 3's servo failed on the first power-up (2026-12-12); most likely a fault in that servo (section 11). The user retired the arm on 2026-12-28 |
| Arm B power-up and USB connection | Verified | 2026-12-16: powers on cool with a steady adapter light (the user); COM5 appears only after the USB-C cable is connected (`[System.IO.Ports.SerialPort]::GetPortNames()` before and after); replies to `pymycobot` queries once the base menu is set to USB UART (`hardware/mycobot/read_arm_state.py` output in the 2026-12-16 session log) |
| Arm B first commanded motion | Verified (one trial) | 2026-12-16: `hardware/mycobot/nudge_j6.py` turned joint 6 from 63.54° toward 73.54° (reached 72.94°) and back toward 63.54° (reached 64.24°) at speed 15; the other joints did not change; the user saw it move both ways |
| Real-arm helper scripts `hardware/mycobot/read_arm_state.py` and `nudge_j6.py` | Verified (run on arm B: `read_arm_state.py` twice, `nudge_j6.py` once) | Python syntax check in the 2026-12-16 `/wrap`; no unit tests |
| Desk mount (D-010) | Verified for slow moves in front of the arm (2026-12-26, old place), and used for the full-speed games in its new place | Designed in `cad/mount/`; assembled by the user; `mount_reach_test.py` completed on arm B, 2026-12-26 (environment_setup.md section 9). EXP-025 to EXP-029 ran on it with the new bottom half. The user said the slow test was repeated (2026-12-30); output not seen |
| `hardware/mycobot/mount_reach_test.py` | Verified (run on arm B: full route once, `--fold` once) | Also run offline against a simulated arm, including a stuck joint, a hot servo and a user stop. No unit tests in the repo |
| Pin hole size for the mount: 5.0 mm | Chosen by the user | the user, 2026-12-26, after a test strip with 4.8, 4.9, 5.0 and 5.1 mm holes was prepared. How each hole fitted was not reported |
| 2026-12-18 speed-test session committed and pushed | Verified | commit `c328a22`; `git_sync.sh` on 2026-12-25 and 2026-12-26: `RESULT: up-to-date`, ahead 0, behind 0 |
| Ring, stand and five printed tracks (D-019): `cad/ring/`, `cad/track/` | **Verified in use, 2026-12-30:** the 30 mm ring with the rods Hard, Extra hard and Brutal. Rods Easy and Medium and the 40 mm ring are not tried | EXP-025 to EXP-029; the user's photos and videos. The legs have the right height: 186.7 mm by ruler against 187.4 to 188.1 mm by the model (environment_setup.md section 9). `cad/track/check_stand.py`: smallest space between ring and stand 7.9 mm (2026-12-29). Strength not checked |
| The five tracks as numbers: `sim/show_tracks.py`, `pack_policy.py --show` | Verified on the real arm for Hard, Extra hard and Brutal | EXP-024 to EXP-029. Brutal is no longer refused, since the table's real width is in `mount_reach_test.py` (2026-12-30). Easy: only its start was visited. Medium: rehearsed with the pretend arm only |
| 2026-12-25 mount design session committed and pushed | Verified | commit `5b05acc`; `git_sync.sh` on 2026-12-26: `RESULT: up-to-date`, ahead 0, behind 0 |
| 2026-12-26 mount test and Franka session committed and pushed | Verified | commit `c9cbdfe`; `git_sync.sh` on 2026-12-26: `RESULT: up-to-date`, ahead 0, behind 0 |
| Corrected myCobot 280 M5 URDF, `build_urdf.py` and `check_urdf.py` in `assets/mycobot_280_m5/` | Verified | `check_urdf.py`: 0 failures, 2026-12-26. Imported into Isaac Lab by the user on 2026-12-27: upright and in one piece (screenshot), 0.85 kg, limits kept (read from the USD) |
| Full Franka reach training run (EXP-007) | Trained, not evaluated | TensorBoard events and 21 checkpoints in the run folder |
| `play` with a trained checkpoint and the viewer | Verified (watched, not measured) | the user, 2026-12-26: "it worked, the arms reach the target then snap back" |
| 2026-12-26 URDF session committed and pushed | Verified | commit `a87871b`; `git_sync.sh` on 2026-12-28: `RESULT: up-to-date`, ahead 0, behind 0 |
| Joint range test, `sim/joint_range_test.py` | Verified (simulation) | run by the user, 2026-12-27: every joint reached every target, at most 0.36° error at rest (environment_setup.md section 8) |
| Track design and fixed-plan test, `sim/buzz_track.py` and `sim/follow_track_test.py` | Verified (simulation) | run by the user, 2026-12-27: 0 touches both ways, smallest gap 20.6 mm |
| Our own tasks, `sim/ring_task/`: `MyCobot-Ring-Reach`, `MyCobot-Buzz-Wire`, `MyCobot-Buzz-Wire-Errors` | Verified (they train); the warm-up only smoke-tested | EXP-008 to EXP-022. `sim/check_ring_task.py`: 16 checks, `sim/check_track_game.py`: 69 checks, both 0 failures on 2026-12-29, without physics steps |
| 800 random tracks (600 training, 100 validation, 100 test), `sim/make_tracks.py` | Verified | fixed seed; the arm can follow all of them (kinematics). The file is not in Git |
| Simulated real-arm errors, `sim/ring_task/arm_errors.py` (D-015) | Implemented; sizes not verified | the delay and the staying behind are measured on joint 6 of arm B (2026-12-28); the other sizes are guesses |
| Scoring program, `sim/score_track_game.py` | Verified | used for EXP-010 and EXP-014 to EXP-022 |
| Trained game policies | Evaluated (simulation, validation tracks) | section 10 |
| The policy on the real arm: `sim/pack_policy.py`, `hardware/mycobot/policy_brain.py`, `play_policy.py`, `pretend_arm.py` (D-018, D-020) | **Verified:** in the air (EXP-023, EXP-024) and with ring and track (EXP-025 to EXP-029) | `sim/check_policy_brain.py`: 5 checks, 0 failures (2026-12-29; `policy_brain.py` has not changed since). With the joint 6 correction the policy decides the same on 1885 recorded readings (2026-12-30). Rehearsals with a pretend arm. No unit tests |
| Touch counter, `hardware/buzz_wire/buzz_wire.ino` | Verified on the real ring and track | 5 taps, 5 touches on the bench (2026-12-27). Real game: four counts on Hard and one on Brutal, pasted by the user (EXP-025, EXP-028); it still beeped in a test by hand after a silent lap (EXP-027). The user made the buzz lower, 1000 instead of 4000 Hz |
| Delay tests, `hardware/mycobot/read_speed_test.py` and `delay_test.py` | Verified (run on arm B, 2026-12-28: the first once, the second twice) | environment_setup.md section 9; every reading of the second run is in `hardware/mycobot/measurements/` |
| Plain-language documentation in all project code | Done | the user's request, 2026-12-27. In the five older scripts only documentation changed (their code compared equal to `a87871b`) |
| Stream test, `hardware/mycobot/stream_test.py` | Verified (run on arm B five times, 2026-12-28) | environment_setup.md section 9; the messages are in `hardware/mycobot/measurements/` |
| The work of 2026-12-27 and 2026-12-28 committed and pushed | Verified | commits `c663eae`, `0b132b4`, `3e201dd` and `64eb431`; `git_sync.sh` on 2026-12-29: `RESULT: up-to-date`, ahead 0, behind 0 |
| The work of 2026-12-28 and 2026-12-29 committed and pushed | Verified | commits `edb09fb` and `e7c921f`; `git_sync.sh` on 2026-12-30: `RESULT: up-to-date`, ahead 0, behind 0 |
| The first real games of 2026-12-30 committed and pushed | Verified | commit `0531138`; `git_sync.sh` on 2026-12-30: `RESULT: up-to-date`, ahead 0, behind 0 |
| The game with a real ring and track | Evaluated on three tracks, 30 mm ring | section 10, EXP-025 to EXP-029 |
| Claude removed from the commit messages | Done on this computer; on GitHub after the user's push | 2026-12-30, at the user's request: the last 8 commits got new numbers, files unchanged (D-021) |
| The full D-015 experiment | Planned; first result in simulation (EXP-014, EXP-015) | section 10 |

## 9. Training runs completed

| ID | What | Status | Source |
|---|---|---|---|
| EXP-001 | Cartpole smoke test: `Isaac-Cartpole-Direct`, 64 environments, 10 iterations, seed 42, Newton | trained-not-evaluated (pipeline check; not meant to be evaluated) | [docs/experiment_log.md](docs/experiment_log.md) |
| EXP-002 to EXP-005 | Franka reach speed tests: 512, 1024, 2048 and 4096 environments, 20 iterations each, seed 42 | trained-not-evaluated (speed tests; not meant to be evaluated) | [docs/experiment_log.md](docs/experiment_log.md) |
| EXP-006 | Franka reach with the viewer open: 1024 environments, 100 iterations, seed 42 | trained-not-evaluated | [docs/experiment_log.md](docs/experiment_log.md) |
| EXP-007 | Full Franka reach run: 4096 environments, 1000 iterations, seed 42 | trained-not-evaluated | [docs/experiment_log.md](docs/experiment_log.md) |
| EXP-008, EXP-009 | Smoke tests of our own two tasks: 64 environments, 10 iterations | trained-not-evaluated (pipeline checks) | [docs/experiment_log.md](docs/experiment_log.md) |
| EXP-010 | Buzz wire game, first full run, perfect arm: 1500 iterations | evaluated | [docs/experiment_log.md](docs/experiment_log.md) |
| EXP-011 | Perfect arm for D-015, first attempt | failed (NaN at the start, fixed) | [docs/experiment_log.md](docs/experiment_log.md) |
| EXP-012 | Perfect arm, second attempt: 1500 iterations, strict penalties from the start | trained-not-evaluated (did not learn the game well) | [docs/experiment_log.md](docs/experiment_log.md) |
| EXP-013 | Perfect arm, 400 iterations, gentle penalties throughout | trained-not-evaluated | [docs/experiment_log.md](docs/experiment_log.md) |
| EXP-014 | Perfect arm, 400 iterations, gentle then strict | evaluated | [docs/experiment_log.md](docs/experiment_log.md) |
| EXP-015 | Arms with errors, 400 iterations, gentle then strict | evaluated | [docs/experiment_log.md](docs/experiment_log.md) |
| EXP-016 | Arms with errors, 20 decisions a second, measured delay, 400 iterations | evaluated | [docs/experiment_log.md](docs/experiment_log.md) |
| EXP-017 to EXP-020 | The same with a smaller ring: holes of 40, 30, 20 and 10 mm | evaluated | [docs/experiment_log.md](docs/experiment_log.md) |
| EXP-021, EXP-022 | Holes of 30 and 20 mm again, with tight arms and expensive shaking (D-017), 1000 iterations | evaluated | [docs/experiment_log.md](docs/experiment_log.md) |

Runs of a policy on the real arm, not trainings: EXP-023 to EXP-029 (section 10).

EXP-001 to EXP-005 are too short to show learning, and EXP-006 had only started to learn. EXP-007 learned the task: its training
success rate was 0.99 at iteration 150 and 1.00 over the last 50 iterations, with a position error of 0.047 m (TensorBoard). These
are training metrics from one seed, not an evaluation. EXP-010 to EXP-022 used 4096 environments and seed 42.

## 10. Evaluation procedures and results

The table is from simulation, on the 100 validation tracks, 10 tries of 20 s each (`sim/score_track_game.py`, run by the user; sources and
conditions in the experiment log). The 100 test tracks are **unused** and stay so until the final score.

| Policy | Clean tries, perfect arm | Clean tries, arms with errors |
|---|---|---|
| EXP-010, `model_200` to `model_1499` (older code, not comparable with the two below) | 100% | no valid score |
| EXP-014, `model_399` (practised on a perfect arm) | 98.0% | 61.3% |
| EXP-015, `model_399` (practised with errors) | 100% | 99.8% |
| **EXP-016, `model_399`** (20 decisions a second, measured delay; not comparable with the rows above) | 100% | 99.8% |
| EXP-017, `model_399` (as EXP-016, ring with a 40 mm hole) | 100% | 99.9% |
| EXP-018, `model_399` (as EXP-016, ring with a 30 mm hole) | 74.0% | 94.0% |
| EXP-019, `model_399` (as EXP-016, ring with a 20 mm hole) | 0.0% | 87.0% |
| EXP-020, `model_399` (as EXP-016, ring with a 10 mm hole) | 0.0% | 0.0% |
| EXP-021, `model_999` (30 mm hole, trained so that shaking does not pay, D-017) | 98.0% | 95.6% |
| EXP-022, `model_999` (20 mm hole, same training) | 100% | 84.0% |
| **EXP-022, `model_999`, playing with a 30 mm ring** | not scored | **100%** |
| **EXP-022, `model_999`, playing with a 40 mm ring** | not scored | **100%** |

**On the real arm** (arm B, EXP-022's policy, full speed, in the air without a ring and a track; one try each, by the arm's own readings):

| Run | Track | There and back | Ring's middle off the track, median / worst | Space a 40 / 30 mm ring would have kept |
|---|---|---|---|---|
| EXP-023 | the 385 mm design in `sim/buzz_track.py` | yes, 16.6 s | 1.3 / 3.6 mm | 11.0 / 7.2 mm |
| EXP-024 | Extra hard, 425 mm | yes, 19.4 s | 1.8 / 5.6 mm | 3.8 / 0.5 mm |

**With a real ring and track** (arm B, EXP-022's policy, 30 mm ring, full speed, 2026-12-30; one lap is there and back):

| Run | Track | What was different | Laps | Touches | Least space for a 30 mm ring, by the arm's readings |
|---|---|---|---|---|---|
| EXP-025 | Hard, 368 mm | the ring sat about 45 degrees turned | 6 | 6, 5, 7 and 4 in the four counts pasted (1020 to 1328 ms) | 5.8 mm if the ring had stood straight |
| EXP-026 | Hard | joint 6 corrected | 7 | **none heard** | 5.6 mm |
| EXP-027 | Extra hard, 425 mm | joint 6 corrected | 7 | **none heard** | 0.3 mm |
| EXP-028 | Brutal, 406 mm | the planned start pose | 3 | one long touch near the start of each lap (1650 ms in the one counted) | −1.7 mm |
| EXP-029 | Brutal | a better start pose | 8 | **none heard** | 1.8 mm |

- "None heard" is by the user's ears. The counter's own output was pasted only for EXP-025 and EXP-028. One lap each of EXP-026 and EXP-027 was filmed, and their sound has no buzz.
  The buzzer was tested by hand after the first lap of EXP-027, and it beeped.
- There are 3 to 8 laps per case, one policy and one seed. No pass mark was set beforehand, so this is not yet the measured finding of D-015.

- One seed per policy. 400 iterations each for EXP-014 to EXP-020, 1000 for EXP-021 and EXP-022.
- A test without physics, one error at a time, shows that almost only the delay matters: EXP-014 had 66.3% clean tries with the delay alone
  and 98.5 to 98.8% with each of the others. The delay simulated then was shorter than arm B's (section 11).
- The stock Franka policy (EXP-007) was only watched, not measured.

## 11. Bugs, blockers, limitations and risks

Nothing here stops the game from being played. The most important ones come first.

### Open problems, risks and facts to account for

| Item | Status | Notes |
|---|---|---|
| **On the real arm the ring sits about 45 degrees away from where the simulation has it** | Worked around in software (D-020); cause open | Turned about its own stick. It caused the touches of EXP-025. `play_policy.py` turns joint 6 by 45 degrees more (`RING_TURN_DEG`). **That is right only while the ring's plate sits in the holes used on 2026-12-30, or half a turn away.** Mark the plate and the end plate with a pen. Possible causes: joint 6's zero, or the plate's place on the motor (hypotheses) |
| `play_policy.py` does not notice a touch | Open | The Arduino is not connected to it yet. The user must watch and stop it |
| Little room on the harder tracks | Risk | By the arm's own readings a 30 mm ring had only 0.3 to 1.0 mm to spare on Extra hard (EXP-027) and 1.8 mm on Brutal (EXP-029), and still no beep was heard. A ring or rod that sits a little differently could touch |
| **The ring must come off before the arm is folded** | Fact to account for | In the 3D models the ring comes within 0.2 to 0.3 mm of the arm in the folding route (2026-12-30). Take the rod out, then the ring off, then fold |
| Arm B stopped answering for 3.0 s once | Open | 2026-12-28, in the last turn of the second delay test; the movement was completed. Cause unknown. Any program that plays the game must stop the arm when readings stay away |
| A question sent right after an order often gets no answer | Fact to account for | In 13 of 20 turns. `pymycobot` then waits about 215 ms before it asks again. A reader of our own with a shorter wait (`stream_test.py`) avoids the long wait, but not the lost questions |
| Between laps on Brutal the ring waits about 9 mm off the middle | Open, small | By the arm's readings 1.8 to 2.4 mm of space for a 30 mm ring at the very start (EXP-029) |
| A rod can go into the posts turned over | Fact to account for | It happened with Hard on 2026-12-30: the user turned it round. Mark each rod's right end |
| The strength of the posts, the slot joint and the ring's stick is not checked | Risk | Only fits and spaces were calculated (D-019). They held through the 31 laps of 2026-12-30, with touches of up to 2.5 s |
| The ring is not kept square to the track | Open | The stricter penalty did not improve it (EXP-013 against EXP-014) |
| The arm's own parts are not checked against the track during training | Risk | The scoring program checks a sample of poses and found no hits (EXP-010, EXP-014, EXP-015). It is not a complete check |
| EXP-014's policy touches on validation tracks 7 and 24 in every try | Open | On a perfect arm, about 4.8 s after the start. Look at it again after the next training |
| The simulated motors are not matched to arm B | Risk (sim-to-real) | Importer defaults: 100 N·m/rad, damping 1. The weakest simulated motors (0.3 times that) sag by roughly 1.2° (estimated), more than was measured |
| The distance from the clamped edge to the arm's centre is calculated, not measured | Low risk | 55 mm in `sim/arm_model.py`. The user has been asked for it. The game does not depend on it: the track is fixed to the mount |
| EXP-010's policies do not work with the current code | Fact to account for | Joint speeds are now averages over a decision. `score_track_game.py` refuses older policies. `score_validation_model_200.json` and `_1499.json` in EXP-010's folder hold invalid zeros; the valid numbers are in the experiment log |
| The Isaac Lab checkout follows a branch (`release/3.0.0`) | Risk (reproducibility) | `git pull` in `C:\dev\IsaacLab` would change the code under every later run. Do not pull without recording the new commit (D-005). Each run folder's `git/IsaacLab.diff` records the commit it ran on |
| The adapter's polarity symbol and model number are not read | Low risk | SANSUN, label 12V 5A. Measured +12.24 V unloaded (the user, 2026-12-16; probe orientation not stated). Arm B's servos report a positive 12.2–12.3 V on it, which a reversed supply would not give (inference). The plug works in arm B's socket; its fit was not described |
| The desk mount's slow test in its new place has no recorded output | Low risk | The user said it was done (2026-12-30); neither the output nor whether the new bottom half was on is recorded. The full-speed games ran on it without a reported problem. Straight sideways (±90°), backwards over the clamps and heavier loads are untested. The table stands on carpet and shook very slightly on one move (the user, 2026-12-26) |
| The arm's DC socket size and label polarity are not measured | Low risk | The SANSUN plug powers arm B, so it fits well enough to make contact. Elephant Robotics' parameters page gives 6.5 × 2.0 mm, most guides 5.5 × 2.1 mm. Neither arm's polarity symbol has been read |
| Arm B stops up to about 0.9° from its targets | Risk (sim-to-real) | Joint 6 always stops 0.59 to 0.62° short, in the direction of the movement (2026-12-28, 10° turns at speed 15). Joints 1 to 3: up to 0.88° (2026-12-26, single readings). The simulation now does the same, 0.5 to 0.9° (2026-12-28) |
| The firmware's flange height and the URDF's differ by about 10 mm with the arm upright | Open, but harmless for the game | 420.3 against 410.6 mm; 6.2 mm total difference when folded (2026-12-26). At the start of the Easy track the model is right to about 1 mm (ruler, 2026-12-30). Cause unknown |
| The stock reach task accepts a 5 cm error | Fact to account for | An episode ends in success within 0.05 m and 0.2 rad, so EXP-007's error stays near 0.047 m. The myCobot task needs a tighter tolerance |
| Runs with the same seed are not identical | Fact to account for | EXP-003 and EXP-006 drifted apart from iteration 2 (training_protocol.md section 8). Experiments need several seeds |
| The mount's strength over time is not tested | Risk | It held at full reach on 2026-12-26 with 8 pins. Check the pins, bolts and clamps before each session. Four 4.4 mm holes at ±22 mm are a possible screw fixing (untested) |
| myCobot 280 servos: position control only, limited accuracy and command rate | Risk | Partly measured (2026-12-28): answers take 13.0 ms (about 75 a second), and an order takes 140 to 225 ms to show. It follows at most 23 orders a second (D-016), and joint 6 at least 47 degrees/s. Still to measure: the other joints (TODO P3) |
| Arm B's servos run at two voltages: joints 1–3 read 12.2–12.3 V, joints 4–6 read 7.4–7.6 V | Fact to account for | `get_servo_voltages`, 2026-12-16. The wrist servos are probably a lower-voltage type fed through a converter inside the arm (hypothesis). A replacement servo must match its joint's group |
| A touch in the game is calculated, not simulated | Fact to account for | The ring and track do not push each other in the simulator, and the check runs 20 times a second. Real contact is not modelled |
| The simulated masses, speed limit (3.14 rad/s) and torque limits (5 and 1.5 N·m) are estimates | Risk (sim-to-real) | No published speed or torque was found (2026-12-26). Replace them with measurements on arm B (TODO P3). The ring and stick have no weight in the simulation |
| 8 GB VRAM | Low risk so far | The Franka reach peaked at 792 MiB with 4096 environments (EXP-005, `nvidia-smi` samples one second apart). The game showed 3146 MiB in one sample during start-up, with SolidCraft open (EXP-010); its peak was not recorded. Isaac Sim's 16 GB minimum does not apply to the Newton-only install |
| 31.7 GB RAM vs Isaac Sim's 32 GB minimum | Low risk | Applies only if Isaac Sim is added. Avoid other heavy apps during simulation |
| The repo is in OneDrive and its path has spaces | Risk (mitigated) | Isaac Lab and its logs live at `C:\dev\IsaacLab` (D-006, Accepted). Project code that runs from this repo must write its logs outside OneDrive |
| Minor warnings in EXP-001 from stock code | Low risk | A Newton `FutureWarning` about shape-color replacement, and RSL-RL `UserWarning`s that `obs_groups` is empty (it falls back to the `policy` group). Revisit if they appear in this project's own task |

### Solved (kept as a record)

| Item | Status | Notes |
|---|---|---|
| **The simulated delay was shorter than arm B's** | Resolved in simulation (2026-12-28): EXP-016 learned and was scored with the measured delay | Until EXP-015: readings 0 to 67 ms late (0 to 2 decisions). Measured on 2026-12-28: 140 to 225 ms from an order to the first visible movement (4 to 7 decisions), for single orders from standing still, and about 230 to 290 ms in a stream of 30 orders a second, which the arm cannot keep up with (next row). Now 1 to 3 decisions of 50 ms. Before EXP-016, no policy should run on the arm |
| **Arm B cannot keep up with 30 orders and 30 questions a second** | Resolved: the game now decides 20 times a second (D-016) | Stream test, 2026-12-28: 41 to 43% of the orders got no receipt, and 47 to 49% of the questions were never answered. At 10, 15 and 20 a second nothing was lost (joint 6 only). With all six joints in every order, 20 to 23 a second still lost nothing, and 24 lost 5% of the questions |
| **The first policies for the 30 and 20 mm rings (EXP-018, EXP-019) shake** | Resolved in simulation (2026-12-28): in the exam on perfect arms, 0.8 and 2.2% of the orders of the new ones (EXP-021, EXP-022) turn back | Found on 2026-12-28 (EXP-017 entry): on perfect arms 64 to 70% of their joint orders turn back at the next decision, and the 20 mm policy fails every try. Joints that stay behind hide it in simulation. Do not run EXP-018 and EXP-019 on the real arm |
| The height of the track's legs | Resolved (2026-12-30) | At the start of Easy the end plate's underside is 186.7 mm above the table by ruler and 187.4 to 188.1 mm by our model, so the printed legs are right (environment_setup.md section 9) |
| **The planned start pose touches on Brutal** | Resolved for the real arm (EXP-029, D-020) | The ring can be at the start with the arm bent in different ways. The policy soon left the planned pose, and the ring touched the rod meanwhile (EXP-028). `choose_start()` now plays two laps in its own sums first, and takes the pose in which a lap ends if the planned one is too tight. For Extra hard it would now also choose the other pose; that is only rehearsed, because EXP-027 was played before |
| `--stay` once swung the arm back with the rod in | Resolved (2026-12-30) | The agent's mistake: about five touches after each lap of EXP-028. Now the rod may stay in only for moves of at most 45 degrees per joint that keep enough space; otherwise the program asks for the rod to be taken out |
| `play_policy.py` refused the Brutal track | Resolved (2026-12-30) | `TABLE_HALF_W` in `mount_reach_test.py` was half of the table's shorter side. It is now 381 mm, half of the 762 mm long side on which the mount sits |
| Isaac Lab's `quat_from_matrix` returns NaN for slightly inexact rotations | Resolved (worked around) | EXP-011. Training switches on TF32, a faster and less exact multiplication. Our code now uses quaternions, and `check_track_game.py` tests with TF32 |
| Strict penalties from the start stop the arm from learning | Resolved | EXP-012; a gradual change works (EXP-014) |
| Restarting only some arms crashed, and with errors a try began with a jump of up to 8.6 mm | Resolved (2026-12-27) | Both found and fixed before EXP-015; `check_track_game.py` covers them |
| Four WhatsApp photos of the user's were in the repository root | Resolved (2026-12-29) | Moved to `hardware/mycobot/photos/`, which Git ignores. They hold no location or other EXIF data |
| NVIDIA driver 592.15 vs Isaac Lab's minimum | Resolved (2026-12-18) | The 3.0.0 docs at the tag ask for 580.88 or newer on Windows. The 595.97 recorded on 2026-10-29 came from the `main` branch docs (environment_setup.md section 2). EXP-001 trained on 592.15, and the audit passes. Update the driver only if a CUDA or driver error appears, or before moving past 3.0.0. One user report (not official) describes Isaac Sim 5.1 GUI crashes on an RTX 5070 Ti with driver 595.79, a reason not to update without need |
| Isaac Lab runs crash at start-up with `UnicodeEncodeError` ('charmap' codec) when their output is redirected to a file | Resolved (workaround) | EXP-001 attempt 1. The start-up summary contains non-ASCII characters, and Python on Windows writes redirected output as cp1252. Set `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8` before such runs (training_protocol.md section 2). An interactive PowerShell window is probably unaffected (hypothesis; the user's own `--help` run printed fine) |
| `ISAACLAB_PATH` was not visible in VS Code's shells | Resolved (2026-12-18) | Visible since VS Code was restarted: the audit finds the checkout without it being passed by hand |
| **Arm A: the joint 3 servo failed on the first power-up (2026-12-12): it overheated and an electrolytic capacitor inside it burst** | Closed (2026-12-28): the user retired arm A | The 2026-12-12 sequence (black screen, blinking adapter light, one hot motor, a smell of hot plastic, a burst capacitor found inside) is in environment_setup.md section 9. On 2026-12-16 the user said the failed motor is **joint 3**. **Cause classified as most likely a fault inside that servo**, not the adapter. Evidence (2026-12-16): the adapter reads +12.24 V unloaded; arm B, the same model with the same "DC 12 V 60 W" label, runs normally on it; arm B's joint 3 is one of its 12 V servos (reads 12.2 V), so arm A's joint 3 was most likely fed its normal voltage. Not confirmed: the capacitor's printed voltage (the user read "25 or 250"), the multimeter probe orientation, and arm A's internal wiring. Arm A stays unpowered until a joint 3 servo is fitted. The other five servos are untested |
| Arm B's base boots into Wi-Fi mode, so USB commands get no reply | Resolved (procedure) | On power-up it tries Wi-Fi (fails), then shows the "Basic Transponder" menu with **WLAN Server** selected. In that mode every query returned −1, and the debug log showed the request `fe fe 02 20 fa` sent three times with zero bytes back. Selecting **USB UART** (UP, then OK) gives "connect test Atom:ok", after which all queries answer. Arm B powered on when the adapter was plugged in; no button press was reported. Procedure in environment_setup.md section 9 |
| Error information 2 on arm B | Resolved (explained) | It means joint 2 is past its limit. The arm had been folded to −141.76° (limit ±140°). The code stayed after the joint was back in range and blocked no move |
| Error information 19 on arm B: joint 2 did not move | Resolved (2026-12-29) | First real run of `play_policy.py` (user, 2026-12-28): it stopped at the first unfolding step, before the policy played. The arm stood at [−6.67, 7.11, −26.54, −136.4, 1.84, 113.55] and joint 2 did not move at all. `pymycobot` says 16 to 19 is collision protection. In the simulation's shapes the end plate touches the upper arm in that pose, and still did after each of the first four planned moves; so the arm probably refused (inference). The program now opens joint 4 first in such a pose. On 2026-12-29 the arm unfolded from a similar pose (joint 4 at −136.7°, joint 3 at −0.4°) in the new order without an error (EXP-024). `mount_reach_test.py` still unfolds joint 2 first: use `play_policy.py --home` before it |
| The user's photos and LEGO STLs | Resolved (2026-12-18) | The photos are in `hardware/mycobot/photos/` and the two STLs in `cad/lego/`; Git ignores both folders, so they stay local. The user downloaded the STLs, and their source and licence are not recorded. They were pushed in `a00f256` and removed the same day (section 8). GitHub may keep the erased commit reachable by its hash for a while (general knowledge); the repo is private |
| The Franka reach's penalties jump at iteration 188 | Resolved (observed) | In EXP-007 the reward dipped from −0.06 (iteration 185) to −0.28 (iteration 200) and was positive by iteration 250 |
| Elephant Robotics' docs contradict themselves on the voltage (12V 5A in the specs table, "8.4V 5A" adapter in the socket text) | Resolved for both arms | Arm A's base label reads "12V 60W" (2026-12-07) and arm B's "DC 12 V 60 W" (2026-12-16). Trust the label over the docs for any future replacement |
| The mount needs four M3 × 25 mm bolts and four M3 nuts | Resolved (2026-12-26) | The user bolted the halves together; the bolt size used was not stated |
| The arm could tip over when it reaches out | Mitigated (2026-12-26) | It is on the clamped mount. The user wants to avoid damaging arm B (2026-12-16) |
| Importing the myCobot URDF into Isaac Lab 3.0 | Resolved (2026-12-27) | The user ran it; command and result in environment_setup.md section 8 |
| Isaac Lab 3.0 may not ship a Franka reach task with a Newton preset | Resolved (2026-12-18) | `Isaac-Reach-Franka` runs on Newton (EXP-002 to EXP-006) |
| The Isaac Lab and Isaac Sim facts in the docs were fetched on 2026-10-29 | Resolved (2026-12-18) | Re-checked: 3.0.0 is still the newest release, and `release/3.0.0` has later bug fixes but no new tag. The website docs show `main`, which has moved past 3.0.0, so read the docs at the tag |
| The official myCobot 280 M5 URDF has no masses, placeholder limits, a G Base mesh, and a wrong `Y_UP` tag on six of seven meshes | Resolved in the corrected copy (2026-12-26) | Fixes are listed in [assets/mycobot_280_m5/README.md](assets/mycobot_280_m5/README.md) |
| Newton's own URDF reader ignores the velocity limit | Resolved for our use | It loaded as 1,000,000 rad/s (2026-12-26). The USD that Isaac Lab's importer writes keeps the limit (2026-12-27) |
| The original brief says "my PyTorch CUDA build suggests I have one", but the only PyTorch found is a CPU build | Resolved as a fact | An NVIDIA GPU exists (verified). Isaac Lab's uv setup installs its own CUDA PyTorch |
| `gh auth status` still shows the old account name `nuhshaheer-2007` | Cosmetic | Fetching and `gh repo view` work. The CLI caches the login name locally |
| `uv` is not installed | Resolved (2026-12-18) | uv 0.14.0 installed. `release/3.0.0` does not pin a uv version (`[tool.uv]` in its `pyproject.toml`). The first `uv run --locked` did not change `uv.lock` (`git status` clean afterwards) |

## 12. Checkpoints and experiment artifacts

Twenty-two run folders exist, outside Git (D-003); the audit on 2026-12-30 matched all of them to the experiment log. All can be
regenerated with the commands in their entries.

- EXP-001: `C:\dev\IsaacLab\logs\rsl_rl\cartpole_direct\2026-12-18_19-44-22_exp001_smoke`. Console logs, VRAM samples and the
  wrapper script are in `C:\dev\IsaacLab\logs\console\`. Its only value is as a pipeline check.
- EXP-002 to EXP-006: in `C:\dev\IsaacLab\logs\rsl_rl\reach_franka\`. The speed tests hold `model_0.pt` and `model_19.pt`.
  EXP-006 (`2026-12-18_21-34-34_viewer_1024`) holds `model_0.pt`, `model_50.pt` and `model_99.pt`; the last is only
  partly trained.
- EXP-007 (`2026-12-26_18-36-07_exp007_full`, same folder) holds 21 checkpoints. `model_999.pt` is the project's first fully
  trained policy. Its `exported` subfolder holds `policy.pt` and `policy.onnx`, written at 18:56 on 2026-12-26, after training ended.

- EXP-008: `C:\dev\IsaacLab\logs\rsl_rl\mycobot_ring_reach\2026-12-27_20-29-06_smoke`.
- EXP-009 to EXP-022: in `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\`. **The policy that plays the real game is `model_999.pt` in
  `2026-12-28_20-56-53_ring20mm_smooth` (EXP-022).** For the 50 mm ring: `model_399.pt` in `2026-12-28_17-43-27_exp016_errors_20hz`. Older ones, for the 30 a second game: `model_399.pt` in
  `2026-12-27_23-17-13_exp014_stricter` and `2026-12-27_23-56-36_exp015_errors_short`, each with its `score_validation_*.json` files.
  EXP-011 saved no checkpoint.
- The tracks and goals (`sim/random_tracks.npz`, `sim/ring_goals.npz`) are not in Git. `sim/make_tracks.py` and `sim/make_goals.py` make them
  again with a fixed seed.
- The imported robot is at `C:\dev\mycobot-usd`.
- `hardware/mycobot/policy_pack.npz` is EXP-022's policy packed with one track, **Brutal** since 2026-12-30. It is not in Git; `sim/pack_policy.py` makes it again.
- The readings of every run on the real arm are in `hardware/mycobot/measurements/play_policy_*.csv` (in the repository), 41 of them from 2026-12-30. The user's videos are not in the repository.

The real-arm readings of 2026-12-16 and 2026-12-28 are hardware checks, not experiments; they are recorded in environment_setup.md
section 9. The readings of the second delay test are in `hardware/mycobot/measurements/` (in the repository).

## 13. Unresolved design choices

- Decided on 2026-12-18 by the user, all Accepted:
  - D-005: Isaac Lab `release/3.0.0` pinned at a recorded commit, Newton physics, no Isaac Sim.
  - D-006: install at `C:\dev\IsaacLab`.
  - D-008: the build order, with the stock Franka reach task as a one-time pipeline test.
  - D-009: Windows 11 first.
  - D-012: the task, pointing a tip at a target around a box. Superseded by D-014 on 2026-12-27.
- D-007 (the RL library, RSL-RL) and D-010 (real-arm power and mounting) are Accepted since 2026-12-26: the full Franka run trained,
  and the mount passed its slow reach test.
- D-011 (Tentative): real-arm control from a separate Python 3.12 venv, `C:\dev\mycobot-venv`, with `pymycobot`.
- D-013 (Accepted 2026-12-27): the simulation model is a scripted, corrected copy of the official URDF.
- D-014 (Accepted 2026-12-27): the buzz wire game. Its sizes are still Tentative.
- D-015 (Accepted 2026-12-27): the experiment, training with against without real-arm errors. The error sizes are Tentative.
- D-016 to D-018 (Accepted 2026-12-28): 20 decisions a second; practice on tight arms with expensive shaking; how a policy runs on the real arm.
- D-019 (Accepted 2026-12-30): the printed track: legs that slide into the mount, and five rods that lift out.
- D-020 (Accepted 2026-12-30): the ring's 45 degree turn is corrected in software, and the program chooses the start pose.
- Open, not yet a decision:
  - how many seeds and iterations the D-015 comparison gets, and a pass mark for the real arm
  - how the policy should cope with the delay: only practise with it, or also be told its own recent orders
  - whether to use Weights & Biases in addition to TensorBoard
  - whether to move this repo out of OneDrive

## 14. Highest-priority next steps

See [TODO.md](TODO.md) for details and verification criteria.

1. **Agent and user:** finish the design of the experiment (D-015, TODO P4). The real game works now, so touches can be counted on the real arm: choose the track, the number of
   laps per policy and a pass mark. Brutal, or a smaller ring, looks most useful: on easier tracks both policies might play clean.
2. **User:** a perfect-arm run at 20 decisions a second, the other half of that comparison (TODO P3).
3. **Agent:** let `play_policy.py` read the touch counter, so that it can count and stop by itself.
4. **User at the arm:** mark how the ring sits with a pen. Any time: play Easy and Medium, and try the 40 mm ring.
5. **Agent and user:** find out why the end plate is 45 degrees off.

## 15. Last documented update

- 2026-12-30: the first real buzz wire games.
  - The user printed the rings, the legs, the bottom half and three rods, taped and wired them, and checked the height with a ruler.
  - Hard was played first with 4 to 7 touches a lap (EXP-025). The user said that the ring sat wrong. A video showed that it was turned by about 45 degrees; after a correction of joint 6 there were no more beeps (EXP-026).
  - Extra hard: seven silent laps (EXP-027). Brutal: a long touch at each start (EXP-028), gone with a better start pose (EXP-029: eight silent laps).
  - `play_policy.py` got `--stay`, the correction and the choice of the start pose (D-020). No training.
  - The user committed and pushed it (`0531138`) and called the project a big success. The state in this file and in the README was rewritten to say so, with solved problems moved to their own table.

- 2026-12-28 to 2026-12-29: a policy on the real arm, smaller rings, and the printed track.
  - The user found that arm B follows 20 orders a second. The game was changed to that pace (D-016) and trained again (EXP-016: 99.8% clean tries on arms with errors).
  - Smaller rings were trained and scored (EXP-017 to EXP-022). The policy that practised with a 20 mm ring (EXP-022) plays 100% of tries clean with a 30 or 40 mm ring.
  - It ran on the real arm twice, at full speed in the air (EXP-023, EXP-024).
  - The agent designed the ring, a stand that slides into the mount and five tracks (D-019), and made a Bambu Studio project, eight plates in the end. The user was printing plate 1.

- 2026-12-27 to 2026-12-28: catch-up, the buzz wire game and arm B's delay.
  - The user imported the robot. The task changed to a buzz wire game (D-014), and the experiment was chosen (D-015).
  - The agent wrote the scene, the game, the simulated errors, the checks and the scoring program. The user ran most tests and trainings.
  - Eight runs were recorded (EXP-008 to EXP-015). Three were scored on the validation tracks: practice with errors gave 99.8% clean tries on arms
    with errors, against 61.3% without.
  - The user measured arm B's delay. It is longer than simulated, so both policies have to be trained again.

- 2026-12-26 (second session): catch-up and the corrected myCobot URDF.
  - The agent built the corrected copy with a build script and a check script (D-013). The user has not run the import yet.
  - No training, evaluation or arm motion.

- 2026-12-26: mount test and the full Franka run.
  - The user assembled the mount and ran a slow full-reach test on arm B with a new script, then folded and powered off the arm.
  - The user trained the Franka reach in full (EXP-007) and watched the policy with `play`.
  - D-007 and D-010 became Accepted. No documented evaluation.

- 2026-12-25 to 2026-12-26: catch-up and desk mount design.
  - The agent designed the mount in SolidCraft at the user's request, from the dimensions of Elephant Robotics' own G Base mesh,
    and built a Bambu Studio project for the user's P1S printer.
  - The user chose 5.0 mm pin holes and reported that it is printing.
  - No training, evaluation or arm motion. EXP-007 is still the next run.

- 2026-12-18 (second session): catch-up, LEGO files and the Franka reach speed test.
  - The user's two downloaded LEGO STLs were removed from GitHub and its history; the local copies stay.
  - The user ran the Franka reach at 512, 1024, 2048 and 4096 environments (EXP-002 to EXP-005) and once with the viewer
    (EXP-006). 4096 was the fastest, at 122,990 steps per second.
  - The stock task's design was recorded in training_protocol.md, and stale text in several documents was corrected.
  - No evaluation. The full training run is left for the next session.

- 2026-12-18: catch-up, task choice and the Isaac Lab install.
  - The task was decided: point a tip at a target around a box (D-012). Grasping, a wrist camera and an Arduino
    contact sensor were discussed and deferred.
  - The user photographed and measured the base and the flange for the mount and the tip (their CAD).
  - The Isaac Lab release was re-checked: 3.0.0's driver minimum is 580.88, not 595.97, so no driver update is needed.
  - D-005, D-006, D-008's build order and D-009 were accepted.
  - The official URDF was found and reviewed.
  - The user installed uv 0.14.0 and Isaac Lab `release/3.0.0` `0e073af84`.
  - The Cartpole smoke test EXP-001 passed on its second attempt (the first hit a text-encoding error).
  - From now on the user runs the tests, with the agent explaining.

- 2026-12-16: catch-up and second-arm bring-up. The user was given a second myCobot 280 M5 (arm B, "DC 12 V 60 W").
  The SANSUN adapter measured +12.24 V and powered arm B with no heat. Arm B appeared as COM5 and, once set to USB
  UART mode, reported all six joints through `pymycobot` 4.0.8 in a new venv (D-011). Joint 6 moved 10° and back.
  Arm A's failed servo is joint 3; the cause is classified as most likely a fault in that servo. Two hardware scripts
  were added in `hardware/mycobot/`. No installation or training; the driver is still 592.15.

- 2026-12-12 (second session): catch-up. The SANSUN 12V 5A adapter arrived. On the arm's first power-up one servo
  overheated and a capacitor in it burst; the cause is not determined, and the arm stays unpowered. Stale commit
  references fixed. No installation or training; the driver is still 592.15.

- 2026-12-07 to 2026-12-12: catch-up and hardware-purchasing session.
  - The arm was identified as the myCobot 280 M5, with "12V 60W" on its base label.
  - The Talentcell battery pack was rejected in favor of a 12 V 5 A wall adapter, which the user ordered.
  - A 3D-printed mount with LEGO Technic pins is planned (D-010).
  - Stale commit references were fixed. No installation or training yet; the driver is still 592.15.

- 2026-11-17: catch-up session. Fixed the GitHub owner name after the account rename. The project switched from legged
  locomotion to the myCobot 280 arm (D-008). Windows-first was proposed (D-009). No installation or training yet.
- 2026-10-29: initial setup session, committed as `f23eb58` and pushed by the user.

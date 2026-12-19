# Project Status: isaac-sim-rl

> This is the authoritative snapshot of the project's current state. `/wrap` updates it at the end of every session.
> History lives in [docs/sessions/SESSION_LOG.md](docs/sessions/SESSION_LOG.md) and runs in
> [docs/experiment_log.md](docs/experiment_log.md).

**Last updated:** 2026-12-18, by session [2026-12-18-isaac-lab-install-and-task-choice](docs/sessions/2026-12-18-isaac-lab-install-and-task-choice.md)
**Code revision:** `227d6f2` on `main` (the 2026-12-16 second-arm commit), which is on GitHub (`origin/main`,
ahead 0 and behind 0 by `git_sync.sh` on 2026-12-18). This session's edits are uncommitted.
**Stage:** Phase 1, **build step 1 ("Install Isaac Lab") is done**, and build step 2 (the stock Franka reach task,
run once as a pipeline test) is next.
- **Verified:** Isaac Lab 3.0 (`release/3.0.0` at `0e073af84`, Newton physics, no Isaac Sim) is installed at
  `C:\dev\IsaacLab` and trains on this laptop's GPU. The Cartpole smoke test EXP-001 ran 10 of 10 iterations
  (section 9).
- No RL code of this project, no arm-task training run and no evaluation exists yet.
- **The task is decided (D-012):** point a 3D-printed tip at a target while avoiding a box, with the positions given
  as numbers.
- **Real arm:** arm B (a second myCobot 280 M5) works over USB and has moved joint 6. It must not make larger motions
  until a desk mount exists (D-010). Arm A is Blocked by a failed joint 3 servo (section 11).
- **How the user wants to work (2026-12-18):** they run tests and training themselves, and the agent walks them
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
  It is to point a tip at target positions while avoiding a box (D-012, Accepted 2026-12-18). The build order is
  Accepted (2026-12-18): a stock Franka reach run as a one-time pipeline test, then a myCobot environment written in
  this repo, then the real arm, then the experiment.
- **Stage:** Isaac Lab is installed and smoke-tested (EXP-001). The project-management infrastructure (Git repo,
  private GitHub remote, handoff documents, `/catchup`, `/wrap`) is Verified (2026-10-29 session log).

## 2. Task the robot is intended to learn

- **Pointing around a box (Planned; D-012, 2026-12-18):** move a pointer tip on the myCobot 280's flange to a commanded
  target position while avoiding a box on the desk. The positions of the target and the box are given to the policy as
  numbers (no camera). The baseline is the arm's built-in `send_coords`, which does not avoid obstacles. Whether target
  orientation is included is undecided. Grasping is deferred.
- **Stock pipeline test (Planned):** `Isaac-Reach-Franka`, which the installed 3.0 source registers in
  `isaaclab_tasks/core/reach/config/franka/`, with Newton as its default physics (read 2026-12-18, not run). Its
  defaults: 4096 environments, 1000 iterations of 24 steps each, 1/120 s physics step, decimation 4, 12 s episodes
  (`reach_env_cfg.py`, `rsl_rl_ppo_cfg.py`). It is a one-time check (D-008), not a phase of its own.
- The success criteria (metrics and thresholds) are **not defined yet**. Candidates are in
  [docs/training_protocol.md](docs/training_protocol.md) section 12.

## 3. Simulation environment and scene

- **Isaac Lab installed (Verified, 2026-12-18):** `release/3.0.0` at `0e073af84d22` (`v3.0.0-10-g0e073af84`) in
  `C:\dev\IsaacLab`, with its uv environment `.venv` (4.4 GB). The physics is Newton (`physics=newton_mjwarp`),
  without Isaac Sim (D-005, Accepted). EXP-001 ran on it.
- No scene of this project's own exists yet (**Planned**: the myCobot, a target and a box; D-012).
- Windows 11 first, with a Linux dual boot only if a trigger occurs (D-009, Accepted 2026-12-18).

## 4. Robot, assets, observations, actions, rewards

- **Real robots:** the user has two Elephant Robotics **myCobot 280 M5** arms (M5Stack variant). Neither came with
  kit accessories, and **no gripper is needed** for the reach task. Serial numbers are not recorded for either.
  - **Arm A** (the user's first, 2026-11-17): base label **"12V 60W"** (the user, 2026-12-07). **Blocked:** its
    joint 3 servo failed on the first power-up (2026-12-12) and must be replaced (section 11).
  - **Arm B** (given to the user on 2026-12-16; the user: "they said i could have it"): base label
    **"my cobot 280 m5, DC 12 V 60 W"** (the user). **Verified working** on 2026-12-16: it powers on with no heat,
    appears as **COM5** (CH9102 USB-serial chip), and reports joint angles, servo temperatures and voltages and
    firmware versions (Atom 7.2, base 2.4) through `pymycobot` 4.0.8. Joint 6 moved 10° and back on command.
    The user wants to avoid damaging it. It is the project's real arm from now on.
  - The SANSUN 12V 5A adapter measured **+12.24 V** unloaded (the user's multimeter, 2026-12-16) and runs arm B
    normally. A USB-C cable the user already had carries data.
  - **Still needed:** a desk mount (planned: 3D-printed, with LEGO Technic pins; D-010) before any motion larger
    than turning joint 6. The user's photos (2026-12-18) show a 5 × 5 grid of Technic holes and 8 plain holes under the
    base. The user does the CAD.
  - **Pointer tip (Planned, D-012):** designed by the user. It mounts on the joint 6 flange, which has a 3 × 3 grid of
    Technic holes and 4 brass inserts. The inserts' holes measure about 1.8 mm, and the user thinks they are M2; to be
    confirmed by test-fitting a screw.

  Details are in [docs/environment_setup.md](docs/environment_setup.md) section 9.
- **Simulation asset (found, not imported):** Elephant Robotics' official `mycobot_280_m5.urdf`, in
  `elephantrobotics/mycobot_ros2`, branch `humble`, commit `98fe056bdb9c`. It was read on 2026-12-18.
  - Its joint limits match arm B's firmware except joint 5: the URDF allows −155°/+160°, the firmware ±165°.
  - It has **no masses or inertias**, placeholder `velocity="0"` limits, and the G Base mesh on its root link.
  - Details are in environment_setup.md section 9. The firmware reports J1 ±168°, J2 ±140°, J3 ±150°, J4 ±150°,
    J5 ±165°, J6 ±180° (`get_joint_min_angle` / `get_joint_max_angle`, 2026-12-16).
- Observations, actions, rewards and terminations: none defined. For the stock task they will be copied from its config
  into [docs/training_protocol.md](docs/training_protocol.md) once it is confirmed.

## 5. RL algorithm and training framework

- PPO in Isaac Lab (D-008, Accepted, carried over from D-001).
- The library is **Tentative**: RSL-RL (`rsl-rl-lib` 5.5.1, installed, audit 2026-12-18). It ran Cartpole in
  EXP-001. D-007 becomes Accepted once an arm task trains with it.
- The training CLI flags are confirmed in [docs/training_protocol.md](docs/training_protocol.md) section 2.

## 6. Environment configuration and key hyperparameters

- Only EXP-001's smoke-test settings exist (64 environments, 10 iterations, seed 42; experiment log). Each run records
  its number of environments, timestep and PPO hyperparameters in the experiment log.

## 7. Simulation, physics, rendering and compute

Machine facts, **Verified** on 2026-10-29 by command output (details in [docs/environment_setup.md](docs/environment_setup.md)).
The OS, driver, uv and Isaac Lab rows were re-checked by `audit_project.sh` on 2026-11-17, 2026-12-07, 2026-12-12 and
2026-12-18.

| Item | Value |
|---|---|
| OS | Windows 11 Home 10.0.26300 (audit, 2026-12-07 to 2026-12-18); it was 10.0.26200 on 2026-10-29 |
| CPU / RAM | Intel Core i9-14900HX (24 cores, 32 threads) / 31.7 GB |
| GPU | NVIDIA GeForce RTX 5070 Laptop GPU, 8151 MiB VRAM, compute capability 12.0 (Blackwell); Intel UHD integrated GPU also present |
| NVIDIA driver | 592.15 (`nvidia-smi` reports CUDA 13.1 driver API), unchanged since 2026-10-29. It meets Isaac Lab 3.0.0's Windows minimum of 580.88 (audit PASS, 2026-12-18) |
| Isaac Lab | **installed 2026-12-18:** `C:\dev\IsaacLab`, `release/3.0.0` at `0e073af84` (`v3.0.0-10-g0e073af84`); Python 3.12.16 (uv-managed); `isaaclab` 28.0.2, `isaaclab_rl` 1.5.1, `isaaclab_tasks` 25.2.0, `newton` 1.6.1, `warp-lang` 1.17.0, `rsl-rl-lib` 5.5.1, `tensorboard` 2.21.0. **Isaac Sim not installed.** `ISAACLAB_PATH` is set for the user (`setx`); VS Code must be restarted before its shells see it (audit ENV, 2026-12-18) |
| uv | **0.14.0**, installed 2026-12-18 in `%USERPROFILE%\.local\bin` (on the user PATH) |
| PyTorch | in the Isaac Lab environment: **`2.11.0+cu130`**, `torch.cuda.is_available()` True, sees the RTX 5070 Laptop GPU at capability (12, 0); a GPU matrix multiply ran (2026-12-18). Elsewhere only `2.13.0+cpu` in Python 3.11 |
| Real-arm control environment | `C:\dev\mycobot-venv`: a venv from Python 3.12.2 (`py -3.12`) with `pymycobot` 4.0.8, `pyserial` 3.5, `numpy` 2.5.5 and `bleak` 3.1.0 (pip output, 2026-12-16; D-011, Tentative) |
| myCobot USB-serial driver | already present: arm B enumerates as "USB-Enhanced-SERIAL CH9102 (COM5)", manufacturer wch.cn, status OK (`Get-CimInstance Win32_PnPEntity`, 2026-12-16) |

Physics: Newton with the MuJoCo-Warp solver (`newton_mjwarp`), training without a window (D-005). No renderer or
camera is used. A viewer can be opened with `--viz newton_gl` (not tried yet).

## 8. Implemented features and completed milestones

| Item | Status | Evidence |
|---|---|---|
| Git repository (`main`) with `.gitignore` and `.gitattributes` | Verified | `git status`; audit shows no large or secret files would be published |
| Private GitHub repo `nuhshaheer/isaac-sim-rl`, set as `origin` | Verified | created 2026-10-29 as `nuhshaheer-2007/isaac-sim-rl`; the user renamed the account to `nuhshaheer` (stated 2026-11-17). On 2026-11-17 `gh repo view` resolved both names to `nuhshaheer/isaac-sim-rl`, PRIVATE |
| Initial setup committed and pushed | Verified | commit `f23eb58` (2026-10-29 11:16 -0400); `git_sync.sh` on 2026-11-17: ahead 0, behind 0; `gh repo view` pushedAt 2026-10-29T15:16:31Z |
| 2026-11-17 session (D-008 arm switch) committed and pushed | Verified | commit `4f59560` (2026-11-17 12:08 -0500); `git branch -r --contains 4f59560` lists `origin/main`; `git_sync.sh` on 2026-12-07: ahead 0, behind 0 |
| Both 2026-12-12 sessions committed and pushed | Verified | commits `3c435a0` (2026-12-12 18:43 -0500) and `b78e4ff` (2026-12-13 08:29 -0500); `git branch -r --contains b78e4ff` lists `origin/main`; `git_sync.sh` on 2026-12-16: ahead 0, behind 0 |
| 2026-12-16 session (second arm) committed and pushed | Verified | commit `227d6f2` (2026-12-16 23:19 -0500); `git branch -r --contains 227d6f2` lists `origin/main`; `git_sync.sh` on 2026-12-18: `RESULT: up-to-date`, ahead 0, behind 0 |
| Handoff documents (this file, TODO, decisions, background, setup, protocol, experiment log, session logs) | Verified | `check_docs.sh` reports 0 failures |
| `/catchup` skill and `git_sync.sh` | Verified | tested 2026-10-29 (see that session log); used for real on 2026-11-17: `RESULT: up-to-date`, no files changed |
| `/wrap` skill, `check_docs.sh` and `audit_project.sh` | Verified | tested 2026-10-29 (see that session log); run again for the 2026-11-17 session. On 2026-12-16 the audit's ARTIFACTS check was extended to flag photos and videos (`jpg`, `jpeg`, `png`, `heic`, `webp`, `mov`) after it missed an untracked JPEG. On 2026-12-18 its driver threshold changed from 595.97 to 580.88 (D-005), and with `ISAACLAB_PATH` set it reported the checkout, its revision, the package versions and the EXP-001 run folder |
| `git push` / `git clean` / `git reset --hard` deny rules in `.claude/settings.json` | Implemented, unverified | the JSON is valid; enforcement deliberately not tested, because that would mean running `git push` |
| uv 0.14.0 | Verified | installed by the user 2026-12-18; `uv --version` (the user) and `uv.exe --version` (the agent) |
| Isaac Lab 3.0 installation (`release/3.0.0` `0e073af84`, Newton, no Isaac Sim) at `C:\dev\IsaacLab` | Verified | cloned and `uv run --locked isaaclab train --help` run by the user (156 packages, lock file unchanged: `git status` clean); PyTorch CUDA and Warp GPU checks; EXP-001 trained |
| Cartpole smoke test (EXP-001) | Verified (pipeline only) | 10 of 10 iterations, exit code 0, checkpoints `model_0.pt` and `model_9.pt`; attempt 1 failed on a text-encoding error (section 11) |
| Training CLI flags for RSL-RL in Isaac Lab 3.0 | Verified | `uv run --locked isaaclab train --rl_library rsl_rl --help`; recorded in training_protocol.md section 2 |
| Official myCobot 280 M5 URDF located and reviewed | Verified (read only) | `gh api`, `mycobot_ros2` `humble` `98fe056bdb9c`; review in environment_setup.md section 9. Not imported |
| Task choice: point a tip around a box (D-012) | Accepted decision | the user, 2026-12-18 |
| myCobot 280 M5 identified (variant, power rating, accessories) | Verified | the user's statements and the base label "12V 60W" (2026-12-07); see environment_setup.md section 9 |
| 12 V power adapter received and checked | Verified | SANSUN brand, label 12V 5A (the user, 2026-12-12 and 2026-12-16). Measured +12.24 V unloaded with the user's multimeter (the user, 2026-12-16), and it runs arm B with its 12 V servos reading 12.2–12.3 V. Model number and polarity symbol still not read |
| Arm A bring-up | Blocked | Joint 3's servo failed on the first power-up (2026-12-12); most likely a fault in that servo (section 11). Needs a replacement servo |
| Arm B power-up and USB connection | Verified | 2026-12-16: powers on cool with a steady adapter light (the user); COM5 appears only after the USB-C cable is connected (`[System.IO.Ports.SerialPort]::GetPortNames()` before and after); replies to `pymycobot` queries once the base menu is set to USB UART (`hardware/mycobot/read_arm_state.py` output in the 2026-12-16 session log) |
| Arm B first commanded motion | Verified (one trial) | 2026-12-16: `hardware/mycobot/nudge_j6.py` turned joint 6 from 63.54° toward 73.54° (reached 72.94°) and back toward 63.54° (reached 64.24°) at speed 15; the other joints did not change; the user saw it move both ways |
| Real-arm helper scripts `hardware/mycobot/read_arm_state.py` and `nudge_j6.py` | Verified (run on arm B: `read_arm_state.py` twice, `nudge_j6.py` once) | Python syntax check in the 2026-12-16 `/wrap`; no unit tests |
| Desk mount (D-010) | Planned (the user's CAD) | the underside photo and the LEGO reference STLs are recorded in environment_setup.md section 9 |
| Pointer tip (D-012) | Planned (the user's CAD) | requirements in TODO P0-hardware |
| Stock Franka reach test, myCobot environment, sim-to-real test, research experiment | Planned | — |

## 9. Training runs completed

| ID | What | Status | Source |
|---|---|---|---|
| EXP-001 | Cartpole smoke test: `Isaac-Cartpole-Direct`, 64 environments, 10 iterations, seed 42, Newton | trained-not-evaluated (pipeline check; not meant to be evaluated) | [docs/experiment_log.md](docs/experiment_log.md) |

EXP-001 shows that the install trains and saves checkpoints. Ten iterations is far too few to learn Cartpole, so it
shows nothing about learning. No arm task has been trained.

## 10. Evaluation procedures and results

**None.** The planned evaluation protocol is in [docs/training_protocol.md](docs/training_protocol.md) section 12. It is Tentative.

## 11. Bugs, blockers, limitations and risks

| Item | Status | Notes |
|---|---|---|
| NVIDIA driver 592.15 vs Isaac Lab's minimum | Resolved (2026-12-18) | The 3.0.0 docs at the tag ask for 580.88 or newer on Windows. The 595.97 recorded on 2026-10-29 came from the `main` branch docs (environment_setup.md section 2). EXP-001 trained on 592.15, and the audit passes. Update the driver only if a CUDA or driver error appears, or before moving past 3.0.0. One user report (not official) describes Isaac Sim 5.1 GUI crashes on an RTX 5070 Ti with driver 595.79, a reason not to update without need |
| Isaac Lab runs crash at start-up with `UnicodeEncodeError` ('charmap' codec) when their output is redirected to a file | Resolved (workaround) | EXP-001 attempt 1. The start-up summary contains non-ASCII characters, and Python on Windows writes redirected output as cp1252. Set `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8` before such runs (training_protocol.md section 2). An interactive PowerShell window is probably unaffected (hypothesis; the user's own `--help` run printed fine) |
| `ISAACLAB_PATH` is set (`setx`) but VS Code's shells do not see it until VS Code is restarted | Housekeeping | Until then, pass `ISAACLAB_PATH="C:/dev/IsaacLab"` to `audit_project.sh` by hand, or the audit reports no checkout |
| The Isaac Lab checkout follows a branch (`release/3.0.0`) | Risk (reproducibility) | `git pull` in `C:\dev\IsaacLab` would change the code under every later run. Do not pull without recording the new commit (D-005). Each run folder's `git/IsaacLab.diff` records the commit it ran on |
| **Arm A: the joint 3 servo failed on the first power-up (2026-12-12): it overheated and an electrolytic capacitor inside it burst** | **Blocked** (arm A only) | The 2026-12-12 sequence (black screen, blinking adapter light, one hot motor, a smell of hot plastic, a burst capacitor found inside) is in environment_setup.md section 9. On 2026-12-16 the user said the failed motor is **joint 3**. **Cause classified as most likely a fault inside that servo**, not the adapter. Evidence (2026-12-16): the adapter reads +12.24 V unloaded; arm B, the same model with the same "DC 12 V 60 W" label, runs normally on it; arm B's joint 3 is one of its 12 V servos (reads 12.2 V), so arm A's joint 3 was most likely fed its normal voltage. Not confirmed: the capacitor's printed voltage (the user read "25 or 250"), the multimeter probe orientation, and arm A's internal wiring. Arm A stays unpowered until a joint 3 servo is fitted. The other five servos are untested |
| The adapter's polarity symbol and model number are not read | Low risk | SANSUN, label 12V 5A. Measured +12.24 V unloaded (the user, 2026-12-16; probe orientation not stated). Arm B's servos report a positive 12.2–12.3 V on it, which a reversed supply would not give (inference). The plug works in arm B's socket; its fit was not described |
| No desk mount | **Blocked** (motion beyond joint 6) | Arm B stands loose on the desk. Only joint 6 has been moved. A mount must be built before any larger motion (D-010). The USB-C cable is solved: a cable the user already had carries data |
| The arm's DC socket size and label polarity are not measured | Low risk | The SANSUN plug powers arm B, so it fits well enough to make contact. Elephant Robotics' parameters page gives 6.5 × 2.0 mm, most guides 5.5 × 2.1 mm. Neither arm's polarity symbol has been read |
| Arm B's base boots into Wi-Fi mode, so USB commands get no reply | Resolved (procedure) | On power-up it tries Wi-Fi (fails), then shows the "Basic Transponder" menu with **WLAN Server** selected. In that mode every query returned −1, and the debug log showed the request `fe fe 02 20 fa` sent three times with zero bytes back. Selecting **USB UART** (UP, then OK) gives "connect test Atom:ok", after which all queries answer. Arm B powered on when the adapter was plugged in; no button press was reported. Procedure in environment_setup.md section 9 |
| Joint 6 stopped 0.60° and 0.70° short of its targets in its one move test | Risk (sim-to-real) | `nudge_j6.py`, speed 15, 4 s settle, 2026-12-16. Two samples only. Possible causes: a servo deadband, gear backlash, or reading before it settled (hypotheses). Repeat it to measure repeatability (TODO P3) |
| The user's photos and LEGO STLs | Photos resolved; STL removal waiting for the user's push | The three photos are now in `hardware/mycobot/photos/`, which `.gitignore` excludes, so they stay local. The two STLs are in `cad/lego/` (renamed `technic-friction-pin.stl` and `technic-beam-1x5.stl`). The user downloaded them and did not make them (2026-12-18), so `.gitignore` now excludes `cad/lego/` too. They were pushed in `a00f256`; the user still has to push their removal (TODO P0) |
| Elephant Robotics' docs contradict themselves on the voltage (12V 5A in the specs table, "8.4V 5A" adapter in the socket text) | Resolved for both arms | Arm A's base label reads "12V 60W" (2026-12-07) and arm B's "DC 12 V 60 W" (2026-12-16). Trust the label over the docs for any future replacement |
| The arm has no base, so it can tip over when it reaches out | Risk | Fix it to the desk before any fast motion. Test slowly at full reach first (D-010; training_protocol.md section 17). The user wants to avoid damaging arm B (2026-12-16) |
| myCobot 280 servos: position control only, limited accuracy and command rate | Risk | Partly measured: one joint 6 move (row above). Command rate, latency and repeatability are still to be measured before designing the sim's control rate (TODO P3) |
| Arm B's servos run at two voltages: joints 1–3 read 12.2–12.3 V, joints 4–6 read 7.4–7.6 V | Fact to account for | `get_servo_voltages`, 2026-12-16. The wrist servos are probably a lower-voltage type fed through a converter inside the arm (hypothesis). A replacement servo must match its joint's group |
| Importing the myCobot URDF into Isaac Lab 3.0 | Risk | Untested here. The `importers` extra converts URDFs without Isaac Sim (3.0.0 docs), but whether it installs on Windows, and whether it reads the Collada meshes and `package://` paths, is untested |
| D-012: a collision penalty can teach the policy to freeze; collision detection with Newton is untested | Risk | Plan in D-012: train with the box removed first, then add it, with a curriculum if needed |
| Isaac Lab 3.0 may not ship a Franka reach task with a Newton preset | Mostly resolved | The 3.0.0 source registers `Isaac-Reach-Franka` with a Newton default (read 2026-12-18). Not run yet |
| The Isaac Lab and Isaac Sim facts in the docs were fetched on 2026-10-29 | Resolved (2026-12-18) | Re-checked: 3.0.0 is still the newest release, and `release/3.0.0` has later bug fixes but no new tag. The website docs show `main`, which has moved past 3.0.0, so read the docs at the tag |
| The official myCobot 280 M5 URDF has no masses, placeholder velocity limits and a G Base mesh on its root | Fact to fix before training | Read 2026-12-18; details in environment_setup.md section 9 |
| 8 GB VRAM | Risk (reduced) | Isaac Sim's 16 GB minimum does not apply to the Newton-only install (3.0.0 docs). EXP-001 (64 Cartpole environments) raised whole-GPU use from 1025 to 1286 MiB. The limit for arm tasks at thousands of environments is not measured yet (TODO P2) |
| 31.7 GB RAM vs Isaac Sim's 32 GB minimum | Low risk | Applies only if Isaac Sim is added. Avoid other heavy apps during simulation |
| The repo is in OneDrive and its path has spaces | Risk (mitigated) | Isaac Lab and its logs live at `C:\dev\IsaacLab` (D-006, Accepted). Project code that runs from this repo must write its logs outside OneDrive |
| The original brief says "my PyTorch CUDA build suggests I have one", but the only PyTorch found is a CPU build | Resolved as a fact | An NVIDIA GPU exists (verified). Isaac Lab's uv setup installs its own CUDA PyTorch |
| `gh auth status` still shows the old account name `nuhshaheer-2007` | Cosmetic | Fetching and `gh repo view` work. The CLI caches the login name locally |
| `uv` is not installed | Resolved (2026-12-18) | uv 0.14.0 installed. `release/3.0.0` does not pin a uv version (`[tool.uv]` in its `pyproject.toml`). The first `uv run --locked` did not change `uv.lock` (`git status` clean afterwards) |
| Minor warnings in EXP-001 from stock code | Low risk | A Newton `FutureWarning` about shape-color replacement, and RSL-RL `UserWarning`s that `obs_groups` is empty (it falls back to the `policy` group). Revisit if they appear in this project's own task |

## 12. Checkpoints and experiment artifacts

One run folder exists, outside Git (D-003); the audit on 2026-12-18 matched it to the experiment log:

- EXP-001: `C:\dev\IsaacLab\logs\rsl_rl\cartpole_direct\2026-12-18_19-44-22_exp001_smoke` (126 KB). It holds
  `model_0.pt` and `model_9.pt`, the TensorBoard events, `params/` and `git/IsaacLab.diff`. Its console logs, VRAM
  samples and wrapper script are in `C:\dev\IsaacLab\logs\console\`. It can be regenerated with the command in its
  experiment entry. Its only value is as a pipeline check.

The real-arm readings of 2026-12-16 are hardware checks, not experiments; they are recorded in environment_setup.md
section 9 and the 2026-12-16 session log.

## 13. Unresolved design choices

- Decided on 2026-12-18 by the user, all Accepted:
  - D-005: Isaac Lab `release/3.0.0` pinned at a recorded commit, Newton physics, no Isaac Sim.
  - D-006: install at `C:\dev\IsaacLab`.
  - D-008: the build order, with the stock Franka reach task as a one-time pipeline test.
  - D-009: Windows 11 first.
  - D-012: the task, pointing a tip at a target around a box.
- D-007 (Tentative): the RL library (RSL-RL).
- D-010: real-arm power and mounting. The 12 V 5 A wall adapter is Accepted; the 3D-printed mount is Tentative.
  The SANSUN adapter measured +12.24 V and runs arm B normally (2026-12-16), so it most likely did not cause arm A's
  servo failure.
- D-011 (Tentative): real-arm control from a separate Python 3.12 venv, `C:\dev\mycobot-venv`, with `pymycobot`.
- Open, not yet a decision:
  - whether the reach task includes target orientation
  - the reach metrics and success thresholds
  - the research question (proposed: domain randomization and the sim-to-real gap)
  - whether to use Weights & Biases in addition to TensorBoard
  - whether to move this repo out of OneDrive

## 14. Highest-priority next steps

See [TODO.md](TODO.md) for details and verification criteria.

1. **User, with the agent walking them through it: the Franka reach speed test (TODO P2).** The user types the
   commands; the agent explains each part and the output. Run `Isaac-Reach-Franka` for a few iterations at a few
   environment counts, note steps per second and VRAM, then estimate a short baseline's duration. A run longer than
   about 5 minutes needs the user's go-ahead. Restart VS Code first, so that `ISAACLAB_PATH` is visible.
2. **User (CAD and hardware):**
   - Build the desk mount for arm B (D-010). It gates every motion larger than turning joint 6.
   - Test-fit an M2 screw in a flange insert, then design the pointer tip (D-012).
   - Keep arm A unpowered and ask Elephant Robotics for a joint 3 servo.
3. **Agent, read-only:** prepare the myCobot URDF fixes (masses, velocity limits, mesh paths, the base mesh), to
   walk the user through importing it with the `importers` extra (TODO P3).
4. Optional, with the user at arm B: the five-repeat joint 6 test (TODO P3).

## 15. Last documented update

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

# Project Status: isaac-sim-rl

> This is the authoritative snapshot of the project's current state. `/wrap` updates it at the end of every session.
> History lives in [docs/sessions/SESSION_LOG.md](docs/sessions/SESSION_LOG.md) and runs in
> [docs/experiment_log.md](docs/experiment_log.md).

**Last updated:** 2026-12-16, by session [2026-12-16-second-mycobot-bring-up-and-first-motion](docs/sessions/2026-12-16-second-mycobot-bring-up-and-first-motion.md)
**Code revision:** `b78e4ff` on `main` (the 2026-12-12 servo-failure documentation commit), which is on GitHub
(`origin/main`, ahead 0 and behind 0 by `git_sync.sh` on 2026-12-16). This session's edits are uncommitted.
**Stage:** Phase 1, build step 1 ("Install Isaac Lab"). **Not started.** No simulator, RL code, training run,
checkpoint or evaluation exists yet. On 2026-11-17 the project switched from legged locomotion to the user's myCobot 280
robot arm (D-008). **Real-arm bring-up is Verified on a second arm:** on 2026-12-16 the user was given a second
myCobot 280 M5 (**arm B**). It powers up cool on the SANSUN adapter, appears as COM5, reports all six joints over USB
through `pymycobot`, and turned joint 6 by 10° and back on command. The first arm (**arm A**) is still Blocked: its
joint 3 servo failed on 2026-12-12, most likely from a fault inside that servo rather than the adapter (section 11).
Arm B must not make larger motions until a desk mount exists (D-010).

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
- **Robot and task (D-008, Accepted 2026-11-17):** the user's Elephant Robotics myCobot 280, a 6-DOF desktop arm, learning
  to reach target positions. A stock arm task comes first, then a myCobot environment written in this repo, then the real
  arm. The detailed build order is **Tentative** (D-008).
- **Stage:** pre-installation. The project-management infrastructure (Git repo, private GitHub remote, handoff
  documents, `/catchup`, `/wrap`) is Verified (2026-10-29 session log).

## 2. Task the robot is intended to learn

- **Reaching (Planned):** move the myCobot 280's end effector to a commanded target position. Whether target orientation
  is included is undecided.
- **Stock warm-up task (Planned):** a Franka reach task from Isaac Lab. Isaac Lab 2.x had `Isaac-Reach-Franka-v0`; whether
  3.0 still ships it, and with a Newton preset, is untested here.
- The success criteria (metrics and thresholds) are **not defined yet**. Candidates are in
  [docs/training_protocol.md](docs/training_protocol.md) section 12.

## 3. Simulation environment and scene

- None exists. **Planned.** Isaac Lab 3.0.0 is the leading candidate. The physics backend (Newton without Isaac Sim, or
  Isaac Sim 6.2 PhysX) is undecided. See D-005.
- The operating system is proposed as Windows 11 first, with a Linux dual boot only if needed (D-009, Tentative).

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
    than turning joint 6.

  Details are in [docs/environment_setup.md](docs/environment_setup.md) section 9.
- **Simulation asset (Planned):** a URDF of the 280 is expected to be available from Elephant Robotics (untested here).
  It must be imported into Isaac Lab 3.0 and checked against the real arm's joint limits. Arm B's firmware reports
  J1 ±168°, J2 ±140°, J3 ±150°, J4 ±150°, J5 ±165°, J6 ±180° (`get_joint_min_angle` / `get_joint_max_angle`, 2026-12-16).
- Observations, actions, rewards and terminations: none defined. For the stock task they will be copied from its config
  into [docs/training_protocol.md](docs/training_protocol.md) once it is confirmed.

## 5. RL algorithm and training framework

- PPO in Isaac Lab (D-008, Accepted, carried over from D-001).
- The library is **Tentative**: RSL-RL, which Isaac Lab 3.0.0 bundles at version 5.5.1 according to its release notes
  (untested here). See D-007.

## 6. Environment configuration and key hyperparameters

- None. The number of environments, the timestep and the PPO hyperparameters will be recorded per run in the experiment log.

## 7. Simulation, physics, rendering and compute

Machine facts, **Verified** on 2026-10-29 by command output (details in [docs/environment_setup.md](docs/environment_setup.md)).
The OS, driver, uv and Isaac Lab rows were re-checked by `audit_project.sh` on 2026-11-17, 2026-12-07 and 2026-12-12.
Only the OS build changed.

| Item | Value |
|---|---|
| OS | Windows 11 Home 10.0.26300 (audit, 2026-12-07 and 2026-12-12); it was 10.0.26200 on 2026-10-29 |
| CPU / RAM | Intel Core i9-14900HX (24 cores, 32 threads) / 31.7 GB |
| GPU | NVIDIA GeForce RTX 5070 Laptop GPU, 8151 MiB VRAM, compute capability 12.0 (Blackwell); Intel UHD integrated GPU also present |
| NVIDIA driver | 592.15 (`nvidia-smi` reports CUDA 13.1 driver API); still 592.15 on 2026-11-17, 2026-12-07 and 2026-12-12 |
| Isaac Sim / Isaac Lab / RL libraries | **not installed**; on 2026-12-07 there was no `C:\dev\IsaacLab` and `ISAACLAB_PATH` was unset |
| uv | **not installed** (2026-12-12) |
| PyTorch | only `2.13.0+cpu` in Python 3.11; **no CUDA PyTorch build exists** on the machine |
| Real-arm control environment | `C:\dev\mycobot-venv`: a venv from Python 3.12.2 (`py -3.12`) with `pymycobot` 4.0.8, `pyserial` 3.5, `numpy` 2.5.5 and `bleak` 3.1.0 (pip output, 2026-12-16; D-011, Tentative) |
| myCobot USB-serial driver | already present: arm B enumerates as "USB-Enhanced-SERIAL CH9102 (COM5)", manufacturer wch.cn, status OK (`Get-CimInstance Win32_PnPEntity`, 2026-12-16) |

The rendering and physics configuration is undecided (D-005).

## 8. Implemented features and completed milestones

| Item | Status | Evidence |
|---|---|---|
| Git repository (`main`) with `.gitignore` and `.gitattributes` | Verified | `git status`; audit shows no large or secret files would be published |
| Private GitHub repo `nuhshaheer/isaac-sim-rl`, set as `origin` | Verified | created 2026-10-29 as `nuhshaheer-2007/isaac-sim-rl`; the user renamed the account to `nuhshaheer` (stated 2026-11-17). On 2026-11-17 `gh repo view` resolved both names to `nuhshaheer/isaac-sim-rl`, PRIVATE |
| Initial setup committed and pushed | Verified | commit `f23eb58` (2026-10-29 11:16 -0400); `git_sync.sh` on 2026-11-17: ahead 0, behind 0; `gh repo view` pushedAt 2026-10-29T15:16:31Z |
| 2026-11-17 session (D-008 arm switch) committed and pushed | Verified | commit `4f59560` (2026-11-17 12:08 -0500); `git branch -r --contains 4f59560` lists `origin/main`; `git_sync.sh` on 2026-12-07: ahead 0, behind 0 |
| Both 2026-12-12 sessions committed and pushed | Verified | commits `3c435a0` (2026-12-12 18:43 -0500) and `b78e4ff` (2026-12-13 08:29 -0500); `git branch -r --contains b78e4ff` lists `origin/main`; `git_sync.sh` on 2026-12-16: ahead 0, behind 0 |
| Handoff documents (this file, TODO, decisions, background, setup, protocol, experiment log, session logs) | Verified | `check_docs.sh` reports 0 failures |
| `/catchup` skill and `git_sync.sh` | Verified | tested 2026-10-29 (see that session log); used for real on 2026-11-17: `RESULT: up-to-date`, no files changed |
| `/wrap` skill, `check_docs.sh` and `audit_project.sh` | Verified | tested 2026-10-29 (see that session log); run again for the 2026-11-17 session. On 2026-12-16 the audit's ARTIFACTS check was extended to flag photos and videos (`jpg`, `jpeg`, `png`, `heic`, `webp`, `mov`) after it missed an untracked JPEG; it now warns on that file |
| `git push` / `git clean` / `git reset --hard` deny rules in `.claude/settings.json` | Implemented, unverified | the JSON is valid; enforcement deliberately not tested, because that would mean running `git push` |
| Isaac Lab installation | Planned | — |
| myCobot 280 M5 identified (variant, power rating, accessories) | Verified | the user's statements and the base label "12V 60W" (2026-12-07); see environment_setup.md section 9 |
| 12 V power adapter received and checked | Verified | SANSUN brand, label 12V 5A (the user, 2026-12-12 and 2026-12-16). Measured +12.24 V unloaded with the user's multimeter (the user, 2026-12-16), and it runs arm B with its 12 V servos reading 12.2–12.3 V. Model number and polarity symbol still not read |
| Arm A bring-up | Blocked | Joint 3's servo failed on the first power-up (2026-12-12); most likely a fault in that servo (section 11). Needs a replacement servo |
| Arm B power-up and USB connection | Verified | 2026-12-16: powers on cool with a steady adapter light (the user); COM5 appears only after the USB-C cable is connected (`[System.IO.Ports.SerialPort]::GetPortNames()` before and after); replies to `pymycobot` queries once the base menu is set to USB UART (`hardware/mycobot/read_arm_state.py` output in the 2026-12-16 session log) |
| Arm B first commanded motion | Verified (one trial) | 2026-12-16: `hardware/mycobot/nudge_j6.py` turned joint 6 from 63.54° toward 73.54° (reached 72.94°) and back toward 63.54° (reached 64.24°) at speed 15; the other joints did not change; the user saw it move both ways |
| Real-arm helper scripts `hardware/mycobot/read_arm_state.py` and `nudge_j6.py` | Verified (run on arm B: `read_arm_state.py` twice, `nudge_j6.py` once) | Python syntax check in the 2026-12-16 `/wrap`; no unit tests |
| Desk mount (D-010) | Planned | — |
| Stock arm task, myCobot environment, sim-to-real test, research experiment | Planned | — |

## 9. Training runs completed

**None.** No training run has been started. See [docs/experiment_log.md](docs/experiment_log.md).

## 10. Evaluation procedures and results

**None.** The planned evaluation protocol is in [docs/training_protocol.md](docs/training_protocol.md) section 12. It is Tentative.

## 11. Bugs, blockers, limitations and risks

| Item | Status | Notes |
|---|---|---|
| NVIDIA driver 592.15 is older than the 595.97 that Isaac Lab 3.0.0 / Isaac Sim 6.2 list for Windows | **Blocked** (installation) | Needs a user-side driver update. Still 592.15 on 2026-12-16 (audit). One user report (not official) describes Isaac Sim 5.1 GUI crashes on an RTX 5070 Ti with driver 595.79; record before and after versions |
| **Arm A: the joint 3 servo failed on the first power-up (2026-12-12): it overheated and an electrolytic capacitor inside it burst** | **Blocked** (arm A only) | The 2026-12-12 sequence (black screen, blinking adapter light, one hot motor, a smell of hot plastic, a burst capacitor found inside) is in environment_setup.md section 9. On 2026-12-16 the user said the failed motor is **joint 3**. **Cause classified as most likely a fault inside that servo**, not the adapter. Evidence (2026-12-16): the adapter reads +12.24 V unloaded; arm B, the same model with the same "DC 12 V 60 W" label, runs normally on it; arm B's joint 3 is one of its 12 V servos (reads 12.2 V), so arm A's joint 3 was most likely fed its normal voltage. Not confirmed: the capacitor's printed voltage (the user read "25 or 250"), the multimeter probe orientation, and arm A's internal wiring. Arm A stays unpowered until a joint 3 servo is fitted. The other five servos are untested |
| The adapter's polarity symbol and model number are not read | Low risk | SANSUN, label 12V 5A. Measured +12.24 V unloaded (the user, 2026-12-16; probe orientation not stated). Arm B's servos report a positive 12.2–12.3 V on it, which a reversed supply would not give (inference). The plug works in arm B's socket; its fit was not described |
| No desk mount | **Blocked** (motion beyond joint 6) | Arm B stands loose on the desk. Only joint 6 has been moved. A mount must be built before any larger motion (D-010). The USB-C cable is solved: a cable the user already had carries data |
| The arm's DC socket size and label polarity are not measured | Low risk | The SANSUN plug powers arm B, so it fits well enough to make contact. Elephant Robotics' parameters page gives 6.5 × 2.0 mm, most guides 5.5 × 2.1 mm. Neither arm's polarity symbol has been read |
| Arm B's base boots into Wi-Fi mode, so USB commands get no reply | Resolved (procedure) | On power-up it tries Wi-Fi (fails), then shows the "Basic Transponder" menu with **WLAN Server** selected. In that mode every query returned −1, and the debug log showed the request `fe fe 02 20 fa` sent three times with zero bytes back. Selecting **USB UART** (UP, then OK) gives "connect test Atom:ok", after which all queries answer. Arm B powered on when the adapter was plugged in; no button press was reported. Procedure in environment_setup.md section 9 |
| Joint 6 stopped 0.60° and 0.70° short of its targets in its one move test | Risk (sim-to-real) | `nudge_j6.py`, speed 15, 4 s settle, 2026-12-16. Two samples only. Possible causes: a servo deadband, gear backlash, or reading before it settled (hypotheses). Repeat it to measure repeatability (TODO P3) |
| An untracked photo is in the repo root (`WhatsApp Image 2026-12-16 at 22.44.06.jpeg`) | Housekeeping | The user's photo of arm B's menu. Do not commit it (D-003 keeps media out of Git). The user can move it out of the repo |
| Elephant Robotics' docs contradict themselves on the voltage (12V 5A in the specs table, "8.4V 5A" adapter in the socket text) | Resolved for both arms | Arm A's base label reads "12V 60W" (2026-12-07) and arm B's "DC 12 V 60 W" (2026-12-16). Trust the label over the docs for any future replacement |
| The arm has no base, so it can tip over when it reaches out | Risk | Fix it to the desk before any fast motion. Test slowly at full reach first (D-010; training_protocol.md section 17). The user wants to avoid damaging arm B (2026-12-16) |
| myCobot 280 servos: position control only, limited accuracy and command rate | Risk | Partly measured: one joint 6 move (row above). Command rate, latency and repeatability are still to be measured before designing the sim's control rate (TODO P3) |
| Arm B's servos run at two voltages: joints 1–3 read 12.2–12.3 V, joints 4–6 read 7.4–7.6 V | Fact to account for | `get_servo_voltages`, 2026-12-16. The wrist servos are probably a lower-voltage type fed through a converter inside the arm (hypothesis). A replacement servo must match its joint's group |
| Importing the myCobot URDF into Isaac Lab 3.0 | Risk | Untested here. Isaac Lab 3.0 is new and has few examples |
| Isaac Lab 3.0 may not ship a Franka reach task with a Newton preset | Risk | Untested here. Check the task list after installing |
| The Isaac Lab and Isaac Sim facts in the docs were fetched on 2026-10-29 | Risk | Re-check for a newer patch release and changed requirements before installing. Not re-checked as of 2026-12-16 |
| 8 GB VRAM is below Isaac Sim's documented 16 GB baseline | Risk | May limit the number of parallel environments and rendering. Headless Newton training is hypothesized to be lighter (untested) |
| 31.7 GB RAM is at the documented 32 GB minimum for Isaac Sim | Risk | Minor; avoid running other heavy apps during simulation |
| The repo is in OneDrive and its path has spaces | Risk | Syncing multi-GB training logs through OneDrive is undesirable, and some tooling breaks on spaces (hypothesis). D-006 proposes keeping Isaac Lab and its logs at `C:\dev\IsaacLab` |
| The original brief says "my PyTorch CUDA build suggests I have one", but the only PyTorch found is a CPU build | Resolved as a fact | An NVIDIA GPU exists (verified). Isaac Lab's uv setup installs its own CUDA PyTorch |
| `gh auth status` still shows the old account name `nuhshaheer-2007` | Cosmetic | Fetching and `gh repo view` work. The CLI caches the login name locally |
| `uv` is not installed | Planned | Isaac Lab 3.0 recommends uv |

## 12. Checkpoints and experiment artifacts

**None exist.** On 2026-12-16 `audit_project.sh` found no run folders under `./logs` and no Isaac Lab checkout. The
real-arm readings of 2026-12-16 are hardware checks, not experiments; they are recorded in environment_setup.md
section 9 and the 2026-12-16 session log.
Training outputs will live outside Git (D-003) and be recorded in the experiment log.

## 13. Unresolved design choices

- D-005 (Open): the Isaac Lab version and physics backend.
- D-006 (Tentative): install Isaac Lab and keep training logs outside OneDrive, at `C:\dev\IsaacLab`.
- D-007 (Tentative): the RL library (RSL-RL).
- D-008 build order (Tentative): the switch to the arm is Accepted; the step order awaits the user's confirmation.
- D-009 (Tentative): Windows 11 first, Linux dual boot only if needed.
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

1. **User:** update the NVIDIA driver to at least 595.97 and record the before and after versions.
2. **User:** decide D-005 (Isaac Lab 3.0.0 with Newton is recommended), confirm D-006, and confirm or change the D-008
   build order and D-009.
3. **User (hardware): build the desk mount for arm B (D-010).** It gates every motion larger than turning joint 6.
   Keep arm A unpowered, and ask Elephant Robotics support for a joint 3 servo for the 280 M5, with the photos and
   arm A's serial number. Optional: read the voltage printed on arm A's burst capacitor.
4. **Agent, no approval needed:** re-check the current Isaac Lab release and requirements (read-only web research).
   Optional, with the user present: repeat the joint 6 move five times on arm B to measure its repeatability.
5. With approval: install `uv`, clone Isaac Lab at `C:\dev\IsaacLab`, run `uv run isaaclab train --help`, then the
   Cartpole smoke test (EXP-001).
6. Confirm a stock Franka reach task exists in Isaac Lab 3.0, and find the largest number of environments that fits in 8 GB VRAM.

## 15. Last documented update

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

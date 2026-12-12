# Project Status: isaac-sim-rl

> This is the authoritative snapshot of the project's current state. `/wrap` updates it at the end of every session.
> History lives in [docs/sessions/SESSION_LOG.md](docs/sessions/SESSION_LOG.md) and runs in
> [docs/experiment_log.md](docs/experiment_log.md).

**Last updated:** 2026-12-12, by session [2026-12-12-mycobot-power-and-mount](docs/sessions/2026-12-12-mycobot-power-and-mount.md)
**Code revision:** `4f59560` on `main` (the D-008 arm-switch commit), which is on GitHub (`origin/main`, ahead 0 and
behind 0 by `git_sync.sh` on 2026-12-07). This session's documentation edits are uncommitted.
**Stage:** Phase 1, build step 1 ("Install Isaac Lab"). **Not started.** No simulator, project code, training run,
checkpoint or evaluation exists yet. On 2026-11-17 the project switched from legged locomotion to the user's myCobot 280
robot arm (D-008). Hardware bring-up has started on the purchasing side: the arm is identified as the 280 **M5** and a
12 V power adapter has been ordered (D-010).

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

- **Real robot:** the user's Elephant Robotics **myCobot 280 M5** (M5Stack variant; the user, 2026-12-07). The power
  label on the base reads **"12V 60W"** (the user, 2026-12-07), matching Elephant Robotics' spec sheet (DC 12V, 5A, 60W).
  The user has none of the kit's accessories: no power adapter, no cables, no base and no gripper. **No gripper is
  needed** for the reach task. Hardware work is **Blocked** until the following are in place:
  - the ordered 12 V adapter arrives (model not recorded)
  - a USB-C data cable is found or bought
  - a desk mount exists (planned: 3D-printed, with LEGO Technic pins; D-010)

  Details are in [docs/environment_setup.md](docs/environment_setup.md) section 9.
- **Simulation asset (Planned):** a URDF of the 280 is expected to be available from Elephant Robotics (untested here).
  It must be imported into Isaac Lab 3.0 and checked against the real arm's joint limits.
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

The rendering and physics configuration is undecided (D-005).

## 8. Implemented features and completed milestones

| Item | Status | Evidence |
|---|---|---|
| Git repository (`main`) with `.gitignore` and `.gitattributes` | Verified | `git status`; audit shows no large or secret files would be published |
| Private GitHub repo `nuhshaheer/isaac-sim-rl`, set as `origin` | Verified | created 2026-10-29 as `nuhshaheer-2007/isaac-sim-rl`; the user renamed the account to `nuhshaheer` (stated 2026-11-17). On 2026-11-17 `gh repo view` resolved both names to `nuhshaheer/isaac-sim-rl`, PRIVATE |
| Initial setup committed and pushed | Verified | commit `f23eb58` (2026-10-29 11:16 -0400); `git_sync.sh` on 2026-11-17: ahead 0, behind 0; `gh repo view` pushedAt 2026-10-29T15:16:31Z |
| 2026-11-17 session (D-008 arm switch) committed and pushed | Verified | commit `4f59560` (2026-11-17 12:08 -0500); `git branch -r --contains 4f59560` lists `origin/main`; `git_sync.sh` on 2026-12-07: ahead 0, behind 0 |
| Handoff documents (this file, TODO, decisions, background, setup, protocol, experiment log, session logs) | Verified | `check_docs.sh` reports 0 failures |
| `/catchup` skill and `git_sync.sh` | Verified | tested 2026-10-29 (see that session log); used for real on 2026-11-17: `RESULT: up-to-date`, no files changed |
| `/wrap` skill, `check_docs.sh` and `audit_project.sh` | Verified | tested 2026-10-29 (see that session log); run again for the 2026-11-17 session |
| `git push` / `git clean` / `git reset --hard` deny rules in `.claude/settings.json` | Implemented, unverified | the JSON is valid; enforcement deliberately not tested, because that would mean running `git push` |
| Isaac Lab installation | Planned | — |
| myCobot 280 M5 identified (variant, power rating, accessories) | Verified | the user's statements and the base label "12V 60W" (2026-12-07); see environment_setup.md section 9 |
| myCobot 280 hardware bring-up | Blocked | 12 V adapter ordered, not yet arrived; USB-C data cable and desk mount still needed (D-010) |
| Stock arm task, myCobot environment, sim-to-real test, research experiment | Planned | — |

## 9. Training runs completed

**None.** No training run has been started. See [docs/experiment_log.md](docs/experiment_log.md).

## 10. Evaluation procedures and results

**None.** The planned evaluation protocol is in [docs/training_protocol.md](docs/training_protocol.md) section 12. It is Tentative.

## 11. Bugs, blockers, limitations and risks

| Item | Status | Notes |
|---|---|---|
| NVIDIA driver 592.15 is older than the 595.97 that Isaac Lab 3.0.0 / Isaac Sim 6.2 list for Windows | **Blocked** (installation) | Needs a user-side driver update. Still 592.15 on 2026-12-12 (audit). One user report (not official) describes Isaac Sim 5.1 GUI crashes on an RTX 5070 Ti with driver 595.79; record before and after versions |
| The myCobot 280 M5 has no accessories: the ordered adapter has not arrived, and there is no USB-C data cable and no base | **Blocked** (hardware bring-up) | The user ordered a 12 V adapter on 2026-12-07; the model was not recorded. When it arrives, check that the plug fits snugly and record the model. A USB-C data cable is still needed, possibly one the user already has. A mount must be built (D-010) |
| The DC socket size and polarity are not confirmed | Risk | Elephant Robotics' parameters page gives the socket as 6.5 mm outer and 2.0 mm inner; most guides give 5.5 × 2.1 mm. The user sees a round socket, which does not distinguish the sizes. Polarity was not read from the label; center-positive is assumed (the usual case, untested here) |
| Elephant Robotics' docs contradict themselves on the voltage (12V 5A in the specs table, "8.4V 5A" adapter in the socket text) | Resolved for this unit | The base label of the user's arm reads "12V 60W" (2026-12-07). Trust the label over the docs for any future replacement |
| The arm has no base, so it can tip over when it reaches out | Risk | Fix it to the desk before any fast motion. Test slowly at full reach first (D-010; training_protocol.md section 17) |
| myCobot 280 servos: position control only, limited accuracy and command rate | Risk | Untested here. Measure command rate, latency and repeatability before designing the sim's control rate (TODO P3) |
| Importing the myCobot URDF into Isaac Lab 3.0 | Risk | Untested here. Isaac Lab 3.0 is new and has few examples |
| Isaac Lab 3.0 may not ship a Franka reach task with a Newton preset | Risk | Untested here. Check the task list after installing |
| The Isaac Lab and Isaac Sim facts in the docs were fetched on 2026-10-29 | Risk | Re-check for a newer patch release and changed requirements before installing. Not re-checked as of 2026-12-12 |
| 8 GB VRAM is below Isaac Sim's documented 16 GB baseline | Risk | May limit the number of parallel environments and rendering. Headless Newton training is hypothesized to be lighter (untested) |
| 31.7 GB RAM is at the documented 32 GB minimum for Isaac Sim | Risk | Minor; avoid running other heavy apps during simulation |
| The repo is in OneDrive and its path has spaces | Risk | Syncing multi-GB training logs through OneDrive is undesirable, and some tooling breaks on spaces (hypothesis). D-006 proposes keeping Isaac Lab and its logs at `C:\dev\IsaacLab` |
| The original brief says "my PyTorch CUDA build suggests I have one", but the only PyTorch found is a CPU build | Resolved as a fact | An NVIDIA GPU exists (verified). Isaac Lab's uv setup installs its own CUDA PyTorch |
| `gh auth status` still shows the old account name `nuhshaheer-2007` | Cosmetic | Fetching and `gh repo view` work. The CLI caches the login name locally |
| `uv` is not installed | Planned | Isaac Lab 3.0 recommends uv |

## 12. Checkpoints and experiment artifacts

**None exist.** On 2026-12-12 `audit_project.sh` found no run folders under `./logs` and no Isaac Lab checkout.
Training outputs will live outside Git (D-003) and be recorded in the experiment log.

## 13. Unresolved design choices

- D-005 (Open): the Isaac Lab version and physics backend.
- D-006 (Tentative): install Isaac Lab and keep training logs outside OneDrive, at `C:\dev\IsaacLab`.
- D-007 (Tentative): the RL library (RSL-RL).
- D-008 build order (Tentative): the switch to the arm is Accepted; the step order awaits the user's confirmation.
- D-009 (Tentative): Windows 11 first, Linux dual boot only if needed.
- D-010: real-arm power and mounting. The 12 V 5 A wall adapter is Accepted; the 3D-printed mount is Tentative.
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
3. **User (hardware):** when the adapter arrives, check the plug fit and record the model. Find or buy a USB-C data
   cable. Build the 3D-printed mount (D-010). Then confirm the arm powers on and appears as a COM port.
4. **Agent, no approval needed:** re-check the current Isaac Lab release and requirements (read-only web research).
5. With approval: install `uv`, clone Isaac Lab at `C:\dev\IsaacLab`, run `uv run isaaclab train --help`, then the
   Cartpole smoke test (EXP-001).
6. Confirm a stock Franka reach task exists in Isaac Lab 3.0, and find the largest number of environments that fits in 8 GB VRAM.

## 15. Last documented update

- 2026-12-07 to 2026-12-12: catch-up and hardware-purchasing session.
  - The arm was identified as the myCobot 280 M5, with "12V 60W" on its base label.
  - The Talentcell battery pack was rejected in favor of a 12 V 5 A wall adapter, which the user ordered.
  - A 3D-printed mount with LEGO Technic pins is planned (D-010).
  - Stale commit references were fixed. No installation or training yet; the driver is still 592.15.

- 2026-11-17: catch-up session. Fixed the GitHub owner name after the account rename. The project switched from legged
  locomotion to the myCobot 280 arm (D-008). Windows-first was proposed (D-009). No installation or training yet.
- 2026-10-29: initial setup session, committed as `f23eb58` and pushed by the user.

# TODO: isaac-sim-rl

**Last updated:** 2026-11-17

Prioritized task list. Keep it consistent with [PROJECT_STATUS.md](PROJECT_STATUS.md). `/wrap` updates it at the end of every session.
Each task has a **Done when** line: the evidence that proves it is finished. Tasks marked **(user)** need the user's own action.

The plan follows D-008 (2026-11-17): a 6-DOF arm (the user's myCobot 280) learning to reach targets, in place of legged
locomotion. **Rough effort estimate** (the agent's guess on 2026-11-17, not measured): about 50–110 hours of the
user's time in total. The breakdown is in the
[2026-11-17 session log](docs/sessions/2026-11-17-catchup-and-mycobot-arm-pivot.md).

## P0: Unblock installation and decisions

- [ ] **Update the NVIDIA driver to 595.97 or later (user).** The current driver is 592.15 (still 592.15 on 2026-11-17). Note the old version for rollback.
  - Done when: `nvidia-smi` shows 595.97 or later, and the audit ENV section no longer warns about the driver.
- [ ] **Decide the Isaac Lab version and physics backend (user + agent): D-005.** Recommended: Isaac Lab 3.0.0, with Newton
  (no Isaac Sim) for headless training first and Isaac Sim 6.2 added only if needed.
  - Done when: D-005 is `Accepted` in [DECISIONS.md](DECISIONS.md) with its rationale.
- [ ] **Confirm the install location (user): D-006.** The proposal is `C:\dev\IsaacLab`, outside OneDrive, with no spaces in the path.
  - Done when: D-006 is `Accepted` or revised.
- [ ] **Confirm or change the D-008 build order and D-009, Windows first (user).**
  - Done when: both entries in DECISIONS.md are `Accepted` or revised.

## P0-hardware: Get the myCobot 280 ready (user; can run alongside P1 and P2)

- [ ] **Identify the myCobot 280 variant and check for a gripper (user).** The variant (M5Stack, Raspberry Pi, Jetson
  Nano or Arduino) is printed on the base or its label.
  - Done when: the variant, the power rating printed on the base, and whether a gripper exists are recorded in
    [docs/environment_setup.md](docs/environment_setup.md) section 9.
- [ ] **Get the matching power adapter and a USB data cable (user).** Match the voltage, current and plug size printed on
  the base or in Elephant Robotics' docs for that variant. Do not guess: the wrong voltage can damage the servos.
  - Done when: the arm powers on and the computer sees it on a serial (COM) port, or on the network for the Raspberry Pi version.

## P1: Install and smoke-test Isaac Lab

- [ ] **Re-check the current Isaac Lab release and requirements** before installing. The docs' facts date from 2026-10-29.
  - Done when: environment_setup.md section 2 names the release to install, with the date checked.
- [ ] **Install `uv`** (ask the user first; it installs to the user account). See [docs/environment_setup.md](docs/environment_setup.md) section 5.
  - Done when: `uv --version` works in a new terminal, and the version is recorded in environment_setup.md.
- [ ] **Clone Isaac Lab and set `ISAACLAB_PATH`.**
  - Done when: the audit ENV section reports the checkout at the chosen tag and the package versions, and
    environment_setup.md section 1 is updated with them.
- [ ] **Run the Cartpole smoke test** (`Isaac-Cartpole-Direct`, headless, small iteration count). First check the
  real flag names with `uv run isaaclab train --help`.
  - Done when: the run completes, a checkpoint and TensorBoard events exist, and the run is recorded as EXP-001 with its
    command, duration, VRAM use and the exact flags that worked. A failure is also a valid result: record it.
- [ ] **(Optional) Verify Isaac Sim 6.2 starts on this GPU** (`uv sync --extra isaacsim`, then the `create_empty.py` tutorial).
  - Done when: the result (works or fails, with the error) is recorded in environment_setup.md section 7.

## P2: Stock arm task (build step 2)

- [ ] **Confirm a stock arm reach task in Isaac Lab 3.0.** List the available manipulation task IDs and check for a Franka
  reach task with a Newton preset (Isaac Lab 2.x had `Isaac-Reach-Franka-v0`). Record the choice as a decision.
  - Done when: a decision entry exists, and the task's observations, actions, rewards, terminations and timestep are
    copied into [docs/training_protocol.md](docs/training_protocol.md) sections 3 to 6 with the config file paths.
- [ ] **Find the largest number of environments that fits in 8 GB VRAM** for that task (short runs, doubling the count).
  - Done when: the measured VRAM per environment count is in training_protocol.md section 5.
- [ ] **Define the reach evaluation metrics and success thresholds**, for example the final end-effector position error
  and the fraction of episodes within a tolerance.
  - Done when: training_protocol.md section 12 is no longer Tentative.
- [ ] **Train the baseline stock policy** (ask the user before launching anything longer than about 5 minutes).
  - Done when: an EXP entry has status `trained-not-evaluated` or better, with checkpoint paths.
- [ ] **Evaluate the baseline** with the documented protocol.
  - Done when: the EXP entry has status `evaluated` with metrics and the evaluation command.

## P3: myCobot 280 environment and real arm (build steps 3 and 4)

- [ ] **Get the myCobot 280 URDF and import it into Isaac Lab 3.0.** Record its source and revision, and check its joint
  limits against Elephant Robotics' specifications for the user's variant.
  - Done when: the arm loads in simulation, its joints move within their limits, and the import steps are recorded.
- [ ] **Scaffold the custom task package in this repo.** Check whether Isaac Lab 3.0 still provides an external-project
  template, and decide where its logs go (not OneDrive).
  - Done when: the task registers, a smoke test runs, and the result is recorded.
- [ ] **Write the reach environment and reward, train and evaluate in simulation.** Same evidence standard as P2.
- [ ] **Drive the real arm from Python** (`pymycobot`, untested here) **and measure it:** the command rate it accepts, the
  delay between command and motion, and how repeatably it reaches the same position. Needs P0-hardware.
  - Done when: the measurements and the commands used are in training_protocol.md section 17.
- [ ] **Run a simulation-trained policy on the real arm**, slowly, inside safe joint and workspace limits.
  - Done when: an EXP entry records the real-arm test with its conditions and measured reach error.

## P4: Research question (build step 5)

- [ ] **Confirm the question and write the experiment design before running anything.** Proposed (D-008): does domain
  randomization reduce the sim-to-real gap, measured as reach error on the real arm? The fallback, if the hardware is not
  ready: a simulation-only reward-shaping or sample-efficiency study. The design needs a hypothesis, conditions, seeds per
  condition, a metric and a stopping rule.
  - Done when: a design section exists in [docs/experiment_log.md](docs/experiment_log.md) and a decision entry exists.
- [ ] **Run, analyze and write up the measured finding.**

## Backlog / later

- [ ] Set up a Linux dual boot only if a D-009 trigger occurs, and before the first baseline training run.
- [ ] Decide whether to use Weights & Biases (needs an API key kept in an ignored `.env`) or TensorBoard only.
- [ ] Decide whether to move this repo out of OneDrive.
- [ ] Decide how to publish the final policy (Git LFS for one small exported policy, or a GitHub Release asset).
- [ ] Later tasks on the arm, such as grasping or lifting, if a gripper is available.
- [ ] Optional: sim-to-real on the mecanum robot (Project 1). Building a physical legged robot (the brief's original
  Phase 2) is dropped under D-008.

## Done

- [x] 2026-10-29: Git repo initialized; private GitHub repo `isaac-sim-rl` created and set as `origin`.
- [x] 2026-10-29: handoff documentation created from verified machine facts and the original brief.
- [x] 2026-10-29: `/catchup` and `/wrap` skills and their helper scripts implemented and tested (see the session log).
- [x] 2026-10-29: initial setup committed (`f23eb58`) and pushed by the user. Evidence: `git_sync.sh` on 2026-11-17
  reported ahead 0 and behind 0, and `gh repo view` reported pushedAt 2026-10-29T15:16:31Z.
- [x] 2026-11-17: docs updated for the GitHub account rename (`nuhshaheer-2007` → `nuhshaheer`).
- [x] 2026-11-17: project switched from legged locomotion to the myCobot 280 arm (D-008).

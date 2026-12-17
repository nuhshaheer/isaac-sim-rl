# TODO: isaac-sim-rl

**Last updated:** 2026-12-16

Prioritized task list. Keep it consistent with [PROJECT_STATUS.md](PROJECT_STATUS.md). `/wrap` updates it at the end of every session.
Each task has a **Done when** line: the evidence that proves it is finished. Tasks marked **(user)** need the user's own action.

The plan follows D-008 (2026-11-17): a 6-DOF arm (the user's myCobot 280) learning to reach targets, in place of legged
locomotion. **Rough effort estimate** (the agent's guess on 2026-11-17, not measured): about 50–110 hours of the
user's time in total. The breakdown is in the
[2026-11-17 session log](docs/sessions/2026-11-17-catchup-and-mycobot-arm-pivot.md).

## P0: Unblock installation and decisions

- [ ] **Update the NVIDIA driver to 595.97 or later (user).** The current driver is 592.15 (still 592.15 on 2026-12-16, by `audit_project.sh`). Note the old version for rollback.
  - Done when: `nvidia-smi` shows 595.97 or later, and the audit ENV section no longer warns about the driver.
- [ ] **Decide the Isaac Lab version and physics backend (user + agent): D-005.** Recommended: Isaac Lab 3.0.0, with Newton
  (no Isaac Sim) for headless training first and Isaac Sim 6.2 added only if needed.
  - Done when: D-005 is `Accepted` in [DECISIONS.md](DECISIONS.md) with its rationale.
- [ ] **Confirm the install location (user): D-006.** The proposal is `C:\dev\IsaacLab`, outside OneDrive, with no spaces in the path.
  - Done when: D-006 is `Accepted` or revised.
- [ ] **Confirm or change the D-008 build order and D-009, Windows first (user).**
  - Done when: both entries in DECISIONS.md are `Accepted` or revised.

## P0-hardware: Get the myCobot 280 ready (user; can run alongside P1 and P2)

Two arms, both myCobot 280 M5 (PROJECT_STATUS section 4). **Arm B** (given to the user on 2026-12-16) works and is
the project's real arm. **Arm A** (the first) has a failed joint 3 servo and stays unpowered.

- [ ] **Build a desk mount for arm B (user): D-010.** This now gates every motion larger than turning joint 6. The
  plan is a 3D-printed plate that the arm attaches to with the user's blue LEGO Technic friction pins, clamped or
  fixed to the desk. The user wants to avoid damaging arm B (2026-12-16).
  - A Thingiverse "myCobot Lego Base Plate" design exists (untested here); measure the holes on the arm's underside first.
  - Print a small test strip with holes of about 4.8, 4.9 and 5.0 mm to tune the pin fit.
  - Keep the power socket, the USB-C port and the M5Stack buttons reachable.
  - Done when: the arm is fixed down and does not lift or flex when moved slowly to full reach in several directions,
    and the mount design and the test are recorded in environment_setup.md section 9.
- [ ] **Get a joint 3 servo for arm A and fit it (user).** Contact Elephant Robotics support with the photos of the
  burst capacitor and arm A's serial number, and ask for a **joint 3** servo for the **280 M5** (whether they sell
  spares is untested here). On arm B, joints 1–3 run at about 12 V and joints 4–6 at about 7.5 V, so the two groups
  are probably different servo types (hypothesis): order the one for joint 3. Replace the whole servo, not only the
  capacitor: the heat and smell suggest more damage on its board (hypothesis).
  - Done when: the new servo is fitted, and its source and part number are recorded in environment_setup.md section 9.
- [ ] **Power arm A up again after the repair (user + agent).** Use the same checks and menu steps as arm B
  (environment_setup.md section 9): stay at the wall plug, select USB UART, then run `hardware/mycobot/read_arm_state.py`.
  - Done when: arm A powers on with no heat and `read_arm_state.py` reports six joint angles, all servo temperatures
    and voltages, and error information 0, recorded in environment_setup.md section 9.
- [ ] **Record both arms' serial numbers (user).** Read them from the base labels.
  - Done when: they are in environment_setup.md section 9.
- [ ] **Optional: read the voltage printed on arm A's burst capacitor (user).** It would confirm the classified cause.
  A rating of 16 V or more fits a servo fault; 10 V or less would contradict it.
  - Done when: the rating is recorded in environment_setup.md section 9.

## P1: Install and smoke-test Isaac Lab

- [ ] **Re-check the current Isaac Lab release and requirements** before installing. The docs' facts date from
  2026-10-29. This is read-only web research, so an agent can do it without approval, and before the driver update.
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
- [ ] **Measure the real arm from Python** (arm B, `pymycobot` 4.0.8 in `C:\dev\mycobot-venv`, D-011): the command
  rate it accepts, the delay between command and motion, and how repeatably it reaches the same position. Reading the
  state and moving joint 6 already work (2026-12-16, training_protocol.md section 17). Anything beyond joint 6 needs
  the desk mount (P0-hardware).
  - First, optional and allowed before the mount: repeat the joint 6 move of `hardware/mycobot/nudge_j6.py` five times,
    with the user present, and report the mean and spread of the error. One move stopped 0.60° and 0.70° short.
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
- [ ] Later tasks on the arm, such as grasping or lifting. These would need a gripper, which the user does not have and
  considers too expensive for now (2026-12-07).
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
- [x] 2026-12-16: **first commanded motion of a real arm.** `hardware/mycobot/nudge_j6.py` turned arm B's joint 6 by
  10° and back at speed 15; the arm's readings and the user's eyes agree. Recorded in training_protocol.md section 17.

# TODO: isaac-sim-rl

**Last updated:** 2026-10-29

Prioritized task list. Keep it consistent with [PROJECT_STATUS.md](PROJECT_STATUS.md). `/wrap` updates it at the end of every session.
Each task has a **Done when** line: the evidence that proves it is finished. Tasks marked **(user)** need the user's own action.

## P0: Unblock installation

- [ ] **Commit and push the initial setup (user).** Review the files listed in the 2026-10-29 session log, then commit and push from your own terminal.
  - Done when: `git status -sb` shows `main...origin/main` with nothing ahead, and GitHub shows the files.
- [ ] **Decide the Isaac Lab version and physics backend (user + agent): D-005.** Recommended: Isaac Lab 3.0.0, with Newton
  (no Isaac Sim) for headless training first and Isaac Sim 6.2 added only if needed.
  - Done when: D-005 is `Accepted` in [DECISIONS.md](DECISIONS.md) with its rationale.
- [ ] **Confirm the install location (user): D-006.** The proposal is `C:\dev\IsaacLab`, outside OneDrive, with no spaces in the path.
  - Done when: D-006 is `Accepted` or revised.
- [ ] **Update the NVIDIA driver to 595.97 or later (user).** The current driver is 592.15. Note the old version for rollback.
  - Done when: `nvidia-smi` shows 595.97 or later, and the audit ENV section no longer warns about the driver.

## P1: Install and smoke-test Isaac Lab

- [ ] **Install `uv`.** See [docs/environment_setup.md](docs/environment_setup.md) section 5.
  - Done when: `uv --version` works in a new terminal, and the version is recorded in environment_setup.md.
- [ ] **Clone Isaac Lab v3.0.0 and set `ISAACLAB_PATH`.**
  - Done when: the audit ENV section reports the checkout at tag `v3.0.0` and the package versions, and
    environment_setup.md section 1 is updated with them.
- [ ] **Run the Cartpole smoke test** (`Isaac-Cartpole-Direct`, headless, small iteration count). First check the
  real flag names with `uv run isaaclab train --help`.
  - Done when: the run completes, a checkpoint and TensorBoard events exist, and the run is recorded as EXP-001 with its
    command, duration, VRAM use and the exact flags that worked. A failure is also a valid result: record it.
- [ ] **(Optional) Verify Isaac Sim 6.2 starts on this GPU** (`uv sync --extra isaacsim`, then the `create_empty.py` tutorial).
  - Done when: the result (works or fails, with the error) is recorded in environment_setup.md section 7.

## P2: Stock locomotion task (build step 2)

- [ ] **Choose the stock task and robot.** List the available locomotion task IDs in Isaac Lab 3.0, then pick a flat-terrain
  velocity task for ANYmal or a Unitree quadruped. Record the choice as a decision.
  - Done when: a decision entry exists, and the task's observations, actions, rewards, terminations and timestep are
    copied into [docs/training_protocol.md](docs/training_protocol.md) sections 3 to 6 with the config file paths.
- [ ] **Find the largest number of environments that fits in 8 GB VRAM** for that task (short runs, doubling the count).
  - Done when: the measured VRAM per environment count is in training_protocol.md section 5.
- [ ] **Define the locomotion evaluation metrics and success thresholds**, for example velocity-tracking error and fall rate.
  - Done when: training_protocol.md section 12 is no longer Tentative.
- [ ] **Train the baseline stock policy** (ask the user before launching; the run will be long).
  - Done when: an EXP entry has status `trained-not-evaluated` or better, with checkpoint paths.
- [ ] **Evaluate the baseline** with the documented protocol.
  - Done when: the EXP entry has status `evaluated` with metrics and the evaluation command.

## P3: Own environment and reward (build steps 3 and 4)

- [ ] **Scaffold the custom task package in this repo.** Check whether Isaac Lab 3.0 still provides an external-project
  template, and decide where its logs go (not OneDrive).
  - Done when: the task registers, a smoke test runs, and the result is recorded.
- [ ] **Write a reward function, train and evaluate.** Same evidence standard as P2.

## P4: Research question (build step 5)

- [ ] **Choose the question** (domain-randomization ablation, reward shaping or sample efficiency) and write the experiment
  design before running anything: hypothesis, conditions, seeds per condition, metric and stopping rule.
  - Done when: a design section exists in [docs/experiment_log.md](docs/experiment_log.md) and a decision entry exists.
- [ ] **Run, analyze and write up the measured finding.**

## Backlog / later

- [ ] Decide whether to use Weights & Biases (needs an API key kept in an ignored `.env`) or TensorBoard only.
- [ ] Decide whether to move this repo out of OneDrive.
- [ ] Decide how to publish the final policy (Git LFS for one small exported policy, or a GitHub Release asset).
- [ ] Phase 2 (optional, only after Phase 1 works): a physical robot, or a sim-to-real transfer to the mecanum robot (Project 1).

## Done

- [x] 2026-10-29: Git repo initialized; private GitHub repo `isaac-sim-rl` created and set as `origin` (nothing pushed).
- [x] 2026-10-29: handoff documentation created from verified machine facts and the original brief.
- [x] 2026-10-29: `/catchup` and `/wrap` skills and their helper scripts implemented and tested (see the session log).

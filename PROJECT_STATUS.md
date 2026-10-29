# Project Status: isaac-sim-rl

> This is the authoritative snapshot of the project's current state. `/wrap` updates it at the end of every session.
> History lives in [docs/sessions/SESSION_LOG.md](docs/sessions/SESSION_LOG.md) and runs in
> [docs/experiment_log.md](docs/experiment_log.md).

**Last updated:** 2026-10-29, by session [2026-10-29-project-setup-and-handoff-workflow](docs/sessions/2026-10-29-project-setup-and-handoff-workflow.md)
**Code revision:** no commits yet. The setup files are uncommitted in the working tree, and the user makes the first commit and push.
**Stage:** Phase 1, build step 1 of 5 ("Install Isaac Lab"). **Not started.** No simulator, project code, training run,
checkpoint or evaluation exists yet. Only the repository, the documentation and the agent workflow exist.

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

- **Objective:** own an RL training loop end to end, as described in the original brief in [PROJECT_BACKGROUND.md](PROJECT_BACKGROUND.md).
  The plan is to train a PPO locomotion policy in Isaac Lab, first on a stock task, then on an environment and reward
  function written in this repo, and then to run one controlled experiment that produces a measured finding.
- **Stage:** pre-installation. The project-management infrastructure is in place: the Git repo, the private GitHub
  remote, the handoff documents, `/catchup` and `/wrap`. That infrastructure is Verified (see the 2026-10-29 session log).

## 2. Task the robot is intended to learn

- Legged locomotion, most likely velocity-command tracking on flat and then rough terrain. **Planned.**
  The exact stock task ID is not chosen. ANYmal or Unitree are the candidates from the brief.
- The success criteria (metrics and thresholds) are **not defined yet**. See section 13.

## 3. Simulation environment and scene

- None exists. **Planned.** Isaac Lab 3.0.0 is the leading candidate. The physics backend (Newton without Isaac Sim, or
  Isaac Sim 6.2 PhysX) is undecided. See D-005.

## 4. Robot, assets, observations, actions, rewards

- Robot asset: undecided, **Planned**. The candidates are ANYmal (C or D) and a Unitree quadruped such as Go2. The
  exact assets and task IDs in Isaac Lab 3.0 must be confirmed after installation.
- Observations, actions, rewards and terminations: none defined. For the stock task they will be copied from its config
  into [docs/training_protocol.md](docs/training_protocol.md) once it is chosen.

## 5. RL algorithm and training framework

- PPO, as the brief requires (D-001, Accepted).
- The library is **Tentative**: RSL-RL, which Isaac Lab 3.0.0 bundles at version 5.5.1 according to its release notes
  (untested here). See D-007.

## 6. Environment configuration and key hyperparameters

- None. The number of environments, the timestep and the PPO hyperparameters will be recorded per run in the experiment log.

## 7. Simulation, physics, rendering and compute

Machine facts, **Verified** on 2026-10-29 by command output (details in [docs/environment_setup.md](docs/environment_setup.md)):

| Item | Value |
|---|---|
| OS | Windows 11 Home 10.0.26200 |
| CPU / RAM | Intel Core i9-14900HX (24 cores, 32 threads) / 31.7 GB |
| GPU | NVIDIA GeForce RTX 5070 Laptop GPU, 8151 MiB VRAM, compute capability 12.0 (Blackwell); Intel UHD integrated GPU also present |
| NVIDIA driver | 592.15 (`nvidia-smi` reports CUDA 13.1 driver API) |
| Isaac Sim / Isaac Lab / RL libraries | **not installed** (none importable from any Python on the machine) |
| PyTorch | only `2.13.0+cpu` in Python 3.11; **no CUDA PyTorch build exists** on the machine |

The rendering and physics configuration is undecided (D-005).

## 8. Implemented features and completed milestones

| Item | Status | Evidence |
|---|---|---|
| Git repository (`main`) with `.gitignore` and `.gitattributes` | Verified | `git status`; audit shows no large or secret files would be published |
| Private GitHub repo `nuhshaheer-2007/isaac-sim-rl`, set as `origin` | Verified | created 2026-10-29; `gh repo view` reports PRIVATE and empty; `git ls-remote origin` succeeds |
| Handoff documents (this file, TODO, decisions, background, setup, protocol, experiment log, session logs) | Verified | `check_docs.sh` reports 0 failures |
| `/catchup` skill and `git_sync.sh` | Verified | git_sync tested in 8 sandbox scenarios; a fresh headless agent ran the literal `/catchup` command on this repo, gave a correct summary and changed no files (hash-checked) |
| `/wrap` skill, `check_docs.sh` and `audit_project.sh` | Verified | audit tested against planted secrets, artifacts and runs; check_docs caught all 14 planted doc errors; fresh agents ran `/wrap` twice on a repo copy: one log, one index row, nothing staged or committed; also executed for this session |
| `git push` / `git clean` / `git reset --hard` deny rules in `.claude/settings.json` | Implemented, unverified | the JSON is valid; enforcement deliberately not tested, because that would mean running `git push` |
| Isaac Lab installation | Planned | — |
| Stock-task training, custom environment, research experiment | Planned | — |

## 9. Training runs completed

**None.** No training run has been started. See [docs/experiment_log.md](docs/experiment_log.md).

## 10. Evaluation procedures and results

**None.** The planned evaluation protocol is in [docs/training_protocol.md](docs/training_protocol.md) section 12. It is Tentative.

## 11. Bugs, blockers, limitations and risks

| Item | Status | Notes |
|---|---|---|
| NVIDIA driver 592.15 is older than the 595.97 that Isaac Lab 3.0.0 / Isaac Sim 6.2 list for Windows | **Blocked** (installation) | Needs a user-side driver update. One user report (not official) describes Isaac Sim 5.1 GUI crashes on an RTX 5070 Ti with driver 595.79; record before and after versions |
| 8 GB VRAM is below Isaac Sim's documented 16 GB baseline | Risk | May limit the number of parallel environments and rendering. Headless Newton training is hypothesized to be lighter (untested) |
| 31.7 GB RAM is at the documented 32 GB minimum for Isaac Sim | Risk | Minor; avoid running other heavy apps during simulation |
| The repo is in OneDrive and its path has spaces | Risk | Syncing multi-GB training logs through OneDrive is undesirable, and some tooling breaks on spaces (hypothesis). D-006 proposes keeping Isaac Lab and its logs at `C:\dev\IsaacLab` |
| The original brief says "my PyTorch CUDA build suggests I have one", but the only PyTorch found is a CPU build | Resolved as a fact | An NVIDIA GPU exists (verified). Isaac Lab's uv setup installs its own CUDA PyTorch |
| `uv` is not installed | Planned | Isaac Lab 3.0 recommends uv |

## 12. Checkpoints and experiment artifacts

**None exist.** `audit_project.sh` found no run folders under `./logs` and no Isaac Lab checkout.
Training outputs will live outside Git (D-003) and be recorded in the experiment log.

## 13. Unresolved design choices

- D-005 (Open): the Isaac Lab version and physics backend.
- D-006 (Tentative): install Isaac Lab and keep training logs outside OneDrive, at `C:\dev\IsaacLab`.
- D-007 (Tentative): the RL library (RSL-RL).
- Open, not yet a decision:
  - which stock task and robot to use
  - the locomotion success metrics and thresholds
  - which research question to study (domain-randomization ablation, reward shaping or sample efficiency)
  - whether to use Weights & Biases in addition to TensorBoard
  - whether to move this repo out of OneDrive

## 14. Highest-priority next steps

See [TODO.md](TODO.md) for details and verification criteria.

1. **User:** review this setup, then commit and push it manually (commands in the 2026-10-29 session log).
2. **User:** decide D-005 (Isaac Lab 3.0.0 is recommended) and confirm the install location (D-006).
3. **User:** update the NVIDIA driver to at least 595.97 and record the before and after versions.
4. Install `uv` and clone Isaac Lab v3.0.0, then run the Cartpole smoke test with a small iteration count. Record it as EXP-001.
5. Choose the stock locomotion task and find the largest number of environments that fits in 8 GB VRAM.

## 15. Last documented update

- 2026-10-29: initial setup session. No commit yet; the user makes the first commit.

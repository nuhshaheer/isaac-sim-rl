# isaac-sim-rl

Reinforcement learning development, simulation environments, training, and evaluation in NVIDIA Isaac Sim.

## Objective

The goal is to learn RL and Isaac Lab by owning a reinforcement learning training loop end to end. A 6-DOF desktop
robot arm, an Elephant Robotics **myCobot 280 M5**, learns with **PPO** in **NVIDIA Isaac Lab** to **point a 3D-printed
tip at a target while avoiding a box** (D-012 in [DECISIONS.md](DECISIONS.md)). This replaced the original
legged-locomotion plan (D-008).

1. Check the pipeline once on a stock arm task (Isaac Lab's Franka reach).
2. Train the myCobot 280 environment and reward written in this repo.
3. Run the policy on the real arm, and compare it with the arm's built-in move command, which does not avoid obstacles.
4. Run one controlled experiment. Proposed: does domain randomization reduce the sim-to-real gap?

The deliverable is **a trained policy plus a measured finding about how it was trained**. The full brief and
background are in [PROJECT_BACKGROUND.md](PROJECT_BACKGROUND.md).

## Current state (2026-12-26)

| Part | Status |
|---|---|
| Isaac Lab 3.0 (`release/3.0.0`, Newton physics, no Isaac Sim) on Windows 11, RTX 5070 Laptop GPU (8 GB) | **Installed and working** (EXP-001) |
| Stock Franka reach pipeline test | **Trained** in full: training success rate 1.00 after 1000 iterations (EXP-007). Not formally evaluated |
| myCobot 280 M5 simulation model | Corrected URDF built and checked ([assets/mycobot_280_m5/](assets/mycobot_280_m5/)); not imported into Isaac Lab yet |
| myCobot environment, reward, training | Planned |
| Real arm (arm B) | Works over USB (`pymycobot`); moved slowly to full reach in front of its mount |
| Desk mount | Built and tested for slow moves ([cad/](cad/)) |
| Pointer tip | Planned |

The authoritative, detailed state is in **[PROJECT_STATUS.md](PROJECT_STATUS.md)**, the next tasks are in
**[TODO.md](TODO.md)**, and every training run is in **[docs/experiment_log.md](docs/experiment_log.md)**.

## Repository layout

```text
isaac-sim-rl/
├── CLAUDE.md               # rules and workflow for AI agents (read automatically by Claude Code)
├── README.md               # this file
├── PROJECT_STATUS.md       # authoritative current-state snapshot
├── PROJECT_BACKGROUND.md   # motivation, task definition, constraints, references, original brief
├── DECISIONS.md            # numbered technical decisions (D-NNN) with status and rationale
├── TODO.md                 # prioritized tasks with "Done when" criteria
├── assets/mycobot_280_m5/  # simulation model of the arm: corrected URDF, meshes, build and check scripts
├── cad/                    # 3D models: the desk mount; the pointer tip to come (downloaded LEGO parts stay local)
├── hardware/mycobot/       # real-arm scripts (pymycobot): read_arm_state.py, nudge_j6.py, mount_reach_test.py
│   └── photos/             # reference photos of the arm, kept locally (git-ignored)
├── docs/
│   ├── environment_setup.md    # machine facts, the verified Isaac Lab install, robot hardware
│   ├── training_protocol.md    # training/evaluation protocol (planned → verified as it is exercised)
│   ├── experiment_log.md       # index + records of every training/evaluation run (EXP-NNN)
│   └── sessions/
│       ├── SESSION_LOG.md      # index of AI work sessions
│       └── YYYY-MM-DD-topic.md # one log per session
└── .claude/
    ├── settings.json           # denies git push / git clean / git reset --hard for Claude
    ├── skills/catchup/SKILL.md # /catchup
    ├── skills/wrap/            # /wrap + session-log template
    └── scripts/                # git_sync.sh, check_docs.sh, audit_project.sh (Bash)
```

The project code so far is the model's two scripts in `assets/mycobot_280_m5/` (D-013) and `hardware/mycobot/`: three small `pymycobot` scripts for the real arm: a read-only state
check, a joint 6 first-motion test and a slow full-reach test (D-011). The custom task package and its configs will be added when the myCobot task is built (build step 3 of D-008).
Isaac Lab itself and all training outputs live outside this repository, in `C:\dev\IsaacLab` (D-003 and D-006 in
[DECISIONS.md](DECISIONS.md)).

## Environment setup

See [docs/environment_setup.md](docs/environment_setup.md).

- **Verified:** Windows 11, i9-14900HX, 31.7 GB RAM, RTX 5070 Laptop GPU with 8 GB VRAM, driver 592.15. Isaac Lab
  `release/3.0.0` at `0e073af84` in `C:\dev\IsaacLab`, with uv 0.14.0, Python 3.12.16, PyTorch 2.11.0 (CUDA 13.0),
  Newton 1.6.1 and RSL-RL 5.5.1. Isaac Sim is not installed (D-005).
- Installed by: the official uv installer, then
  `git clone --branch release/3.0.0 https://github.com/isaac-sim/IsaacLab.git C:\dev\IsaacLab` and
  `uv run --locked isaaclab train --help` (environment_setup.md section 5).

## Training and evaluation workflow

See [docs/training_protocol.md](docs/training_protocol.md), which lists the confirmed training flags. From
`C:\dev\IsaacLab`:

```powershell
# train (verified, EXP-001 to EXP-007); runs without a window unless --viz newton_gl is given
uv run --locked isaaclab train --rl_library rsl_rl --task <TASK_ID> --num_envs <N> --max_iterations <N> --seed <N> physics=newton_mjwarp
# watch a trained policy (verified, EXP-007)
uv run --locked isaaclab play --rl_library rsl_rl --task <TASK_ID> --num_envs 16 --checkpoint <model_N.pt> --viz newton_gl physics=newton_mjwarp
```

Runs are written to `C:\dev\IsaacLab\logs\rsl_rl\<experiment>\<timestamp>_<run_name>\`.

Every run is recorded in [docs/experiment_log.md](docs/experiment_log.md). Checkpoints are not stored in Git.

## Working with AI agents: `/catchup` and `/wrap`

The project is built to be continued by any new agent session without the previous conversation.

- **`/catchup`**: run at the start of a session in Claude Code, opened in this folder. It does the following:
  - fetches from GitHub, and fast-forwards only when that is safe (it never pushes, and never overwrites local changes)
  - reads the docs
  - audits the code, runs, checkpoints and running jobs
  - summarizes the state and the next task
  You can add a task, for example `/catchup install Isaac Lab`.
- **`/wrap`**: run at the end of a session. It does the following:
  - audits the whole project
  - updates PROJECT_STATUS, TODO, the experiment log and the decisions
  - writes this session's log, or updates it if `/wrap` is rerun
  - validates
  - prints the exact commands for you to review, commit and push
  It does not commit unless you ask, and it never pushes.

The helper scripts can also be run by hand from Git Bash at the repository root:

```bash
bash .claude/scripts/git_sync.sh --check-only   # fetch + report ahead/behind; changes nothing
bash .claude/scripts/check_docs.sh              # documentation consistency
bash .claude/scripts/audit_project.sh           # read-only audit: git, env, jobs, runs, artifacts, secrets
```

## Committing and pushing (manual: you do this, never the agent)

Run these from the repository root, in Git Bash or PowerShell (the VS Code terminal works). `/wrap` prints the exact
file list for each session.

```bash
cd "C:/Users/nuhbm/OneDrive/Desktop/nuhs projects/3 - RL in Isaac Lab"
git status                       # what changed
git diff -- <files>              # review unstaged changes
git add -- <specific files>      # stage only what you intend to publish
git diff --cached                # review exactly what will be committed
git commit -m "<message>"        # commit locally
git push -u origin main          # first push; afterwards just: git push
```

- **If GitHub has newer commits** (the push is rejected): run `git pull --ff-only origin main`, then push again.
- **If the branches have diverged:** run `git pull --rebase origin main`. Resolve any conflicts, then
  `git add <file>` and `git rebase --continue`, or back out with `git rebase --abort`. Then push.
- **Never force-push.**

The GitHub repository is **private**: https://github.com/nuhshaheer/isaac-sim-rl.

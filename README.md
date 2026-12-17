# isaac-sim-rl

Reinforcement learning development, simulation environments, training, and evaluation in NVIDIA Isaac Sim.

## Objective

The goal is to learn RL and Isaac Lab by owning a reinforcement learning training loop end to end. The project trains a
reaching policy for a 6-DOF robot arm, an Elephant Robotics **myCobot 280**, with **PPO** in **NVIDIA Isaac Lab**.
This replaced the original legged-locomotion plan on 2026-11-17 (D-008 in [DECISIONS.md](DECISIONS.md)).

1. Train on a stock arm task (a Franka reach task).
2. Train on a myCobot 280 environment and reward function written in this repo.
3. Run the policy on the real arm.
4. Run one controlled experiment, such as a domain-randomization ablation (proposed: does it reduce the sim-to-real
   gap?), reward shaping or sample efficiency.

The deliverable is **a trained policy plus a measured finding about how it was trained**. The full brief and
background are in [PROJECT_BACKGROUND.md](PROJECT_BACKGROUND.md).

## Current state (2026-12-16)

**Pre-installation.** The repository, the documentation and the agent workflow are set up. Isaac Lab is not installed
yet, and no environment, training run or checkpoint exists. The NVIDIA driver must be updated first (592.15 is
installed; Isaac Lab 3.0.0 lists 595.97 for Windows).

**Real arm:** the user has two myCobot 280 M5 arms. Arm B, given to the user on 2026-12-16, works. It connects over
USB as COM5, reports its joints through `pymycobot`, and has turned joint 6 by 10° and back on command. It needs a
3D-printed desk mount before any larger motion (D-010). Arm A's joint 3 servo failed on its first power-up
(2026-12-12), most likely from a fault inside that servo, and it needs a replacement.
The authoritative, detailed state is in **[PROJECT_STATUS.md](PROJECT_STATUS.md)**, and the next tasks are in **[TODO.md](TODO.md)**.

## Repository layout

```text
isaac-sim-rl/
├── CLAUDE.md               # rules and workflow for AI agents (read automatically by Claude Code)
├── README.md               # this file
├── PROJECT_STATUS.md       # authoritative current-state snapshot
├── PROJECT_BACKGROUND.md   # motivation, task definition, constraints, references, original brief
├── DECISIONS.md            # numbered technical decisions (D-NNN) with status and rationale
├── TODO.md                 # prioritized tasks with "Done when" criteria
├── hardware/mycobot/       # real-arm scripts (pymycobot): read_arm_state.py, nudge_j6.py
├── docs/
│   ├── environment_setup.md    # verified machine facts + planned Isaac Lab install procedure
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

The only project code so far is `hardware/mycobot/`: two small `pymycobot` scripts for the real arm, a read-only state
check and a joint 6 first-motion test (D-011). The custom task package and its configs will be added when Phase 1
reaches build step 3.
Isaac Lab itself and all training outputs live outside this repository: the plan is `C:\dev\IsaacLab`
(see D-003 and D-006 in [DECISIONS.md](DECISIONS.md)).

## Environment setup

See [docs/environment_setup.md](docs/environment_setup.md).

- **Verified:** the machine facts (Windows 11, i9-14900HX, 31.7 GB RAM, RTX 5070 Laptop GPU with 8 GB VRAM,
  driver 592.15). Isaac Sim, Isaac Lab, uv and the RL libraries are not installed.
- **Untested here:** the installation procedure (uv plus Isaac Lab v3.0.0), taken from the official docs.

## Training and evaluation workflow

See [docs/training_protocol.md](docs/training_protocol.md). Every command there is currently **Planned (untested here)**.
The documented Isaac Lab 3.0.0 entry points are:

```powershell
cd C:\dev\IsaacLab
uv run isaaclab train --rl_library rsl_rl --task <TASK_ID> physics=newton_mjwarp   # untested here
uv run isaaclab play  --rl_library rsl_rl --task <TASK_ID> --viz newton_gl         # untested here
```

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

# isaac-sim-rl

Reinforcement learning development, simulation environments, training, and evaluation in NVIDIA Isaac Sim.

## Objective

The goal is to learn RL and Isaac Lab by owning a reinforcement learning training loop end to end. A 6-DOF desktop
robot arm, an Elephant Robotics **myCobot 280 M5**, learns with **PPO** in **NVIDIA Isaac Lab** to **play a buzz wire game**: carry
a ring along a curved track and back without touching it (D-014 in [DECISIONS.md](DECISIONS.md)). This replaced the
original legged-locomotion plan (D-008) and a pointing task (D-012).

1. Check the pipeline once on a stock arm task (Isaac Lab's Franka reach).
2. Train the myCobot 280 environment and reward written in this repo.
3. Run the policy on the real arm, along a 3D-printed track, with an Arduino counting the touches.
4. Run one controlled experiment (D-015): does practising with the errors of a real arm reduce touches?

The deliverable is **a trained policy plus a measured finding about how it was trained**. The full brief and
background are in [PROJECT_BACKGROUND.md](PROJECT_BACKGROUND.md).

## Current state (2026-12-30)

| Part | Status |
|---|---|
| Isaac Lab 3.0 (`release/3.0.0`, Newton physics, no Isaac Sim) on Windows 11, RTX 5070 Laptop GPU (8 GB) | **Installed and working** (EXP-001) |
| Stock Franka reach pipeline test | **Trained** in full (EXP-007). Not formally evaluated |
| myCobot 280 M5 simulation model | **Working** in Isaac Lab ([assets/mycobot_280_m5/](assets/mycobot_280_m5/)) |
| Buzz wire game: environment, reward, training ([sim/](sim/)) | **Evaluated in simulation** on 100 tracks it never practised on. The best policy plays 100% of tries clean with a 30 or 40 mm ring and real-arm errors (EXP-022, one seed) |
| Experiment: practice with real-arm errors | **First result, simulation only:** 99.8% clean tries on arms with errors, against 61.3% without such practice (EXP-015, EXP-014). One seed each, and an older version of the game |
| Real arm (arm B) | **Plays the real game.** With a printed 30 mm ring: 22 laps at full speed without a beep, on the tracks Hard, Extra hard and Brutal, after two corrections (EXP-025 to EXP-029, D-020) |
| Desk mount | Built and in use ([cad/](cad/)) |
| Touch counter (Arduino) | Works in the real game ([hardware/buzz_wire/](hardware/buzz_wire/)). `play_policy.py` does not read it yet |
| Printed ring and track | Printed and in use ([cad/README.md](cad/README.md)): both rings, the stand and three of the five tracks |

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
├── cad/                    # 3D models: the desk mount, the ring, the stand and five tracks (downloaded LEGO parts stay local)
├── sim/                    # the buzz wire game in simulation
│   ├── ring_task/          # the Isaac Lab tasks: scene, observations, rewards, simulated real-arm errors, PPO settings
│   ├── arm_model.py, buzz_track.py          # the arm's geometry; the track's design
│   ├── make_goals.py, make_tracks.py        # make the practice goals and the random tracks (run once)
│   ├── check_ring_task.py, check_track_game.py, route_check.py   # checks without physics
│   ├── joint_range_test.py, follow_track_test.py                 # simulator tests without a policy
│   ├── score_track_game.py # scores trained policies
│   ├── show_tracks.py      # the five tracks to print, as numbers
│   └── pack_policy.py, check_policy_brain.py   # get a policy ready for the real arm; check that it chooses the same there
├── hardware/
│   ├── buzz_wire/          # Arduino sketch that counts and sounds touches
│   └── mycobot/            # real-arm scripts (pymycobot): state, mount test, delay and stream tests, play_policy.py (runs a policy)
│       ├── measurements/   # readings saved by the tests and by play_policy.py
│       └── photos/         # reference photos of the arm, kept locally (git-ignored)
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

Every program starts with a plain-language explanation of what it does, why, and how to run it.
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
# train a stock task (verified, EXP-001 to EXP-007); runs without a window unless --viz newton_gl is given
uv run --locked isaaclab train --rl_library rsl_rl --task <TASK_ID> --num_envs <N> --max_iterations <N> --seed <N> physics=newton_mjwarp
# train the game: first point Python at this repo's sim folder; run sim/make_tracks.py once before (verified, EXP-009 to EXP-022)
$env:PYTHONPATH = "C:\Users\nuhbm\OneDrive\Desktop\nuhs projects\3 - RL in Isaac Lab\sim"
uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Buzz-Wire-Errors --num_envs 4096 --max_iterations 400 --seed 42 --run_name <expNNN_name>
# watch a trained policy (verified, EXP-007)
uv run --locked isaaclab play --rl_library rsl_rl --task <TASK_ID> --num_envs 16 --checkpoint <model_N.pt> --viz newton_gl physics=newton_mjwarp
```

Runs are written to `C:\dev\IsaacLab\logs\rsl_rl\<experiment>\<timestamp>_<run_name>\`.

How to score a policy is in training_protocol.md section 12. Every run is recorded in [docs/experiment_log.md](docs/experiment_log.md). Checkpoints are not stored in Git.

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

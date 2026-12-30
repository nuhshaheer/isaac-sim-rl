# isaac-sim-rl

A robot arm that learned to play a buzz wire game in simulation, and then played it for real.

**The project is a success (2026-12-30).** A policy trained with reinforcement learning on a laptop carries a ring along 3D-printed, copper-wrapped tracks on a real desktop arm, there and
back, at full speed, without a beep. It had never practised on these tracks, and it has no camera: it is only told the track's shape as numbers.

## The result

The arm is an Elephant Robotics **myCobot 280 M5** with 6 joints. The policy was trained with **PPO** in **NVIDIA Isaac Lab 3.0** (Newton physics, without Isaac Sim) in about 18 minutes, on an
RTX 5070 Laptop GPU with 8 GB.

**On the real arm** (30 mm ring, 6 mm track, full speed; one lap is there and back):

| Track | Length | Recorded laps without a beep | Time per lap | Source |
|---|---|---|---|---|
| Hard | 368 mm | 7 of 7 | 15.7 to 15.8 s | EXP-026 |
| Extra hard | 425 mm | 7 of 7 | 19.4 s | EXP-027 |
| Brutal | 406 mm | 8 of 8 | 18.2 to 18.3 s | EXP-029 |

Two things had to be corrected on the way. At first Hard had 4 to 7 touches a lap, because the ring sat about 45 degrees turned (EXP-025). Later Brutal had one long touch near each start,
because of the pose in which the arm began (EXP-028). The policy itself was never changed (D-020 in [DECISIONS.md](DECISIONS.md)). Beeps were judged by ear, and the buzzer was tested by hand.

**In simulation** the same policy played 1000 of 1000 tries without a touch, on 100 tracks it had never practised on, with a 30 mm ring and the simulated errors of a real arm (EXP-022).

## What was learned about training

The first three are measured in simulation, with one training run per policy. That is a first result, not a final one.

- **Practising with a smaller ring helps.** With a 30 mm ring, the policy that had practised with a 20 mm ring played 100% of tries clean, the one that had practised with 30 mm 95.6%. The ring
  was the only difference in their training (EXP-022, EXP-021).
- **Practising with the errors of a real arm helps.** On arms with errors: 99.8% clean tries with such practice, 61.3% without (EXP-015, EXP-014). This was an older version of the game, with a shorter
  delay than the real arm has. The comparison still has to be repeated with the present version (D-015).
- **A simulated error can hide a fault.** Two policies shook, and only an exam on perfect arms showed it: 74.0% and 0% clean. After longer training in which shaking does not pay: 98.0% and 100% (EXP-018, EXP-019, EXP-021, EXP-022; D-017).
- **On the real arm, it matters a lot how the ring is mounted.** One correction of 45 degrees took Hard from 4 to 7 touches a lap to none heard (EXP-025, EXP-026).

## The goals, and where they stand

| Goal of the original brief | Status |
|---|---|
| Install Isaac Lab | **Done** (EXP-001) |
| Run a stock task | **Done**, with a robot arm instead of a walking robot (EXP-007, D-008) |
| An environment and reward of our own | **Done**: the buzz wire game in [sim/ring_task/](sim/ring_task/) (D-014) |
| Train with PPO | **Done**: 22 recorded runs, short tests included (EXP-001 to EXP-022) |
| Study one real question | **First results** (above). The final comparison of D-015, with several training runs per policy, is not done |
| Optional: bring a policy to a physical robot | **Done**: EXP-023 to EXP-029 |

The full brief is in [PROJECT_BACKGROUND.md](PROJECT_BACKGROUND.md). The detailed state is in **[PROJECT_STATUS.md](PROJECT_STATUS.md)**, the open tasks are in
**[TODO.md](TODO.md)**, and every run is in **[docs/experiment_log.md](docs/experiment_log.md)**.

## What was built

| Part | Where |
|---|---|
| The game in simulation: tracks, rewards, simulated arm errors, training and scoring | [sim/](sim/) |
| A corrected simulation model of the arm | [assets/mycobot_280_m5/](assets/mycobot_280_m5/) |
| The program that lets the policy move the real arm | [hardware/mycobot/play_policy.py](hardware/mycobot/play_policy.py) |
| The touch counter with a buzzer (Arduino) | [hardware/buzz_wire/](hardware/buzz_wire/) |
| The 3D-printed desk mount, rings and stand, and five track designs, of which three are printed and played | [cad/](cad/README.md) |

How to play the real game, step by step: [docs/training_protocol.md](docs/training_protocol.md) section 17.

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

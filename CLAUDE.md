# CLAUDE.md: instructions for AI agents working on isaac-sim-rl

## What this project is

Reinforcement learning for a 6-DOF robot arm in NVIDIA Isaac Lab (Isaac Sim ecosystem). The goal is to learn RL and
Isaac Lab by owning an RL training loop end to end. The robot is the user's Elephant Robotics myCobot 280, learning to play
a buzz wire game: carry a ring along a 3D-printed track and back without touching it. The track is given as numbers, with
no camera (D-014, which replaced pointing around a box, D-012). This replaced the original legged-locomotion plan on
2026-11-17 (D-008). The plan is:

1. Check the pipeline once on a stock arm task (Isaac Lab's `Isaac-Reach-Franka`).
2. Train on a myCobot 280 environment and reward function written in this repo.
3. Run the policy on the real arm.
4. Run one controlled experiment (D-015): does training with simulated real-arm errors reduce touches?

The deliverable is a trained policy plus a measured finding about how it was trained.
The full brief is in [PROJECT_BACKGROUND.md](PROJECT_BACKGROUND.md).

The current state is always in [PROJECT_STATUS.md](PROJECT_STATUS.md). Do not rely on this file for status.

## Reading order for a new agent

Run `/catchup` first. It does all of this. Done by hand, the order is:

1. [PROJECT_STATUS.md](PROJECT_STATUS.md): the authoritative current state.
2. [TODO.md](TODO.md): prioritized next tasks.
3. [docs/experiment_log.md](docs/experiment_log.md): every training and evaluation run.
4. [docs/sessions/SESSION_LOG.md](docs/sessions/SESSION_LOG.md), then the newest session log. Read older logs only when needed.
5. [docs/training_protocol.md](docs/training_protocol.md) and [docs/environment_setup.md](docs/environment_setup.md).
6. [DECISIONS.md](DECISIONS.md) and [PROJECT_BACKGROUND.md](PROJECT_BACKGROUND.md).

Then check the documents against the code, logs and checkpoints. Documentation can be stale; evidence wins.

## Session workflow

- **Start:** `/catchup` (defined in [.claude/skills/catchup/SKILL.md](.claude/skills/catchup/SKILL.md)). It syncs from
  GitHub safely (fetch, then fast-forward only), reads the docs, audits the project and summarizes the state and the next task.
- **End:** `/wrap` (defined in [.claude/skills/wrap/SKILL.md](.claude/skills/wrap/SKILL.md)). It audits the project,
  updates every affected document, writes or updates this session's log, validates, and gives the user exact
  commands to commit and push.
- Helper scripts live in `.claude/scripts/`. All are Bash: on Windows use the Bash tool (Git Bash), never PowerShell.
  - `git_sync.sh` syncs from GitHub safely and never pushes.
  - `check_docs.sh` checks documentation consistency.
  - `audit_project.sh` is a read-only audit of Git state, environment, running jobs, training runs, artifacts and secrets.

## Git rules (strict)

- **Never push.** Never run `git push` in any form, and never publish to GitHub by any other route (no `gh` commands that
  upload content). The user reviews and pushes every change from their own terminal. `.claude/settings.json` denies
  `git push`, `git clean` and `git reset --hard` for the Bash and PowerShell tools. Do not work around the deny rules.
- Never force anything: no force-push, no `git reset --hard`, no `git clean`, no `git checkout -- <file>` or
  `git restore` on changes you did not make, and no `git stash drop`. Stop and ask instead.
- Do not commit unless the user explicitly authorizes a local commit in the current session. By default,
  leave changes uncommitted and unstaged, and give the user the commands.
- **No Claude line in commit messages (the user, 2026-12-30):** never put `Co-Authored-By: Claude` or "Generated with Claude Code" into a commit message, a pull request or a commit command
  that you give to the user. GitHub would list Claude as a contributor. `.claude/settings.json` switches it off too (D-021).
- Never `git add -A` or `git add .`. Name the files.
- Uncommitted changes you did not make belong to the user. Preserve them and mention them.
- Pulling is allowed only as a fast-forward when it is safe (`git_sync.sh` enforces this). Report divergence or
  conflicts. Do not resolve them destructively.
- Branch: `main`. Remote: `origin` = https://github.com/nuhshaheer/isaac-sim-rl (public, seen on 2026-12-30: anyone can read what is pushed). The account was renamed from
  `nuhshaheer-2007`; GitHub redirects the old name.

## Evidence rules

- Never invent training results, rewards, success rates, step counts, checkpoint contents or evaluation metrics.
  Every number in the docs must come from a log, file or command output you saw, and must name its source
  (experiment ID, file path or command).
- A run that was launched has not necessarily finished. A run that finished has not necessarily learned the task.
  A policy that trained is not evaluated until an evaluation under documented conditions has been run.
- Use the status labels defined in [PROJECT_STATUS.md](PROJECT_STATUS.md): Verified; Implemented, unverified;
  Training in progress; Trained, not evaluated; Evaluated; Planned; Blocked; Tentative.
- Separate facts from hypotheses. Mark anything taken from external docs but not yet confirmed on this machine as
  "untested here".

## Compute and long-running jobs

The GPU is an RTX 5070 Laptop GPU with 8 GB VRAM. That is below Isaac Sim's documented 16 GB baseline, so be conservative.

- **The user runs the tests and training themselves (stated 2026-12-18): "i want to be able to do the tests myself,
  and you like walk me through them, i actually want to learn it all".** For every smoke test, training run,
  evaluation or `play`:
  - give the exact command for the user to type in their own PowerShell
  - explain each part of it, say what output to expect and what to look for, and explain any jargon the first time
  - ask the user to paste the output back, then explain the result and record it in the docs

  Do not launch these runs yourself unless the user asks you to. Read-only checks, `--help` calls, reading configs
  and recording results remain yours to do.
- Before any GPU job, run `bash .claude/scripts/audit_project.sh` and check the JOBS section. Run one GPU job at a time.
- **Allowed without asking** (for a run the user asked you to launch, or for checks): syntax and import checks, unit
  tests, `--help` calls, and smoke tests that are headless, use few environments and few iterations, and are expected
  to finish within about 5 minutes. Record the exact command.
- **Ask the user first** for anything larger. Give the command, the expected duration and the expected VRAM use. Run
  approved long jobs in the background with output written to a log file, and record them in
  `docs/experiment_log.md` with status `running`.
- Never stop, kill or restart a training or simulation process you did not start in this session without the user's
  explicit authorization. If a run looks stuck, report it with evidence.
- Never start a long training run just to understand the project.

## Checkpoints, logs and experiment records

- Training outputs (`logs/`, checkpoints, TensorBoard events, videos, exported policies) are **not** committed to Git.
  See D-003 in [DECISIONS.md](DECISIONS.md). They live on disk, outside OneDrive where possible (D-006).
- Never delete, move, rename or overwrite run folders, checkpoints, simulation assets or experiment records without the
  user's explicit authorization.
- Every run that produced checkpoints or TensorBoard events gets an entry in
  [docs/experiment_log.md](docs/experiment_log.md), with its run-folder name, so that `audit_project.sh` can match it.
  Smoke tests may be grouped into one entry.
- An entry needs enough to reproduce the run:
  - the code revision of this repo and of Isaac Lab
  - the exact command and the folder it was run from
  - the task ID, number of environments and seed(s)
  - the config overrides and the location of the dumped config
  - package versions (from the ENV section of the audit)
  - the run folder and checkpoint paths
- Record failed and abandoned runs too, with what went wrong. Failures are results.

## Recording changes and problems

- Configuration changes (task configs, rewards, hyperparameters, physics settings) go in the session log. If they
  affect results, they also go in the experiment entry.
- Significant technical choices get a numbered entry in [DECISIONS.md](DECISIONS.md). Never delete an old decision:
  mark it `Superseded` and link to its replacement.
- Bugs, instability and unresolved issues go in PROJECT_STATUS.md section 11 and in [TODO.md](TODO.md).
  Failed approaches go in the session log and, if they are lessons, in PROJECT_BACKGROUND.md.

## Coding conventions

The project code:

- `assets/mycobot_280_m5/`: the robot model (generated: edit `build_urdf.py`, then run it and `check_urdf.py`; D-013).
- `sim/`: the buzz wire game. The Isaac Lab tasks are in `sim/ring_task/`. After changing them, run `sim/check_ring_task.py` and
  `sim/check_track_game.py` with Isaac Lab's Python (no physics, under a minute). Training needs `PYTHONPATH` set to `sim` and
  `--external_callback ring_task.register` (training_protocol.md section 3).
- `hardware/mycobot/`: real-arm scripts that use `pymycobot` from the venv `C:\dev\mycobot-venv` (D-011). Never send a motion
  command to the real arm without the user's go-ahead in the current session: the user must be at the arm. Its desk mount is
  tested only in front of the arm: slow moves (D-010) and full-speed games along the printed tracks (EXP-023 to EXP-029).
  The ring sits about 45 degrees turned on the real arm, and `play_policy.py` corrects that for one way of mounting the ring (D-020).
  `play_policy.py` runs a trained policy on the arm (D-018). It repeats the game's sums in `policy_brain.py`, so after any change to what the policy sees or does,
  run `sim/check_policy_brain.py` too.
- `hardware/buzz_wire/`: the Arduino touch counter.
- `cad/ring/` and `cad/track/`: the printed ring, stand and rods (D-019). `sim/show_tracks.py` holds the five tracks' numbers. After changing them or a part, run
  `cad/track/build_rods.py` and `cad/track/check_stand.py` with Isaac Lab's Python (under a minute).

Conventions:

- Document all code so that a layman can follow it (the user, 2026-12-27): start each file with what it does, why and how to
  run it, and give every function a plain-language docstring.
- Target Isaac Lab 3.0 and Python 3.12. Follow Isaac Lab's own config-class and task-registration patterns, and match
  the style of surrounding code.
- Keep project code, such as the custom task and its reward terms, in this repository. Isaac Lab itself stays in its own
  checkout at `C:\dev\IsaacLab`, outside OneDrive (D-006).
- 3D models go in `cad/`. The user designs them, unless they ask the agent to, as they did for the desk mount. Photos
  of the hardware go in `hardware/mycobot/photos/`, which Git ignores.
- Isaac Lab 3.0 changed quaternion order from WXYZ to XYZW. Check this when porting 2.x examples.
- Note in PROJECT_STATUS.md and TODO.md any test or check added, or still missing, for new code.

## Environment notes

- The OS is Windows 11. This repo is inside OneDrive and its path contains spaces, so always quote paths.
- **Isaac Lab is installed** at `C:\dev\IsaacLab`: the `release/3.0.0` branch at `0e073af84`, with uv 0.14.0, Newton
  physics and **no Isaac Sim** (D-005). See [docs/environment_setup.md](docs/environment_setup.md).
  - Run it with `uv run --locked ...` from that folder (or `uv run --directory C:/dev/IsaacLab --locked ...`).
  - Do not `git pull` it without recording the new commit.
  - Read Isaac Lab's docs at the tag or branch in use, not the website, which shows `main`.
- `ISAACLAB_PATH=C:\dev\IsaacLab` is set for the user. `audit_project.sh` uses it to report versions and runs. A shell
  started before it was set needs `ISAACLAB_PATH="C:/dev/IsaacLab"` passed by hand.
- When an Isaac Lab command's output is redirected to a file, set `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8` first.
  Otherwise it crashes at start-up with a `UnicodeEncodeError` (EXP-001).

# Session: Isaac Lab install, Cartpole smoke test, task choice (D-012) and repo tidy-up

**Date:** 2026-12-18
**Session ID:** f7ef109c-b81f-4899-b941-942379510914
**Agent:** Claude Code VS Code extension (claude-opus-5-5)
**Starting commit:** 227d6f2 Bring up a second myCobot 280 M5 over USB, record its first motion and classify arm A's servo failure
**Ending commit:** uncommitted: see Commit section

## Starting state and objective

- `/catchup` was run. `main` at `227d6f2` was up to date with GitHub, and the working tree was clean.
- Stage at start: build step 1 not started. Isaac Lab and uv were not installed. Arm B (the second myCobot 280 M5)
  worked over USB, and arm A was kept unpowered after its joint 3 servo failed. The decisions on the Isaac Lab version
  (D-005), its location (D-006) and the OS (D-009) were still open, and the docs said the driver needed an update.
- Objectives, as the session went:
  - answer the user's questions about scope, the pointer tip, gripper versus pointing, obstacle avoidance without a
    camera, the Arduino, and whether the Franka run is worth doing
  - settle the open decisions and the task
  - install uv and Isaac Lab (done by the user) and smoke-test the pipeline
  - tidy the repository for GitHub (the user's request: "organize the folder so it looks nice on github. like make a
    cad folder etc.")

## Work completed

1. **Scope and task discussion.** The user proposed: CAD a tip and a base, build a URDF from them and the official
   myCobot model, train, and test on the real arm. The agent explained the hard parts: the URDF has no masses, the
   sim-to-real gap, and the need for a measured finding.
   - The user takes on all CAD and asks for help when needed (saved to memory).
   - The user measured the flange's brass inserts at about 1.8 mm, so M2 screws (to be confirmed by a test fit).
   - The user shared photos of the base underside and the end flange, and added two LEGO Technic STLs.
   - The user asked about using the spinning flange to drive a gripper. The agent explained it, and the gripper was
     deferred.
2. **Task decision (D-012).** The user chose "straight pointing around a box":
   - The arm moves a tip to a target while avoiding a box. Positions are given to the policy as numbers, with no camera.
   - The user asked why RL is needed if the arm can already move to a point. The agent explained that `send_coords`
     (the arm's built-in inverse kinematics, in `pymycobot` 4.0.8) reaches points but knows nothing about obstacles, so
     it becomes the baseline.
   - The user offered an Arduino Mega 2560 for collision sensing, then decided against it: collisions are counted by
     eye.
3. **Decisions settled** with AskUserQuestion:
   - D-005: `release/3.0.0`, pinned
   - D-006: `C:\dev\IsaacLab`
   - D-009: Windows 11 first
   - D-008: run the Franka reach once. The user asked "is it even worth it"; the agent recommended keeping it as a
     short pipeline and speed test.
4. **Driver correction.** At the `v3.0.0` tag, `docs/source/isaaclab/installation.rst` asks for driver 580.88 on Windows
   (580.65.06 on Linux). The 595.97 in the docs came from the `main` branch. The installed 592.15 is therefore fine.
   `audit_project.sh` thresholds were corrected.
5. **Release contents checked (read-only, from GitHub at the `release/3.0.0` branch):**
   - the `importers` extra (`isaacsim-asset-isolated==6.2.0.0`)
   - `scripts/tools/convert_urdf.py`
   - `Isaac-Reach-Franka` and `Isaac-Reach-Franka-OSC`, with Newton as their default physics
   - the Franka reach defaults: 4096 environments, 24 steps per environment per iteration, 1000 iterations, dt 1/120,
     decimation 4, 12 s episodes, hidden layers [64, 64]
6. **Install, done by the user in PowerShell, with the agent explaining each command:**
   - uv 0.14.0 (the user asked whether pip still works: yes, it is unaffected)
   - the long-paths registry setting: explained, already enabled
   - the clone of `release/3.0.0` to `C:\dev\IsaacLab` at `0e073af84d22439a71dcbb5078d37e354673c058`
   - `setx ISAACLAB_PATH`
   - `uv run --locked isaaclab train --help`: Python 3.12.16, 156 packages in 10.37 s
7. **Checks by the agent:**
   - CUDA PyTorch check: `torch 2.11.0+cu130`, CUDA available, capability (12, 0), a matrix multiply on the GPU worked
   - `wp.init()`: Warp 1.17.0 sees `cuda:0`
   - `uv.lock` unchanged after `--locked`
   - `isaaclab train --rl_library rsl_rl --help`: flags recorded in training_protocol.md section 2
8. **EXP-001 Cartpole smoke test** (run by the agent, before the user's new preference below):
   - attempt 1 failed with `UnicodeEncodeError`
   - attempt 2 passed: 10 of 10 iterations, two checkpoints, peak whole-GPU VRAM 1286 MiB
   - The user asked what the Cartpole smoke test was. The agent explained it in plain words.
9. **URDF located and read.** The official 280 M5 URDF is in `elephantrobotics/mycobot_ros2`, branch `humble`, read at
   commit `98fe056bdb9c`. Its problems are listed in environment_setup.md section 9:
   - no inertial data
   - placeholder velocity and effort limits
   - Collada meshes with `package://` paths
   - joint names offset by one
   - a J5 limit that differs from the firmware
10. **Standing preference** (the user, verbatim): "from now on, i want to be able to do the tests myself, and you like
    walk me thoguh them, i actually want to learn it all". It was recorded in CLAUDE.md (Compute section),
    PROJECT_BACKGROUND.md section 5, TODO.md and memory.
11. **Repository tidied** at the user's request:
    - the LEGO STLs moved into `cad/lego/` with descriptive names
    - the photos moved into `hardware/mycobot/photos/` with dated names, and that folder is ignored by Git
    - `cad/README.md` written
    - README.md rewritten with a current-state table and the new layout
12. `/wrap`: docs updated, the 2026-12-16 log's Ending commit backfilled, this log written, and the checks run.

## Files changed

All uncommitted. This agent made every change in the repository except the content of the five moved files, which
are the user's:

- `.claude/scripts/audit_project.sh`: driver thresholds 595.97/595.58.03 → 580.88/580.65.06, with the source in a comment.
- `.gitignore`: ignores `hardware/mycobot/photos/` (personal photos with chat-app names; kept local).
- `CLAUDE.md`:
  - the task description now follows D-012, and step 1 is the stock-arm pipeline check
  - the user-runs-tests preference is the first rule of the Compute section
  - Isaac Lab installed, `ISAACLAB_PATH` and `PYTHONUTF8` notes
  - the `cad/` and photos convention
- `DECISIONS.md`: D-005, D-006, D-009 and the D-008 build order are Accepted. New D-012: the pointing-around-a-box task.
- `PROJECT_STATUS.md`: whole snapshot updated (stage, environment, EXP-001, URDF, D-012, risks, next steps).
- `PROJECT_BACKGROUND.md`:
  - D-012 task
  - the accepted decisions
  - the user's constraints (CAD, running tests, no Arduino)
  - driver correction, EXP-001 VRAM
  - URDF and `pymycobot` references
  - two setup lessons
- `README.md`: objective per D-012, a current-state table, the layout with `cad/`, the verified setup commands.
- `TODO.md`:
  - re-prioritized
  - install and smoke test done
  - mount and tip tasks for the user
  - Franka tasks rewritten for the user to run
  - URDF fix list
- `cad/README.md` (new): what each `cad/` folder holds, the LEGO parts' sizes, what the simulation needs from the tip.
- `docs/environment_setup.md`:
  - status line and section 1 (installed versions)
  - section 2 driver re-check and correction
  - section 4 uv verified
  - section 5 steps 1–6 verified
  - section 6 `ISAACLAB_PATH` and the UTF-8 variables
  - section 7 the UTF-8 issue
  - section 8 the verified train command
  - section 9 the URDF review and the new file paths
- `docs/experiment_log.md`: EXP-001 entry and index row.
- `docs/training_protocol.md`: section 2 verified CLI flags, the Windows UTF-8 note, the run folder layout.
- `docs/sessions/2026-12-16-second-mycobot-bring-up-and-first-motion.md`: **Ending commit** backfilled to `227d6f2` (the
  only change).
- `docs/sessions/2026-12-18-isaac-lab-install-and-task-choice.md` (this file) and `docs/sessions/SESSION_LOG.md` (new row).
- Moved at the user's request (the user's files; contents unchanged, sizes checked after the move):
  - `connector.stl` → `cad/lego/technic-friction-pin.stl` (86,484 bytes)
  - `1x5 piece.stl` → `cad/lego/technic-beam-1x5.stl` (108,884 bytes)
  - three WhatsApp photos → `hardware/mycobot/photos/2026-12-16_armB_base-menu.jpeg`,
    `2026-12-18_base-underside.jpeg`, `2026-12-18_end-flange.jpeg` (Git-ignored)

Outside the repository:
- `C:\dev\IsaacLab`: cloned by the user.
- `C:\dev\IsaacLab\logs\console\`: EXP-001 console logs, VRAM CSVs and a copy of the run wrapper (written by the agent).

## Code and configuration changes

- `audit_project.sh`: `MIN_DRIVER_WINDOWS` 595.97 → 580.88 and `MIN_DRIVER_LINUX` 595.58.03 → 580.65.06.
- No task, reward, hyperparameter or physics configuration was written or changed. EXP-001 used Isaac Lab's stock
  Cartpole task with only CLI overrides (`--num_envs 64 --max_iterations 10 --seed 42`).

## Training and evaluation commands executed

- EXP-001 (both attempts), in Git Bash, through `uv run --directory C:/dev/IsaacLab`. The command ran in
  `C:\dev\IsaacLab`, wrapped in `timeout 480` with output redirected:
  `uv run --locked isaaclab train --rl_library rsl_rl --task Isaac-Cartpole-Direct --num_envs 64 --max_iterations 10 --seed 42 --run_name exp001_smoke physics=newton_mjwarp`.
  Attempt 2 added `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8`.
- No evaluation (`play`) was run.

## Tests, training runs and outcomes

- **Code inspected:**
  - Isaac Lab `release/3.0.0` installation docs, task registrations, the Franka reach configs, `convert_urdf.py`
  - the 280 M5 URDF
  - `pymycobot` 4.0.8 `send_coords`
- **Environment checks** (the agent): the CUDA PyTorch check, `wp.init()`, `uv.lock` unchanged, `train --help` with the
  RSL-RL flags.
- **Simulation tested:** EXP-001.
  - Attempt 1 failed after 5 s (`UnicodeEncodeError`).
  - Attempt 2 completed 10 of 10 iterations (rc 0), 111 s wall clock, "Training time: 44.66 seconds", about 3,700
    steps/s at iterations 7–9, peak whole-GPU VRAM 1286 MiB.
- **Training completed:** only the 10-iteration smoke test. That is far too few to learn Cartpole: the mean reward was
  0.11 at iteration 0 and −2.04 at iteration 9.
- **Policy evaluated:** none.
- **Not run:**
  - the Franka reach (left for the user to run, walked through)
  - `play`
  - URDF import
  - the `importers` extra
  - any real-arm motion (no arm commands were sent this session)
- `/wrap` validation: see the end of this log.

## Checkpoints and artifacts

- Run folder `C:\dev\IsaacLab\logs\rsl_rl\cartpole_direct\2026-12-18_19-44-22_exp001_smoke`, not in Git (D-003). It
  holds `model_0.pt` and `model_9.pt` (45,575 bytes each), a TensorBoard events file, `params/env.yaml`,
  `params/agent.yaml` and `git/IsaacLab.diff`.
- Console logs, VRAM CSVs and `run_exp001.sh` are in `C:\dev\IsaacLab\logs\console\`.
- `cad/lego/*.stl`: in the repository folder, untracked until the user decides (licence; see TODO P0).

## Bugs, failed approaches and troubleshooting

- **EXP-001 attempt 1:** `UnicodeEncodeError: 'charmap' codec can't encode characters`, raised in
  `isaaclab/app/loading_screen.py`.
  - Cause: redirected stdout on Windows uses cp1252.
  - Fix: `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8`. Attempt 2 passed.
- **Truncated PyTorch check:** the first check's output was cut off by `tail -8`. A rerun showed the full result.
- **Wrong driver minimum:** the docs said 595.97, taken from the `main` branch. Corrected to 580.88 from the `v3.0.0`
  tag. Lesson recorded in PROJECT_BACKGROUND.md section 8.
- **`ISAACLAB_PATH` not visible:** set with `setx`, but the agent's shell started earlier and does not see it. Passed by
  hand for the audit. The user should restart VS Code.
- **Agent slip:** the README said "build step 2" for the custom task. Corrected to step 3 of D-008 before the wrap.
- **Jargon:** the user found "pointer tip" and "Cartpole smoke test" confusing. Both were re-explained in plain words.
  Later walk-throughs should explain terms the first time they are used.

## Decisions

- **D-005 Accepted:** Isaac Lab 3.0 `release/3.0.0` pinned at `0e073af84`, Newton, no Isaac Sim, and the `importers`
  extra for URDF conversion.
- **D-006 Accepted:** `C:\dev\IsaacLab`.
- **D-009 Accepted:** Windows 11 first.
- **D-008:** build order Accepted, with the Franka reach run once as a pipeline and speed test.
- **D-012 (new; Accepted for the task, its "Risks and plan" details Tentative):**
  - task: point a tip at a target while avoiding a box
  - positions given as numbers, no camera
  - `send_coords` as the baseline
  - gripper deferred
  - collisions on the real arm counted by eye
  - planned: a box-removed setting and a curriculum

## Unresolved issues and blockers

- The URDF needs fixes before import: masses and inertias, velocity limits, mesh paths and the base mesh. Converting
  it without Isaac Sim is untested here.
- Detecting collisions with the box in Newton is untested.
- The VRAM and speed of the arm tasks at large environment counts are unmeasured.
- **Arm B has no desk mount yet (D-010).** This gates any motion larger than turning joint 6.
- Arm A is still waiting for a joint 3 servo.
- The STL licence is unconfirmed, so `cad/lego/` is not committed yet.
- `ISAACLAB_PATH` becomes visible to VS Code only after a restart.

## Remaining tasks

- TODO P2:
  - the Franka reach speed and memory test (the user runs it, walked through)
  - record the Franka task's design
  - train the Franka reach once
  - watch and measure it
  - define the D-012 metrics
- TODO P0-hardware: the mount, then the M2 test fit and the pointer tip (the user's CAD).
- TODO P3: the URDF fixes and import.

## Recommended first task for the next agent

Walk the user through the **Franka reach speed and memory test** (TODO P2). The user types every command in their own
PowerShell, from `C:\dev\IsaacLab`, after restarting VS Code. The agent:
- explains each flag and the expected output
- asks for the output to be pasted back
- records it as EXP entries

Start with `--task Isaac-Reach-Franka --help`, then short runs at a few environment counts.

Done when: training_protocol.md section 5 has a table of environment count, peak VRAM and steps per second, each with
its EXP ID, and an estimate of a full run's duration.

## Commit

Not committed and not pushed. No commit was authorized this session.

Files for the user's manual commit (group a):
- `.claude/scripts/audit_project.sh`, `.gitignore`, `CLAUDE.md`, `DECISIONS.md`, `PROJECT_BACKGROUND.md`,
  `PROJECT_STATUS.md`, `README.md`, `TODO.md`, `cad/README.md`
- `docs/environment_setup.md`, `docs/experiment_log.md`, `docs/training_protocol.md`
- `docs/sessions/2026-12-16-second-mycobot-bring-up-and-first-motion.md`,
  `docs/sessions/2026-12-18-isaac-lab-install-and-task-choice.md`, `docs/sessions/SESSION_LOG.md`

The user's `cad/lego/*.stl` go in a separate commit, only once the licence is confirmed. The photos are Git-ignored.

Suggested message: "Install Isaac Lab 3.0 and smoke-test it (EXP-001), choose the pointing-around-a-box task (D-012),
accept D-005/D-006/D-009, add cad/ folder".

## /wrap validation

All checks were run in Git Bash from the repository root after the documentation updates:

- `bash .claude/scripts/check_docs.sh`: 0 failures, 0 warnings. Six session logs are indexed once each, and the
  relative links resolve in 20 Markdown files.
- `ISAACLAB_PATH="C:/dev/IsaacLab" PATH="/c/Users/nuhbm/.local/bin:$PATH" bash .claude/scripts/audit_project.sh`:
  0 failures, 0 warnings.
  - The driver passes the 580.88 minimum.
  - ENV matches environment_setup.md section 1.
  - No jobs running.
  - The one run folder (EXP-001) is recorded.
  - No large files to publish. Three git-ignored media files remain: the photos.
  - No credentials.
- `bash .claude/scripts/git_sync.sh --check-only`: `RESULT: up-to-date`, ahead 0 and behind 0. The working tree has
  13 modified and 4 untracked files.
- Values re-checked at the wrap:
  - the Isaac Lab commit date, 2026-12-02 (`git -C C:/dev/IsaacLab log -1`)
  - `git --version` 2.54.0.windows.1
  - C: free space, 281 GB (`df -h`)
  - Warp 1.17.0 with CUDA Toolkit 12.9, seeing `cuda:0` at sm_120 (`wp.init()`)
- **Not validated:**
  - No Python code changed, so there was nothing to compile.
  - No task or config changed, so no smoke test was needed.
  - `play` and the Franka reach were not run. They are left for the user.

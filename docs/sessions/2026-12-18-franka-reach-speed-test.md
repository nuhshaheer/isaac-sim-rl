# Session: Franka reach speed test, first look at the viewer, and LEGO files removed from GitHub

**Date:** 2026-12-18
**Session ID:** 04c8ba30-5164-4667-beaf-992eae280774
**Agent:** Claude Code VS Code extension (claude-opus-5-5)
**Starting commit:** a00f256 Add LEGO Technic reference parts for the arm mount (erased from `main` during this session; see Work completed)
**Ending commit:** uncommitted: see Commit section

## Starting state and objective

- `/catchup` was run. `main` at `a00f256` was up to date with GitHub, and the working tree was clean.
- Stage at start: Isaac Lab installed and smoke-tested on Cartpole (EXP-001). No arm task had been run.
- Objectives, as the session went:
  - remove two LEGO files the user had downloaded from GitHub (the user: "can we uncommit the technic pieces i found online")
  - run the Franka reach speed and memory test (TODO P2), with the user typing every command and the agent explaining

## Work completed

1. **Catch-up.** Both check scripts reported 0 failures and 0 warnings. Comparing the documents with the repository still
   found stale text in five of them, listed under Bugs.
2. **LEGO files removed from GitHub.** The user had downloaded `technic-beam-1x5.stl` and `technic-friction-pin.stl` and did
   not make them.
   - The agent untracked them with `git rm --cached`, added `cad/lego/` to `.gitignore` and corrected the documents that
     linked to them. The local copies were not changed (same SHA-256 before and after).
   - The agent recommended erasing commit `a00f256`, which was the newest commit and held only those two files. The user ran
     `git reset --soft HEAD~1`, committed `7b6df14` and pushed with `--force-with-lease`.
   - Checked after a fetch: `git ls-tree`, `git log origin/main -- cad/lego` and GitHub's API no longer show the files.
3. **Task options.** The user ran `--task=Isaac-Reach-Franka --help`, and the agent explained the flags and presets. The
   presets are recorded in training_protocol.md section 2.
4. **Speed and memory test.** The user ran 512, 1024, 2048 and 4096 environments (EXP-002 to EXP-005), with `nvidia-smi`
   sampling memory in a second window.
5. **Viewer.** The user asked to watch a run. The agent suggested a separate run, so that the viewer would not distort the
   speed table (EXP-006). It worked, and the user sent a screenshot.
6. **`/wrap`.** The user chose to leave the full training run for next time. During the wrap the agent:
   - recorded the stock task's design from its config files
   - found that the penalties jump at about iteration 188
   - compared the two 1024-environment runs, which used the same seed

## Files changed

In commit `7b6df14` (made and pushed by the user): `.gitignore`, `PROJECT_STATUS.md`, `TODO.md`, `cad/README.md` and
`docs/environment_setup.md`, all for the LEGO removal.

Uncommitted, all by this agent:

- `docs/experiment_log.md`: entries and index rows for EXP-002 to EXP-006.
- `docs/training_protocol.md`: status and pipeline table; presets and viewer; the Franka reach's design (sections 3, 4 and 6);
  the speed table and full-run estimate (section 5); seeds, run outputs, checkpoints and TensorBoard.
- `PROJECT_STATUS.md`: the snapshot.
- `TODO.md`: the speed test, VS Code restart, LEGO and task-design items moved to Done; the EXP-007 task with its commands.
- `docs/environment_setup.md`: stale statements in sections 2 and 3; `ISAACLAB_PATH`; the viewer.
- `DECISIONS.md`: a follow-up line on D-007. Its status is unchanged.
- `PROJECT_BACKGROUND.md`: measured VRAM, the same-seed finding and two lessons.
- `README.md`: the current-state table, the `cad/` line and the train comment.
- `docs/sessions/2026-12-18-isaac-lab-install-and-task-choice.md`: **Ending commit** backfilled to `dc93c96` (the only change).
- `docs/sessions/SESSION_LOG.md` (new row) and this file.

## Code and configuration changes

- `.gitignore` now excludes `cad/lego/`.
- No task, reward, hyperparameter or physics configuration was changed. Every run used stock settings with command-line
  overrides only.

## Training and evaluation commands executed

All were run by the user in PowerShell, from `C:\dev\IsaacLab`:

- EXP-002 to EXP-005, with `<N>` = 512, 1024, 2048 and 4096, and `<name>` = `exp002_speed_512`, `exp003_speed_1024`,
  `exp004_speed_2048` and `exp005_speed_4096`:
  `uv run --locked isaaclab train --rl_library rsl_rl --task=Isaac-Reach-Franka --num_envs <N> --max_iterations 20 --seed 42 --run_name <name> physics=newton_mjwarp`
- EXP-006 (as given by the agent; not pasted back):
  `uv run --locked isaaclab train --rl_library rsl_rl --task=Isaac-Reach-Franka --num_envs 1024 --max_iterations 100 --seed 42 --run_name viewer_1024 --viz newton_gl --max_visible_envs 16 physics=newton_mjwarp`
- No evaluation (`play`) was run.

## Tests, training runs and outcomes

- **Training completed (short runs only).** Speeds are means of iterations 1–19 from the TensorBoard events. Memory is the
  highest `nvidia-smi` sample the user pasted.

  | ID | Environments | Steps per second | Time per iteration | Peak VRAM |
  |---|---|---|---|---|
  | EXP-002 | 512 | 18,551 | 0.676 s | 280 MiB |
  | EXP-003 | 1024 | 36,257 | 0.684 s | 360 MiB |
  | EXP-004 | 2048 | 72,770 | 0.677 s | 528 MiB |
  | EXP-005 | 4096 | 122,990 | 0.805 s | 792 MiB |
- **EXP-006** (viewer open, 100 iterations) ran at 21,772 steps/s. Its training success rate rose from 0 to 0.215 (mean of the
  last 10 iterations). The orientation error fell from 1.758 to 0.351 rad, and the position error only from 0.259 to 0.197 m.
- **Same-seed comparison.** EXP-003 and EXP-006 matched at first, then differed from iteration 2 (value loss) and iteration 3
  (mean reward). Runs are therefore not bitwise reproducible. EXP-006 had the viewer open, so this was not a strict repeat.
- **Code inspected:** the Franka reach environment, reward and PPO configs, `modify_reward_weight`, the pose command, and the
  viewer's controls.
- **Policy evaluated:** none.
- **Not run:** the full Franka training, `play`, resuming from a checkpoint, TensorBoard's web page (only
  `tensorboard --version`), and any real-arm command.
- **`/wrap` validation**, in Git Bash from the repository root, after the updates:
  - `bash .claude/scripts/check_docs.sh`: 0 failures, 0 warnings (7 session logs)
  - `bash .claude/scripts/audit_project.sh`: 0 failures, 0 warnings. No jobs running, all 6 run folders recorded, no large files
    and no credentials to publish
  - `bash .claude/scripts/git_sync.sh --check-only`: `RESULT: up-to-date`, ahead 0 and behind 0
  - No Python, task or config file in this repository changed, so there was nothing to compile or smoke-test

## Checkpoints and artifacts

In `C:\dev\IsaacLab\logs\rsl_rl\reach_franka\`, not in Git (D-003):

- `2026-12-18_21-28-54_exp002_speed_512`, `2026-12-18_21-39-10_exp003_speed_1024`, `2026-12-18_21-40-36_exp004_speed_2048`
  and `2026-12-18_21-41-56_exp005_speed_4096`: `model_0.pt` and `model_19.pt` each
- `2026-12-18_21-34-34_viewer_1024` (EXP-006): `model_0.pt`, `model_50.pt` and `model_99.pt`

## Bugs, failed approaches and troubleshooting

- No run failed.
- **Stale documents that the check scripts did not catch.** `check_docs.sh` checks structure and links, not meaning. Found by
  reading and corrected in this wrap:
  - PROJECT_STATUS.md and the previous session log said the last session's work was uncommitted
  - training_protocol.md said no training pipeline existed
  - environment_setup.md still listed uv as missing, and D-005, D-006 and D-009 as undecided
  - TODO.md still listed the VS Code restart
- **Force-push.** The agent recommended `git push --force-with-lease` to erase the LEGO commit, without pointing out that the
  README says never to force-push. It worked, and nothing else was lost: `a00f256` held only the two files. Any other clone
  of the repository would now report a diverged history.
- **Overlap.** The agent's documentation checks ran during part of EXP-004. No iteration was unusually slow, so the run was not
  repeated. The agent ran nothing during EXP-005.

## Decisions

- No new decisions. D-007 (RSL-RL) got a follow-up line and stays Tentative until the full Franka run.
- 4096 environments for the full Franka run: the task's default and the fastest count measured.
- Downloaded models are not published (the user, 2026-12-18).

## Unresolved issues and blockers

- The LEGO files' source and licence are not recorded. They are local only.
- VRAM and speed for the myCobot task are unmeasured, because the task does not exist yet.
- Unchanged from before: arm B has no desk mount, arm A needs a joint 3 servo, and the URDF needs masses and other fixes.

## Remaining tasks

- TODO P2: the full Franka run (EXP-007), reading through the task design, watching and measuring the trained policy, and the
  D-012 metrics.
- TODO P0-hardware: the mount and the pointer tip (the user's CAD).
- TODO P3: the URDF fixes and import.

## Recommended first task for the next agent

Walk the user through the **full Franka reach training run, EXP-007**. The commands are in TODO P2, and the user has already
seen them. Tell them before it starts that the reward may dip at about iteration 188, when the penalties jump
(training_protocol.md section 4).

Done when: an EXP-007 entry has status `trained-not-evaluated` or better, with the reward curve described from the TensorBoard
events and the checkpoint paths.

## Commit

Not committed and not pushed by the agent. No commit was authorized this session. The user committed and pushed `7b6df14`
during the session.

Files for the user's manual commit:

- `DECISIONS.md`, `PROJECT_BACKGROUND.md`, `PROJECT_STATUS.md`, `README.md`, `TODO.md`
- `docs/environment_setup.md`, `docs/experiment_log.md`, `docs/training_protocol.md`
- `docs/sessions/2026-12-18-franka-reach-speed-test.md`, `docs/sessions/2026-12-18-isaac-lab-install-and-task-choice.md`,
  `docs/sessions/SESSION_LOG.md`

Suggested message: "Speed-test the Franka reach task up to 4096 environments (EXP-002 to EXP-006) and record its design".

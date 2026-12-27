# Experiment Log

This is an index and record of every significant training and evaluation run. It is separate from the AI session logs:
a session log says what an agent did, while this file says what each run was and what it showed.

**Rules**

- Every run that produced checkpoints or TensorBoard events gets an entry, including failed, interrupted and abandoned runs.
  Put the run-folder name in the entry: `audit_project.sh` warns about any run folder this file does not mention.
- Never record a number you did not read from a log, file or command output. Name the source.
- Keep **training metrics** (from training logs) separate from **evaluation results** (from a documented evaluation run).
- Update an existing entry by its ID. Never create a second entry for the same run.
- `check_docs.sh` requires each entry to have a unique `### EXP-NNN` ID, a valid `**Status:**`, the reproducibility
  fields marked "required" in the template, and a row in the index table.

**Status values:** `planned` · `running` · `interrupted` · `failed` · `trained-not-evaluated` · `evaluated` · `abandoned`

## Index

| ID | Date | Objective | Status | Run folder | Headline result (source) |
|---|---|---|---|---|---|
| EXP-001 | 2026-12-18 | Cartpole smoke test: does Isaac Lab 3.0 with Newton train on this laptop? | trained-not-evaluated | `2026-12-18_19-44-22_exp001_smoke` | The pipeline works: 10 of 10 iterations, exit code 0, 111 s wall clock; whole-GPU VRAM peaked at 1286 MiB (console log; nvidia-smi samples). Attempt 1 failed on a text-encoding error |
| EXP-002 | 2026-12-18 | Franka reach speed and memory test, 512 environments | trained-not-evaluated | `2026-12-18_21-28-54_exp002_speed_512` | 20 of 20 iterations; about 18,600 steps/s (mean of iterations 1–19, TensorBoard `Perf/total_fps`); whole-GPU VRAM peaked at 280 MiB (the user's nvidia-smi samples) |
| EXP-003 | 2026-12-18 | Franka reach speed and memory test, 1024 environments | trained-not-evaluated | `2026-12-18_21-39-10_exp003_speed_1024` | 20 of 20 iterations; about 36,300 steps/s (mean of iterations 1–19, TensorBoard `Perf/total_fps`); whole-GPU VRAM peaked at 360 MiB (the user's nvidia-smi samples) |
| EXP-004 | 2026-12-18 | Franka reach speed and memory test, 2048 environments | trained-not-evaluated | `2026-12-18_21-40-36_exp004_speed_2048` | 20 of 20 iterations; about 72,800 steps/s (mean of iterations 1–19, TensorBoard `Perf/total_fps`); whole-GPU VRAM peaked at 528 MiB (the user's nvidia-smi samples) |
| EXP-005 | 2026-12-18 | Franka reach speed and memory test, 4096 environments | trained-not-evaluated | `2026-12-18_21-41-56_exp005_speed_4096` | 20 of 20 iterations; about 123,000 steps/s (mean of iterations 1–19, TensorBoard `Perf/total_fps`); whole-GPU VRAM peaked at 792 MiB (the user's nvidia-smi samples) |
| EXP-006 | 2026-12-18 | Franka reach with the 3D viewer open, 1024 environments | trained-not-evaluated | `2026-12-18_21-34-34_viewer_1024` | The viewer works. 100 of 100 iterations; training success rate rose from 0 to about 0.21 (mean of the last 10 iterations, TensorBoard `Metrics/success_rate`); about 21,800 steps/s |
| EXP-007 | 2026-12-26 | Full Franka reach training run, 4096 environments, 1000 iterations | trained-not-evaluated | `2026-12-26_18-36-07_exp007_full` | 1000 of 1000 iterations in about 18.5 min; training success rate 1.00 (mean of the last 50 iterations, TensorBoard `Metrics/success_rate`), first above 0.99 by iteration 150. Final position error 0.047 m, just inside the task's 0.05 m tolerance |

*The real-arm hardware checks of 2026-12-16 (state readout and a joint 6 move, no policy) are not experiments; they are recorded in [training_protocol.md](training_protocol.md) section 17 and [environment_setup.md](environment_setup.md) section 9.*

## Entry template

Copy this block into the Entries section below, then replace `NNN` with the next number (EXP-001, EXP-002, ...)
and fill in every field. Write "n/a" or "unknown" rather than leaving a field out.

```markdown
### EXP-NNN: <short title>
- **Status:** planned | running | interrupted | failed | trained-not-evaluated | evaluated | abandoned   (required)
- **Dates:** started YYYY-MM-DD HH:MM; ended YYYY-MM-DD HH:MM (or "still running")
- **Objective:** the question this run answers (required)
- **Code revision:** isaac-sim-rl <commit> (dirty? yes/no); Isaac Lab <tag/commit> (required)
- **Task / environment:** task ID, number of environments, physics backend, terrain
- **Config:** config files or classes, every override compared with the defaults, and the dumped config path in the run folder
- **Algorithm and hyperparameters:** library and version; PPO settings that differ from the task defaults (or "task defaults, see <file>")
- **Command:** the exact command, and the directory it was run from (required)
- **Seed(s):** (required)
- **Compute:** GPU, driver, peak VRAM, wall-clock time, steps per second (if logged)
- **Duration:** iterations or environment steps completed, out of the number planned
- **Run folder:** absolute path (outside Git)
- **Checkpoint location:** paths of the final and best checkpoints, or "none" (required)
- **Training metrics:** values read from the training logs, with the iteration and the source file
- **Evaluation:** command, checkpoint, episodes, seeds and conditions, or "not evaluated"
- **Results:** evaluation metrics with their source, or "none: not evaluated" (required)
- **Failures / anomalies:** errors, warnings, instability, NaNs, crashes
- **Interpretation and limitations:** what this does and does not show
- **Follow-up:** the recommended next experiment
```

## Entries

### EXP-001: Isaac Lab Cartpole smoke test (Newton, headless)
- **Status:** trained-not-evaluated. This was a pipeline smoke test, not meant to be evaluated.
- **Dates:**
  - attempt 1: started 2026-12-18 19:43:53 −05:00, failed after 5 s
  - attempt 2: started 2026-12-18 19:44:17, ended 19:46:08 −05:00
- **Objective:** check that Isaac Lab 3.0 (`release/3.0.0`, Newton, no Isaac Sim; D-005) installs and trains on this
  Windows laptop's 8 GB GPU, before any arm task.
- **Code revision:**
  - isaac-sim-rl `227d6f2`. Dirty: yes, with this session's uncommitted documentation edits only; no code involved.
  - Isaac Lab `release/3.0.0` at `0e073af84d22439a71dcbb5078d37e354673c058` (`git describe`:
    `v3.0.0-10-g0e073af84`), with a clean working tree (`git/IsaacLab.diff` in the run folder).
- **Task / environment:** `Isaac-Cartpole-Direct`, 64 environments, physics `newton_mjwarp`, device `cuda:0`, no terrain.
- **Config:**
  - Task defaults, except `--num_envs 64`, `--max_iterations 10`, `--seed 42` and `--run_name exp001_smoke`.
  - From `params/env.yaml`: physics step 1/120 s, decimation 2, episode length 5.0 s.
  - The dumped config is `params/env.yaml` and `params/agent.yaml` in the run folder.
- **Algorithm and hyperparameters:** RSL-RL 5.5.1 PPO with the task defaults (`CartpoleDirectPPORunnerCfg`),
  including `num_steps_per_env` 16 and `save_interval` 50 (`params/agent.yaml`).
- **Command:**
  - Run in Git Bash, from `C:\dev\IsaacLab` via `uv run --directory C:/dev/IsaacLab`, with `PYTHONUTF8=1` and
    `PYTHONIOENCODING=utf-8` set.
  - `uv run --locked isaaclab train --rl_library rsl_rl --task Isaac-Cartpole-Direct --num_envs 64 --max_iterations 10 --seed 42 --run_name exp001_smoke physics=newton_mjwarp`
  - It was wrapped in `timeout 480`, with the output written to a console log and `nvidia-smi` sampling memory every
    second. The wrapper is `C:\dev\IsaacLab\logs\console\run_exp001.sh`.
- **Seed(s):** 42
- **Compute:**
  - RTX 5070 Laptop GPU (8 GB), driver 592.15, no Isaac Sim.
  - Packages (`audit_project.sh` ENV): Python 3.12.16, uv 0.14.0, torch 2.11.0+cu130, warp-lang 1.17.0,
    newton 1.6.1, rsl-rl-lib 5.5.1, isaaclab 28.0.2, isaaclab_rl 1.5.1, isaaclab_tasks 25.2.0, tensorboard 2.21.0.
  - Whole-GPU VRAM: 1025 MiB before the run and a peak of 1286 MiB (the vram CSV). Fusion 360 and Steam were also
    using the GPU, so the run's own share is about 260 MiB (inferred from the difference).
  - Time: 111 s for the whole command; RSL-RL reported "Training time: 44.66 seconds".
  - Speed: about 3,700 steps per second at iterations 7–9 (35 at iteration 0, which includes warm-up).
- **Duration:** 10 of 10 iterations planned; 10,240 environment steps.
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\cartpole_direct\2026-12-18_19-44-22_exp001_smoke`. Console logs:
  `C:\dev\IsaacLab\logs\console\EXP-001_cartpole_smoke.log` (attempt 1) and
  `EXP-001_cartpole_smoke_attempt2.log`, with VRAM samples in `EXP-001_cartpole_smoke_attempt2_vram.csv`.
- **Checkpoint location:** `model_0.pt` and `model_9.pt` in the run folder (45,575 bytes each). TensorBoard events:
  `events.out.tfevents.1797641134.NuhsLaptop.25004.0`.
- **Training metrics** (attempt 2 console log):
  - iteration 0: mean reward 0.11, mean episode length 8.50
  - iteration 9: mean reward −2.04, mean episode length 79.93, mean action std 1.04

  Ten iterations is far too few to learn Cartpole. These numbers show only that training ran.
- **Evaluation:** not evaluated (not intended).
- **Results:** none: not evaluated. The pipeline check passed.
- **Failures / anomalies:**
  - **Attempt 1 failed after 5 s** with `UnicodeEncodeError: 'charmap' codec can't encode characters`, in
    `isaaclab/app/loading_screen.py`. The run summary contains non-ASCII characters, and with stdout redirected to a
    file Python on Windows encodes output as cp1252. It left no run folder. The fix is to set `PYTHONUTF8=1` and
    `PYTHONIOENCODING=utf-8`. An interactive PowerShell window is probably unaffected (hypothesis), but any run whose
    output is redirected to a file needs them.
  - Attempt 2 warnings, all from stock code:
    - Newton `FutureWarning`: "shape color replacement is enabled"
    - RSL-RL `UserWarning`s: `obs_groups` is empty, so it falls back to the `policy` group for the actor and critic
- **Interpretation and limitations:**
  - It shows that the install, CUDA PyTorch, Warp and Newton, and RSL-RL work together on this machine and write
    checkpoints, TensorBoard events and the config.
  - It says nothing about learning, VRAM at large environment counts, or arm tasks. The speed at 64 environments is
    not a throughput estimate for 4096.
- **Follow-up:** an `Isaac-Reach-Franka` smoke run to measure speed and VRAM at a few environment counts
  (TODO P2), then a short baseline run.

### EXP-002: Franka reach speed and memory test, 512 environments
- **Status:** trained-not-evaluated. This was a speed and memory test, not meant to be evaluated.
- **Dates:** started 2026-12-18 21:28:54 −05:00 (`run.json`); ended about 21:30 (checkpoint file time)
- **Objective:** measure training speed and VRAM for `Isaac-Reach-Franka` at 512 environments (TODO P2). First run of an
  arm task on this machine, and the first run typed by the user.
- **Code revision:** isaac-sim-rl `7b6df14`, clean; Isaac Lab `release/3.0.0` at
  `0e073af84d22439a71dcbb5078d37e354673c058`, clean (`git/IsaacLab.diff` in the run folder)
- **Task / environment:** `Isaac-Reach-Franka`, 512 environments, physics `newton_mjwarp`, device `cuda:0`, no terrain
- **Config:** task defaults except `--num_envs 512`, `--max_iterations 20`, `--seed 42` and the run name. From
  `params/env.yaml`: physics step 1/120 s, decimation 4, episode length 12.0 s. Dumped config: `params/` in the run folder
- **Algorithm and hyperparameters:** RSL-RL 5.5.1 PPO, task defaults (`FrankaReachPPORunnerCfg`), including
  `num_steps_per_env` 24
- **Command:** run by the user in PowerShell, from `C:\dev\IsaacLab`:
  `uv run --locked isaaclab train --rl_library rsl_rl --task=Isaac-Reach-Franka --num_envs 512 --max_iterations 20 --seed 42 --run_name exp002_speed_512 physics=newton_mjwarp`
- **Seed(s):** 42
- **Compute:**
  - RTX 5070 Laptop GPU (8 GB), driver 592.15. Package versions as in EXP-001 (same checkout and lock file)
  - Whole-GPU VRAM: 0 MiB before the run and a peak of 280 MiB (`nvidia-smi -l 1` in a second window, pasted by the
    user; samples one second apart can miss short peaks)
  - Speed, iterations 1–19 (`Perf/total_fps`): mean 18,551 steps/s, range 14,513–24,400. Mean time per iteration:
    0.389 s collecting and 0.287 s learning
  - Iteration 0 took 60.47 s (203 steps/s), so it is left out of the average
  - "Ready in 20.1s", then "Training time: 74.44 seconds" (the user's console output)
- **Duration:** 20 of 20 iterations; 245,760 environment steps
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\reach_franka\2026-12-18_21-28-54_exp002_speed_512`
- **Checkpoint location:** `model_0.pt` and `model_19.pt` in the run folder
- **Training metrics** (console output):
  - iteration 0: mean reward −0.12, mean episode length 13.43, position error 0.2454 m, success rate 0.0000
  - iteration 19: mean reward −2.86, mean episode length 353.67, position error 0.2131 m, success rate 0.0000
- **Evaluation:** not evaluated (not intended)
- **Results:** none: not evaluated. The speed and memory measurement succeeded
- **Failures / anomalies:** none
- **Interpretation and limitations:**
  - The falling mean reward does not show the policy getting worse. The logged episodes grew from 13 to 354 steps (the
    limit is 360), and most reward terms are penalties added at every step. Reward per step stayed about the same:
    −0.0089 at iteration 0 and −0.0081 at iteration 19 (calculated from the numbers above)
  - Position error moved between 0.20 and 0.28 m with no clear trend. Twenty iterations is too few to learn the task
- **Follow-up:** the same test at 1024, 2048 and 4096 environments

### EXP-003: Franka reach speed and memory test, 1024 environments
- **Status:** trained-not-evaluated. This was a speed and memory test, not meant to be evaluated.
- **Dates:** started 2026-12-18 21:39:10 −05:00 (run-folder name); training took 17.17 s
- **Objective:** as EXP-002, at 1024 environments (TODO P2)
- **Code revision:** isaac-sim-rl `7b6df14`, dirty with documentation edits only; Isaac Lab `release/3.0.0` at
  `0e073af84d22439a71dcbb5078d37e354673c058`, clean
- **Task / environment:** `Isaac-Reach-Franka`, 1024 environments, physics `newton_mjwarp`, device `cuda:0`, no viewer
- **Config:** as EXP-002 except `--num_envs 1024`. Dumped config: `params/` in the run folder
- **Algorithm and hyperparameters:** RSL-RL 5.5.1 PPO, task defaults (`FrankaReachPPORunnerCfg`)
- **Command:** run by the user in PowerShell, from `C:\dev\IsaacLab`:
  `uv run --locked isaaclab train --rl_library rsl_rl --task=Isaac-Reach-Franka --num_envs 1024 --max_iterations 20 --seed 42 --run_name exp003_speed_1024 physics=newton_mjwarp`
- **Seed(s):** 42
- **Compute:**
  - RTX 5070 Laptop GPU (8 GB), driver 592.15. Package versions as in EXP-001
  - Whole-GPU VRAM: 0 MiB before the run and a peak of 360 MiB (`nvidia-smi -l 1`, pasted by the user)
  - Speed, iterations 1–19 (`Perf/total_fps`): mean 36,257 steps/s, range 29,120–43,455. Mean time per iteration:
    0.401 s collecting and 0.283 s learning
  - Iteration 0 took 3.38 s, against 60.47 s in EXP-002. The compiled GPU code was probably cached (hypothesis)
  - "Ready in 9.0s", then "Training time: 17.17 seconds" (the user's console output)
- **Duration:** 20 of 20 iterations; 491,520 environment steps
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\reach_franka\2026-12-18_21-39-10_exp003_speed_1024`
- **Checkpoint location:** `model_0.pt` and `model_19.pt` in the run folder
- **Training metrics** (console output), iteration 19: mean reward −2.69, mean episode length 354.60, success rate 0.0167
- **Evaluation:** not evaluated (not intended)
- **Results:** none: not evaluated. The speed and memory measurement succeeded
- **Failures / anomalies:** none
- **Interpretation and limitations:** 1.95 times EXP-002's speed for twice the environments, with nearly the same time per
  iteration, so the GPU was not yet the limit at 512. Twenty iterations is too few to learn the task
- **Follow-up:** 2048 (EXP-004) and 4096 (EXP-005) environments

### EXP-004: Franka reach speed and memory test, 2048 environments
- **Status:** trained-not-evaluated. This was a speed and memory test, not meant to be evaluated.
- **Dates:** started 2026-12-18 21:40:36 −05:00 (run-folder name); training took 18.22 s
- **Objective:** as EXP-002, at 2048 environments (TODO P2)
- **Code revision:** isaac-sim-rl `7b6df14`, dirty with documentation edits only; Isaac Lab `release/3.0.0` at
  `0e073af84d22439a71dcbb5078d37e354673c058`, clean
- **Task / environment:** `Isaac-Reach-Franka`, 2048 environments, physics `newton_mjwarp`, device `cuda:0`, no viewer
- **Config:** as EXP-002 except `--num_envs 2048`. Dumped config: `params/` in the run folder
- **Algorithm and hyperparameters:** RSL-RL 5.5.1 PPO, task defaults (`FrankaReachPPORunnerCfg`)
- **Command:** run by the user in PowerShell, from `C:\dev\IsaacLab`:
  `uv run --locked isaaclab train --rl_library rsl_rl --task=Isaac-Reach-Franka --num_envs 2048 --max_iterations 20 --seed 42 --run_name exp004_speed_2048 physics=newton_mjwarp`
- **Seed(s):** 42
- **Compute:**
  - RTX 5070 Laptop GPU (8 GB), driver 592.15. Package versions as in EXP-001
  - Whole-GPU VRAM: 0 MiB before the run and a peak of 528 MiB (`nvidia-smi -l 1`, pasted by the user)
  - Speed, iterations 1–19 (`Perf/total_fps`): mean 72,770 steps/s, range 65,362–77,177. Mean time per iteration:
    0.402 s collecting and 0.275 s learning. Iteration 0 took 4.56 s
  - "Ready in 9.6s", then "Training time: 18.22 seconds" (the user's console output)
- **Duration:** 20 of 20 iterations; 983,040 environment steps
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\reach_franka\2026-12-18_21-40-36_exp004_speed_2048`
- **Checkpoint location:** `model_0.pt` and `model_19.pt` in the run folder
- **Training metrics** (console output), iteration 19: mean reward −2.57, mean episode length 353.60, success rate 0.0324
- **Evaluation:** not evaluated (not intended)
- **Results:** none: not evaluated. The speed and memory measurement succeeded
- **Failures / anomalies:** none
- **Interpretation and limitations:** 2.01 times EXP-003's speed, with the same time per iteration. The agent's
  documentation checks overlapped part of this run; no iteration was unusually slow, so it was not repeated
- **Follow-up:** EXP-005

### EXP-005: Franka reach speed and memory test, 4096 environments
- **Status:** trained-not-evaluated. This was a speed and memory test, not meant to be evaluated.
- **Dates:** started 2026-12-18 21:41:56 −05:00 (run-folder name); training took 20.9 s
- **Objective:** as EXP-002, at 4096 environments (TODO P2)
- **Code revision:** isaac-sim-rl `7b6df14`, dirty with documentation edits only; Isaac Lab `release/3.0.0` at
  `0e073af84d22439a71dcbb5078d37e354673c058`, clean
- **Task / environment:** `Isaac-Reach-Franka`, 4096 environments, physics `newton_mjwarp`, device `cuda:0`, no viewer
- **Config:** as EXP-002 except `--num_envs 4096`. Dumped config: `params/` in the run folder
- **Algorithm and hyperparameters:** RSL-RL 5.5.1 PPO, task defaults (`FrankaReachPPORunnerCfg`)
- **Command:** run by the user in PowerShell, from `C:\dev\IsaacLab`:
  `uv run --locked isaaclab train --rl_library rsl_rl --task=Isaac-Reach-Franka --num_envs 4096 --max_iterations 20 --seed 42 --run_name exp005_speed_4096 physics=newton_mjwarp`
- **Seed(s):** 42
- **Compute:**
  - RTX 5070 Laptop GPU (8 GB), driver 592.15. Package versions as in EXP-001
  - Whole-GPU VRAM: 0 MiB before the run and a peak of 792 MiB (`nvidia-smi -l 1`, pasted by the user)
  - Speed, iterations 1–19 (`Perf/total_fps`): mean 122,990 steps/s, range 107,137–145,755. Mean time per iteration:
    0.520 s collecting and 0.284 s learning. Iteration 0 took 4.78 s
  - "Ready in 9.3s", then "Training time: 20.9 seconds" (the user's console output)
- **Duration:** 20 of 20 iterations; 1,966,080 environment steps
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\reach_franka\2026-12-18_21-41-56_exp005_speed_4096`
- **Checkpoint location:** `model_0.pt` and `model_19.pt` in the run folder
- **Training metrics** (console output), iteration 19: mean reward −2.48, mean episode length 354.28, success rate 0.0245
- **Evaluation:** not evaluated (not intended)
- **Results:** none: not evaluated. The speed and memory measurement succeeded
- **Failures / anomalies:** none
- **Interpretation and limitations:** 1.69 times EXP-004's speed for twice the environments. Collecting took
  longer (0.520 s against 0.402 s), so the GPU is starting to fill up. Memory is far from the limit
- **Follow-up:** one full training run at 4096 environments

### EXP-006: Franka reach with the 3D viewer open, 1024 environments
- **Status:** trained-not-evaluated. The user ran it to watch training in the viewer.
- **Dates:** started 2026-12-18 21:34:34, last checkpoint 21:37:09 −05:00 (run-folder name and file time). It ran before
  EXP-003; the IDs follow the run names
- **Objective:** check that `--viz newton_gl` works on this machine, and let the user see the task
- **Code revision:** isaac-sim-rl `7b6df14`, dirty with documentation edits only; Isaac Lab `release/3.0.0` at
  `0e073af84d22439a71dcbb5078d37e354673c058`, clean
- **Task / environment:** `Isaac-Reach-Franka`, 1024 environments (16 drawn), physics `newton_mjwarp`, device `cuda:0`,
  viewer `newton_gl`
- **Config:** task defaults except the flags in the command. Dumped config: `params/` in the run folder
- **Algorithm and hyperparameters:** RSL-RL 5.5.1 PPO, task defaults (`FrankaReachPPORunnerCfg`)
- **Command:** run by the user in PowerShell, from `C:\dev\IsaacLab`. This is the command the agent gave; the user did
  not paste it back, but the run folder confirms the task, 1024 environments, 100 iterations and the seed:
  `uv run --locked isaaclab train --rl_library rsl_rl --task=Isaac-Reach-Franka --num_envs 1024 --max_iterations 100 --seed 42 --run_name viewer_1024 --viz newton_gl --max_visible_envs 16 physics=newton_mjwarp`
- **Seed(s):** 42
- **Compute:**
  - RTX 5070 Laptop GPU (8 GB), driver 592.15. Package versions as in EXP-001
  - Whole-GPU VRAM: 884 MiB in one sample during the run; the peak was not recorded
  - Speed, iterations 1–99 (`Perf/total_fps`): mean 21,772 steps/s, about 40% below EXP-003. Mean collection time was
    0.859 s against 0.401 s without the viewer; learning time was the same
- **Duration:** 100 of 100 iterations; 2,457,600 environment steps
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\reach_franka\2026-12-18_21-34-34_viewer_1024`
- **Checkpoint location:** `model_0.pt`, `model_50.pt` and `model_99.pt` in the run folder
- **Training metrics** (TensorBoard events):

  | Metric | Iteration 0 | 25 | 50 | 75 | 99 | Mean of the last 10 |
  |---|---|---|---|---|---|---|
  | `Train/mean_reward` | −0.12 | −2.57 | −2.10 | −1.78 | −1.69 | −1.79 |
  | `Metrics/success_rate` | 0.000 | 0.056 | 0.080 | 0.201 | 0.209 | 0.215 |
  | `Metrics/ee_pose/position_error` (m) | 0.259 | 0.226 | 0.244 | 0.201 | 0.197 | 0.210 |
  | `Metrics/ee_pose/orientation_error` (rad) | 1.758 | 1.013 | 0.545 | 0.343 | 0.351 | 0.384 |
- **Evaluation:** not evaluated
- **Results:** none: not evaluated. The viewer works (the user's screenshot)
- **Failures / anomalies:** none
- **Interpretation and limitations:**
  - The policy had started to learn: the orientation error fell a lot, the position error only a little, and the reward
    was still rising when the run stopped. These are training metrics with exploration noise, from one seed
  - Its speed must not be compared with the runs that had no viewer
- **Follow-up:** a full training run once the speed table is complete

### EXP-007: Franka reach, full training run
- **Status:** trained-not-evaluated
- **Dates:** started 2026-12-26 18:36:07, ended 18:55:00 −05:00 (`run.json` and checkpoint file times)
- **Objective:** train the stock Franka reach once in full, as the one-time pipeline test (D-008, build step 2)
- **Code revision:** isaac-sim-rl `5b05acc`, dirty (documentation and `hardware/mycobot/mount_reach_test.py` only; no code used by
  the run); Isaac Lab `release/3.0.0` at `0e073af84d22439a71dcbb5078d37e354673c058`, clean (`git/IsaacLab.diff`)
- **Task / environment:** `Isaac-Reach-Franka`, 4096 environments, physics `newton_mjwarp`, no terrain
- **Config:** task defaults with `--num_envs 4096`, `--max_iterations 1000` (both also the task's defaults) and `--seed 42`. Dumped
  config: `params/` in the run folder
- **Algorithm and hyperparameters:** RSL-RL 5.5.1 PPO, task defaults (`FrankaReachPPORunnerCfg`)
- **Command:** run by the user in PowerShell, from `C:\dev\IsaacLab`. This is the command the agent gave; the user did not paste
  it back, but the run folder confirms the task, environments, iterations, seed and run name:
  `uv run --locked isaaclab train --rl_library rsl_rl --task=Isaac-Reach-Franka --num_envs 4096 --max_iterations 1000 --seed 42 --run_name exp007_full physics=newton_mjwarp`
- **Seed(s):** 42
- **Compute:**
  - RTX 5070 Laptop GPU (8 GB), driver 592.15. Package versions as in EXP-001. VRAM not recorded
  - Speed (`Perf/total_fps`): mean 93,934 steps/s over iterations 1–999, against 122,990 in EXP-005. It was about 78,000 at the
    sampled iterations 400 to 800; the cause is not known. 1110 s between the first and last logged iterations
- **Duration:** 1000 of 1000 iterations; 98,304,000 environment steps
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\reach_franka\2026-12-26_18-36-07_exp007_full`
- **Checkpoint location:** final `model_999.pt`, plus one every 50 iterations from `model_0.pt`, in the run folder. An
  `exported` subfolder holds `policy.pt` and `policy.onnx`, written at 18:56, by `play` (`play_rsl_rl.py` lines 146–148)
- **Training metrics** (TensorBoard events; training conditions, with exploration noise):

  | Metric | Iteration 0 | 50 | 100 | 150 | 200 | 300 | 500 | 999 | Mean of the last 50 |
  |---|---|---|---|---|---|---|---|---|---|
  | `Train/mean_reward` | −0.17 | −1.91 | −0.90 | −0.11 | −0.28 | 0.01 | 0.09 | 0.08 | 0.11 |
  | `Metrics/success_rate` | 0.000 | 0.169 | 0.733 | 0.992 | 0.993 | 1.000 | 1.000 | 1.000 | 1.000 |
  | `Metrics/ee_pose/position_error` (m) | 0.240 | 0.248 | 0.099 | 0.051 | 0.046 | 0.044 | 0.044 | 0.047 | 0.047 |
  | `Metrics/ee_pose/orientation_error` (rad) | 1.694 | 0.395 | 0.203 | 0.175 | 0.188 | 0.187 | 0.186 | 0.184 | 0.184 |
  | `Train/mean_episode_length` (steps) | 19.6 | 325 | 194 | 61 | 66 | 45 | 38 | 37 | 34 |
- **Reward curve:** it fell to −2.80 at iteration 15, rose to −0.06 at iteration 185, dipped after the penalties increased at
  iteration 188 (−0.28 at iteration 200), was positive by iteration 250, and changed little after about iteration 500
- **Evaluation:** not evaluated. On 2026-12-26 the user watched the policy in the viewer and reported "it worked, the arms reach the
  target then snap back" (an episode restarts on success). This is qualitative. The command given to the user, from `C:\dev\IsaacLab`:
  `uv run --locked isaaclab play --rl_library rsl_rl --task=Isaac-Reach-Franka --num_envs 16 --checkpoint logs/rsl_rl/reach_franka/2026-12-26_18-36-07_exp007_full/model_999.pt --viz newton_gl physics=newton_mjwarp`
- **Results:** none: not evaluated
- **Failures / anomalies:** none; every logged value is finite
- **Interpretation and limitations:**
  - The pipeline learns the task. The success rate had levelled off by about iteration 250; later iterations mainly made the arm
    faster (shorter episodes) and smoother (smaller action-rate penalty)
  - The position error stays near 0.047 m because an episode ends as soon as the hand is within 0.05 m and 0.2 rad. The policy is
    not asked to get closer, so this is not its best possible accuracy. The myCobot task needs a tighter tolerance
  - One seed, training metrics only
- **Follow-up:** the myCobot environment (TODO P3); optionally a measured evaluation of this checkpoint

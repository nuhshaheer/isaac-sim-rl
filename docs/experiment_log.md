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
| EXP-008 | 2026-12-27 | Smoke test of this repo's own ring reach task (warm-up for the buzz wire game) | trained-not-evaluated | `2026-12-27_20-29-06_smoke` | 10 of 10 iterations in 11.66 s with 64 environments, no errors, all values finite (console). Nothing learned, as expected |
| EXP-009 | 2026-12-27 | Smoke test of the buzz wire game with random tracks | trained-not-evaluated | `2026-12-27_20-45-31_smoke` | 10 of 10 iterations in 13.02 s with 64 environments, no errors, all values finite (console). Every try still ended in a touch, as expected. The reward was corrected afterwards |
| EXP-010 | 2026-12-27 | Buzz wire game, first full training run, 4096 environments, 1500 iterations | evaluated | `2026-12-27_20-51-18_exp010_full` | 100% of 1000 tries without a touch on 100 validation tracks, for each of 4 checkpoints; median smallest gap 13.3 mm (`model_200`) to 9.3 mm (`model_1499`) (`score_validation_*.json`). Ideal simulation, no added errors |
| EXP-011 | 2026-12-27 | Buzz wire game, perfect arm for the D-015 comparison, first attempt | failed | `2026-12-27_22-21-21_exp011_perfect` | Stopped at the start: NaN values in the policy's inputs (console). No checkpoints. Cause found and fixed the same evening |
| EXP-012 | 2026-12-27 | Buzz wire game, perfect arm for the D-015 comparison, second attempt | trained-not-evaluated | `2026-12-27_22-38-28_exp012_perfect` | 1500 of 1500 iterations, but it did not learn the game well: mean reward −0.20, 0.49 trips per try and 8% of tries ending in a touch (training tracks, mean of the last 50 iterations, TensorBoard) |
| EXP-013 | 2026-12-27 | Buzz wire game, perfect arm, short run with gentle penalties throughout | trained-not-evaluated | `2026-12-27_23-10-18_exp013_gentle` | It learned the game: mean reward 40.2, 4.57 trips per try, 0.4% of tries ending in a touch (training tracks, mean of iterations 350 to 399, TensorBoard) |
| EXP-014 | 2026-12-27 | Buzz wire game, perfect arm, short run with penalties that become strict | evaluated | `2026-12-27_23-17-13_exp014_stricter` | It learned the game and kept playing when the penalties rose: 3.90 trips per try, 0.8% of tries ending in a touch (training tracks, mean of iterations 350 to 399, TensorBoard). Validation tracks: 98.0% clean on a perfect arm, 61.3% with real-arm errors (`score_validation_*.json`) |
| EXP-015 | 2026-12-27 | Buzz wire game, arms with errors, short run | evaluated | `2026-12-27_23-56-36_exp015_errors_short` | It learned the game with real-arm errors about as well as the perfect arm did in EXP-014: 3.78 trips per try, 1.0% of tries ending in a touch (training tracks, mean of iterations 350 to 399, TensorBoard). Validation tracks: 100% clean on a perfect arm, 99.8% with real-arm errors (`score_validation_*.json`) |
| EXP-016 | 2026-12-28 | Buzz wire game, arms with errors, 20 decisions a second and the measured delay, short run | evaluated | `2026-12-28_17-43-27_exp016_errors_20hz` | It learned the game: mean reward 36.35, 3.65 trips per try, 0.1% of tries ending in a touch (training tracks, mean of iterations 350 to 399, TensorBoard). On 100 validation tracks: 99.8% clean tries on arms with errors, 100% on perfect arms |
| EXP-017 | 2026-12-28 | Buzz wire game, arms with errors, ring with a 40 mm hole | evaluated | `2026-12-28_18-34-20_ring40mm` | It learned the game as well as with the 50 mm ring: 0.1% of tries ending in a touch (training tracks, mean of iterations 350 to 399, TensorBoard). On 100 validation tracks: 99.9% clean tries on arms with errors, 100% on perfect arms |
| EXP-018 | 2026-12-28 | Buzz wire game, arms with errors, ring with a 30 mm hole | evaluated | `2026-12-28_18-41-17_ring30mm` | It learned the game, less safely: 8.2% of tries ending in a touch, and still falling at the end (training tracks, mean of iterations 350 to 399, TensorBoard). On 100 validation tracks: 94.0% clean tries on arms with errors, 74.0% on perfect arms |
| EXP-019 | 2026-12-28 | Buzz wire game, arms with errors, ring with a 20 mm hole | evaluated | `2026-12-28_18-50-31_ring20mm` | It learned the game partly: 25.0% of tries ending in a touch, still falling slowly at the end (training tracks, mean of iterations 350 to 399, TensorBoard). On 100 validation tracks: 87.0% clean tries on arms with errors, 0.0% on perfect arms |
| EXP-020 | 2026-12-28 | Buzz wire game, arms with errors, ring with a 10 mm hole | evaluated | `2026-12-28_19-03-39_ring10mm` | It did not learn the game: every try ended in a touch, from the first iteration to the last (training tracks, mean of iterations 350 to 399, TensorBoard). On 100 validation tracks: 0.0% clean tries on arms with errors, 0.0% on perfect arms |
| EXP-021 | 2026-12-28 | Buzz wire game, 30 mm hole again, with tight arms and expensive shaking (D-017) | evaluated | `2026-12-28_20-38-21_ring30mm_smooth` | It learned the game: 1.6% of tries ending in a touch (training tracks, mean of iterations 950 to 999, TensorBoard), against 8.2% in EXP-018. On 100 validation tracks: 95.6% clean tries on arms with errors, 98.0% on perfect arms. It no longer shakes (0.8% on perfect arms) |
| EXP-022 | 2026-12-28 | Buzz wire game, 20 mm hole again, with tight arms and expensive shaking (D-017) | evaluated | `2026-12-28_20-56-53_ring20mm_smooth` | On 100 validation tracks: 84.0% clean tries on arms with errors, 100% on perfect arms, and **100% with errors when it plays with a 30 or 40 mm ring**. It no longer shakes (2.2% on perfect arms). Touches in training hardly fell: 21.4% of tries (training tracks, mean of iterations 950 to 999, TensorBoard), against 25.0% in EXP-019, and level since about iteration 500 |
| EXP-023 | 2026-12-28 | First run of a policy on the real arm: EXP-022's, in the air, at full speed | evaluated | none (readings in `hardware/mycobot/measurements/`) | There and back once in 16.6 s without a stop. By the arm's own readings a 40 mm ring would have kept at least 11.0 mm of space, a 30 mm ring 7.2 mm. No ring, no track, one try |
| EXP-024 | 2026-12-29 | The Extra hard track on the real arm: EXP-022's policy, in the air, at full speed | evaluated | none (readings in `hardware/mycobot/measurements/`) | There and back once in 19.4 s without a stop. By the arm's own readings a 40 mm ring would have kept at least 3.8 mm of space, a 30 mm ring 0.5 mm. No ring, no track, one try |
| EXP-025 | 2026-12-30 | First real games: EXP-022's policy on the printed Hard track, 30 mm ring, full speed, **ring sitting about 45° off** | evaluated | none (readings in `hardware/mycobot/measurements/`) | 6 laps there and back in 15.9 s each. The touch counter's 4 pasted counts: 6, 5, 7 and 4 touches, 1328, 1020, 1164 and 1060 ms. Cause: the ring was turned about its stick |
| EXP-026 | 2026-12-30 | The same game after joint 6 was corrected by 45° | evaluated | none (readings in `hardware/mycobot/measurements/`) | 7 laps recorded, 15.7 to 15.8 s each. **No beeps, by the user's ears**; no buzz in the sound of the one filmed lap. The buzzer still beeped in a test by hand later that night (EXP-027) |
| EXP-027 | 2026-12-30 | The printed Extra hard track, EXP-022's policy, 30 mm ring, full speed, joint 6 corrected | evaluated | none (readings in `hardware/mycobot/measurements/`) | **7 laps there and back, 19.4 s each, not one beep**, by the user's ears. No buzz in the sound of the filmed lap, and the buzzer beeped in a test by hand after the first lap. By the arm's own readings a 30 mm ring kept only 0.3 to 1.0 mm of space at the tightest place |
| EXP-028 | 2026-12-30 | The printed Brutal track, EXP-022's policy, 30 mm ring, full speed, from the planned start pose | evaluated | none (readings in `hardware/mycobot/measurements/`) | 3 laps, 17.6 to 17.7 s each. **One long touch near the start of every lap**, 1650 ms in the one that was counted. 5 more touches (2781 ms) came after the lap, when the program moved the arm back with the rod still in |
| EXP-029 | 2026-12-30 | Brutal again, starting in the pose in which a lap ends | evaluated | none (readings in `hardware/mycobot/measurements/`) | **8 laps there and back, 18.2 to 18.3 s each, no touches**, by the user's ears. By the arm's own readings a 30 mm ring kept at least 1.8 mm of space |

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

### EXP-008: myCobot ring reach, smoke test
- **Status:** trained-not-evaluated
- **Dates:** started 2026-12-27 20:29:06 −05:00 (run-folder name); ended 2026-12-27 20:29 (checkpoint file time)
- **Objective:** does this repo's first own task run in training? (D-014, warm-up without a track)
- **Code revision:** isaac-sim-rl `a87871b`, dirty: `sim/` was not committed. Isaac Lab `release/3.0.0` at
  `0e073af84d22439a71dcbb5078d37e354673c058`
- **Task / environment:** `MyCobot-Ring-Reach` (`sim/ring_task/`), 64 environments, physics Newton MJWarp, device `cuda:0`, viewer open
- **Config:** task defaults except the flags in the command. Dumped config: `params/` in the run folder
- **Algorithm and hyperparameters:** RSL-RL 5.5.1 PPO, `RingReachAgentCfg` in `sim/ring_task/agent_cfg.py`
- **Command:** run by the user in PowerShell, from `C:\dev\IsaacLab`, with `PYTHONPATH` set to this repo's `sim` folder:
  `uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Ring-Reach --num_envs 64 --max_iterations 10 --seed 42 --run_name smoke --viz newton`
- **Seed(s):** 42
- **Compute:** RTX 5070 Laptop GPU (8 GB), driver 592.15. VRAM not recorded. 1,663 steps/s at the last iteration, with the viewer open
- **Duration:** 10 of 10 iterations, 15,360 environment steps, 11.66 s (console)
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_ring_reach\2026-12-27_20-29-06_smoke`
- **Checkpoint location:** `model_0.pt` and `model_9.pt` in the run folder
- **Training metrics** (the user's console output), first and last iteration: mean reward −0.27 and −2.89; mean episode length 13.21
  and 105.76 steps; `distance_mm` 109.4 and 126.9; `tilt_deg` 48.6 and 55.7; `at_goal` 0 and 0
- **Evaluation:** not evaluated
- **Results:** none: not evaluated. The task trains without errors
- **Failures / anomalies:** none; every printed value is finite
- **Interpretation and limitations:** a pipeline check only; nothing was learned, as expected in 10 iterations. The reward fell while
  the logged episodes were still getting longer, which adds up more penalties per episode
- **Follow-up:** a smoke test of the game itself, `MyCobot-Buzz-Wire`

### EXP-009: Buzz wire game, smoke test
- **Status:** trained-not-evaluated
- **Dates:** started 2026-12-27 20:45:31 −05:00 (run-folder name); ended the same evening after 13.02 s of training (console)
- **Objective:** does the game itself, with random tracks, run in training? (D-014)
- **Code revision:** isaac-sim-rl `a87871b`, dirty: `sim/` was not committed. Isaac Lab `release/3.0.0` at
  `0e073af84d22439a71dcbb5078d37e354673c058`
- **Task / environment:** `MyCobot-Buzz-Wire` (`sim/ring_task/`), 64 environments, 600 training tracks, Newton MJWarp, `cuda:0`, viewer open
- **Config:** task defaults except the flags in the command. Dumped config: `params/` in the run folder. The reward was changed after this run:
  here reaching an end paid 3 points and there was no `too_fast` penalty
- **Algorithm and hyperparameters:** RSL-RL 5.5.1 PPO, `BuzzWireAgentCfg` in `sim/ring_task/track_cfg.py`
- **Command:** run by the user in PowerShell, from `C:\dev\IsaacLab`, with `PYTHONPATH` set to this repo's `sim` folder:
  `uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Buzz-Wire --num_envs 64 --max_iterations 10 --seed 42 --run_name smoke --viz newton_gl`
- **Seed(s):** 42
- **Compute:** RTX 5070 Laptop GPU (8 GB), driver 592.15. VRAM not recorded. 1,532 steps/s at the last iteration, with the viewer open
- **Duration:** 10 of 10 iterations, 15,360 environment steps
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-27_20-45-31_smoke`
- **Checkpoint location:** in the run folder
- **Training metrics** (the user's console output), first and last iteration: mean reward −5.77 and −4.36; mean episode length 5.47 and
  8.10 steps; `trips` 0.04 and 0.27; `touched` 1.00 and 1.00
- **Evaluation:** not evaluated
- **Results:** none: not evaluated. The game trains without errors, and the viewer shows a track for every arm (the user's screenshot)
- **Failures / anomalies:** none; every printed value is finite
- **Interpretation and limitations:** a pipeline check only. Every try still ended in a touch. Some tries start close to an end, so a trip
  can be made in a few steps; `trips` alone is not proof of following the track
- **Follow-up:** a full training run with the corrected reward

### EXP-010: Buzz wire game, first full training run
- **Status:** evaluated (validation tracks, simulation)
- **Dates:** started 2026-12-27 20:51:18 −05:00 (run-folder name); last checkpoint 21:06:00 (file time)
- **Objective:** can the arm learn to carry the ring along random tracks and back without touching? (D-014)
- **Code revision:** isaac-sim-rl `a87871b`, dirty: `sim/` was not committed. Isaac Lab `release/3.0.0` at
  `0e073af84d22439a71dcbb5078d37e354673c058`
- **Task / environment:** `MyCobot-Buzz-Wire` (`sim/ring_task/`), 4096 environments, 600 training tracks, Newton MJWarp, `cuda:0`, no viewer
- **Config:** task defaults except the flags in the command, with the reward corrected after EXP-009 (`reached_end` 1 point, `too_fast` -0.5).
  Dumped config: `params/` in the run folder
- **Algorithm and hyperparameters:** RSL-RL 5.5.1 PPO, `BuzzWireAgentCfg` in `sim/ring_task/track_cfg.py`
- **Command:** run by the user in PowerShell, from `C:\dev\IsaacLab`, with `PYTHONPATH` set to this repo's `sim` folder. This is the
  command the agent gave; the user has not pasted it back:
  `uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Buzz-Wire --num_envs 4096 --max_iterations 1500 --seed 42 --run_name exp010_full`
- **Seed(s):** 42
- **Compute:** RTX 5070 Laptop GPU (8 GB), driver 592.15. Whole-GPU VRAM 3146 MiB in one sample during start-up (the user's `nvidia-smi`,
  20:51:31), with SolidCraft open; the peak was not recorded
- **Duration:** 1500 of 1500 iterations, 147,456,000 environment steps, 874 s between the first and last logged iterations. Mean speed over the
  last 50 iterations: 171,960 steps/s
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-27_20-51-18_exp010_full`
- **Checkpoint location:** final `model_1499.pt`, plus one every 50 iterations from `model_0.pt`, in the run folder
- **Training metrics** (TensorBoard events; training tracks, with exploration noise):

  | Metric | Iteration 0 | 50 | 100 | 200 | 500 | 1000 | 1499 | Mean of the last 50 |
  |---|---|---|---|---|---|---|---|---|
  | `Train/mean_reward` | −6.10 | 7.03 | 31.63 | 39.23 | 39.71 | 39.68 | 39.88 | 39.70 |
  | `Episode_Termination/touch` | 0.827 | 0.341 | 0.005 | 0.002 | 0.008 | 0.006 | 0.005 | 0.0035 |
  | `Metrics/track/trips` | 0.03 | 18.67 | 8.92 | 5.10 | 4.43 | 4.62 | 4.46 | 4.42 |
  | `Metrics/track/smallest_gap_mm` | −1.4 | 1.6 | 9.2 | 11.9 | 10.3 | 9.1 | 8.1 | 8.2 |
- **Evaluation:** 2026-12-27, about 21:13 to 21:17, run by the user with `sim/score_track_game.py`. 100 validation tracks, 10 tries each, 20 s per try,
  start at the right-hand end with up to ±0.02 rad of random offset per joint, seed 0, best action (no exploration noise), 1000 environments,
  `cuda:0`. Source: `score_validation_model_<N>.json` in the run folder. The test tracks have not been used
- **Results:**

  | Checkpoint | Clean tries | There and back | Trips | Speed (mm/s) | Median smallest gap (mm) | Fastest joint (deg/s) | Tracks with arm hits |
  |---|---|---|---|---|---|---|---|
  | `model_200.pt` | 100% | 100% | 4.48 | 52.5 | 13.3 | 23.3 | 0 |
  | `model_500.pt` | 100% | 100% | 4.09 | 48.7 | 11.1 | 21.3 | 0 |
  | `model_1000.pt` | 100% | 100% | 4.06 | 48.3 | 10.7 | 18.9 | 0 |
  | `model_1499.pt` | 100% | 100% | 3.89 | 46.8 | 9.3 | 13.1 | 0 |

  Arm hits: one try per track, one pose every 0.5 s, limit 5 mm; not a complete collision check

  Viewer check (qualitative), run by the user with `isaaclab play` on 16 validation tracks, after being given the command for `model_200.pt`: the ring
  follows the wire, the movement is smooth, and no part of the arm passed through the wire (the user's report and screenshot)
- **Failures / anomalies:**
  - Training: none; every logged value is finite
  - A second scoring on 2026-12-27, run by the user after the real-arm errors were added to the code, crashed with `--errors 0` and with
    `--errors 1`, and gave no scores (console output: `RuntimeError: The size of tensor a (4) must match the size of tensor b (1000)`).
    Cause: `ArmErrors.real_target` used the errors of all arms when only some started a new try. Fixed; `sim/check_track_game.py` now
    checks a restart of 3 arms out of 100 (0 failures, without physics)
  - A third scoring on 2026-12-27, run by the user after that fix, gave 0% clean tries for `model_200` and `model_1499`, with `--errors 0` and
    with `--errors 1` (console output). These are not valid scores of the policies. The code had changed what `joint_speeds` means: the
    policies learned with the simulator's speed at the end of a decision (`joint_vel_rel`, `params/env.yaml`), and were now given the average
    speed over the decision (`reported_speeds`). For this motor (stiffness 100, damping 1) the second is about 8 times larger (calculated)
  - Evidence: a test without physics, with the joints placed exactly where the policy asks, 100 validation tracks, 300 decisions. With the
    average speed all 100 arms touched within 31 decisions; with the calculated end-of-decision speed none touched. Same for both policies
  - `score_validation_model_200.json` and `score_validation_model_1499.json` now hold those invalid zeros, and so do `score_validation_errors1_model_200.json` and
    `score_validation_errors1_model_1499.json`. The valid numbers are in the table above. `sim/score_track_game.py` now refuses policies that learned with the old speed
- **Interpretation and limitations:**
  - It learned the task on the training tracks. The reward had almost levelled off by iteration 200
  - Around iteration 40 it raced from end to end (about 22 trips per try) with almost no gap, then slowed down
  - After iteration 200 the smallest gap shrank from about 12 to 8 mm while the reward hardly changed, so the last checkpoint may not be the best
  - On the validation tracks no checkpoint touched in 1000 tries, so clean tries cannot rank them. `model_200` keeps the largest gap
  - All are faster than the intended 40 mm/s
  - The ring is not kept square to the track: the training `not_square` term averaged -0.066 at weight -0.5, a mean of 0.13 for 1 - cos(angle)
  - One seed. Simulation only: no sensor noise, motors not matched to arm B, and the arm's own parts are not checked against the track
- **Follow-up:** add real-arm errors (sensor noise, joint offsets, a misplaced track) and score again

### EXP-011: Buzz wire game, perfect arm, first attempt
- **Status:** failed
- **Dates:** started 2026-12-27 22:21:21 −05:00 (run-folder name); stopped by an error soon after the start
- **Objective:** the perfect-arm half of the comparison in D-015
- **Code revision:** isaac-sim-rl `a87871b`, dirty: `sim/` was not committed. Isaac Lab `release/3.0.0` at
  `0e073af84d22439a71dcbb5078d37e354673c058`
- **Task / environment:** `MyCobot-Buzz-Wire` (`sim/ring_task/`), 4096 environments, 600 training tracks, Newton MJWarp, `cuda:0`, no viewer
- **Command:** run by the user in PowerShell, from `C:\dev\IsaacLab`, with `PYTHONPATH` set to this repo's `sim` folder:
  `uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Buzz-Wire --num_envs 4096 --max_iterations 1500 --seed 42 --run_name exp011_perfect`
- **Seed(s):** 42
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-27_22-21-21_exp011_perfect`
- **Checkpoint location:** none; it stopped before the first save
- **Results:** none
- **Failures / anomalies:** `ValueError: The observation group 'policy' returned by the environment contains NaN values` (console output).
  Cause: the training command switches on TF32, a faster but less exact matrix multiplication on the GPU. `ArmErrors.believed_ring` multiplied
  matrices, so its rotations were slightly inexact, and Isaac Lab's `quat_from_matrix` returns NaN for those. Reproduced with physics by the
  agent, with the user's permission: with TF32 on, the ring's turn was NaN for 3279 of 4096 arms at the first step; with TF32 off, 5
  iterations ran without an error. Writing the motor stiffness and damping at every restart was suspected first, and ruled out by a test
- **Fix:** `believed_ring` now uses quaternions instead of matrices. Afterwards, 60 training iterations with TF32 on ran without NaN, for a
  perfect arm and with `errors.size` 1 (nothing saved). `sim/check_track_game.py` now also checks with TF32: 0 failures on `cpu` and `cuda:0`
- **Follow-up:** train again as `exp012_perfect`, then `exp013_errors`

### EXP-012: Buzz wire game, perfect arm, second attempt
- **Status:** trained-not-evaluated
- **Dates:** started 2026-12-27 22:38:28 −05:00 (run-folder name); ended about 23:02:32 (time of the last file)
- **Objective:** the perfect-arm half of the comparison in D-015
- **Code revision:** isaac-sim-rl `a87871b`, dirty: `sim/` was not committed. Isaac Lab `release/3.0.0` at
  `0e073af84d22439a71dcbb5078d37e354673c058`
- **Task / environment:** `MyCobot-Buzz-Wire` (`sim/ring_task/`), 4096 environments, 600 training tracks, Newton MJWarp, `cuda:0`, no viewer
- **Config:** task defaults. Changed since EXP-010: `too_fast` −0.5 to −2.0, `not_square` −0.5 to −2.0, and joint speeds from the last two
  readings. Dumped config: `params/` in the run folder
- **Command:** given by the agent and run by the user in PowerShell; the user has not pasted it back:
  `uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Buzz-Wire --num_envs 4096 --max_iterations 1500 --seed 42 --run_name exp012_perfect`
- **Seed(s):** 42
- **Duration:** 1500 of 1500 iterations, 1435 s between the first and last logged iterations; 104,924 steps/s (mean of the last 50), against 171,960
  in EXP-010
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-27_22-38-28_exp012_perfect`
- **Checkpoint location:** `model_*.pt` in the run folder
- **Training metrics** (TensorBoard events; training tracks, with exploration noise):

  | Metric | Iteration 0 | 40 | 100 | 200 | 500 | 1000 | 1499 | Mean of the last 50 |
  |---|---|---|---|---|---|---|---|---|
  | `Train/mean_reward` | −6.57 | −5.07 | −4.96 | −5.67 | −5.80 | −3.38 | −0.002 | −0.20 |
  | `Train/mean_episode_length` (decisions) | 4.80 | 1.50 | 4.98 | 281.66 | 430.31 | 366.62 | 573.72 | 568.41 |
  | `Metrics/track/trips` | 0.03 | 0.02 | 0.13 | 0.28 | 0.71 | 0.84 | 0.46 | 0.49 |
- **Evaluation:** not evaluated
- **Results:** none: not evaluated. In training it mostly stays on the track without getting far
- **Failures / anomalies:** it did not learn the game well. Every logged value is finite
- **Interpretation and limitations:**
  - Early on it ended its tries almost at once (1.5 decisions at iteration 40): touching cost less than playing on
  - Likely cause: the stronger `too_fast` penalty. Calculated without physics, one decision with random movements (standard deviation 0.35) on top of
    the right movement at 40 mm/s earns −2.90 points per second with the new weights and −1.22 with the old ones
  - Confirmed by EXP-013 (one seed): with the gentle weights and the new joint speeds it learns as well as EXP-010
- **Follow-up:** EXP-013 and EXP-014

### EXP-013: Buzz wire game, short run with gentle penalties
- **Status:** trained-not-evaluated
- **Dates:** started 2026-12-27 23:10:18 −05:00 (run-folder name)
- **Objective:** did the stronger penalties cause the failure of EXP-012, or the new way of measuring joint speeds?
- **Code revision:** isaac-sim-rl `a87871b`, dirty: `sim/` was not committed. Isaac Lab `release/3.0.0` at
  `0e073af84d22439a71dcbb5078d37e354673c058`
- **Task / environment:** `MyCobot-Buzz-Wire` (`sim/ring_task/`), 4096 environments, 600 training tracks, Newton MJWarp, `cuda:0`, no viewer
- **Config:** `too_fast` −0.5 and `not_square` −0.5 throughout, as in EXP-010; joint speeds from the last two readings, as in EXP-012. Dumped
  config: `params/` in the run folder
- **Command:** run by the agent with the user's permission, from `C:\dev\IsaacLab`, with `PYTHONPATH` set to this repo's `sim` folder:
  `uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Buzz-Wire --num_envs 4096 --max_iterations 400 --seed 42 --run_name exp013_gentle env.curriculum.stricter.params.strict=-0.5`
- **Seed(s):** 42
- **Duration:** 400 of 400 iterations, exit code 0, 402 s between the first and last logged iterations
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-27_23-10-18_exp013_gentle`
- **Checkpoint location:** `model_*.pt` in the run folder, the last is `model_399.pt`
- **Training metrics** (TensorBoard events; training tracks, with exploration noise; mean of iterations 350 to 399):

  | Metric | EXP-010 | EXP-012 | EXP-013 | EXP-014 |
  |---|---|---|---|---|
  | `Train/mean_reward` (weights differ) | 39.85 | −7.87 | 40.15 | 35.10 |
  | `Metrics/track/trips` | 4.56 | 0.39 | 4.57 | 3.90 |
  | `Episode_Termination/touch` | 0.0052 | 0.1845 | 0.0038 | 0.0077 |
  | `Metrics/track/smallest_gap_mm` | 10.8 | 2.1 | 9.9 | 8.8 |
  | `too_fast` divided by its weight | 0.21 | 0.03 | 0.22 | 0.07 |
  | `not_square` divided by its weight | 0.11 | 0.18 | 0.07 | 0.07 |
- **Evaluation:** not evaluated
- **Results:** none: not evaluated. In training it learned as well as EXP-010 over the same iterations
- **Failures / anomalies:** none; every logged value is finite
- **Interpretation and limitations:** the new joint speeds do not prevent learning; the strict penalties from the start did. One seed
- **Follow-up:** EXP-014

### EXP-014: Buzz wire game, short run with penalties that become strict
- **Status:** evaluated (validation tracks, simulation)
- **Dates:** started 2026-12-27 23:17:13 −05:00 (run-folder name)
- **Objective:** does the arm keep playing well when the penalties rise after it has learned the game?
- **Code revision:** isaac-sim-rl `a87871b`, dirty: `sim/` was not committed. Isaac Lab `release/3.0.0` at
  `0e073af84d22439a71dcbb5078d37e354673c058`
- **Task / environment:** `MyCobot-Buzz-Wire` (`sim/ring_task/`), 4096 environments, 600 training tracks, Newton MJWarp, `cuda:0`, no viewer
- **Config:** task defaults. `too_fast` and `not_square` start at −0.5 and move to −2.0 between iterations 150 and 300 (`StricterCfg` in
  `sim/ring_task/track_cfg.py`). Dumped config: `params/` in the run folder
- **Command:** run by the agent with the user's permission, from `C:\dev\IsaacLab`, with `PYTHONPATH` set to this repo's `sim` folder:
  `uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Buzz-Wire --num_envs 4096 --max_iterations 400 --seed 42 --run_name exp014_stricter`
- **Seed(s):** 42
- **Duration:** 400 of 400 iterations, exit code 0, 448 s between the first and last logged iterations
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-27_23-17-13_exp014_stricter`
- **Checkpoint location:** `model_*.pt` in the run folder, the last is `model_399.pt`
- **Training metrics:** in the table of EXP-013
- **Evaluation:** 2026-12-28, together with EXP-015; the numbers are in that entry
- **Results:** 98.0% clean tries on a perfect arm and 61.3% with real-arm errors. In training it kept playing while the penalties rose
- **Failures / anomalies:** on a perfect arm it touched in all 10 tries on validation tracks 7 and 24, about 4.8 s after the start. Every logged
  value is finite
- **Interpretation and limitations:**
  - Against EXP-013 it goes too fast about a third as much and makes fewer trips, as intended
  - The ring is not kept squarer: `not_square` divided by its weight is the same in both runs
  - The smallest gap is about 1 mm less, and touches in training are 0.8% instead of 0.4%. One seed
  - Two later code changes are not in this run: perfect arms no longer rewrite the motor strength at a restart, and with errors a try now begins
    from the ordered angles instead of the reported ones (`sim/ring_task/arm_errors.py`, `track_parts.py`)
- **Follow-up:** a short run of `MyCobot-Buzz-Wire-Errors`, then the two full runs of D-015

### EXP-015: Buzz wire game, arms with errors, short run
- **Status:** evaluated (validation tracks, simulation)
- **Dates:** started 2026-12-27 23:56:36 −05:00 (run-folder name); last checkpoint 2026-12-28 00:03:13 (file time)
- **Objective:** can the arm learn the game with the real-arm errors switched on? (D-015)
- **Code revision:** isaac-sim-rl `a87871b`, dirty: `sim/` was not committed. Isaac Lab `release/3.0.0` at
  `0e073af84d22439a71dcbb5078d37e354673c058`
- **Task / environment:** `MyCobot-Buzz-Wire-Errors` (`sim/ring_task/`), 4096 environments, 600 training tracks, Newton MJWarp, `cuda:0`, no viewer
- **Config:** task defaults: `errors.size` 1.0, penalties that become strict between iterations 150 and 300, and a try begins from the ordered
  angles (fixed after EXP-014). Dumped config: `params/` in the run folder
- **Command:** given by the agent and run by the user in PowerShell; the user has not pasted it back:
  `uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Buzz-Wire-Errors --num_envs 4096 --max_iterations 400 --seed 42 --run_name exp015_errors_short`
- **Seed(s):** 42
- **Duration:** 400 of 400 iterations, 389 s between the first and last logged iterations
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-27_23-56-36_exp015_errors_short`
- **Checkpoint location:** `model_*.pt` in the run folder, the last is `model_399.pt`
- **Training metrics** (TensorBoard events; training tracks, with exploration noise; mean of iterations 350 to 399):

  | Metric | EXP-014 (perfect arm) | EXP-015 (errors) |
  |---|---|---|
  | `Train/mean_reward` | 35.10 | 36.28 |
  | `Metrics/track/trips` | 3.90 | 3.78 |
  | `Episode_Termination/touch` | 0.0077 | 0.0097 |
  | `Metrics/track/smallest_gap_mm` | 8.8 | 10.1 |
- **Evaluation:** 2026-12-28, run by the user with `sim/score_track_game.py`. 100 validation tracks, 10 tries each, 20 s per try, seed 0, best
  action, 1000 environments, `cuda:0`. Source: `score_validation_model_399.json` and `score_validation_errors1_model_399.json` in each run
  folder. The test tracks have not been used

  | Policy (`model_399.pt`) | Errors | Clean tries | Trips | Speed (mm/s) | Median smallest gap (mm) | Fastest joint (deg/s) | Tracks with arm hits |
  |---|---|---|---|---|---|---|---|
  | EXP-014 (perfect practice) | 0 | 98.0% | 3.39 | 41.6 | 9.8 | 18 | 0 |
  | EXP-015 (practice with errors) | 0 | 100% | 3.36 | 40.5 | 11.1 | 25 | 0 |
  | EXP-014 (perfect practice) | 1 | 61.3% | 2.11 | 41.6 | 6.2 | 71 | 0 |
  | EXP-015 (practice with errors) | 1 | 99.8% | 3.27 | 40.2 | 8.7 | 73 | 0 |
- **Which error matters:** a test by the agent without physics (joints placed exactly where the motors aim, 400 tries on validation tracks, 8 s each,
  one kind of error at a time, motor strength left out). Clean tries:

  | Policy | None | Motor offset | Reading offset | Reading noise | Delay | Misplaced track | All of these |
  |---|---|---|---|---|---|---|---|
  | EXP-014 | 98.5% | 98.5% | 98.8% | 98.5% | 66.3% | 98.5% | 65.8% |
  | EXP-015 | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
- **Results:** practice with errors gave 99.8% clean tries on arms with errors, against 61.3% without it. In training the reward passed 0 at iteration 36 and touches fell below 1% by iteration 100
- **Failures / anomalies:** none; every logged value is finite
- **Interpretation and limitations:**
  - Almost all of the difference comes from the delay of the readings, 0 to 2 decisions (0 to 67 ms). That size is a guess: the real arm's delay
    has not been measured. With a shorter real delay the benefit could be much smaller, and with a longer one this policy may fail too
  - One training seed per policy, and 400 iterations instead of 1500. EXP-014 ran before two code changes that should not matter for a perfect arm
- **Follow-up:** arm B's delay was measured on 2026-12-28 and is longer (140 to 225 ms, docs/environment_setup.md section 9). Correct the error
  sizes, then repeat both trainings with several seeds

### EXP-016: Buzz wire game, arms with errors, 20 decisions a second and the measured delay, short run
- **Status:** evaluated (validation tracks, simulation)
- **Dates:** started 2026-12-28 17:43:27 −05:00 (run-folder name); last event written 17:50:47 (file time)
- **Objective:** can the arm still learn the game at the pace arm B can follow, with the delay measured on it? (D-015, D-016)
- **Code revision:** isaac-sim-rl `f740577`, committed 50 s before the start; the only uncommitted files were four photos. Isaac Lab `release/3.0.0` at
  `0e073af84d22439a71dcbb5078d37e354673c058`
- **Task / environment:** `MyCobot-Buzz-Wire-Errors` (`sim/ring_task/`), 4096 environments, 600 training tracks, Newton MJWarp, `cuda:0`, no viewer
- **Config:** task defaults. Changed since EXP-015: `decimation` 6 (was 4), delay of the readings 1 to 3 decisions of 50 ms (was 0 to 2 of 33 ms), joints
  stop 0.5 to 0.9 degrees short on the side they come from (was a fixed offset), one-off weights 20 and -100 (were 30 and -150, the same
  points). Dumped config: `params/` in the run folder, where `decimation: 6` and `delay` 1 to 3 were confirmed
- **Command:** given by the agent and run by the user in PowerShell, from `C:\dev\IsaacLab` with `PYTHONPATH` set to `sim`; the user has not pasted it back:
  `uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Buzz-Wire-Errors --num_envs 4096 --max_iterations 400 --seed 42 --run_name exp016_errors_20hz`
- **Seed(s):** 42
- **Packages (audit, same day):** isaaclab 28.0.2, isaaclab_rl 1.5.1, isaaclab_tasks 25.2.0, torch 2.11.0+cu130, warp-lang 1.17.0, newton 1.6.1, driver 592.15
- **Duration:** 400 of 400 iterations, 431 s between the first and last logged iterations
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-28_17-43-27_exp016_errors_20hz`
- **Checkpoint location:** `model_*.pt` in the run folder, the last is `model_399.pt`
- **Training metrics** (TensorBoard events; training tracks, with exploration noise; mean of iterations 350 to 399):

  | Metric | EXP-015 (old delay, 30 a second) | EXP-016 (measured delay, 20 a second) |
  |---|---|---|
  | `Train/mean_reward` | 36.28 | 36.35 |
  | `Metrics/track/trips` | 3.78 | 3.65 |
  | `Episode_Termination/touch` | 0.0097 | 0.0011 |
  | `Metrics/track/smallest_gap_mm` | 10.1 | 11.3 |
- **Evaluation:** 2026-12-28, run by the user with `sim/score_track_game.py`, once with `--errors 1` and once with `--errors 0` (files written 17:59:38 and
  18:00:34). 100 validation tracks, 10 tries each, 20 s per try, seed 0, best action, 1000 environments, `cuda:0`. Source: the console output and
  `score_validation_errors1_model_399.json` and `score_validation_model_399.json` in the run folder. The test tracks have not been used

  | Policy (`model_399.pt`) | Errors | Clean tries | There and back | Trips | Speed (mm/s) | Median smallest gap (mm) | Fastest joint (deg/s) | Tracks with arm hits |
  |---|---|---|---|---|---|---|---|---|
  | EXP-016 | 1 (the new sizes) | 99.8% | 99.8% | 3.17 | 40.3 | 10.7 | 42 | 0 |
  | EXP-016 | 0 | 100% | 100% | 3.49 | 42.2 | 12.0 | 22 | 0 |
- **Results:** with the measured delay it plays 998 of 1000 tries without a touch. In training, touches were 0.6% of tries by iterations 100 to 109, and stayed at 0.2% or less from iteration 150 (means of 10
  iterations, read every 50)
- **Interpretation and limitations:**
  - The two touches (tracks 17 and 22, once each) both came about 0.2 s after the start, when hardly any reading had arrived. Probably an unlucky starting
    position (hypothesis, not looked into)
  - EXP-015 also scored 99.8%, but on smaller errors and at another pace, so the two scores do not show which policy is better
  - The fastest joint reached 42 degrees/s with errors. Arm B's stream test covered only about 23 degrees/s, at speed setting 15
  - One seed. The delay was measured on joint 6 only, and the motor strength, noise and track misplacement are still guesses
- **Follow-up:** test faster moves on arm B, then let the policy move the real arm. For the comparison of D-015: a perfect-arm run at the same pace

### EXP-017: Buzz wire game, arms with errors, ring with a 40 mm hole
- **Status:** evaluated (validation tracks, simulation)
- **Dates:** started 2026-12-28 18:34:20 −05:00 (run-folder name); last event written 18:41:12 (file time)
- **Objective:** how do touches change when the ring gets smaller? Compare with EXP-016 (50 mm)
- **Code revision:** isaac-sim-rl `c9639ba`, committed 12 s before the first start; Isaac Lab `release/3.0.0` at `0e073af84d22439a71dcbb5078d37e354673c058`
- **Task / environment:** `MyCobot-Buzz-Wire-Errors`, 4096 environments, 600 training tracks, Newton MJWarp, `cuda:0`, no viewer
- **Config:** as in EXP-016, except `commands.track.ring_hole_mm`. A smaller ring also starts closer to the centre and counts `off_centre` compared with
  its own hole (training_protocol.md section 3). Dumped config: `params/` in each run folder; hole, `decimation: 6` and error size 1.0 were confirmed there
- **Command:** given by the agent as a PowerShell loop over 40, 30, 20 and 10, and run by the user from `C:\dev\IsaacLab`; not pasted back:
  `uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Buzz-Wire-Errors --num_envs 4096 --max_iterations 400 --seed 42 --run_name "ring${hole}mm" env.commands.track.ring_hole_mm=$hole`
- **Seed(s):** 42. **Packages:** as in EXP-016 (same day)
- **Duration:** 400 of 400 iterations, 403 s between the first and last logged iterations
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-28_18-34-20_ring40mm`
- **Checkpoint location:** `model_*.pt` in the run folder, the last is `model_399.pt`
- **Evaluation:** 99.9% clean tries on arms with errors, 100% on perfect arms, with the 40 mm ring. 2026-12-28, run by the user with
  `sim/score_track_game.py`: 100 validation tracks, 10 tries each, 20 s per try, seed 0, best action (files written 19:28 to 19:34; console output not
  pasted). Source: the `score_validation_*.json` files in the run folders. The test tracks have not been used. All sizes together, arms with errors:

  | Policy | Learned with | Played with | Clean tries | Trips | Speed (mm/s) | Median smallest gap (mm) | Fastest joint (deg/s) |
  |---|---|---|---|---|---|---|---|
  | EXP-016 | 50 mm | 50 mm | 99.8% | 3.17 | 40.3 | 10.7 | 42 |
  | EXP-016 | 50 mm | 40 mm | 95.9% | 3.07 | 40.3 | 6.3 | 41 |
  | EXP-016 | 50 mm | 30 mm | 70.6% | 2.31 | 40.1 | 2.7 | 41 |
  | EXP-016 | 50 mm | 20 mm | 13.2% | 0.49 | 40.3 | 0.8 | 40 |
  | EXP-017 | 40 mm | 40 mm | 99.9% | 3.17 | 40.1 | 9.0 | 42 |
  | EXP-018 | 30 mm | 30 mm | 94.0% | 3.13 | 40.9 | 4.0 | 43 |
  | EXP-019 | 20 mm | 20 mm | 87.0% | 2.67 | 38.0 | 1.8 | 42 |
  | EXP-020 | 10 mm | 10 mm | 0.0% | 0.00 | 62.0 | none | 42 |

  No track had an arm hit in any of these
- **Results:** it learned the game as well as with the 50 mm ring: 0.1% of tries ending in a touch (training tracks)
- **Failures / anomalies:** none
- **Training metrics of all four sizes** (TensorBoard events; training tracks, with exploration noise; mean of iterations 350 to 399):

  | Run | Hole | `Train/mean_reward` | `Metrics/track/trips` | `Episode_Termination/touch` | `Metrics/track/smallest_gap_mm` |
  |---|---|---|---|---|---|
  | EXP-016 | 50 mm | 36.35 | 3.65 | 0.0011 | 11.3 |
  | EXP-017 | 40 mm | 36.98 | 3.65 | 0.0012 | 8.6 |
  | EXP-018 | 30 mm | 24.90 | 3.56 | 0.0822 | 2.6 |
  | EXP-019 | 20 mm | 24.46 | 2.92 | 0.2502 | 1.0 |
  | EXP-020 | 10 mm | -4.89 | 0.02 | 1.0000 | -1.6 |
- **Interpretation and limitations:**
  - Training numbers only, one seed each. The policies for 30 and 20 mm still tried out larger random movements (`Policy/mean_std` 0.17 and 0.19, against
    0.05 and 0.06 for 50 and 40 mm), so without that noise they may touch less than these numbers say
  - 400 iterations were not enough for 30 and 20 mm. Differences between sizes are partly differences in how far the learning had got
  - Practising with a small ring made the arm more precise: with a 30 mm ring 94.0% against 70.6% for the 50 mm policy, with 20 mm 87.0% against 13.2%
- **The policies for 30 and 20 mm shake (test by the agent, 2026-12-28; no physics: joints placed exactly where the motors aim; 1000 tries of 8 s on the
  validation tracks; scratch script).** They change direction from one decision to the next. Joints that stay behind hide most of it, which is why they
  score worse on perfect arms:

  | Policy | Orders that turn back, perfect arms | Orders that turn back, arms with errors | Clean on perfect arms |
  |---|---|---|---|
  | 50 mm (EXP-016) | 13.0% | 3.3% | 100% |
  | 40 mm (EXP-017) | 2.3% | 3.3% | 100% |
  | 30 mm (EXP-018) | 63.6% | 17.7% | 78.8% |
  | 20 mm (EXP-019) | 69.5% | 26.5% | 0.0% |

  - With only the staying behind switched on, the 20 mm policy was clean in 100% of tries; with no errors in 0%
  - In the same test, with errors, the 20 mm policy played a 30 mm ring with 99.9% clean tries, the 40 mm policy with 97.6% and the 30 mm policy with 96.6%
  - The staying behind was measured on joint 6 moving and joints 1 to 3 at rest only. A real joint with less of it could start to shake
- **Follow-up:** make the policy unable to rely on the staying behind (some arms with little or none) and make shaking cost more, then train the small
  sizes again, for longer

### EXP-018: Buzz wire game, arms with errors, ring with a 30 mm hole
- **Status:** evaluated (validation tracks, simulation)
- **Dates:** started 2026-12-28 18:41:17 −05:00 (run-folder name); last event written 18:50:16 (file time)
- **Objective:** as EXP-017, with a 30 mm hole
- **Code revision:** isaac-sim-rl `c9639ba`; Isaac Lab as in EXP-017
- **Config:** as EXP-017, with `env.commands.track.ring_hole_mm=30`
- **Command:** the same loop as EXP-017, with `$hole` = 30
- **Seed(s):** 42
- **Training metrics, interpretation and follow-up:** in the EXP-017 entry, for all four sizes together
- **Duration:** 400 of 400 iterations, 530 s between the first and last logged iterations
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-28_18-41-17_ring30mm`
- **Checkpoint location:** `model_*.pt` in the run folder, the last is `model_399.pt`
- **Evaluation:** 94.0% clean tries on arms with errors, 74.0% on perfect arms, with the 30 mm ring. Conditions and the full table: EXP-017 entry
- **Results:** it learned the game, less safely: 8.2% of tries ending in a touch, and still falling at the end (training tracks)
- **Failures / anomalies:** none; it was still improving: 15% of tries ended in a touch around iteration 300, and 6.6% at 390 to 399

### EXP-019: Buzz wire game, arms with errors, ring with a 20 mm hole
- **Status:** evaluated (validation tracks, simulation)
- **Dates:** started 2026-12-28 18:50:31 −05:00 (run-folder name); last event written 19:03:33 (file time)
- **Objective:** as EXP-017, with a 20 mm hole
- **Code revision:** isaac-sim-rl `c9639ba`; Isaac Lab as in EXP-017
- **Config:** as EXP-017, with `env.commands.track.ring_hole_mm=20`
- **Command:** the same loop as EXP-017, with `$hole` = 20
- **Seed(s):** 42
- **Training metrics, interpretation and follow-up:** in the EXP-017 entry, for all four sizes together
- **Duration:** 400 of 400 iterations, 762 s between the first and last logged iterations
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-28_18-50-31_ring20mm`
- **Checkpoint location:** `model_*.pt` in the run folder, the last is `model_399.pt`
- **Evaluation:** 87.0% clean tries on arms with errors, 0.0% on perfect arms, with the 20 mm ring. Conditions and the full table: EXP-017 entry
- **Results:** it learned the game partly: 25.0% of tries ending in a touch, still falling slowly at the end (training tracks)
- **Failures / anomalies:** none; it was still improving slowly: 28% around iteration 300, and 24% at 390 to 399

### EXP-020: Buzz wire game, arms with errors, ring with a 10 mm hole
- **Status:** evaluated (validation tracks, simulation)
- **Dates:** started 2026-12-28 19:03:39 −05:00 (run-folder name); last event written 19:14:08 (file time)
- **Objective:** as EXP-017, with a 10 mm hole
- **Code revision:** isaac-sim-rl `c9639ba`; Isaac Lab as in EXP-017
- **Config:** as EXP-017, with `env.commands.track.ring_hole_mm=10`
- **Command:** the same loop as EXP-017, with `$hole` = 10
- **Seed(s):** 42
- **Training metrics, interpretation and follow-up:** in the EXP-017 entry, for all four sizes together
- **Duration:** 400 of 400 iterations, 620 s between the first and last logged iterations
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-28_19-03-39_ring10mm`
- **Checkpoint location:** `model_*.pt` in the run folder, the last is `model_399.pt`
- **Evaluation:** 0.0% clean tries on arms with errors, 0.0% on perfect arms, with the 10 mm ring. Conditions and the full table: EXP-017 entry
- **Results:** it did not learn the game: every try ended in a touch, from the first iteration to the last (training tracks)
- **Failures / anomalies:** it never got past the start. About 72% of tries begin with a touch (4000 starts without physics, training_protocol.md section 3), and a beginner's random movements end the others at once, so it hardly ever saw a try go well (hypothesis)

### EXP-021: Buzz wire game, 30 mm hole again, with tight arms and expensive shaking
- **Status:** evaluated (validation tracks, simulation)
- **Dates:** started 2026-12-28 20:38:21 −05:00 (run-folder name); last event written 20:56:48 (file time)
- **Objective:** does the changed training (D-017) give a policy for the 30 mm ring that does not shake? Compare with EXP-018
- **Code revision:** isaac-sim-rl `476504a`, committed 20:16:58; Isaac Lab `release/3.0.0` at `0e073af84d22439a71dcbb5078d37e354673c058`
- **Task / environment:** `MyCobot-Buzz-Wire-Errors`, 4096 environments, 600 training tracks, Newton MJWarp, `cuda:0`, no viewer
- **Config:** as EXP-018, with the two changes of D-017 (`tight_arms: 0.25`; `jerky` from -0.01 to -0.2 between iterations 150 and 300) and 1000 iterations
  instead of 400. All confirmed in the dumped config, `params/` in the run folder
- **Command:** given by the agent as a PowerShell loop over 30 and 20, and run by the user from `C:\dev\IsaacLab`; not pasted back:
  `uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Buzz-Wire-Errors --num_envs 4096 --max_iterations 1000 --seed 42 --run_name "ring${hole}mm_smooth" env.commands.track.ring_hole_mm=$hole`
- **Seed(s):** 42. **Packages:** as in EXP-016 (same day)
- **Duration:** 1000 of 1000 iterations, 1099 s between the first and last logged iterations
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-28_20-38-21_ring30mm_smooth`
- **Checkpoint location:** `model_*.pt` in the run folder, the last is `model_999.pt`
- **Evaluation:** 95.6% clean tries on arms with errors, 98.0% on perfect arms, with the 30 mm ring. 2026-12-28, run by the user with
  `sim/score_track_game.py` at `476504a`: 100 validation tracks, 10 tries each, 20 s per try, seed 0, best action (files written 21:28 to 21:30; console
  output not pasted). Source: the `score_validation_*model_999.json` files in the run folders. The test tracks have not been used. With EXP-022:

  | Policy | Played with | Arms | Clean tries | Trips | Speed (mm/s) | Median smallest gap (mm) | Fastest joint (deg/s) | Shaky |
  |---|---|---|---|---|---|---|---|---|
  | EXP-021 (30 mm) | 30 mm | with errors | 95.6% | 3.03 | 40.1 | 4.5 | 43 | 1.0% |
  | EXP-021 (30 mm) | 30 mm | perfect | 98.0% | 3.34 | 41.0 | 7.2 | 15 | 0.8% |
  | EXP-022 (20 mm) | 20 mm | with errors | 84.0% | 2.72 | 39.1 | 1.8 | 42 | 3.5% |
  | EXP-022 (20 mm) | 20 mm | perfect | 100% | 3.36 | 40.6 | 5.0 | 11 | 2.2% |
  | EXP-022 (20 mm) | 30 mm | with errors | **100%** | 3.08 | 39.0 | 6.3 | 43 | 3.4% |
  | EXP-022 (20 mm) | 40 mm | with errors | **100%** | 3.1 | 39 | 10.9 | 43 | 3.4% |

  The last row was run later the same evening; its numbers come from the console output that the user pasted. No track had an arm hit in any of these. In the same exam the older policies had 94.0% and 74.0% (EXP-018), and 87.0% and 0.0% (EXP-019)
- **Results:** it learned the game: 1.6% of tries ending in a touch at the end, and the space left during a try grew (training tracks)
- **Failures / anomalies:** none
- **Training metrics, with EXP-022 and the runs they repeat** (TensorBoard events; training tracks, with exploration noise):

  | Run | Hole | Iterations | `Train/mean_reward` | `Metrics/track/trips` | `Episode_Termination/touch` | `Metrics/track/smallest_gap_mm` | `Policy/mean_std` |
  |---|---|---|---|---|---|---|---|
  | EXP-018 | 30 mm | 350 to 399 | 24.90 | 3.56 | 0.0822 | 2.6 | 0.17 |
  | EXP-021 | 30 mm | 350 to 399 | 35.01 | 3.63 | 0.0207 | 4.5 | 0.05 |
  | EXP-021 | 30 mm | 950 to 999 | 36.82 | 3.59 | 0.0162 | 5.0 | 0.04 |
  | EXP-019 | 20 mm | 350 to 399 | 24.46 | 2.92 | 0.2502 | 1.0 | 0.19 |
  | EXP-022 | 20 mm | 350 to 399 | 26.10 | 3.14 | 0.2275 | 1.2 | 0.09 |
  | EXP-022 | 20 mm | 500 to 549 | 27.19 | 3.14 | 0.2147 | 1.2 | 0.09 |
  | EXP-022 | 20 mm | 950 to 999 | 27.69 | 3.06 | 0.2136 | 1.2 | 0.09 |

  The rewards of the old and new runs are not directly comparable, because the weight of `jerky` changed
- **Test without physics (the agent, 2026-12-28; not an evaluation).** Joints placed exactly where the motors aim; 1000 tries of 8 s on the validation tracks;
  scratch script. "Shaky" is the share of joint orders that turn back at the next decision. The old policies are from the same kind of test:

  | Policy | Ring played with | Clean, perfect arm | Clean, all errors | Clean, all errors but tight, delay 1 / 2 / 3 | Shaky, perfect arm | Shaky, all errors |
  |---|---|---|---|---|---|---|
  | EXP-018 (30 mm, old) | 30 mm | 78.8% | 96.6% | 96.4 / 71.5 / 93.7% | 63.6% | 17.7% |
  | EXP-021 (30 mm, new) | 30 mm | 98.0% | 96.0% | 97.2 / 97.7 / 97.7% | 0.7% | 1.1% |
  | EXP-019 (20 mm, old) | 20 mm | 0.0% | 88.2% | 81.9 / 0.1 / 38.6% | 69.5% | 26.5% |
  | EXP-022 (20 mm, new) | 20 mm | 100% | 85.4% | 95.3 / 95.0 / 94.9% | 1.1% | 2.7% |
  | EXP-021 (30 mm, new) | 20 mm | 89.0% | 50.0% | not tested | 0.7% | 1.0% |
  | EXP-022 (20 mm, new) | 30 mm | 100% | 99.9% | not tested | 1.1% | 2.7% |
  | EXP-017 (40 mm) | 30 mm | 99.9% | 97.5% | not tested | 2.3% | 3.3% |
- **Interpretation and limitations:**
  - The changes of D-017 did what they were made for: neither policy shakes, and neither depends on joints that stay behind
  - They were made together, with more iterations, on one seed each, so this does not show which of them did it
  - **Practising with a smaller ring than the one played with helped:** with a 30 mm ring and errors, the 20 mm policy played 1000 of 1000 tries clean, the 30 mm
    policy 956. One seed each. No touch in 1000 tries still allows a true share of up to about 0.3% (95% confidence)
  - With errors, each new policy scores about the same as the old one with its own ring (95.6 against 94.0%, 84.0 against 87.0%). The gain is on perfect arms, where
    nothing hides the shaking
  - All 20 touches of the 30 mm policy on a perfect arm came within the first half second, so it sometimes starts badly. Not looked into yet
- **Follow-up:** the 20 mm policy (EXP-022) is the best candidate for the real arm, with a 40 or 30 mm ring. Its first run on the arm is in the air, with
  `hardware/mycobot/play_policy.py` (D-018)

### EXP-022: Buzz wire game, 20 mm hole again, with tight arms and expensive shaking
- **Status:** evaluated (validation tracks, simulation)
- **Dates:** started 2026-12-28 20:56:53 −05:00 (run-folder name); last event written 21:15:21 (file time)
- **Objective:** as EXP-021, with a 20 mm hole. Compare with EXP-019
- **Code revision:** isaac-sim-rl `476504a`; Isaac Lab as in EXP-021
- **Config:** as EXP-021, with `env.commands.track.ring_hole_mm=20`
- **Command:** the same loop as EXP-021, with `$hole` = 20
- **Seed(s):** 42
- **Training metrics, test without physics and follow-up:** in the EXP-021 entry, for both sizes together
- **Duration:** 1000 of 1000 iterations, 1100 s between the first and last logged iterations
- **Run folder:** `C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-28_20-56-53_ring20mm_smooth`
- **Checkpoint location:** `model_*.pt` in the run folder, the last is `model_999.pt`
- **Evaluation:** 84.0% clean tries on arms with errors, 100% on perfect arms, with the 20 mm ring; 100% on arms with errors with a 30 mm and with a 40 mm ring. Conditions and
  the full table: EXP-021 entry
- **Results:** it learned to play without shaking, but 21.4% of tries still ended in a touch at the end (training tracks)
- **Failures / anomalies:** none. The share of tries ending in a touch stayed level from about iteration 500 (21.5%) to the end (21.4%)
- **Interpretation and limitations:** what limits the 20 mm ring now is the arm's errors, not the policy's skill (test without physics, 1000 tries of 8 s):
  - perfect arm 100% clean; only the delay 100%; all errors 85.4%
  - all errors but one: without the delay 90.2%, without the reading offset 94.8%, with the track exactly in its place 95.9%, without staying behind about 95%
  - with all errors, 4.0% of tries begin with a touch, and 8.0% have touched within half a second
  - The reading offset and the track's misplacement are guesses. The policy cannot see either, so longer training is not expected to help (hypothesis)
- **Follow-up:** measure those two errors on arm B before spending more training on rings of 20 mm or less

### EXP-023: First run of a policy on the real arm, in the air
- **Status:** evaluated (real arm, without a ring and a track; one try of two trips)
- **Dates:** 2026-12-28; the readings were saved at 22:52:19 (file name)
- **Objective:** can the policy of EXP-022 move arm B along the track as it does in simulation?
- **Code revision:** isaac-sim-rl `476504a`, dirty: yes (`play_policy.py`, `policy_brain.py` and `pack_policy.py` were not committed yet); Isaac Lab was not used for the run
- **Task / environment:** arm B on its mount, nothing on the end plate, no track on the table. The track is the design in `sim/buzz_track.py`, 385 mm, which the policy did not practise on
- **Config:** `play_policy.py full`: 20 decisions and orders a second, speed setting 35, refresh mode on
- **Command:** `C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\play_policy.py full`, from the main folder, run by the user
- **Seed(s):** n/a (the policy makes no random choices when it plays)
- **Duration:** 2 of 2 trips, 332 rounds in 16.6 s
- **Checkpoint location:** `model_999.pt` of EXP-022, packed in `hardware/mycobot/policy_pack.npz` (not in Git)
- **Evaluation:** this run. Readings: `hardware/mycobot/measurements/play_policy_2026-12-28_22-52-19.csv`
- **Results:** from the console, and from a scratch script that read the same file; all by the arm's own joint readings
  - It reached the left end and came back, at 38 mm a second on average, and never stopped by itself. 0 of 753 questions got no answer in time
  - The ring's middle would have been 1.3 mm from the track's middle (median), 3.6 mm at worst, which was at the very start
  - Least space left for a ring with a hole of 40 / 30 / 20 mm: 11.0 / 7.2 / 3.1 mm
  - Shaky: 0.8% of the steps turned back. Fastest joint: joint 6, at 53 degrees a second; joints 1 to 5 stayed below about 25
- **Failures / anomalies:** an earlier start the same evening stopped while the arm was unfolding, before the policy played (error information 19, PROJECT_STATUS.md section 11).
  The user went straight to full speed: no saved run at a quarter or half speed exists
- **Interpretation and limitations:**
  - The policy handles the real arm's delay and its joints that stop short, on this one track, in this one try
  - It is **not** proof that a real ring would not touch. The arm's readings do not show errors in the arm's own measurements, bending, or a track that is not exactly in its
    place. The firmware and our model already disagree by about 10 mm about the end plate's height when upright
  - There was no ring and stick, so no extra weight
- **Follow-up:** measure the end plate's height with a ruler; run the tracks to be printed in the air; then a real ring on a real track

### EXP-024: The Extra hard track on the real arm, in the air
- **Status:** evaluated (real arm, without a ring and a track; one try of two trips)
- **Dates:** 2026-12-29; the readings were saved at 00:16:10 (file name)
- **Objective:** can arm B follow the hardest track that the program allows at the moment, before it is printed (D-019)?
- **Code revision:** isaac-sim-rl `476504a`, dirty: yes (`play_policy.py`, `policy_brain.py`, `pack_policy.py` and `show_tracks.py` were not committed yet); Isaac Lab `0e073af84`, only to pack the policy
- **Task / environment:** arm B on its mount, nothing on the end plate, no track on the table. The track is Extra hard from `sim/show_tracks.py`, 425 mm
- **Config:** as in EXP-023: 20 decisions and orders a second, speed setting 35, refresh mode on
- **Command:** two, run by the user:
  - from `C:\dev\IsaacLab`: `uv run --locked python "<this repo>\sim\pack_policy.py" C:\dev\IsaacLab\logs\rsl_rl\mycobot_buzz_wire\2026-12-28_20-56-53_ring20mm_smooth\model_999.pt --show extra-hard`
  - from the main folder: `C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\play_policy.py full`
- **Seed(s):** n/a (the policy makes no random choices when it plays)
- **Duration:** 2 of 2 trips, 390 rounds in 19.4 s
- **Checkpoint location:** `model_999.pt` of EXP-022, packed in `hardware/mycobot/policy_pack.npz` (not in Git)
- **Evaluation:** this run. Readings: `hardware/mycobot/measurements/play_policy_2026-12-29_00-16-10.csv`
- **Results:** from the console, repeated with a scratch script from the same file; all by the arm's own joint readings
  - It reached the left end and came back, at 36 mm a second on average, and never stopped by itself. 0 of 956 questions got no answer in time. The user: "it did well"
  - The ring's middle would have been 1.8 mm from the track's middle (median), 5.6 mm at worst
  - Least space left for a ring with a hole of 40 / 30 mm: 3.8 / 0.5 mm. A 20 mm ring would have touched
  - The tight places are near the two ends. Least space for a 40 mm ring: 3.8 mm about 40 mm from the left end, just after turning round, and 5.8 mm in the first 100 mm of the first trip. Between
    100 and 350 mm along the track it was at least 11.3 mm
  - Shaky: 1.1% of the steps turned back. Fastest joint: joint 6, at 56 degrees a second; joints 1 to 5 stayed below 30
  - The rehearsal with the pretend arm (agent, 2026-12-28) had given 1.6 mm (median), 4.5 mm at worst and 6.2 mm of space for a 40 mm ring, so the real arm did a little worse
- **Failures / anomalies:** none. The arm was folded at the start (joint 4 at -136.7 degrees), and unfolding joint 4 first worked (PROJECT_STATUS.md section 11)
- **Interpretation and limitations:** as in EXP-023: no real ring or track, no extra weight, and the arm's own errors and bending do not show. With 3.8 mm to spare, an error of a few
  millimetres in the place of the track or the ring could cause a touch here, so start with Easy. A 30 mm ring is probably too small for this track on the real arm
- **Follow-up:** the same as for EXP-023. Easy, Medium and Hard have not run on the real arm

### EXP-025: First real games on the printed Hard track, with the ring about 45 degrees off
- **Status:** evaluated (real arm, real ring, real track)
- **Dates:** 2026-12-30; six recordings saved between 02:43:46 and 02:52:01 (file names)
- **Objective:** can the policy play the real game?
- **Code revision:** isaac-sim-rl `96cf1e8`, dirty: yes (`play_policy.py` with the new `--stay`, `pretend_arm.py`, `mount_reach_test.py`)
- **Task / environment:** arm B on its mount, printed legs and Hard rod (368 mm), ring with a 30 mm hole (the user, earlier that night), copper tape on both, touch counter on an Arduino Mega (`buzz_wire.ino`, buzzer at 1000 Hz)
- **Config:** as in EXP-023: 20 decisions and orders a second, speed setting 35, refresh mode on
- **Command:** run by the user from the main folder: `C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\play_policy.py full --stay`. The policy was packed with `sim/pack_policy.py ... --show hard`
- **Seed(s):** n/a
- **Duration:** six laps of two trips, 15.9 s each
- **Checkpoint location:** `model_999.pt` of EXP-022, packed in `hardware/mycobot/policy_pack.npz` (not in Git)
- **Evaluation:** the touch counter, and the readings in `play_policy_2026-12-30_02-43-46.csv`, `02-44-44`, `02-50-27`, `02-51-02`, `02-51-27` and `02-52-01`
- **Results:**
  - Touch counter, pasted by the user: **6 touches / 1328 ms, 5 / 1020, 7 / 1164 and 4 / 1060**. On average 5.5 touches and 1143 ms. There are four counts for six laps, and which lap each belongs to was not noted
  - By the arm's own readings the ring's middle was 1.1 to 1.2 mm from the track's middle (median), 3.5 to 6.3 mm at worst, and a ring standing straight would have kept at least 5.8 mm
  - A video of one lap has the buzzer at 1.2, 5.7, 6.5 and 8.0 s after the start: all on the way to the left end
- **Failures / anomalies:** the ring was turned about 45 degrees about its own stick, compared with the simulation. Measured by fitting the camera to three video frames (the rod within 2 px of
  the model on average): best at -50, -40 and -40 degrees, tested in steps of 10; at 0 degrees the misfit was about five times larger. Calculated with a ring turned by 45 degrees, the tight places
  on the way left are at about 1.5, 6 to 7 and 8 to 8.5 s, where the buzzer sounded
- **Before these laps:** one practice lap without the ring at a quarter of the speed (`02-09-53`, 62.3 s, 1.3 mm median, 4.1 mm at worst). Then a lap at full speed (`02-11-47`, 16 s; whether the ring was on is not
  recorded). The rod was first in the posts turned over, with its ends swapped; the user corrected that. A lap at full speed (`02-18-01`) was stopped after 3 s of play
- **Interpretation and limitations:** the policy followed the track well; the touches came from how the ring sat. Why the end plate is 45 degrees off is not known (joint 6's zero, or the plate's place on the motor)
- **Follow-up:** EXP-026

### EXP-026: The printed Hard track again, with joint 6 corrected by 45 degrees
- **Status:** evaluated (real arm, real ring, real track; seven laps)
- **Dates:** 2026-12-30; recordings saved at 02:56:49, 02:57:54, 03:16:58, 03:17:17, 03:17:38, 03:17:57 and 03:18:16 (file names)
- **Objective:** does the correction remove the touches of EXP-025?
- **Code revision:** as in EXP-025, plus `turned()` and `RING_TURN_DEG = 45` in `play_policy.py` (not committed at the time; both are in `915547e`)
- **Command:** as in EXP-025
- **Checkpoint location:** as in EXP-025
- **Task / environment, config:** as in EXP-025. The ring and the rod were not refitted. In a check with 1885 recorded readings the policy saw and decided the same as before; only the real joint 6 turns 45 degrees further
- **Seed(s):** n/a
- **Duration:** seven laps of two trips, 15.7 to 15.8 s each
- **Evaluation:** the user's ears, the sound of the video, and the readings in the seven `play_policy_2026-12-30_*.csv` files with the times above
- **Results:**
  - The user: **"No beeps!"**, and later "i must have played hard like 10 times. no beeps!" (seven laps are recorded). The sound of the video (19.8 s, one whole lap) has no buzz: the buzzer's tones, clear in EXP-025's video, never stand out
  - The video shows the ring standing straight across the rod
  - By the arm's own readings: 1.2 mm from the middle (median), 5.6 to 6.5 mm at worst. A 30 mm ring kept at least 5.6 mm, a 40 mm ring 10.5 mm
- **Failures / anomalies:** none seen
- **Interpretation and limitations:** the touches went from 4 to 7 a lap to none heard in seven laps, with the same policy, ring and track, and only the ring's turn changed. Only one lap was filmed, and the
  counter's own output was not pasted. After EXP-027 the buzzer beeped when ring and rod were joined by hand, so the ring's side of the circuit worked; the Hard rod's own connection was not tested again, but it had beeped in EXP-025 and was not refitted
- **Follow-up:** EXP-027

### EXP-027: The printed Extra hard track, with joint 6 corrected
- **Status:** evaluated (real arm, real ring, real track; seven laps)
- **Dates:** 2026-12-30; recordings saved at 03:41:17, 03:41:51, 03:42:16, 03:43:31, 03:43:54, 03:44:18 and 03:44:42 (file names). The first lap was played before 03:35 and saved later
- **Objective:** can the policy play the hardest track it has been tried on so far, with the 30 mm ring?
- **Code revision:** as in EXP-026
- **Task / environment:** as in EXP-026, with the printed Extra hard rod (425 mm), taped by the user, instead of Hard
- **Config:** as in EXP-023: 20 decisions and orders a second, speed setting 35, refresh mode on
- **Command:** given to the user: `sim/pack_policy.py ... --show extra-hard` (as in EXP-024), then `C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\play_policy.py full`
- **Seed(s):** n/a
- **Duration:** seven laps of two trips, 389 rounds in 19.4 s each
- **Checkpoint location:** `model_999.pt` of EXP-022, packed in `hardware/mycobot/policy_pack.npz` (not in Git)
- **Evaluation:** the user's ears, the sound of the video, a test of the buzzer by hand, and the readings in the seven `play_policy_2026-12-30_*.csv` files with the times above
- **Results:**
  - The user: **"No beeps let's go!"** after the first lap, and "not one beep!" after all of them. The sound of the video (23.0 s, one whole lap) has no buzz
  - By the arm's own readings: 1.8 to 1.9 mm from the middle (median), 4.8 to 6.3 mm at worst. Least space for a 30 mm ring 0.3 to 1.0 mm, each time about 385 mm along the track, just after
    turning round at the left end; for a 40 mm ring 3.7 to 4.3 mm
  - After the first lap the user joined the ring and the rod by hand with something metal: **it beeped**. So the silence was a clean lap and not a loose wire
- **Failures / anomalies:** none seen
- **Interpretation and limitations:** better than expected: in the air (EXP-024) a 30 mm ring would have had only 0.5 mm to spare by the arm's readings, and here it was
  as little as 0.3 mm. So the real errors at that place were too small, or in a lucky direction, to cause a touch. The counter's own output was not pasted
- **Follow-up:** Brutal, where a full-speed rehearsal with the pretend arm had even a 40 mm ring touching

### EXP-028: The printed Brutal track, from the planned start pose
- **Status:** evaluated (real arm, real ring, real track; three laps)
- **Dates:** 2026-12-30; recordings saved at 04:11:08, 04:11:41 and 04:12:11 (file names)
- **Objective:** can the policy play the hardest of the five tracks?
- **Code revision:** isaac-sim-rl `96cf1e8`, dirty: yes (`play_policy.py` with the joint 6 correction and a `--stay` that goes straight to the start)
- **Task / environment:** as in EXP-027, with the printed Brutal rod (406 mm)
- **Config:** as in EXP-023: 20 decisions and orders a second, speed setting 35, refresh mode on
- **Command:** given to the user with "half"; the recordings show full speed: `C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\play_policy.py full --stay`, after `sim/pack_policy.py ... --show brutal`
- **Seed(s):** n/a
- **Duration:** three laps of two trips, 17.6 to 17.7 s each
- **Checkpoint location:** `model_999.pt` of EXP-022, packed in `hardware/mycobot/policy_pack.npz` (not in Git)
- **Evaluation:** the touch counter, the sound of a video (29.8 s), and the readings in `play_policy_2026-12-30_04-11-08.csv`, `04-11-41` and `04-12-11`
- **Results:**
  - Touch counter, pasted by the user for one lap: touch 1 lasted **1650 ms**; touches 2 to 6 lasted 62, 131, 46, 2481 and 61 ms, total 4431 ms. The user: it happened in all three laps, first a big touch, then about five while moving back to the start
  - In the video the buzzer sounds for 1.5 s near the start of the lap, and then not until the lap is over and the arm moves back. So the lap itself had one touch
  - By the arm's own readings the least space for a 30 mm ring was 0.8, -1.7 and -1.7 mm, about 1.8 to 2.5 s after the start, 87 to 122 mm along. On the way back it was at least 6.5 mm
- **Failures / anomalies:** two causes, neither of them the steering along the track
  - The planned start pose. The ring can be at the start with the arm bent in different ways; the policy soon bends it another way (joint 4 by about 80 degrees), and the ring touches the rod meanwhile
  - An error of the agent in `play_policy.py`: its rule for moving back with the rod in was too loose, so the arm swung back to the planned pose by up to 84 degrees
- **Interpretation and limitations:** the rehearsal with the pretend arm had predicted the first touch, at the same place. Only one lap was counted
- **Follow-up:** EXP-029

### EXP-029: Brutal, starting in the pose in which a lap ends
- **Status:** evaluated (real arm, real ring, real track; eight laps)
- **Dates:** 2026-12-30; recordings saved at 04:22:33, 04:23:43, 04:24:07, 04:24:27, 04:24:47, 04:25:07, 04:25:27 and 04:25:47 (file names)
- **Objective:** does a better start pose remove the touch of EXP-028?
- **Code revision:** as in EXP-028, plus `choose_start()` and a stricter rule for moving back in `play_policy.py`. Not committed at the time, but the same file as in `915547e`: it was last changed at 04:15, before these laps
- **Task / environment:** as in EXP-028
- **Config:** as in EXP-028. New: the program first plays two laps in its own sums, and begins in the pose in which a lap ends if the planned pose leaves a 30 mm ring less than 4 mm
- **Command:** `C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\play_policy.py full --stay`
- **Seed(s):** n/a
- **Duration:** eight laps of two trips, 18.2 to 18.3 s each
- **Checkpoint location:** as in EXP-028
- **Evaluation:** the user's ears, and the readings in the eight `play_policy_2026-12-30_*.csv` files with the times above
- **Results:**
  - The user: **"NO TOUCHES!"** after the first lap, and "i did it more times no beeps!" after the others
  - By the arm's own readings: 1.5 to 1.6 mm from the middle (median), 5.9 to 9.1 mm at worst. In laps 2 to 8 the tightest moment was the very start, with 1.8 to 2.4 mm for a 30 mm ring; in lap 1 it was 4.5 mm,
    1.7 s after the start. On the way back it was at least 5.8 mm
- **Failures / anomalies:** none seen
- **Interpretation and limitations:** the same policy, ring and rod; only the start pose changed. No video, and the counter's own output was not pasted. Whether the buzzer was tested by hand before it was not reported
- **Follow-up:** the small move back between laps leaves the ring about 9 mm off the middle at the start, so it could be better; `choose_start()` also picks another start for Extra hard, which has only been rehearsed with the pretend arm

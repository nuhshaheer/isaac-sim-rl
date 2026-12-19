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

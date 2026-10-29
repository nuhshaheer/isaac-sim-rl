# Training and Evaluation Protocol

**Status (2026-10-29): no training pipeline exists yet.** Nothing here has been run on this machine.
Each section is labeled **Planned** (the intended procedure, from Isaac Lab documentation or standard practice) or
**Verified** (run and recorded). When a step is exercised, replace the plan with what actually worked, and cite the
experiment ID.

## 1. Current pipeline

| Component | Status |
|---|---|
| Simulator / Isaac Lab install | Planned (see [environment_setup.md](environment_setup.md)) |
| Task / environment | Planned (stock locomotion task not chosen) |
| Training entry point | Planned |
| Evaluation entry point | Planned |
| Project code in this repo | None |

## 2. Entry points (Planned, from Isaac Lab 3.0.0 docs, untested here)

Run from the Isaac Lab checkout (`C:\dev\IsaacLab`, per D-006):

```powershell
# train
uv run isaaclab train --rl_library rsl_rl --task <TASK_ID> physics=newton_mjwarp
# play / visualize a trained policy
uv run isaaclab play --rl_library rsl_rl --task <TASK_ID> --viz newton_gl
```

- `physics=` selects the backend preset. The documented values are `newton_mjwarp`, `ovphysx` (needs `--extra ovphysx`)
  and `isaacsim_physx` (needs `--extra isaacsim`).
- **Still to be confirmed with `uv run isaaclab train --help`:** the flags for the number of environments, the
  iteration limit, the seed, headless mode, video recording, resume and checkpoint selection. In Isaac Lab 2.x these
  were `--num_envs`, `--max_iterations`, `--seed`, `--headless`, `--video`, `--resume`, `--load_run` and
  `--checkpoint`; 3.0 may differ. That list is from memory of 2.x, not verified. Record the confirmed flags here.

## 3. Task, observation and action spaces (Planned)

The task is not chosen. When it is, copy the following from its config file, citing the file path and Isaac Lab revision:

- the task ID and the environment config class
- the observation terms, with dimensions and noise
- the action space, including the type (for example joint-position targets), scale and dimensions

## 4. Rewards and terminations (Planned)

Record every reward term with its weight, and every termination condition, from the task config. When a reward is
changed, record the old and new values here and in the experiment entry.

## 5. Parallel environments and compute budget (Planned)

- The GPU has 8 GB VRAM (verified), below Isaac Sim's 16 GB minimum, so the number of environments must be measured.
  Do not copy it from references that used larger GPUs.
- Procedure:
  1. Start with a small environment count.
  2. Run a few iterations headless, and read the peak VRAM from `nvidia-smi`.
  3. Double the count until VRAM nears the limit or throughput stops improving.
  4. Record a table of environment count, peak VRAM and steps per second here.

## 6. Simulation timestep and control frequency (Planned)

Record the physics `dt`, the control decimation and the resulting policy frequency, from the task config.

## 7. Randomization and domain randomization (Planned)

Record the randomized quantities and their ranges (friction, mass, pushes, initial state) from the task config.
A domain-randomization ablation is a candidate research question, so these values matter.

## 8. Seed management (Planned)

- Every run sets an explicit seed, and the seed is recorded in the experiment entry.
- Do not assume runs are bitwise reproducible (hypothesis: GPU-parallel physics generally is not). Check this once by
  repeating a short run with the same seed.
- **Tentative:** comparisons between conditions in the research experiment use at least 3 seeds per condition, and
  report the mean and spread. Increase the number of seeds if the variance is high.

## 9. Run outputs and naming (Planned)

- Isaac Lab writes each run to a timestamped folder. In 2.x this was
  `logs/<library>/<experiment_name>/<YYYY-MM-DD_HH-MM-SS>[_<run_name>]/`, under the working directory, with the
  checkpoints, TensorBoard events and a `params/` dump of the env and agent configs. This is from 2.x and must be
  verified for 3.0.
- Outputs stay out of Git (D-003) and out of OneDrive (D-006). Each run gets an entry in
  [experiment_log.md](experiment_log.md) containing its run-folder name.

## 10. Training duration and stopping (Planned)

- Always set the iteration limit explicitly, and record both the planned and the completed iterations.
- Training ending is not the same as convergence. Look at the learning curves before calling a run converged, and never
  call a policy successful without an evaluation.
- Runs longer than about 5 minutes need the user's approval (see [CLAUDE.md](../CLAUDE.md)). Run them in the background
  with output written to a log file.

## 11. Checkpoints, save and resume (Planned)

- Record the checkpoint interval and naming (in RSL-RL 2.x, `model_<iteration>.pt` in the run folder; verify for 3.0).
- Verify the resume procedure on a short run before relying on it for a long one, and record the exact command.
- If a policy is exported for deployment (for example JIT or ONNX), record the export command and output path.

## 12. Evaluation protocol (Tentative; finalize before the first real evaluation)

- Evaluation is separate from training metrics. Training-time reward curves are **training metrics**, and are never
  reported as evaluation results.
- The procedure:
  1. Use a fixed checkpoint (record its path).
  2. Use a fixed set of evaluation seeds.
  3. Use deterministic actions (the policy mean).
  4. Run a fixed number of episodes, and record the command conditions (velocity-command ranges).
- Candidate metrics for locomotion: linear and angular velocity-tracking error, the fall or termination rate, the mean
  episode length, and the mean return. Report the mean and spread across seeds.
- Videos are qualitative evidence only.
- The metric definitions and success thresholds are **Open** until the stock task is chosen (TODO P2).

## 13. Logging and visualization (Planned)

- TensorBoard: `tensorboard --logdir <run root>`. Isaac Lab's training libraries write TensorBoard events by default.
- Weights & Biases is optional and undecided. It needs an API key, which must never be committed.

## 14. Smoke tests agents may run without asking

Smoke tests must be headless, use a small number of environments and a small iteration limit, be expected to finish in
about 5 minutes or less, and run while no other GPU job is active (check the JOBS section of
`bash .claude/scripts/audit_project.sh`). Record the exact command and outcome in the session log. If a smoke test
produced a run folder, also record it in the experiment log.

## 15. Reproducibility checklist (for every experiment entry)

- [ ] This repo's commit (and whether the working tree was dirty), plus Isaac Lab's tag or commit
- [ ] The exact command and the directory it was run from
- [ ] The task ID, number of environments, physics backend and seed(s)
- [ ] The config overrides, and the path to the dumped config in the run folder
- [ ] Package versions (from the ENV section of `audit_project.sh`) and the GPU driver
- [ ] The run folder and checkpoint paths, and the iterations completed versus planned
- [ ] Training metrics (labeled as such) and evaluation results (with the evaluation command), kept separate

## 16. Known limitations

- None measured yet. The expected limitations are the VRAM ceiling (section 5) and the sim-to-real gap, which is out of
  scope for Phase 1.

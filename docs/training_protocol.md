# Training and Evaluation Protocol

**Status (2026-12-16): no training pipeline exists yet.** No simulation or training has been run on this machine;
only the real-arm checks in section 17 have. Since 2026-11-17 the
task is reaching with a 6-DOF arm, the user's myCobot 280, instead of legged locomotion (D-008).
Each section is labeled **Planned** (the intended procedure, from Isaac Lab documentation or standard practice) or
**Verified** (run and recorded). When a step is exercised, replace the plan with what actually worked, and cite the
experiment ID.

## 1. Current pipeline

| Component | Status |
|---|---|
| Simulator / Isaac Lab install | Planned (see [environment_setup.md](environment_setup.md)) |
| Task / environment | Planned: a stock Franka reach task first, then a myCobot 280 reach task written in this repo (D-008) |
| Real robot | **Verified (connection and one small move):** arm B, a myCobot 280 M5, reads its state and moved joint 6 over USB with `pymycobot` (2026-12-16, section 17). Larger motion is Blocked until a desk mount exists. Arm A has a failed joint 3 servo |
| Training entry point | Planned |
| Evaluation entry point | Planned |
| Project code in this repo | Real-arm helper scripts only: `hardware/mycobot/read_arm_state.py` (read-only) and `hardware/mycobot/nudge_j6.py` (joint 6 first-motion test). No RL code |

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
- **Confirmed flags (Verified 2026-12-18, EXP-001):** from
  `uv run --locked isaaclab train --rl_library rsl_rl --help` at `release/3.0.0` `0e073af84`. The first four were
  used in EXP-001.
  - `--num_envs`, `--max_iterations`, `--seed`, `--task`
  - `--run_name` (a suffix to the timestamped run folder) and `--experiment_name`
  - `--checkpoint`: a path, `latest` or `best`, or a W&B run
  - `--logger` (`tensorboard`, `neptune`, `wandb`), `--video`, `--device`
  - `--viz` / `--visualizer`: opens a viewer, for example `newton_gl`
  - **There is no `--headless`:** training runs without a window unless `--viz` is given.
  - Presets are Hydra-style arguments without dashes, at the end: `physics=NAME`, `renderer=NAME` and
    `presets=A,B`. `--task=X --help` lists the task's presets.
  - `--resume_optimizer_state` / `--no-resume_optimizer_state` controls the optimizer when continuing from a checkpoint.
  - The 2.x flags `--headless`, `--resume` and `--load_run` do not appear in the 3.0 help.
- **Windows: redirecting output to a file.** Set `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8` first, or the run dies
  at start-up with a `UnicodeEncodeError` (EXP-001, attempt 1).
- **Run folder (Verified, EXP-001):** `logs/rsl_rl/<experiment_name>/<YYYY-MM-DD_HH-MM-SS>_<run_name>/` under the
  directory the command runs from (`C:\dev\IsaacLab`). It holds `model_<iter>.pt`, `events.out.tfevents.*`,
  `params/env.yaml`, `params/agent.yaml`, `run.json` and `git/IsaacLab.diff`.

## 3. Task, observation and action spaces (Planned)

The stock task is not confirmed yet (a Franka reach task is planned; Isaac Lab 2.x had `Isaac-Reach-Franka-v0`, and 3.0
is untested here). When it is, copy the following from its config file, citing the file path and Isaac Lab revision:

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

Record the randomized quantities and their ranges (for example joint friction and damping, link masses, actuator gains,
action delay, observation noise and initial state) from the task config. The proposed research question (D-008) is
whether domain randomization reduces the sim-to-real gap on the real arm, so these values matter. Base the ranges on the
real-arm measurements in section 17, not on guesses.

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
  4. Run a fixed number of episodes, and record the command conditions (the range of target positions).
- Candidate metrics for reaching: the end-effector position error at the end of each episode (and orientation error, if
  the task includes it), the fraction of episodes that end within a tolerance, the time to reach the target, and the mean
  return. Report the mean and spread across seeds.
- On the real arm, use a fixed list of target positions inside a safe workspace, and measure the reached position the
  same way for every condition. Record how the position was measured, for example from the arm's own reported joint angles.
- Videos are qualitative evidence only.
- The metric definitions and success thresholds are **Open** until the stock task is confirmed (TODO P2).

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

- None measured yet. The expected limitations are the VRAM ceiling (section 5) and the myCobot 280's hobby-grade servos
  (section 17). The sim-to-real gap is now in scope: measuring it is the proposed research question (D-008).

## 17. Real-arm protocol: myCobot 280 (partly Verified on arm B, 2026-12-16)

The connection and one small move are Verified on **arm B**, a second 280 M5 (2026-12-16). Larger motion is Blocked
until a desk mount exists (TODO P0-hardware, D-010). **Arm A** has a failed joint 3 servo, most likely a fault inside
that servo (PROJECT_STATUS section 11, [environment_setup.md](environment_setup.md) section 9).

- **Control (Verified):** Elephant Robotics' `pymycobot` 4.0.8 (`MyCobot280("COM5", 115200)`), over USB serial
  through the base's USB-C port, from `C:\dev\mycobot-venv` (D-011). The base menu must be set to **USB UART**
  (environment_setup.md section 9). The commands are in environment_setup.md section 8. Position commands only;
  no torque control (general knowledge, untested here).
- **Measured so far** (arm B, 2026-12-16; output of `hardware/mycobot/read_arm_state.py`, `nudge_j6.py` and
  `get_joint_min_angle` / `get_joint_max_angle`):
  - firmware: system 7.2, basic 2.4
  - firmware joint limits: J1 ±168°, J2 ±140°, J3 ±150°, J4 ±150°, J5 ±165°, J6 ±180°
  - servo supply: joints 1–3 at 12.2–12.3 V, joints 4–6 at 7.4–7.6 V
  - servo temperatures at rest: 26–31 °C, unchanged by the joint 6 test
  - folded rest pose: [47.37, -137.28, 136.66, 42.89, 152.75, 63.54]°
  - **joint 6 single-move test** (`nudge_j6.py`: `send_angle(6, target, 15)`, then a 4 s wait before reading):

    | Step | Target | Reported | Error (reported − target) |
    |---|---|---|---|
    | start | — | 63.54° | — |
    | +10° | 73.54° | 72.94° | −0.60° (short) |
    | back | 63.54° | 64.24° | +0.70° (short) |

    The other five joints read exactly the same before and after. The user saw the flange turn both ways. One trial
    only: this is not yet a repeatability measurement. The arm stopped short in the direction of travel both times;
    a deadband, backlash or reading before it settled are possible causes (hypotheses).
  - Not measured yet: the command rate, the command-to-motion delay, and repeatability.
- **Power:** a 12 V 5 A wall adapter, not a battery, so that the supply voltage is the same in every measurement (D-010).
- **Measure before designing the simulated task**, and record each value with its command and date:
  - the highest command rate the arm reliably follows
  - the delay between sending a command and the arm moving
  - repeatability: the spread when commanding the same position several times
  - the joint limits the firmware enforces, compared with the URDF
- **Use the measurements:** set the policy's control rate and the action delay in simulation from them, and use them as
  the centre of the randomization ranges (section 7).
- **Power-up checks** (added after the 2026-12-12 servo failure): before connecting any adapter, read its label
  (12V, center-positive) and check the plug fit with the adapter unplugged from the wall. Stay at the wall plug, and
  unplug at once on heat, a burning smell or a blinking adapter light. Do not leave a black-screened arm powered while
  troubleshooting. Then select USB UART on the base menu and run `read_arm_state.py` before any motion
  (environment_setup.md section 9).
- **Safety:** low speed settings, joint limits tighter than the hardware limits, a workspace clear of objects and people,
  and an easy way to cut power. Run every new policy in simulation first.
  - The arm has no factory base. It must be fixed to the desk, and the mount must be checked by moving slowly to full
    reach in several directions before any faster motion.
- **Record:** each real-arm policy test gets an EXP entry with the checkpoint, the target list, the speed settings and
  the measured errors. Hardware checks without a policy, such as the 2026-12-16 joint 6 test, are recorded in this
  section and in environment_setup.md section 9.

# Training and Evaluation Protocol

**Status (2026-12-26): the stock pipeline trains; no project task exists yet.** Isaac Lab's Cartpole and Franka reach tasks
have run on this machine, including one full Franka run (EXP-007). No measured evaluation has been done. Since 2026-11-17 the
project's robot is the user's myCobot 280 (D-008), and its task is pointing around a box (D-012).
Each section is labeled **Planned** (the intended procedure, from Isaac Lab documentation or standard practice) or
**Verified** (run and recorded). When a step is exercised, replace the plan with what actually worked, and cite the
experiment ID.

## 1. Current pipeline

| Component | Status |
|---|---|
| Simulator / Isaac Lab install | **Verified** (EXP-001; [environment_setup.md](environment_setup.md)) |
| Task / environment | Stock Franka reach: **Trained in full** (EXP-007). The myCobot pointing task (D-012): Planned |
| Real robot | **Verified (connection and slow moves in front of the arm):** arm B, a myCobot 280 M5, is on its desk mount and is driven over USB with `pymycobot` (2026-12-26, section 17). Arm A has a failed joint 3 servo |
| Training entry point | **Verified**, up to a full 1000-iteration run (EXP-007; section 2) |
| Evaluation entry point | `play` is **Verified** for watching a policy (EXP-007). Measured evaluation: Planned |
| Project code in this repo | Real-arm helper scripts in `hardware/mycobot/`: `read_arm_state.py` (read-only), `nudge_j6.py` (joint 6 first-motion test) and `mount_reach_test.py` (slow full-reach test and fold). The corrected robot model with its build and check scripts, in `assets/mycobot_280_m5/` (not imported yet). No RL code |

## 2. Entry points (Verified)

Run from the Isaac Lab checkout (`C:\dev\IsaacLab`, per D-006). `train` is Verified (EXP-001 to EXP-007), and so
is `play` (EXP-007):

```powershell
# train
uv run isaaclab train --rl_library rsl_rl --task <TASK_ID> physics=newton_mjwarp
# play / visualize a trained policy
uv run --locked isaaclab play --rl_library rsl_rl --task=<TASK_ID> --num_envs 16 --checkpoint <path to model_N.pt> --viz newton_gl physics=newton_mjwarp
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
  - `--viz` / `--visualizer`: opens a viewer. `--viz newton_gl` is Verified (EXP-006). The help text's `newton` is a
    deprecated alias for it (`sim_launcher.py`). `--max_visible_envs N` limits how many environments are drawn
  - **There is no `--headless`:** training runs without a window unless `--viz` is given.
  - Presets are Hydra-style arguments without dashes, at the end: `physics=NAME`, `renderer=NAME` and
    `presets=A,B`. `--task=X --help` lists the task's presets. For `Isaac-Reach-Franka` (the user's output, 2026-12-18):
    `physics=` takes `isaacsim_physx`, `newton_mjwarp`, `ovphysx` or `physx`; `renderer=` has none; `presets=` takes
    `diffik`, `diffik_abs`, `hold`, `isaacsim_physx`, `joint_pos`, `minimal`, `newton_ik`, `ovphysx` and `physx`.
  - `--resume_optimizer_state` / `--no-resume_optimizer_state` controls the optimizer when continuing from a checkpoint.
  - The 2.x flags `--headless`, `--resume` and `--load_run` do not appear in the 3.0 help.
- **Windows: redirecting output to a file.** Set `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8` first, or the run dies
  at start-up with a `UnicodeEncodeError` (EXP-001, attempt 1).
- **Run folder (Verified, EXP-001):** `logs/rsl_rl/<experiment_name>/<YYYY-MM-DD_HH-MM-SS>_<run_name>/` under the
  directory the command runs from (`C:\dev\IsaacLab`). It holds `model_<iter>.pt`, `events.out.tfevents.*`,
  `params/env.yaml`, `params/agent.yaml`, `run.json` and `git/IsaacLab.diff`.

## 3. Task, observation and action spaces (stock Franka reach; read from its config 2026-12-18)

This is the template for the myCobot task. Sources, in `C:\dev\IsaacLab` at `0e073af84`, with the default presets:
`source/isaaclab_tasks/isaaclab_tasks/core/reach/reach_env_cfg.py` and, beside it, `config/franka/franka_reach_env_cfg.py` and
`config/franka/agents/rsl_rl_ppo_cfg.py`. The weights and timing match EXP-005's dumped `params/env.yaml`.

- **Task:** `Isaac-Reach-Franka`, class `FrankaReachEnvCfg`, manager-based. Move the hand (`panda_hand`) to a target position
  **and orientation**.
- **Target:** x 0.35 to 0.65 m, y −0.2 to 0.2 m, z 0.15 to 0.5 m from the robot's base; roll 0, pitch π (hand pointing
  down), yaw ±3.14 rad. A new target is drawn every 4 s.
- **Observations, 32 numbers** (the total is in the config's docstring; the split is worked out from the joint counts):

  | Term | Size | Noise |
  |---|---|---|
  | joint positions, relative to the default pose (7 arm, 2 finger joints) | 9 | ±0.01 |
  | joint velocities | 9 | ±0.01 |
  | target pose (position and quaternion) | 7 | none |
  | previous action | 7 | none |
- **Actions, 7 numbers:** joint-position targets, equal to the default pose plus 0.5 × the action (the `joint_pos` preset).
- **Reset:** each arm joint starts within ±0.1 rad of its default, with zero velocity.

## 4. Rewards and terminations (stock Franka reach; same sources as section 3)

| Reward term | Weight | Meaning |
|---|---|---|
| `end_effector_position_tracking` | −0.2 | distance to the target, in metres |
| `end_effector_orientation_tracking` | −0.1 | angle to the target, in radians |
| `success` | +10.0 | paid when the episode ends in success |
| `action_rate` | −0.0001, then −0.005 | penalty for changing the action quickly |
| `action_magnitude` | −0.005 | penalty for large actions |
| `joint_vel` | −0.0001, then −0.001 | penalty for fast joints |

- **The penalties jump during training.** The curriculum raises `action_rate` 50 times and `joint_vel` 10 times once the
  environment has taken 4500 steps (`modify_reward_weight`). At 24 steps per iteration that is about **iteration 188**
  (calculated), and EXP-007 confirmed it: the reward dipped from −0.06 to −0.28 and recovered by about iteration 250.
- **Terminations:** success (within 0.05 m and 0.2 rad of the target) ends the episode at once; otherwise it ends after 12 s.
  A trained policy therefore stops just inside the tolerance (0.047 m in EXP-007). Use a tighter tolerance for the myCobot.
- **Reading the reward early in a run:** it falls at first because the logged episodes get longer and most terms are
  penalties at every step, not because the policy gets worse (EXP-002, EXP-006).

When a reward is changed in this project's own task, record the old and new values here and in the experiment entry.

## 5. Parallel environments and compute budget (Verified for the Franka reach, 2026-12-18)

- The GPU has 8 GB VRAM (verified), below Isaac Sim's 16 GB minimum, so the number of environments must be
  measured for each task.
  Do not copy it from references that used larger GPUs.
- Procedure:
  1. Start with a small environment count.
  2. Run a few iterations headless, and read the peak VRAM from `nvidia-smi`.
  3. Double the count until VRAM nears the limit or throughput stops improving.
  4. Record a table of environment count, peak VRAM and steps per second here.
- **Measured, `Isaac-Reach-Franka`, Newton, 20 iterations, seed 42.** Speed is the mean of iterations 1–19; iteration 0
  is left out because it includes warm-up (60 s in EXP-002, 3 s in EXP-003).

  | Environments | Steps per second | Time per iteration | Peak whole-GPU VRAM | Source |
  |---|---|---|---|---|
  | 512 | 18,551 | 0.676 s | 280 MiB | EXP-002 |
  | 1024 | 36,257 | 0.684 s | 360 MiB | EXP-003 |
  | 2048 | 72,770 | 0.677 s | 528 MiB | EXP-004 |
  | 4096 | 122,990 | 0.805 s | 792 MiB | EXP-005 |

  The GPU showed 0 MiB in use before each run. Speed doubled up to 2048 environments and rose 1.69 times from 2048 to
  4096. VRAM is not the limit for this task.
- **Estimated full run** (calculated, not measured): the task's default 1000 iterations at 4096 environments is
  98,304,000 steps, or about 13.4 minutes at 0.805 s per iteration, plus start-up.
- **Measured full run (EXP-007):** about 18.5 minutes (1110 s between the first and last logged iterations), at a mean of 93,934
  steps/s. That is slower than the estimate; the cause is not known.
- With the viewer open (`--viz newton_gl`, 16 of 1024 environments drawn), speed was 21,772 steps/s (EXP-006).

## 6. Simulation timestep and control frequency (stock Franka reach)

Physics step 1/120 s and decimation 4 (EXP-005 `params/env.yaml`), so the policy acts 30 times a second and a 12 s episode
is 360 steps. The myCobot's rate must come from the real-arm measurements in section 17.

## 7. Randomization and domain randomization (Planned)

Record the randomized quantities and their ranges (for example joint friction and damping, link masses, actuator gains,
action delay, observation noise and initial state) from the task config. The proposed research question (D-008) is
whether domain randomization reduces the sim-to-real gap on the real arm, so these values matter. Base the ranges on the
real-arm measurements in section 17, not on guesses.

## 8. Seed management

- Every run sets an explicit seed, and the seed is recorded in the experiment entry.
- **Runs are not bitwise reproducible, even with the same seed** (observed 2026-12-18). EXP-003 and EXP-006 both used 1024
  environments and seed 42. The value loss differed from iteration 2 and the mean reward from iteration 3, by up to 0.03 in
  the first 20 iterations (TensorBoard events). EXP-006 had the viewer open, so a repeat with identical commands would be a
  stricter check.
- **Tentative:** comparisons between conditions in the research experiment use at least 3 seeds per condition, and
  report the mean and spread. Increase the number of seeds if the variance is high.

## 9. Run outputs and naming (Verified, EXP-001 to EXP-007)

- Isaac Lab writes each run to `logs/rsl_rl/<experiment_name>/<YYYY-MM-DD_HH-MM-SS>_<run_name>/` under the working
  directory. The contents are listed in section 2. Start each `--run_name` with the experiment ID, for example `exp007_full`.
- Outputs stay out of Git (D-003) and out of OneDrive (D-006). Each run gets an entry in
  [experiment_log.md](experiment_log.md) containing its run-folder name.

## 10. Training duration and stopping (Planned)

- Always set the iteration limit explicitly, and record both the planned and the completed iterations.
- Training ending is not the same as convergence. Look at the learning curves before calling a run converged, and never
  call a policy successful without an evaluation.
- Runs longer than about 5 minutes need the user's approval (see [CLAUDE.md](../CLAUDE.md)). Run them in the background
  with output written to a log file.

## 11. Checkpoints, save and resume (saving Verified; resuming Planned)

- **Verified:** checkpoints are `model_<iteration>.pt` in the run folder, saved every 50 iterations (`save_interval`) and at the
  end (EXP-006 saved `model_0.pt`, `model_50.pt` and `model_99.pt`).
- Verify the resume procedure on a short run before relying on it for a long one, and record the exact command.
- `play` exports the policy to `exported/policy.pt` and `exported/policy.onnx` in the run folder (seen in EXP-007).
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

## 13. Logging and visualization

- TensorBoard, from `C:\dev\IsaacLab`: `uv run --locked tensorboard --logdir logs/rsl_rl/reach_franka`, then open
  http://localhost:6006. The program starts (`tensorboard --version` gave 2.21.0, 2026-12-18); its web page is untested here.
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

## 17. Real-arm protocol: myCobot 280 (partly Verified on arm B)

The connection, joint 6 moves (2026-12-16) and slow full-reach moves in front of the arm (2026-12-26) are Verified on **arm B**. The
mount test's results and what it did not cover are in [environment_setup.md](environment_setup.md) section 9. To fold the arm from
upright before powering off, run `mount_reach_test.py --fold`. **Arm A** has a failed joint 3 servo, most likely a fault inside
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
  - The arm has no factory base. It must be fixed to the desk, and any changed mount must be checked by moving slowly to full
    reach in several directions before any faster motion.
- **Record:** each real-arm policy test gets an EXP entry with the checkpoint, the target list, the speed settings and
  the measured errors. Hardware checks without a policy, such as the 2026-12-16 joint 6 test, are recorded in this
  section and in environment_setup.md section 9.

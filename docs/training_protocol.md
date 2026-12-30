# Training and Evaluation Protocol

**Status (2026-12-30): this repo's own task, a buzz wire game (D-014), trains and has been evaluated in simulation** (EXP-010 and
EXP-014 to EXP-022). One policy has run on the real arm, twice in the air (EXP-023, EXP-024) and then with a real ring and track (EXP-025 to EXP-029). The robot is the user's myCobot 280 (D-008). Isaac Lab's Cartpole and Franka reach tasks
were used to check the pipeline (EXP-001 to EXP-007); the sections about the Franka reach are kept as a reference.
Each section is labeled **Planned** (the intended procedure, from Isaac Lab documentation or standard practice) or
**Verified** (run and recorded). When a step is exercised, replace the plan with what actually worked, and cite the
experiment ID.

## 1. Current pipeline

| Component | Status |
|---|---|
| Simulator / Isaac Lab install | **Verified** (EXP-001; [environment_setup.md](environment_setup.md)) |
| Task / environment | The buzz wire game, `MyCobot-Buzz-Wire` and `MyCobot-Buzz-Wire-Errors` (D-014, D-015): **Verified**, trained and scored in simulation (section 3). Stock Franka reach: trained in full (EXP-007) |
| Real robot | **Verified (connection, slow moves in front of the arm, delay of single orders):** arm B, a myCobot 280 M5, is on its desk mount and is driven over USB with `pymycobot` (section 17). Arm A has a failed joint 3 servo |
| Training entry point | **Verified**, up to 1500 iterations with 4096 environments (EXP-010, EXP-012; section 2) |
| Evaluation entry point | **Verified:** `sim/score_track_game.py` measures (section 12), `play` is for watching |
| Project code in this repo | `sim/`: the tasks in `sim/ring_task/`, the track design, two checks without physics and the scoring program. `hardware/mycobot/`: scripts for the real arm. `hardware/buzz_wire/`: the touch counter for the Arduino. `assets/mycobot_280_m5/`: the robot model with its build and check scripts |

## 2. Entry points (Verified)

Run from the Isaac Lab checkout (`C:\dev\IsaacLab`, per D-006). `train` is Verified (EXP-001 to EXP-015), and so
is `play` (EXP-007, EXP-010). Our own tasks also need `PYTHONPATH` and `--external_callback` (section 3):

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

### Warm-up task, `MyCobot-Ring-Reach` (smoke-tested in EXP-008; no full training)

The first step of D-014: bring the ring to a random place and tilt, with no track. The code is in `sim/ring_task/`.

- **Goals:** 4000 practice and 500 test goals around the planned track, all reachable, made by `sim/make_goals.py`. The file
  `sim/ring_goals.npz` is not in Git; a fixed seed makes the same list again.
- **Observations, 24 numbers:** joint angles, joint speeds, the ring's remaining movement and turn, and the last action (6 each). No noise yet.
- **Actions, 6 numbers:** each changes a joint's target by at most 0.05 rad, 20 times a second, so targets move at most 57 degrees/s (30 times and 86 degrees/s
  until EXP-015; D-016).
- **One try:** 4 s, from a random safe pose. It does not end early, so the ring must be held at the goal.
- **Success:** within 5 mm and 5 degrees at the end of the try. This is logged as `Metrics/ring_goal/at_goal`.
- **Reward weights:** distance -2.0 per metre; near +1.0 (`1 - tanh(distance / 0.02)`); tilt -0.3 per radian; at_goal +1.0;
  too_low -2.0; jerky -0.01; effort -0.01.
- **Checks (2026-12-27, CPU, 16 arms, no physics steps):** `sim/check_ring_task.py`, 0 failures. The training command's settings also
  load and save.
- **Known gaps:** the arm's parts can pass through each other while moving, the ring has no weight, and the motors are not matched to arm B.

Run from `C:\dev\IsaacLab`, after setting `$env:PYTHONPATH` to this repo's `sim` folder. Do not add `physics=`; the task has one setting:

```powershell
uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Ring-Reach --num_envs 64 --max_iterations 10 --seed 42 --run_name smoke
```

### The game, `MyCobot-Buzz-Wire` (trained and scored on the validation tracks: EXP-010)

Carry the ring along a random track to one end and back again, without touching (D-014). Settings: `sim/ring_task/track_cfg.py`; code:
`track_parts.py`; tracks: `sim/make_tracks.py` (fixed seed, output not in Git).

- **Tracks:** 600 for training, 100 for validation (comparing checkpoints and settings) and 100 for testing (the final score, once).
  Pick a set with `env.commands.track.track_set=validation`. Compare by touches and trips, not by reward, which changes with the weights.
  Average distance 185 to 210 mm, height 100 to 125 mm, 32 to 48 degrees to each
  side, 1 to 3 waves of up to 25 mm sideways and 20 mm up and down; about 15% are plain arcs. The arm can follow all of them (kinematics).
- **Observations, 36 numbers:** joint angles (6), joint speeds (6), the track as seen from the ring at 0, 15, 30, 45 and 60 mm ahead (15),
  the direction to go in (3) and the last action (6). No noise yet. **Actions:** as in the warm-up.
- **One try:** up to 20 s, from a random place and direction on a random track. It ends at once on a touch. The ring turns around 35 mm
  from each end.
- **Touch:** calculated from the distance between ring and track or post, 20 times a second. The simulator does not collide them.
- **Reward weights** (per second): forward +2.0 (full at 40 mm/s), too_fast -0.5 for every 40 mm/s above that, off_centre -1.0, not_square -0.5, leaning -0.2, jerky -0.01 (rising to -0.2 between iterations 150 and 300 since D-017), effort -0.005.
  One-off points: reaching an end +1, a touch -5. EXP-009 used +3 for an end and no too_fast; that made rushing pay
  (found by calculation, not seen in a trained policy).
- **Logged:** `Metrics/track/trips` (ends reached per try), `touched` (share of tries ending in a touch), `smallest_gap_mm`.
- **Checks (2026-12-27, CPU, no physics steps):** `sim/check_track_game.py`, 0 failures. All 100 test tracks were followed there and back by
  hand-set poses with no touch and a smallest gap of 10.5 mm. The 100 validation tracks: the same, 10.6 mm.
- **Known gaps:** as in the warm-up. The arm's own parts are not checked against the track during training.

```powershell
uv run --locked isaaclab train --rl_library rsl_rl --external_callback ring_task.register --task MyCobot-Buzz-Wire --num_envs 64 --max_iterations 10 --seed 42 --run_name smoke --viz newton_gl
```

### The game with real-arm errors, `MyCobot-Buzz-Wire-Errors` (short run scored on the validation tracks: EXP-015)

The same game with random errors per try (`sim/ring_task/arm_errors.py`; D-015). The policy sees only the arm's own readings and the planned
track; the referee uses the true positions. Reaching an end is decided from the arm's readings, as it must be on the real arm.

| Error, per try | Size | Source |
|---|---|---|
| Staying behind, per joint | 0.5 to 0.9 degrees short of the target, on the side the joint comes from. In training since D-017: a quarter of the arms 0, a quarter in between | measured on arm B (joint 6 moving; joints 1 to 3 at rest); the mix is a choice |
| Reading offset, per joint | up to 0.5 degrees | guess |
| Reading noise, every reading | up to 0.1 degrees | guess |
| Delay of the readings | 1 to 3 decisions (50 to 150 ms), on top of the 50 ms until the next decision and the motors' own lag | measured on arm B: 107 ms in all in a stream of 20 orders a second, 140 to 225 ms from standing still. No longer at up to 47 degrees/s (2026-12-28, environment_setup.md section 9) |
| Motor stiffness / damping, per joint | 0.3 to 1.2 / 0.7 to 3.0 times the default | guess |
| Track shifted in x and y / in z / turned | up to 3 mm / 2 mm / 1 degree | guess |

**Changed for both versions after EXP-010:** joint speeds now come from the last two readings instead of the simulator. The penalties `too_fast`
and `not_square` start at -0.5 and move to -2.0 between iterations 150 and 300 (`StricterCfg`). With -2.0 from the start the arm did not learn
the game (EXP-012); with the gradual change it did (EXP-014). EXP-010's own settings are in its `params/env.yaml`.

**Changed for both versions on 2026-12-28, after EXP-015 (D-016):** 20 decisions a second instead of 30. The one-off points are the same (an end +1, a touch
-5), so their weights changed from 30 and -150 to 20 and -100. A joint can now be moved by at most 57 degrees a second (was 86). In EXP-015 the errors
were a random motor offset of up to 0.9 degrees that stayed the same during a try, and a delay of 0 to 2 decisions of 33 ms.

**The start of a try with errors:** the small steps go on from the angles the arm was *sent* to, not from the angles it reports. Before this was
fixed (2026-12-27), an order to stand still moved the ring by up to 8.6 mm, because the motors' miss counted twice (calculated, 4000 arms).

**The ring's size is a setting (2026-12-28):** `ring_hole_mm` of `TrackGameCfg`, 50 by default, more than 6 and at most 50. Add for example
`env.commands.track.ring_hole_mm=30` to the end of a training or `play` command. Its middle stays 80 mm from the flange, so the tracks and plans stay the
same. Two things follow the size: `off_centre` counts compared with the hole, and the random joint angles at the start of a try (up to 0.02 rad at 50 mm)
shrink in step with the space around the track. With errors, 0% of tries begin with a touch at 50 and 40 mm, 0.1% at 30, about 4% at 20 and 72% at
10 mm (4000 starts each, no physics steps). `score_track_game.py` gives each policy the ring it learned with; `--hole 30` overrides that. It also says
how many touches came right at the start.

**Known gap:** the weakest motors (0.3 times the default) also sag under the arm's weight, by roughly 1.2 degrees (estimated from the follow-track
test). Together with the motor offset that is more than was measured on arm B. The arm sees it in its readings. To be replaced by measurements.

`check_track_game.py`: 0 failures, 69 checks, 19 of them for the ring sizes (2026-12-28, both track sets on the CPU, and the test set on the GPU; no physics steps).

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
- **The game** with 4096 environments: 171,960 steps/s in EXP-010 and 104,924 in EXP-012 (mean of the last 50 iterations). 1500 iterations took
  874 and 1435 s; 400 iterations took 389 to 448 s (EXP-013 to EXP-015). Whole-GPU VRAM was 3146 MiB in one sample during start-up, with
  SolidCraft open (EXP-010); the peak was not recorded.

## 6. Simulation timestep and control frequency (stock Franka reach)

Physics step 1/120 s and decimation 4 (EXP-005 `params/env.yaml`), so the policy acts 30 times a second and a 12 s episode
is 360 steps. The game used the same rate until EXP-015. **Arm B cannot follow 30
orders a second**, so the game now uses decimation 6: 20 decisions a second (D-016).

## 7. Randomization and domain randomization (first version used in EXP-015)

The randomized errors and their sizes are in section 3 ("The game with real-arm errors"). The experiment, D-015, asks whether training with them
reduces touches. The delay and the staying behind are measured; the other sizes are guesses. Base the sizes on measurements of arm B (section 17), and
record a change here and in the experiment entry.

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

## 12. Evaluation protocol (Verified in simulation; the real-arm part is Planned)

- Evaluation is separate from training metrics. Training-time curves are **training metrics**, and are never reported as evaluation results.
- **In simulation** (EXP-010, EXP-014, EXP-015): `sim/score_track_game.py` lets a frozen policy play 100 validation tracks, 10 tries each, 20 s per try,
  with its best action (no random trying-out) and seed 0. It writes `score_<set>_[errors1_]<checkpoint>.json` beside the policy:

  ```powershell
  cd C:\dev\IsaacLab
  $env:PYTHONPATH = "C:\Users\nuhbm\OneDrive\Desktop\nuhs projects\3 - RL in Isaac Lab\sim"
  uv run --locked python "C:\Users\nuhbm\OneDrive\Desktop\nuhs projects\3 - RL in Isaac Lab\sim\score_track_game.py" <model.pt> <another model.pt> --errors 1
  ```
- **Main metric:** clean tries, the share of tries without any touch. Also: there and back, trips, speed (about 40 mm/s is wanted), median smallest
  gap, fastest joint, and tracks with arm hits (a sample of poses, not a complete check).
- **Always score twice:** with `--errors 0` and with `--errors 1`.
- **Track sets:** validation tracks for every choice. The 100 test tracks are used once, at the very end (`--track_set test`).
- **Only compare policies scored by the same code.** When the meaning of an observation changes, older policies cannot be scored any more. The program
  refuses policies from before the change of 2026-12-27, and policies that learned at another pace.
- **On the real arm (tried out on 2026-12-30, EXP-025 to EXP-029; the comparison itself is Planned):** count touches with the Arduino over a fixed number of tries, on the same printed
  track for every policy. Press `r` before each lap and write down the count after it: most laps of that night were judged by ear. Test the buzzer by hand before and after, so that silence means
  a clean lap and not a loose wire. The pass mark and the number of tries are open (TODO P4).
- Videos and `play` are qualitative evidence only.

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

- The scores up to EXP-015 used too short a delay and a pace that arm B cannot follow, so they do not hold for the real arm (sections 3 and 17).
- Each policy so far comes from one seed. Same-seed runs also differ (section 8).
- Touches are calculated from distances 20 times a second (30 until EXP-015); ring and track do not push each other. The arm's own parts are not checked during training.
- The motors, masses and limits of the simulated arm are estimates or defaults (PROJECT_STATUS.md section 11).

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
  - **Delay (2026-12-28, `read_speed_test.py` and `delay_test.py`, run by the user):** an answer takes 13.0 ms (median). From an order to the first
    visible movement of joint 6: median 146 ms, 140 to 225 ms (18 turns). It then stops 0.59 to 0.62° short, in the direction of the
    movement. In 13 of 20 turns a question right after an order got no answer, and once the arm was silent for 3.0 s. Details
    are in environment_setup.md section 9.
  - **Stream of orders (2026-12-28, `stream_test.py`, run by the user):** 20 orders a second work, with a delay of 107 ms; the limit is between 23 and 24. Details are in
    environment_setup.md section 9.
  - Not measured yet: the delay of joints 1 to 5.
- **Touch counter for the buzz wire game (D-014; Verified on the real ring and track, 2026-12-30):** `hardware/buzz_wire/buzz_wire.ino` on the user's
  Arduino Mega 2560, with the ring on pin 2, the track on GND and a Murata PKM22EPP-40 buzzer on pin 8 (1000 Hz since 2026-12-30, the user's change: less loud).
  - On the bench (2026-12-27) 5 separate taps gave 5 touches of 141, 132, 134, 117 and 72 ms, 596 ms in total (the user's Serial Monitor output).
  - In the real game it counted scrapes along the track (4 to 7 touches a lap, EXP-025) and long touches of 1650 and 2481 ms (EXP-028).
- **Running a new policy (D-018; first run on the arm: EXP-023):** pack it, rehearse, then run it in the air at a quarter of the speed, with nothing on the end plate:

  ```powershell
  cd C:\dev\IsaacLab
  uv run --locked python "<this repo>\sim\pack_policy.py" <path to model_999.pt>
  cd "<this repo>"
  C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\play_policy.py --pretend
  C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\play_policy.py quarter
  ```

  To play one of the five tracks to be printed, add `--show easy` (or `medium`, `hard`, `extra-hard`, `brutal`) after the model's path (`sim/show_tracks.py`, D-019).
  It saves every reading and order in `hardware/mycobot/measurements/`. What makes it stop by itself is listed at the top of the file.
- **Playing the real game (Verified, EXP-025 to EXP-029; D-020).** Pack the policy with the track that will be in the posts, then:

  ```powershell
  C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\play_policy.py full --stay
  ```

  1. Rod out of the posts, ring on the end plate in its marked holes, touch counter on. The rod must be out because the ring could hit it on the way to the start.
  2. The arm goes straight to the start. **The ring must now stand straight across the place where the rod will be.** If it does not, press Ctrl+C: it sits in the wrong holes.
  3. Put the rod through the ring and into the posts, flat side down and the right way round. Touch ring and rod together with something metal: it must beep. Then press `r` in the Serial Monitor.
  4. Enter plays one lap. Afterwards the arm waits at the start again: Enter plays another one, `q` stops. The program asks for the rod to come out when the way back is not safe.
  5. The program does not notice touches. If the ring pushes against the rod, press Ctrl+C.
  6. At the end: rod out, `play_policy.py --home`, **ring off** (in the 3D models it comes within 0.3 mm of the arm while folding), `mount_reach_test.py --fold`, then the power.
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

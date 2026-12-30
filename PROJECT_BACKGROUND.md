# Project Background: isaac-sim-rl

Durable context: why the project exists, what success means, the relevant background, and the constraints.
The current state is in [PROJECT_STATUS.md](PROJECT_STATUS.md). This file changes slowly.
Labels used here: **Fact** (established or verified), **Hypothesis** (believed but unverified), **Proposal** (an approach not yet decided).

## 1. Motivation and intended outcome

- **Fact (from the brief):** the goal is to "own a reinforcement learning training loop end to end", which fills a gap
  in the author's résumé.
- **Fact (from the brief):** the deliverable is "a policy I trained, plus a measured finding about how I trained it".
  A trained policy alone is not the goal. The project must also produce a controlled, measured result.
- **Fact (the user, 2026-11-17):** the user's aim is to learn RL, Isaac Lab and related skills. The robot and task are a
  means to that, so the user dropped the walking policy in favor of a robot arm they own (D-008).
- **Fact (2026-12-30):** the first half of the deliverable is reached, and more than the brief asked for: the trained policy also plays the game on a real arm, without a beep in 22 of 22 recorded laps on
  three tracks (EXP-026, EXP-027, EXP-029). The user called the project a big success. The second half, the measured finding, has first results in simulation; the final comparison (D-015) is open.
- This is project 3 of a series by the same author. Project 1 is a mecanum-wheel SLAM robot, which is relevant to the
  Phase 2 sim-to-real option. Project 2 is a wind tunnel.

## 2. Task definition and success criteria

- **Fact (from the brief, superseded):** the brief's task was legged locomotion (ANYmal or Unitree). On 2026-11-17 the user
  replaced it with a 6-DOF arm (D-008).
- **Fact (D-008, 2026-11-17):** the robot is the user's Elephant Robotics myCobot 280. The task is reaching: move the end
  effector to a target position. It is trained with PPO in Isaac Lab, first on a stock arm task (a Franka reach task),
  then on a myCobot environment and reward function written for this project, then tested on the real arm.
- **Fact (D-012, the user, 2026-12-18):** the task is narrowed to pointing: the arm moves a 3D-printed tip to a target
  position while avoiding a box in the way. The target and box positions are given to the policy as numbers, so no
  camera is needed. A gripper is deferred. On the real arm, collisions with the box are counted by eye. The baseline to
  beat is the arm's built-in inverse kinematics (`send_coords` in `pymycobot`), which reaches points but knows nothing
  about the box.
- **Fact (D-014, the user, 2026-12-27):** the pointing task was replaced by a buzz wire game, which the user finds more exciting. The arm carries
  a ring along a curved, 3D-printed track and back without touching it. The track is given as numbers. On the real arm an Arduino counts
  the touches, so the user's Arduino Mega is used after all.
- **Fact:** the main metric is the share of tries without a touch on tracks never practised on. A pass mark for the real arm is open.
- **Fact (D-015, the user, 2026-12-27):** the research question is whether training with simulated real-arm errors (domain randomization) reduces
  touches, first in simulation and then on the real arm.

## 3. Relevant robotics and RL background

- **Fact:** PPO (Proximal Policy Optimization) is an on-policy actor-critic algorithm with a clipped surrogate objective.
  It is the standard algorithm for massively parallel locomotion training.
  (Schulman et al., 2017, *Proximal Policy Optimization Algorithms*, arXiv:1707.06347)
- **Fact:** GPU-parallel simulation with thousands of environments can train quadruped locomotion in minutes of wall-clock
  time on one GPU. A terrain curriculum and domain randomization support sim-to-real transfer.
  (Rudin et al., 2021, *Learning to Walk in Minutes Using Massively Parallel Deep Reinforcement Learning*,
  CoRL 2021, arXiv:2109.11978.) This is the origin of the `legged_gym` / RSL-RL lineage that Isaac Lab's locomotion tasks follow.
- **Fact:** Isaac Lab grew out of NVIDIA's Orbit framework (Mittal et al., 2023, *Orbit: A Unified Simulation Framework
  for Interactive Robot Learning Environments*, IEEE RA-L, arXiv:2301.04195).
- **Fact (Isaac Lab docs, 2026-10-29):** Isaac Lab 3.0 is multi-backend. Physics and rendering can run through
  Newton (a Warp-based physics engine), OVPhysX, OVRTX or the full Isaac Sim, and Kit-less Newton workflows do not
  require Isaac Sim. Environments can be trained with RSL-RL, skrl, RL-Games or Stable-Baselines3.
- **Fact:** randomizing a simulator's visual and physical parameters during training can let a policy transfer to real
  hardware without real-world training data. (Tobin et al., 2017, *Domain Randomization for Transferring Deep Neural
  Networks from Simulation to the Real World*, IROS 2017, arXiv:1703.06907; Peng et al., 2018, *Sim-to-Real Transfer of
  Robotic Control with Dynamics Randomization*, ICRA 2018, arXiv:1710.06537, which used a robot arm.)
- Key concepts this project works with (written for the reach task; the game's own choices are in training_protocol.md section 3):
  - Observation space: joint positions and velocities, the target position, and possibly the previous action.
  - Action space: usually joint-position targets, matching the myCobot's position-only servos.
  - Reward terms: a distance-to-target reward plus regularization penalties on action rate and joint velocity.
  - Termination conditions: usually a time limit.
  - Control decimation: the policy acts at a lower rate than physics steps. On the real arm the rate is set by what the
    servos accept (to be measured).
  - Domain randomization: joint friction and damping, masses, actuator gains, action delay and observation noise.
  - The sim-to-real gap: the difference between performance in simulation and on the real arm.

## 4. Environment and framework choices

- The simulator is NVIDIA Isaac Lab (D-008, Accepted; carried over from D-001, now Superseded). **Fact (D-005,
  Accepted 2026-12-18):** Isaac Lab 3.0 from the `release/3.0.0` branch, pinned to the installed commit, with Newton
  physics and no Isaac Sim. It is installed at `C:\dev\IsaacLab`, outside OneDrive (D-006).
- The operating system is Windows 11 first, with a Linux dual boot only if needed (D-009, Accepted 2026-12-18).
- The PPO library is RSL-RL (D-007, Accepted 2026-12-26).
- Training outputs stay out of Git and are recorded in the experiment log (D-003, Accepted).

## 5. Design constraints

- **Fact (from the brief):** nothing is to be bought for Phase 1. Since D-008, the expected purchases for the
  myCobot 280, which the user already owns, are a 12 V power adapter (arrived 2026-12-12) and a replacement joint 3
  servo for arm A (failed 2026-12-12). No USB-C cable had to be bought: one the user had carries data (2026-12-16).
  The mount is to be 3D-printed rather than bought (D-010).
- **Fact (the user, 2026-12-07):** the user is cost-conscious about hardware; a gripper is considered too expensive for now.
- **Fact:** the work happens on one Windows 11 laptop (details in [docs/environment_setup.md](docs/environment_setup.md)).
- **Fact:** agents never push to GitHub. The user reviews and pushes every change (D-002).
- **Fact:** results must be reproducible from recorded commands, revisions, configurations and seeds (D-003).
- **Fact (the user, 2026-12-18):** the user designs all CAD (the mount or base, and the pointer tip) and asks for help
  when needed. On 2026-12-25 they asked the agent to design the desk mount; the pointer tip was still theirs. The
  ring and track replaced it (D-014).
- **Fact (the user, 2026-12-18):** the user wants to learn every step, so they run the tests, training and evaluations
  themselves from their own PowerShell, with the agent explaining each command and its output. The agent does not
  launch these runs unless asked (CLAUDE.md, Compute section).
- **Fact (the user, 2026-12-18, changed 2026-12-27):** no camera or extra sensors on the arm. The Arduino Mega 2560 was not needed for the box task; it
  counts the touches in the buzz wire game (D-014).

## 6. Hardware and compute limitations

All verified on 2026-10-29:

- The GPU is an NVIDIA GeForce RTX 5070 Laptop GPU with **8 GB VRAM**, compute capability 12.0 (Blackwell). Isaac Sim 6.2
  documents 16 GB VRAM (RTX 4080) as its minimum and says GPUs under 16 GB "may be insufficient" for complex scenes.
  - **Hypothesis:** headless, Kit-less Newton training without cameras needs much less VRAM, so 8 GB should be enough
    for a moderate number of environments on proprioceptive tasks such as arm reaching. Confirmed for the stock Franka reach
    on 2026-12-18: 4096 environments peaked at 792 MiB (EXP-005). The buzz wire game also trains with 4096 (EXP-010 to EXP-015);
    one sample showed 3146 MiB, and its peak was not recorded.
- RAM is 31.7 GB, at Isaac Sim's documented 32 GB minimum.
- The CPU is an i9-14900HX with 24 cores and 32 threads. This is not expected to be a bottleneck for GPU-parallel training (hypothesis).
- The laptop also has an Intel UHD integrated GPU.
  - **Hypothesis:** GUI and rendering apps may need to be pinned to the NVIDIA GPU in Windows graphics settings.
    Headless training should not be affected.
- The driver is 592.15. The `v3.0.0` installation docs ask for 580.88 or newer on Windows, so no update is needed.
  (The 595.97 figure recorded earlier came from the docs on the `main` branch; corrected 2026-12-18.)
- **Fact (EXP-001, 2026-12-18):** a 64-environment Cartpole run used 1025 → 1286 MiB of GPU memory in total, as sampled
  by `nvidia-smi` (the baseline includes other programs). The Franka reach's memory use and speed are in
  training_protocol.md section 5 (EXP-002 to EXP-005).
- **Fact (the user, 2026-11-17 and 2026-12-07):** the user owns an Elephant Robotics **myCobot 280 M5**, whose base
  label reads "12V 60W". None of the kit's accessories are present: no adapter, cables, base or gripper. Details are in
  [docs/environment_setup.md](docs/environment_setup.md) section 9.
  - **Hypothesis:** its hobby-grade, position-controlled servos limit accuracy and command rate, so the simulated task
    must be designed around measured values. Confirmed on 2026-12-28 for the delay: 140 to 225 ms
    from an order to visible movement, far more than was assumed in simulation.
  - **Fact (the user, 2026-12-12):** on the arm's first power-up one servo overheated and a capacitor inside it
    burst. On 2026-12-16 the user said it was joint 3, and the cause was classified as most likely a fault inside
    that servo (see PROJECT_STATUS.md section 11).
- **Fact (the user, 2026-12-16):** the user was given a second myCobot 280 M5 (arm B, "DC 12 V 60 W"), and now owns
  it. It works, and it is the project's real arm. The user wants to avoid damaging it, so real-arm work stays small,
  slow and simulation-first.
  - **Fact (arm B readings, 2026-12-16):** joints 1–3 run at about 12 V and joints 4–6 at about 7.5 V; the firmware
    limits are J1 ±168°, J2 ±140°, J3 ±150°, J4 ±150°, J5 ±165°, J6 ±180°. Details are in environment_setup.md section 9.

## 7. Research and technical references

- Isaac Lab repository and releases: https://github.com/isaac-sim/IsaacLab · https://github.com/isaac-sim/IsaacLab/releases
- Isaac Lab installation (3.0): https://isaac-sim.github.io/IsaacLab/main/source/isaaclab/installation.html. This
  website shows the `main` branch; for the installed version read `docs/source/isaaclab/installation.rst` at the
  `v3.0.0` tag or in `C:\dev\IsaacLab`.
- Isaac Sim 6.2 requirements: https://docs.isaacsim.omniverse.nvidia.com/6.2.0/installation/requirements.html
- PPO: arXiv:1707.06347 · massively parallel locomotion: arXiv:2109.11978 · Orbit: arXiv:2301.04195
- Domain randomization: arXiv:1703.06907 · dynamics randomization for sim-to-real: arXiv:1710.06537
- Elephant Robotics myCobot 280 M5 documentation:
  - product parameters: https://docs.elephantrobotics.com/docs/mycobot_280_m5_en/1-ProductInformation/2.ProductParameter/2-ProductParameters.html
  - spec sheet: https://www.elephantrobotics.com/en/mycobot-280-m5-new-specificatons-en/
  - the official URDF (found 2026-12-18): https://github.com/elephantrobotics/mycobot_ros2, branch `humble`,
    `mycobot_description/urdf/mycobot_280_m5/mycobot_280_m5.urdf` (read at commit `98fe056bdb9c`). It has no masses
    or inertias and placeholder joint limits; the fixes needed are in environment_setup.md section 9
  - `pymycobot` 4.0.8 (installed in `C:\dev\mycobot-venv`, D-011); `send_coords` is its built-in inverse kinematics

## 8. Previous approaches and lessons learned

- The pipeline was proven on the stock Franka reach (EXP-007, 2026-12-26), and the project's own game first trained on 2026-12-27 (EXP-010).
- Sim-to-real lesson (2026-12-30): a policy can follow the track well and still touch it. The arm's readings said 1.2 mm from the middle, while the ring itself sat 45 degrees turned (EXP-025). The
  readings cannot show how a tool is mounted: compare a photo of the real robot with the model in the same pose before blaming the policy. The user saw it first.
- Sim-to-real lesson (2026-12-30): the same place can be reached with the arm bent in different ways, and it matters in which one a try begins (EXP-028, EXP-029). The rehearsal without the arm had
  predicted that touch, so take a bad rehearsal seriously.
- Sim-to-real lesson (2026-12-28): measure the real robot's delay before training. Of all the simulated errors, only the delay made the policy
  that had practised on a perfect arm fail (66.3% clean tries; 98.5 to 98.8% with each of the others; EXP-015), and the guess for it was too short.
- Training lesson (2026-12-28): a simulated error can hide a fault. Joints that stay behind swallowed the shaking of the small-ring policies, so they scored 87 to 94% on arms with
  errors and 0 to 74% on perfect arms (EXP-018, EXP-019). Score both, and watch how often the orders turn back (D-017).
- Training lesson (2026-12-28): practising on a harder version pays. The policy that learned with a 20 mm ring played 100% of tries clean with a 30 mm ring, better than the
  policy that learned with 30 mm (95.6%; EXP-021, EXP-022; one seed each).
- Hardware lesson (2026-12-28): arm B refuses a move when its end plate rests against the upper arm (error 19; inference). Open joint 4 first.
- Training lesson (2026-12-27): strict penalties from the start can make quitting cheaper than playing. The arm first ended its tries within 1.5
  decisions, and never learned the game well (EXP-012). Gentle penalties that become strict after it has learned worked (EXP-014).
- Training lesson (2026-12-27): changing what an observation means makes every older policy useless. After joint speeds changed from the simulator's
  value to the average over a decision, good policies scored 0% (EXP-010). Suspect the inputs before the policy.
- Simulation lesson (2026-12-27): `quat_from_matrix` in Isaac Lab 3.0 returns NaN for slightly inexact rotations, and the training command makes GPU matrix
  products inexact (TF32). A task can pass every test and still fail at the start of training (EXP-011). Use quaternions, and test with TF32.
- Simulation lesson (2026-12-27): environments restart one by one during training. Test a restart of only some of them, not only of all.
- Measuring lesson (2026-12-28): when the readings around an event are missing, the time at which it was first *seen* is not the time it happened.
  Save every reading, and work the start out from the curve.
- Training lesson (2026-12-26): a policy learns what is rewarded, not what was meant. The Franka reach ends an episode within 5 cm of
  the target, so the trained policy stops at about 4.7 cm (EXP-007). Set the tolerance to the accuracy that is wanted.
- Simulation lesson (2026-12-26): a mesh file's axis tag can be wrong. Six of the myCobot's seven Collada meshes say `Y_UP`, but the arm
  only fits together if the tag is ignored. Render an assembled robot before trusting a converter.
- Hardware lesson (2026-12-26): from the folded pose, opening joint 3 alone would swing the forearm into the table (calculated).
  Alternate joints 2 and 3. Fold no further than joint 2's ±140° limit.
- Training lesson (2026-12-18): a falling mean reward at the start of a run is not always a worse policy. In the Franka reach
  most reward terms are penalties at every step, and the logged episodes grow from about 13 to 360 steps, so the total falls
  while the reward per step stays about the same (EXP-002).
- Publishing lesson (2026-12-18): two downloaded LEGO models were committed and pushed, then removed at the user's request.
  Check where a file came from before committing it; `cad/lego/` is now ignored by Git.
- Setup lesson (2026-12-18): Isaac Lab's documentation website shows the `main` branch, whose requirements differ
  from the release in use (its driver minimum was 595.97, the `v3.0.0` tag's is 580.88). Read the docs from the
  checkout or the tag that is installed.
- Setup lesson (2026-12-18): on Windows, Isaac Lab crashes at start-up with `UnicodeEncodeError` when its output is
  redirected to a file, because Python then writes in the cp1252 code page. Set `PYTHONUTF8=1` and
  `PYTHONIOENCODING=utf-8` first (EXP-001 attempt 1 failed this way; attempt 2 passed).
- Hardware lesson (2026-12-07): Elephant Robotics' own documentation contradicts itself on the 280 M5's supply. Its
  parameters page gives 12V 5A in the table but mentions an "8.4V 5A" adapter and a 6.5 × 2.0 mm socket in the text,
  while most guides say 5.5 × 2.1 mm. The label on the unit settled the voltage. For electrical ratings, trust the label
  on the device over the docs, and do not guess.
- Hardware lesson (2026-12-12): on the arm's first power-up, a servo's capacitor burst. The adapter's label and plug
  fit had not been reported as checked before it was connected, so whether the adapter caused the failure cannot yet
  be ruled out. For every new power supply: read its label and check the plug fit before connecting, stay at the
  wall plug, and unplug at the first sign of heat, a burning smell or a blinking supply light.
- Hardware lesson (2026-12-16): the 280 M5's base boots into its Wi-Fi mode ("WLAN Server" selected in the "Basic
  Transponder" menu). In that mode USB commands get no reply at all: `pymycobot` returns −1, and the debug log shows
  the request going out and zero bytes coming back. A COM port appearing proves only the cable and the driver. Select
  **USB UART** on the base before blaming the cable, the driver or the baud rate.
- Hardware lesson (2026-12-16): a second, healthy unit of the same model is the quickest way to clear or convict a
  power supply. The same adapter running arm B normally was stronger evidence than any label reading.
- CAD lesson (2026-12-25): for a part that must fit bought hardware, measure the manufacturer's own 3D file. The G Base mesh gave
  the pin grid and bolt positions directly, while the product page's size (174.8 × 166 × 31 mm) did not match it
  (150 × 110 × 32 mm). For press fits, print a small strip with several hole sizes before the full part.
- Setup lesson (2026-10-29): the brief assumed a CUDA PyTorch build was installed, but only a CPU build exists (`torch 2.13.0+cpu`
  in Python 3.11). The GPU itself is present. Do not infer the environment from notes; check it with commands.

## 9. Known simulation limitations and assumptions

- **Fact (observed 2026-12-18):** two runs with the same seed and environment count drifted apart from iteration 2 (EXP-003 and
  EXP-006; one had the viewer open). Comparisons must therefore use several seeds and report the spread.
- **Fact:** a policy that trains well in simulation can still fail on hardware because of the sim-to-real gap. Since
  D-008 this gap is in scope: the real myCobot 280 will be used to measure it. Simulation results alone do not show
  real-world performance.

## 10. Original project brief (verbatim, 2026-10-25)

This was the original `README.md` before the 2026-10-29 setup, preserved exactly:

```markdown
# Reinforcement Learning in Isaac Lab

## Goal
Own a reinforcement learning training loop end to end. This fills the one real gap in my resume.

## What this project is about
Use NVIDIA Isaac Lab to train a robot locomotion policy with PPO: first on a stock task, then on an environment and reward function I write myself. I then run an actual experiment on how training works, so the project produces a measured finding as well as a trained policy.

## Requirements
- Nothing to buy.
- Needs an NVIDIA GPU (my PyTorch CUDA build suggests I have one).

## Build order
1. Install Isaac Lab
2. Run a stock locomotion task on an existing asset (ANYmal or Unitree)
3. Write my own environment and reward function
4. Train with PPO
5. Study one real question, such as:
   - a domain-randomization ablation
   - reward shaping
   - sample efficiency

## Result / deliverable
A policy I trained, plus a measured finding about how I trained it.

## Phase 2 (optional, only after Phase 1 works)
Build a physical legged robot, port the policy to it, and measure the sim-to-real gap.
- Cost: ~$300–500 in servos
- Hexapod = 18 servos; quadruped = 12 servos. The quadruped is harder and worth more.
- Alternative: point the policy at the mecanum robot (Project 1) instead, where sim-to-real transfer is far more tractable.
```

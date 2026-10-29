# Project Background: isaac-sim-rl

Durable context: why the project exists, what success means, the relevant background, and the constraints.
The current state is in [PROJECT_STATUS.md](PROJECT_STATUS.md). This file changes slowly.
Labels used here: **Fact** (established or verified), **Hypothesis** (believed but unverified), **Proposal** (an approach not yet decided).

## 1. Motivation and intended outcome

- **Fact (from the brief):** the goal is to "own a reinforcement learning training loop end to end", which fills a gap
  in the author's résumé.
- **Fact (from the brief):** the deliverable is "a policy I trained, plus a measured finding about how I trained it".
  A trained policy alone is not the goal. The project must also produce a controlled, measured result.
- This is project 3 of a series by the same author. Project 1 is a mecanum-wheel SLAM robot, which is relevant to the
  Phase 2 sim-to-real option. Project 2 is a wind tunnel.

## 2. Task definition and success criteria

- **Fact (from the brief):** the task is legged locomotion, trained with PPO in Isaac Lab, first on a stock task with an
  existing asset (ANYmal or Unitree), then on an environment and reward function written for this project.
- **Proposal:** the stock task should be velocity-command tracking on flat terrain, the standard first task in
  Isaac Lab's locomotion suite. Rough terrain comes later.
- **Open:** quantitative success criteria are not defined yet. Candidate metrics, to be finalized before the first real
  evaluation:
  - linear and angular velocity-tracking error under commanded velocities
  - the fraction of episodes that end in a fall or termination
  - mean episode length and return on a fixed evaluation seed set
- **Fact (from the brief):** the research question will be one of a domain-randomization ablation, reward shaping, or
  sample efficiency. It is not chosen yet.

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
- Key concepts this project will work with:
  - Observation space: proprioception, velocity commands, and possibly a height scan.
  - Action space: usually joint-position targets tracked by PD controllers.
  - Reward terms: tracking rewards plus regularization penalties on torque, action rate and foot slip.
  - Termination conditions.
  - Control decimation: the policy acts at a lower rate than physics steps.
  - Domain randomization: friction, mass and pushes.
  - Curriculum.

## 4. Environment and framework choices

- The simulator is NVIDIA Isaac Lab (D-001, Accepted). The version and backend are Open (D-005); the leaning is
  Isaac Lab 3.0.0 with Newton for headless training.
- The PPO library is RSL-RL (D-007, Tentative).
- Training outputs stay out of Git and are recorded in the experiment log (D-003, Accepted).

## 5. Design constraints

- **Fact (from the brief):** nothing is to be bought for Phase 1.
- **Fact:** the work happens on one Windows 11 laptop (details in [docs/environment_setup.md](docs/environment_setup.md)).
- **Fact:** agents never push to GitHub. The user reviews and pushes every change (D-002).
- **Fact:** results must be reproducible from recorded commands, revisions, configurations and seeds (D-003).

## 6. Hardware and compute limitations

All verified on 2026-10-29:

- The GPU is an NVIDIA GeForce RTX 5070 Laptop GPU with **8 GB VRAM**, compute capability 12.0 (Blackwell). Isaac Sim 6.2
  documents 16 GB VRAM (RTX 4080) as its minimum and says GPUs under 16 GB "may be insufficient" for complex scenes.
  - **Hypothesis:** headless, Kit-less Newton training without cameras needs much less VRAM, so 8 GB should be enough
    for a moderate number of environments on proprioceptive locomotion tasks. This is untested and must be measured.
- RAM is 31.7 GB, at Isaac Sim's documented 32 GB minimum.
- The CPU is an i9-14900HX with 24 cores and 32 threads. This is not expected to be a bottleneck for GPU-parallel training (hypothesis).
- The laptop also has an Intel UHD integrated GPU.
  - **Hypothesis:** GUI and rendering apps may need to be pinned to the NVIDIA GPU in Windows graphics settings.
    Headless training should not be affected.
- The driver is 592.15, older than the 595.97 Isaac Lab 3.0.0 lists for Windows. It must be updated before installation.

## 7. Research and technical references

- Isaac Lab repository and releases: https://github.com/isaac-sim/IsaacLab · https://github.com/isaac-sim/IsaacLab/releases
- Isaac Lab installation (3.0): https://isaac-sim.github.io/IsaacLab/main/source/isaaclab/installation.html
- Isaac Sim 6.2 requirements: https://docs.isaacsim.omniverse.nvidia.com/6.2.0/installation/requirements.html
- PPO: arXiv:1707.06347 · massively parallel locomotion: arXiv:2109.11978 · Orbit: arXiv:2301.04195

## 8. Previous approaches and lessons learned

- None yet. Training has not started.
- Setup lesson (2026-10-29): the brief assumed a CUDA PyTorch build was installed, but only a CPU build exists (`torch 2.13.0+cpu`
  in Python 3.11). The GPU itself is present. Do not infer the environment from notes; check it with commands.

## 9. Known simulation limitations and assumptions

- **Hypothesis:** GPU-parallel physics is generally not bit-for-bit deterministic across runs, even with the same seed.
  Comparisons must therefore use several seeds and report the spread. Check this on the first repeated short run.
- **Fact:** a policy that trains well in simulation can still fail on hardware because of the sim-to-real gap, which is the
  subject of the optional Phase 2. Simulation results alone do not show real-world performance.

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

# Decisions: isaac-sim-rl

A chronological record of significant technical decisions. Never delete an entry. When a decision changes,
mark the old one `Superseded`, link to its replacement, and add the replacement as a new entry.

**Status values:** `Accepted` (in force) · `Tentative` (proposed, being acted on, not final) · `Open` (question
recorded, no decision yet) · `Superseded` (replaced; see link) · `Rejected` (considered and turned down).

---

### D-001: Use Isaac Lab and PPO for legged locomotion, stock task first

- **Date:** 2026-10-25 (from the original project brief, preserved in [PROJECT_BACKGROUND.md](PROJECT_BACKGROUND.md))
- **Status:** Accepted
- **Question:** Which simulator, algorithm and task should the project use to own an RL loop end to end?
- **Decision:**
  - Use NVIDIA Isaac Lab and train a locomotion policy with PPO.
  - Start with a stock task on an existing asset (ANYmal or Unitree).
  - Then write an environment and reward function in this repo.
  - Then study one question, such as a domain-randomization ablation, reward shaping or sample efficiency.
- **Rationale:** Isaac Lab trains many parallel environments on one GPU, ships reference locomotion tasks, and is a
  widely used robot-learning framework. Starting from a stock task separates installation problems from problems in our own code.
- **Alternatives:** none recorded in the brief.
- **Evidence:** the user's brief.

### D-002: Project knowledge lives in the repository; agents never push

- **Date:** 2026-10-29
- **Status:** Accepted
- **Question:** How should work continue across AI sessions without losing context?
- **Decision:**
  - Keep the current state in [PROJECT_STATUS.md](PROJECT_STATUS.md) and the tasks in [TODO.md](TODO.md).
  - Keep runs in [docs/experiment_log.md](docs/experiment_log.md) and one log per session in `docs/sessions/`.
  - Agents start with `/catchup` and end with `/wrap`.
  - Agents may fetch and fast-forward but never push, never force and never commit without explicit authorization.
    The user reviews and pushes manually. `.claude/settings.json` denies `git push`, `git clean` and `git reset --hard`.
- **Rationale:** this was the user's requirement. Separating the current state from history means a new agent reads two
  files to start, not every past session.
- **Alternatives:** relying on conversation history or memory (rejected: it is lost between agents).
- **Evidence:** the user's setup request of 2026-10-29.

### D-003: Training outputs stay out of Git; Git LFS only for a deliberately published final policy

- **Date:** 2026-10-29
- **Status:** Accepted
- **Question:** How should checkpoints, logs, recordings and datasets be handled?
- **Decision:**
  - `.gitignore` excludes the following outputs: `logs/`, `outputs/`, `runs/`, `wandb/`, `videos/`, `checkpoints/`
    and `exported/`.
  - It also excludes model files (`*.pt`, `*.pth`, `*.ckpt`, `*.onnx`, `*.jit`, `*.safetensors`), TensorBoard
    events, datasets and videos.
  - Each run is recorded in the experiment log with its folder path and the information needed to reproduce it.
  - Git LFS 3.7.1 is installed but not configured. Use it later only to publish one small final exported policy, and
    only as a deliberate decision.
- **Rationale:** checkpoints are large, numerous and regenerable. GitHub rejects files over 100 MB, and LFS storage is quota-limited.
  Reproducibility comes from recording the code revision, command, config and seed, not from storing every binary.
- **Alternatives:**
  - Committing checkpoints: rejected.
  - LFS for all checkpoints: rejected as too heavy.
  - External storage such as cloud drives or W&B artifacts: still open for later.
- **Evidence:** `audit_project.sh` flags any large or model file that Git would publish.

### D-004: GitHub repository `isaac-sim-rl`, created private

- **Date:** 2026-10-29
- **Status:** Accepted
- **Question:** Where does the project live online?
- **Decision:** `https://github.com/nuhshaheer-2007/isaac-sim-rl`, created **private** and empty, with the description
  "Reinforcement learning development, simulation environments, training, and evaluation in NVIDIA Isaac Sim."
  It is the `origin` remote, and the branch is `main`.
- **Rationale:** the name was requested by the user, and no existing repo served this project (checked with `gh repo list`).
  Private is the reversible choice and matches the user's other new project repo (`slam-robot`). The user can make it
  public with `gh repo edit nuhshaheer-2007/isaac-sim-rl --visibility public --accept-visibility-change-consequences`.
- **Alternatives:** public from the start (deferred to the user).
- **Evidence:** `gh repo view` reports `"visibility":"PRIVATE","isEmpty":true`.

### D-005: Isaac Lab version and physics backend

- **Date:** 2026-10-29
- **Status:** Open
- **Question:** Which Isaac Lab and Isaac Sim versions, and which physics backend, should be used on this Windows laptop with
  an 8 GB Blackwell GPU?
- **Options** (facts from official docs fetched 2026-10-29; none tested on this machine):
  - **A. Isaac Lab 3.0.0 with Newton, without Isaac Sim (Kit-less).** This is Isaac Lab 3.0's default. It uses
    Python 3.12, PyTorch 2.11 with CUDA 13.0, Warp 1.17, Newton 1.6.1 and RSL-RL 5.5.1, and it supports Windows 11.
    - For: it is NVIDIA's recommended baseline for new projects, and with no RTX renderer it is plausibly lighter
      on 8 GB VRAM (hypothesis).
    - Against: it went GA on 2026-10-20, so it has few community examples yet. The API changed from 2.x (quaternion
      order is now XYZW, data properties return ProxyArray), and not every task may have a Newton preset.
  - **B. Isaac Lab 3.0.0 with Isaac Sim 6.2 (PhysX, RTX rendering).**
    - For: the full stack, including cameras, Kit tools and the ROS bridge.
    - Against: Isaac Sim lists an RTX 4080 with 16 GB VRAM and 32 GB RAM as its minimum.
  - **C. Isaac Lab 2.3.x with Isaac Sim 5.1.**
    - For: a mature API with many tutorials.
    - Against: it is the previous generation. Forum reports describe Blackwell problems on older Isaac Sim versions and
      one GUI crash on an RTX 5070 Ti with Isaac Sim 5.1 (single report, not official).
- **Leaning:** A for training, with B added only if a need appears. This must be confirmed by the user and validated by the
  Cartpole smoke test.
- **Evidence:** https://github.com/isaac-sim/IsaacLab/releases ·
  https://isaac-sim.github.io/IsaacLab/main/source/isaaclab/installation.html ·
  https://docs.isaacsim.omniverse.nvidia.com/6.2.0/installation/requirements.html

### D-006: Install Isaac Lab and keep training logs outside OneDrive

- **Date:** 2026-10-29
- **Status:** Tentative
- **Question:** Where should Isaac Lab and its training outputs live?
- **Decision (proposed):** clone Isaac Lab to `C:\dev\IsaacLab` (outside OneDrive, no spaces), and let training runs
  write to its `logs/` folder. This repo keeps only project code and documents. If project code later runs from this repo,
  configure its log directory outside OneDrive, or move the repo.
- **Rationale:**
  - Training writes many large files continuously. OneDrive would upload them and may hold file locks (hypothesis based
    on general OneDrive behavior, not observed here).
  - The current repo path contains spaces, which some build and launch scripts mishandle (hypothesis, not tested
    with Isaac Lab 3.0).
- **Alternatives:**
  - Keep everything in this OneDrive folder.
  - Move this repo to `C:\dev\isaac-sim-rl` (the user's call).
- **Evidence:** the repo path is `C:\Users\nuhbm\OneDrive\Desktop\nuhs projects\3 - RL in Isaac Lab` (verified).
  Windows long paths are already enabled (`LongPathsEnabled=1`, verified), and Isaac Lab requires them on Windows.

### D-007: RL library: RSL-RL for PPO

- **Date:** 2026-10-29
- **Status:** Tentative
- **Question:** Which PPO implementation should be used?
- **Decision (proposed):** RSL-RL, the library Isaac Lab's own documentation uses in its training examples
  (`isaaclab train --rl_library rsl_rl ...`). Isaac Lab 3.0.0 pins version 5.5.1.
- **Rationale:** it is the default path in Isaac Lab's docs, and it was designed for massively parallel legged-locomotion
  training (Rudin et al. 2021; see PROJECT_BACKGROUND.md).
- **Alternatives:** skrl, RL-Games and Stable-Baselines3, all of which Isaac Lab supports.
- **Evidence:** documentation only; it has not been run here. This becomes Accepted once the locomotion task trains with it.

# Decisions: isaac-sim-rl

A chronological record of significant technical decisions. Never delete an entry. When a decision changes,
mark the old one `Superseded`, link to its replacement, and add the replacement as a new entry.

**Status values:** `Accepted` (in force) · `Tentative` (proposed, being acted on, not final) · `Open` (question
recorded, no decision yet) · `Superseded` (replaced; see link) · `Rejected` (considered and turned down).

---

### D-001: Use Isaac Lab and PPO for legged locomotion, stock task first

- **Date:** 2026-10-25 (from the original project brief, preserved in [PROJECT_BACKGROUND.md](PROJECT_BACKGROUND.md))
- **Status:** Superseded by [D-008](#d-008-use-the-mycobot-280-robot-arm-instead-of-legged-locomotion) on 2026-11-17.
  Isaac Lab and PPO still apply; legged locomotion was dropped in favor of the user's myCobot 280 arm.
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
- **Decision:** `https://github.com/nuhshaheer/isaac-sim-rl`, created **private** and empty, with the description
  "Reinforcement learning development, simulation environments, training, and evaluation in NVIDIA Isaac Sim."
  It is the `origin` remote, and the branch is `main`.
- **Rationale:** the name was requested by the user, and no existing repo served this project (checked with `gh repo list`).
  Private is the reversible choice and matches the user's other new project repo (`slam-robot`). The user can make it
  public with `gh repo edit nuhshaheer/isaac-sim-rl --visibility public --accept-visibility-change-consequences`.
- **Note (2026-11-17):** the repo was created under the account name `nuhshaheer-2007`. The user later renamed the account
  to `nuhshaheer`. The decision itself is unchanged; GitHub redirects the old URL (`gh repo view` on both names, 2026-11-17).
- **Alternatives:** public from the start (deferred to the user).
- **Evidence:** `gh repo view` reports `"visibility":"PRIVATE","isEmpty":true`.

### D-005: Isaac Lab version and physics backend

- **Date:** 2026-10-29 (decided 2026-12-18)
- **Status:** Accepted (the user, 2026-12-18): Isaac Lab 3.0, the `release/3.0.0` branch pinned at a recorded commit,
  with Newton physics and no Isaac Sim (option A).
- **Question:** Which Isaac Lab and Isaac Sim versions, and which physics backend, should be used on this Windows laptop with
  an 8 GB Blackwell GPU?
- **Decision (2026-12-18):**
  - Clone the `release/3.0.0` branch rather than the `v3.0.0` tag, to get the fixes backported since the release,
    including "Fix MJWarp resets with sparse state imports" (`fe9e1121d`). Its head on 2026-12-18 was `0e073af84`.
    Record the commit actually cloned in environment_setup.md section 1 and in every experiment entry. Do not pull it
    again without recording the new commit.
  - Physics: Newton (`physics=newton_mjwarp`), without the `isaacsim` extra. Add the `importers` extra for URDF
    conversion. Isaac Sim stays optional, and only if a need appears.
  - Not `main`: it changes daily, has already dropped features 3.0.0 has (the `isaacsim` extra on 2026-12-12), and
    lists driver 595.97.
  - Driver: the 3.0.0 docs ask for 580.88 or newer on Windows, and the machine has 592.15. `audit_project.sh`'s
    threshold follows this decision.
  - Evidence: the 2026-12-18 re-check in [docs/environment_setup.md](docs/environment_setup.md) section 2.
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
- **Status:** Accepted (the user, 2026-12-18): `C:\dev\IsaacLab`.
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
- **Status:** Accepted (2026-12-26): its condition, the full Franka reach run, was met by EXP-007
- **Question:** Which PPO implementation should be used?
- **Decision (proposed):** RSL-RL, the library Isaac Lab's own documentation uses in its training examples
  (`isaaclab train --rl_library rsl_rl ...`). Isaac Lab 3.0.0 pins version 5.5.1.
- **Rationale:** it is the default path in Isaac Lab's docs, and it was designed for massively parallel legged-locomotion
  training (Rudin et al. 2021; see PROJECT_BACKGROUND.md).
- **Alternatives:** skrl, RL-Games and Stable-Baselines3, all of which Isaac Lab supports.
- **Evidence:** documentation only; it has not been run here. This becomes Accepted once the first real task (now the
  arm reach task, D-008) trains with it.
- **Follow-up (2026-12-18):** RSL-RL 5.5.1 has now run Cartpole (EXP-001) and the Franka reach (EXP-002 to EXP-006) here. In
  EXP-006's 100 iterations the training success rate rose from 0 to about 0.21. It stays Tentative until the full Franka run.
- **Follow-up (2026-12-26):** EXP-007 trained the Franka reach in full, with a training success rate of 1.00 over its last 50 iterations.

### D-008: Use the myCobot 280 robot arm instead of legged locomotion

- **Date:** 2026-11-17
- **Status:** Accepted for the switch to the arm, and for the build order (the user, 2026-12-18). Step 2, the stock
  Franka reach task, is a one-time pipeline test, not a phase of its own. Step 3's task is refined by D-012.
- **Supersedes:** [D-001](#d-001-use-isaac-lab-and-ppo-for-legged-locomotion-stock-task-first).
- **Question:** Which robot and task should the project train, given that the user owns an Elephant Robotics myCobot 280
  and that the aim is to learn RL and Isaac Lab?
- **Decision:**
  - Keep NVIDIA Isaac Lab and PPO, unchanged from D-001.
  - Drop legged locomotion. The user said on 2026-11-17: "we can do it with the 6 dof arm, we dont need to have a walking policy".
  - The target robot is the user's myCobot 280, a 6-DOF desktop arm. The first task of our own is reaching: move the
    end effector to a target position.
  - Build order (Tentative, proposed by the agent on 2026-11-17):
    1. Install Isaac Lab and run the Cartpole smoke test.
    2. Train a stock arm task (a Franka reach task) to learn the pipeline on a known-good setup.
    3. Write a myCobot 280 reach environment and reward in this repo (import its URDF), then train and evaluate it in simulation.
    4. Bring up the real arm (power, Python control) and measure its command rate, latency and accuracy. These numbers
       set the simulated control rate and the randomization ranges.
    5. Research question (proposed): does domain randomization reduce the sim-to-real gap, measured as reach error on
       the real arm? The fallback, if the hardware is not ready, is a simulation-only reward-shaping or sample-efficiency study.
- **Rationale:**
  - The user's aim is to learn RL, Isaac Lab and related skills (stated 2026-11-17); the robot is a means to that.
  - A robot the user already owns makes real sim-to-real testing possible, which a walking policy would not have had in Phase 1.
  - Importing a custom robot into Isaac Lab is a core skill that the stock walking tasks would skip.
  - Reach tasks are small, so they should fit 8 GB of VRAM more easily than locomotion (hypothesis, not measured).
- **Costs and risks:**
  - Reaching is simpler RL than walking, with less reward design.
  - The myCobot's hobby-grade servos take position commands only, with limited accuracy and command rate (untested here).
  - The user has no power adapter or cables for it, so a small purchase is needed. The original brief planned to buy nothing in Phase 1.
- **Alternatives:** keep legged locomotion (D-001), turned down by the user.
- **Evidence:** the user's statements in the 2026-11-17 session. The facts about Isaac Lab 3.0's arm tasks, the myCobot
  URDF and the `pymycobot` library are from general knowledge and untested here.
- **Follow-up (2026-12-18):** the task is refined by [D-012](#d-012-task-point-a-tip-at-a-target-while-avoiding-a-box-with-positions-given-as-numbers):
  pointing a tip at a target while avoiding a box. The rest of D-008 is unchanged.

### D-009: Operating system: Windows 11 first, Linux dual boot only if needed

- **Date:** 2026-11-17
- **Status:** Accepted (the user, 2026-12-18). It was the agent's recommendation in answer to the user's question
  about a Linux dual boot. The switch triggers below still apply.
- **Question:** Should Isaac Lab run on Windows 11, or on a Linux install dual-booted on this laptop?
- **Decision (proposed):** install and train on Windows 11. Set up a Linux dual boot only if one of these happens:
  - the Cartpole or a later smoke test fails with an error specific to Windows
  - a feature the project needs is Linux-only
  - training speed is clearly poor and Windows is the likely cause

  If the project switches, it switches before the first baseline training run, so that every recorded experiment runs on one OS.
- **Rationale:**
  - Isaac Lab 3.0.0 lists Windows 11 x86_64 as supported (official docs, untested here).
  - The planned headless Newton setup (D-005, option A) avoids Isaac Sim's GUI and rendering, where most reported
    Windows problems are.
  - A dual boot on this laptop has costs (general knowledge, untested here): Device Encryption may be on, so the recovery
    key is needed; Secure Boot requires signing the NVIDIA driver; the hybrid Intel + NVIDIA graphics need setup; and a
    Blackwell GPU needs recent Linux drivers and kernels.
  - Linux does not change the hard limits: 8 GB of VRAM and 31.7 GB of RAM.
- **Alternatives:**
  - Linux dual boot now: Ubuntu is Isaac Lab's main platform, with more tutorials and bug reports. It might leave a
    little more VRAM free (hypothesis, not measured).
  - WSL2: not evaluated.
- **Evidence:** C: had 278 GB free on 2026-10-29 ([docs/environment_setup.md](docs/environment_setup.md) section 1),
  enough for a Linux partition if one is needed.

### D-010: Real-arm power and mounting: a 12 V 5 A wall adapter and a 3D-printed LEGO Technic mount

- **Date:** 2026-12-07
- **Status:** Accepted for the power supply (the user ordered an adapter on 2026-12-07). The mount is Accepted since
  2026-12-26, when it was built and passed a slow full-reach test.
- **Question:** The user's myCobot 280 M5 came with none of its kit accessories. How should it be powered and held down?
- **Decision:**
  - **Power:** a mains wall adapter rated 12V DC, 5A (60W), with a 5.5 × 2.1 mm center-positive barrel plug, UL or ETL
    listed. A higher current rating is acceptable; a lower one is not. Not a battery pack.
  - **Mount:** a 3D-printed plate that the arm attaches to with the user's blue LEGO Technic friction pins, clamped or
    fixed to the desk. The official G Base, which clamps to the desk edge, is the fallback.
  - **No gripper:** the reach task does not need one.
- **Rationale:**
  - The base label reads "12V 60W" (the user, 2026-12-07), which matches Elephant Robotics' spec sheet (DC 12V, 5A, 60W).
    The label settles the contradiction in Elephant Robotics' parameters page, which also mentions an 8.4 V adapter.
  - The battery pack the user had found, the Talentcell YB1206000, supplies at most 3 A at 12 V according to the
    manufacturer's answer on a seller page, below the arm's 5 A rating. Its output also falls from 12.6 V to 9.0 V as
    it drains. A sagging supply would add an uncontrolled variable to the real-arm measurements that set the simulated
    control rate and the randomization ranges (D-008, step 4).
  - The arm sits next to the laptop, so a battery would bring no portability benefit.
  - The user can 3D print and has spare LEGO Technic pins, and the official bases also attach with LEGO connectors.
    Building the mount saves the cost of a base.
- **Alternatives:**
  - The Talentcell battery pack: rejected for the reasons above.
  - The official G Base (about $66–70 in search-result snippets on 2026-12-07; not checked on the listing): kept as the
    fallback.
  - The official Flat Base: considered; it was not checked whether it can be fixed to the desk.
- **Evidence:** the user's statements in the 2026-12-07 session. The specification sources are listed in
  [docs/environment_setup.md](docs/environment_setup.md) section 9. The socket size and polarity are not confirmed yet.
- **Follow-up (2026-12-12):** the adapter arrived (SANSUN brand, 12V 5A, according to the user). On the arm's first
  power-up one servo overheated and a capacitor inside it burst. Whether the adapter played a part is not determined
  (PROJECT_STATUS.md section 11). The decision itself, a 12 V 5 A wall adapter, is unchanged; this particular adapter
  must not be used again until its polarity and plug fit are confirmed.
- **Follow-up (2026-12-16):** the SANSUN adapter measured +12.24 V unloaded (the user's multimeter) and runs a second
  280 M5, arm B, normally: no heat, a steady adapter light, and servo voltages of 12.2–12.3 V. So it most likely did
  not cause the 2026-12-12 failure, which is classified as a fault inside arm A's joint 3 servo (PROJECT_STATUS.md
  section 11). It is cleared for use with the power-up checks in [docs/training_protocol.md](docs/training_protocol.md)
  section 17. Its polarity symbol and model number are still unread. The mount is still Tentative and not built; it
  now gates every arm B motion larger than turning joint 6.
- **Follow-up (2026-12-25 and 2026-12-26):** the mount is designed (`cad/mount/`). It stays Tentative until it is tested on the arm.
  - The user asked for a copy of Elephant Robotics' G Shape Base and offered two options: holes for separate pins, or pins
    printed as part of the base. The agent recommended separate pins, because printed pins snap along the print layers and a
    broken one would mean reprinting the base. The user accepted the design by printing it.
  - It follows the official G Base mesh (150 × 110 × 32 mm, two identical halves, the same pin grid and bolt positions), with
    4 mm plates instead of 2.5 mm, because filament prints flex more than the original's resin (general knowledge, untested here).
  - Two halves let each one print flat without supports. The simpler alternative, one solid plate of about 8 mm with the
    clamps on its ends, was offered; the clamps would sit nearer the arm.
  - The pin holes are 5.0 mm (the user, 2026-12-26). The first version had 4.9 mm.
- **Follow-up (2026-12-26, later):** the user bolted the halves, attached arm B with 8 pins, clamped the base to a table and ran a slow
  full-reach test forward, left and right. It held; the table shook very slightly on one move. Sideways at ±90°, backwards and
  faster moves are untested (environment_setup.md section 9).
- **Follow-up (2026-12-27):** the user moved the mount to the middle of the table's longer side, because the arm is too short to use the long
  direction. The slow test has not been repeated there.

### D-011: Real-arm control from a separate Python 3.12 venv with `pymycobot`

- **Date:** 2026-12-16
- **Status:** Tentative. Created this session with the user's approval; revisit when the policy-deployment script is written.
- **Question:** Where should the Python code that talks to the real myCobot run, before Isaac Lab is installed?
- **Decision:**
  - A dedicated venv at `C:\dev\mycobot-venv`, made with the python.org Python 3.12.2 (`py -3.12 -m venv`), holding
    Elephant Robotics' `pymycobot` (4.0.8 on 2026-12-16).
  - The scripts that use it live in this repo under `hardware/mycobot/`, and are run with that venv's `python.exe -I`.
- **Rationale:**
  - Python 3.12 matches Isaac Lab 3.0's Python. The policy-deployment script will probably need PyTorch and
    `pymycobot` together, so matching versions now avoids a mismatch then.
  - A separate venv keeps the user's other Pythons (conda, pixi, python.org) unchanged (environment_setup.md section 4)
    and lives outside OneDrive (D-006's reasoning).
- **Alternatives:**
  - Python 3.14, the py launcher's default: the user asked about it on 2026-12-16; the agent recommended 3.12 instead,
    and the user did not object. 3.14 is very new, packages may not support it yet, and it does not match Isaac Lab.
  - Installing `pymycobot` into Isaac Lab's uv environment: not possible yet, since Isaac Lab is not installed. Revisit
    once it is, for the deployment script.
  - The conda `base` environment: rejected, to avoid changing an environment other projects use.
- **Evidence:** the pip output and the `read_arm_state.py` run of 2026-12-16 (session log 2026-12-16).

### D-012: Task: point a tip at a target while avoiding a box, with positions given as numbers

- **Date:** 2026-12-18
- **Status:** Superseded by [D-014](#d-014-task-buzz-wire-game-guide-a-ring-along-a-3d-printed-track) on 2026-12-27. It was Accepted
  on 2026-12-18 (the user: "i think we can just to straight pointing around a box").
- **Refines:** [D-008](#d-008-use-the-mycobot-280-robot-arm-instead-of-legged-locomotion)'s task, "reaching". The rest
  of D-008 is unchanged.
- **Question:** Which task should the policy learn: plain pointing, pointing around an obstacle, or grasping with a gripper?
- **Decision:**
  - The policy moves a 3D-printed pointer tip on the joint 6 flange to a target position while avoiding a box on the
    desk. The user designs the tip (TODO P0-hardware).
  - The positions of the target and the box, and the box's size, are given to the policy as numbers, with no camera.
    In simulation they are randomized every episode. On the real arm they are measured on a printed grid and typed in.
  - The baseline is the arm's built-in `send_coords`, which works out the joint angles itself (inverse kinematics) and
    does not plan around obstacles.
  - Grasping, and the user's idea of a gripper driven by joint 6, are deferred (TODO backlog).
- **Rationale:**
  - Plain pointing is already solved by the arm's built-in inverse kinematics. With a box in the way, the policy has to
    learn something the built-in command cannot do.
  - Numbers instead of a camera keep training in Newton without rendering, which should suit 8 GB of VRAM (hypothesis).
    They also keep perception out of the RL problem.
  - Grasping would add gripper hardware, contact simulation, finger joints tied to joint 6, and a stall load on the
    small wrist servo.
- **Alternatives:**
  - Plain pointing first: the agent's suggestion. The user chose to go straight to the box.
  - Grasping with a gripper driven by joint 6: deferred.
  - A camera on the end effector: rejected for now. The view moves with the arm, training from images needs rendering
    and Isaac Sim (16 GB VRAM listed as minimum), and the payload is 250 g. A fixed overhead camera reading ArUco
    markers is a later option; it would only replace typing the positions in.
- **Risks and plan (Tentative):**
  - Give the environment a switch that removes the box. Train with the box removed first, as a check that the pipeline
    learns at all. This is a config option, not a separate project.
  - A collision penalty can teach a policy to freeze rather than risk the box. A curriculum that starts with the box
    out of the way may be needed (general RL experience; hypothesis).
  - Detecting collisions in Isaac Lab 3.0 with Newton (contact sensors, or the distance to the box) is untested here.
    The URDF's collision shapes must be checked.
  - Evaluation needs a collision rate as well as the reach error. On the real arm, collisions are counted by eye (the
    user, 2026-12-18: "We can visually see if it collides").
  - On the real arm, use a soft box (cardboard or foam), so that a collision cannot damage the arm.
- **Evidence:** the user's statements in the 2026-12-18 session. In the installed `pymycobot` 4.0.8, `MyCobot280`
  inherits `send_coords(coords, speed, mode)` from `CommandGenerator`, at
  `C:\dev\mycobot-venv\Lib\site-packages\pymycobot\generate.py` line 191, with coordinates in mm and degrees
  (`grep` and `sed`, 2026-12-18). It has not been run on the arm.

### D-013: Simulation model: a scripted, corrected copy of the official 280 M5 URDF

- **Date:** 2026-12-26
- **Status:** Accepted (2026-12-27): its condition was met when the model imported into Isaac Lab and all six joints moved in simulation.
- **Question:** Where should the simulated myCobot come from, and how should the official file's problems be fixed?
- **Decision:**
  - Generate `assets/mycobot_280_m5/` from Elephant Robotics' official files (commit `98fe056bdb9c`) with `build_urdf.py`, and test it
    with `check_urdf.py`. Fix problems in the script, never in the generated files.
  - Use STL meshes, one convex hull per link for collisions, and names that match the firmware's joint numbers.
  - Estimate masses from hull volumes and the 0.85 kg total. Speed and torque limits are estimates until measured.
- **Rationale:** the official geometry agrees with arm B within 10 mm (2026-12-26). A script makes every change visible and repeatable.
- **Alternatives:** modelling the arm from CAD (more work, no known benefit); editing the URDF by hand (changes are easily lost).
- **Evidence:** the fixes and their reasons are in [assets/mycobot_280_m5/README.md](assets/mycobot_280_m5/README.md); check results are in
  the session log 2026-12-26-mycobot-urdf.

### D-014: Task: buzz wire game, guide a ring along a 3D-printed track

- **Date:** 2026-12-27
- **Status:** Accepted for the task, the 3D-printed track and its curved layout (the user: "lets do a 3d printed track", "the curved
  track works"). The sizes and the plan below are Tentative.
- **Supersedes:** [D-012](#d-012-task-point-a-tip-at-a-target-while-avoiding-a-box-with-positions-given-as-numbers).
- **Question:** Which task is more interesting than pointing a probe around a box, with the same arm and training setup?
- **Decision:**
  - The arm guides a closed ring, fixed to the joint 6 flange, along a track held in the air by a post at each end, without touching it.
  - The track curves around the front of the arm and zigzags up and down and side to side.
  - The policy is given the track's shape as numbers. There is no camera, so it cannot notice a track that has moved.
  - The real track is 3D-printed from the same shape as the simulated one, with a conductor along it. An Arduino Mega detects touches.
- **Starting values (Tentative; set at the top of `sim/buzz_track.py`):** a quarter circle at an average of 200 mm from the arm's centre;
  385 mm of track, 95 to 125 mm above the table; waves of 20 mm sideways and 15 mm up and down, slopes up to 34 degrees; ring 50 mm wide
  inside, its centre 80 mm from the flange. At 220 mm, the first choice, the outer bends were out of reach (`buzz_track.py`, 2026-12-27).
- **Rationale:**
  - The user found the pointing task not exciting enough.
  - It needs the ring's orientation as well as its position, so joint 6 matters, and touches are a countable sim-to-real measure.
- **Alternatives:** the box task with a straight or L-shaped probe; a run through hoops; pushing a puck; a gripper driven by the user's
  SM-S2309S servo; a track running away from the arm (much shorter, see Evidence); tracing the track by hand; a camera (possible later).
- **Risks and plan:**
  - One known track could be solved by path planning. Train on many random shapes, and test on shapes not used in training.
  - Order: move the ring to a point, follow a straight track, then gentle curves, then random shapes, then the real arm.
  - Check in simulation that the arm can follow the track before printing it.
- **Evidence:** an inverse-kinematics check of separate poses on the URDF (scratch script, 2026-12-27). At radius 220 mm every pose tested
  from -90 to +90 degrees was reachable, level and at 30 degree slopes, 100 and 150 mm above the table. A track running away from the arm
  was reachable only from about 80 to 240-260 mm when level, and less with slopes. Continuous motion and collisions were not checked.
  At the 200 mm starting values, `buzz_track.py` found a continuous, collision-free plan, and the simulated arm followed it both ways with
  0 touches and a smallest gap of 20.6 mm (`follow_track_test.py`, run by the user, 2026-12-27; docs/environment_setup.md section 8).

### D-015: Experiment: does training with real-arm errors reduce touches?

- **Date:** 2026-12-27
- **Status:** Accepted (the user: "yeah start adding the real arm errors"). The error sizes are Tentative.
- **Question:** What is the controlled experiment, and how is it kept fair?
- **Decision:**
  - Train two policies that differ only in the errors: `MyCobot-Buzz-Wire` (perfect arm) and `MyCobot-Buzz-Wire-Errors`. Same code revision,
    reward, tracks, seed and number of iterations.
  - Score both on the validation tracks, with and without errors. Later compare them on the real arm by counting touches.
  - The test tracks stay unused until the final score.
- **Rationale:** the first policy (EXP-010) made no touches on a perfect arm, so only errors can show a difference. Domain randomization is the
  experiment proposed in CLAUDE.md.
- **Alternatives:** comparing with EXP-010 directly was rejected, because the reward changed afterwards.
- **Risks:** all sizes except the motor offset are guesses. One seed per policy is weak evidence; repeat with more seeds if the difference is small.
- **First result (2026-12-28, one seed, short runs):** on arms with errors, 99.8% clean tries with practice on errors and 61.3% without (EXP-014,
  EXP-015). Almost all of it comes from the delay of the readings, whose size is a guess.
  Measured on arm B afterwards: 140 to 225 ms from order to visible movement, against 0 to 67 ms in these runs. So this result does not hold for
  the real arm yet; correct the delay and train both again.
- **Follow-up (2026-12-28):** the delay is corrected and the pace changed (D-016), so neither EXP-014 nor EXP-015 can be used any more. The version with
  errors is trained first (the user); the comparison needs a new perfect-arm run after that.
- **Evidence:** EXP-010 in [docs/experiment_log.md](docs/experiment_log.md); the sizes are listed in
  [docs/training_protocol.md](docs/training_protocol.md) section 3.

### D-016: The policy decides 20 times a second

- **Date:** 2026-12-28
- **Status:** Accepted (the user: "lets find a pace it can handle").
- **Question:** How many decisions a second should the policy make, now that arm B cannot keep up with the 30 used until EXP-015?
- **Decision:** 20 a second, in both versions of the game (`decimation` 6 in `sim/ring_task/env_cfg.py`). Every decision is one question and one
  order that names all six joints. The arm's refresh mode stays on: a new order replaces the old one.
- **Rationale:** at 20 a second nothing was lost. The limit is between 23 (nothing lost) and 24 (5% of the questions missed); at 30 about half were missed.
  A step of the simulator is 1/120 s, so 20 is an even 6 steps, and the next faster pace, 5 steps, is 24.
- **Alternatives:**
  - 21 to 23 a second: work too, but the delay is only about 6 ms shorter (100 to 101 against 107 ms), there is less room before the limit, and the
    simulator's step would have to change.
  - 15 a second: works too, with a longer delay (135 against 107 ms). The fallback if 20 fails in longer use.
  - Letting the arm save the orders and work through them in chunks (refresh mode off; the user's question): rejected. At 20 a second no order is lost, and
    a line of old orders would keep the arm from correcting a drift at once.
- **Consequences:** policies from before cannot be used or scored any more (`score_track_game.py` refuses them). The comparison of D-015 needs a new
  perfect-arm policy too. The weights of the one-off points changed from 30 and -150 to 20 and -100, for the same 1 and -5 points.
- **Evidence:** four runs of `stream_test.py` on arm B ([docs/environment_setup.md](docs/environment_setup.md) section 9). Measured with joint 6 moving only.

### D-017: Practise on tight arms too, and make shaking expensive

- **Date:** 2026-12-28
- **Status:** Accepted (the user: "yes make those two changes for the smaller rings").
- **Question:** How do we stop the policies for small rings from shaking (EXP-018, EXP-019)?
- **Decision:**
  - `MyCobot-Buzz-Wire-Errors`: a quarter of the practice arms has joints that do not stay behind, a quarter something in between, and half the
    measured 0.5 to 0.9 degrees (`tight_arms = 0.25`).
  - Both versions of the game: the penalty for jerky movement rises from -0.01 to -0.2 between iterations 150 and 300 (`StricterCfg.smoother`).
  - The scoring program keeps all arms at the measured 0.5 to 0.9 degrees, so new scores can be compared with those of EXP-016 to EXP-020. It has a
    new column, `shaky`: the share of joint orders that go the opposite way from the one before.
- **Rationale:** joints that stay behind hide small movements back and forth, and shaking cost almost nothing. The size was measured on joint 6 moving and joints
  1 to 3 at rest only, so a policy may not depend on it. Jerkiness before its weight was about 0.03 for smooth policies and 3.3 to 5.6 for the shaking
  ones on perfect arms. At -0.2 that is less than 0.01 against 0.7 to 1.1 points per second; moving ahead earns 2.
- **Alternatives:** -0.2 from the start was rejected. A beginner's random movements would cost more than touching and stopping, as in EXP-012.
- **Consequences:** every training from now on uses this, also for larger rings. EXP-017 (40 mm) stays usable: in a test without physics it was clean in 100% of
  tries on tight arms with each delay from 1 to 3 decisions. The 20 mm policy (EXP-019) had 82%, 0.1% and 39% there.
- **Evidence:** the EXP-017 entry in [docs/experiment_log.md](docs/experiment_log.md); `sim/check_track_game.py`, 69 checks. **Result (2026-12-28):** the two
  policies trained with it (EXP-021, EXP-022) no longer shake: about 1% of their orders turn back on perfect arms in a test without physics, against 64 to 70%
  before. In the exam: 0.8 and 2.2% shaky, 98.0 and 100% clean on perfect arms (before: 74.0 and 0.0%).

### D-018: How the policy runs on the real arm

- **Date:** 2026-12-28
- **Status:** Accepted (the user: "yes start writing the program for the real arm"). The details below are the agent's choices. Run on the arm twice, in the air, at full speed (EXP-023, 2026-12-28; EXP-024, 2026-12-29). Since 2026-12-30 also with a real ring and track (EXP-025 to EXP-029), with the corrections of [D-020](#d-020-correct-the-rings-45-degree-turn-in-software-and-let-the-program-choose-the-start-pose).
- **Question:** How do we let a policy trained in Isaac Lab move arm B, safely?
- **Decision:**
  - `sim/pack_policy.py` puts the network, one track and the arm's measurements into one file. `hardware/mycobot/policy_brain.py` does the sums of the game
    again with numpy only, so that the arm's own Python setup (D-011) needs neither torch nor Isaac Lab.
  - `sim/check_policy_brain.py` compares it with Isaac Lab. Run it after every change to what the policy sees or does.
  - The first runs are in the air, without a ring and a track, at a quarter, then half, then full speed.
  - Slow motion slows the policy's clock: it decides 5 or 10 times a second instead of 20, and each step is sent as 4 or 2 smaller ones. The arm always gets 20
    orders a second, and the policy sees the same kind of numbers as in training.
- **Rationale:** a policy only works with the numbers that it practised with. Making its steps smaller instead would show it lower speeds than it knows. Every
  order is at most 3 degrees, so the arm stops almost at once when the orders end, whatever the reason.
- **Alternatives:** torch in the arm's setup (large, and the track sums would still have to be written again); smaller steps for slow motion (see above).
- **Evidence:** `check_policy_brain.py`, 3871 decisions on 12 tracks: largest difference 0.000013 in what it sees and chooses. Rehearsals with a pretend arm
  (`play_policy.py --pretend`) at all three speeds, and 12 cases in which something goes wrong or the arm starts elsewhere, all ended as intended. The pretend arm is modelled on joint 6 only.

### D-019: The printed track: legs that slide into the mount, and five rods that lift out

- **Date:** 2026-12-28
- **Status:** Accepted on 2026-12-30: the parts are printed, fit, and were played on (EXP-025 to EXP-029). Before that Tentative. The shape is the user's idea; the sizes are the agent's.
- **Question:** How do we hold a printed track in exactly the place that the policy is told, and which tracks do we print?
- **Decision:**
  - The mount gets a new bottom half with a U-shaped slot in each front corner. Two separate legs with posts slide in, and the corner screws hold them.
  - The track is a separate rod with a square block at each end. Five rods fit the same posts: Easy, Medium, Hard, Extra hard and Brutal.
  - The numbers of the five tracks are in `sim/show_tracks.py`. The rods (`cad/track/build_rods.py`) and the policy (`pack_policy.py --show`) both use them.
  - The ring, its stick and its holder plate are one part, held by LEGO Technic pins like the mount. First ring: 40 mm, then 30 mm.
- **Rationale:** the policy cannot see the track, so the posts must be fixed to the arm's own base. Posts 282 mm apart leave room for tracks of 314 to 425 mm with real
  bends, which show more of what the policy can do (the user). A rod must lift out, because it has to go through a closed ring.
- **Alternatives:** posts on a new one-piece bottom half (too large for the 256 mm bed, or a short track); a track called Impossible (0 of 2000 tries clean, so
  Brutal replaced it: 38 of 200 with a 40 mm ring).
- **Consequences:** the mount must pass its slow test again. The height of the posts waits for the ruler test: our model and the firmware disagree by about 10 mm.
- **Follow-up (2026-12-30):** the user printed the legs before the ruler test, and the test then agreed with our model to about 1 mm, so they are right. The first real games used the 30 mm ring, not the
  40 mm one. The user said that the mount test had been repeated; its output was not seen.
- **Evidence:** 200 tries per track there and back without physics, with the arm's errors, policy EXP-022; clean tries with a 40 / 30 mm ring: Easy, Medium and Hard
  100 / 100%, Extra hard 98.5 / 67%, Brutal 19 / 1% (scratch script, 2026-12-28; not an evaluation). `cad/track/check_stand.py`: everything fits, smallest space between
  ring and stand 7.9 mm (2026-12-29). The first fit tests were a little loose (the user, 2026-12-29), so the leg slot went from 18.4 to 18.2 mm and the rod channel from 8.6 to 8.4 mm. The user chose to print the real parts without testing these sizes.

### D-020: Correct the ring's 45 degree turn in software, and let the program choose the start pose

- **Date:** 2026-12-30
- **Status:** Accepted. The agent's choices, made while the user was playing; all later laps used them.
- **Question:** the policy followed the real track well and still touched it. How do we fix that without training again?
- **Decision:**
  - `play_policy.py` turns joint 6 by 45 degrees more than the simulation says (`RING_TURN_DEG`, `turned()`). It changes the arm's description that the policy's sums use, so the policy itself sees
    the same ring in the same place as in training.
  - The program first plays two laps in its own sums. If the planned start pose leaves a 30 mm ring less than 4 mm of space, and the pose in which a lap ends is better, it begins there (`choose_start()`).
  - With `--stay` the ring may stay on the rod between laps only for a small and roomy move: at most 30 mm along the track and at most 45 degrees per joint. Otherwise the rod must come out.
- **Rationale:** the ring sat about 45 degrees turned about its own stick, and the holes in the end plate only allow quarter turns. On Brutal the ring can be at the start with the arm bent in different
  ways, and the policy soon left the planned one, with the ring on the rod.
- **Alternatives:** a new ring plate with its holes turned by 45 degrees (another print, and the cause is not known yet); setting joint 6's zero again in the arm (changes the arm itself); training again with
  more start poses (not needed for these tracks).
- **Consequences:** the correction is right only while the ring's plate sits in the holes used on 2026-12-30, or half a turn away. A quarter turn off, the ring would lie along the rod. If the cause is found, the
  correction belongs in the arm's model instead (TODO P3).
- **Evidence:** a camera fit to three video frames: best at -50, -40 and -40 degrees. Hard: 4 to 7 touches a lap before (EXP-025), none heard in seven laps after (EXP-026). Brutal: a long touch in each of
  three laps before (EXP-028), none heard in eight laps after (EXP-029). On 1885 recorded readings the corrected program decides the same as before.

### D-021: Take the Claude line out of the commit messages, with one force push

- **Date:** 2026-12-30
- **Status:** Accepted (the user: "yes, back it up and take claude out")
- **Question:** GitHub listed Claude as a contributor. Why, and how can that be undone safely?
- **Decision:**
  - Six commits of 2026-12-28 and 2026-12-29 ended with `Co-Authored-By: Claude`, from commit commands that Claude had given to the user. The line is removed, and must not come back (CLAUDE.md, Git rules).
  - This rewrites the last 8 commits, so GitHub needs one force push. The user does it, once, with `--force-with-lease`, which refuses if GitHub has something else than expected. It is an exception: the rule
    "never force anything" stays.
- **Consequences:** those 8 commits have new numbers. The documents use the new ones. Older records outside this repository, such as the training run folders, may still name the old ones:

  | Old | New |
  |---|---|
  | `026154d` | `c663eae` |
  | `f740577` | `0b132b4` |
  | `c9639ba` | `3e201dd` |
  | `476504a` | `64eb431` |
  | `ddeb060` | `edb09fb` |
  | `96cf1e8` | `e7c921f` |
  | `915547e` | `0531138` |
  | `c3a25a7` | `f6229df` |

- **Evidence:** all 19 commits are there; files, dates, authors and the rest of the messages are the same as before (compared commit by commit). Backup of the old history:
  `C:\dev\backups\isaac-sim-rl_before-cleanup_2026-12-30.bundle`, restored once as a test.

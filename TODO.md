# TODO: isaac-sim-rl

**Last updated:** 2026-12-26

Prioritized task list. Keep it consistent with [PROJECT_STATUS.md](PROJECT_STATUS.md). `/wrap` updates it at the end of every session.
Each task has a **Done when** line: the evidence that proves it is finished. Tasks marked **(user)** need the user's own action.

The plan follows D-008 (2026-11-17): a 6-DOF arm, the user's myCobot 280, instead of legged locomotion. D-012
(2026-12-18) sets the task: point a tip at a target while avoiding a box. **Rough effort estimate** (the agent's
guess on 2026-11-17, not measured): about 50–110 hours of the user's time in total. The breakdown is in the
[2026-11-17 session log](docs/sessions/2026-11-17-catchup-and-mycobot-arm-pivot.md).

**How tests are run (the user, 2026-12-18):** the user types the commands for tests and training runs in their own
PowerShell. The agent walks them through each one: what each part does, what output to expect and how to read it.
The agent then records the result. The user wants to learn every step.

## P0: Housekeeping (user, a few minutes)

Nothing open (2026-12-18).

## P0-hardware: Get the myCobot 280 ready (user; can run alongside P1 and P2)

Two arms, both myCobot 280 M5 (PROJECT_STATUS section 4). **Arm B** (given to the user on 2026-12-16) works and is
the project's real arm. **Arm A** (the first) has a failed joint 3 servo and stays unpowered.

- [ ] **Assemble and test the desk mount for arm B (user): D-010.** This gates every motion larger than turning joint 6.
  The design is done (2026-12-25, `cad/mount/`) and the user reported it printing on 2026-12-26. The user wants to avoid
  damaging arm B (2026-12-16).
  - Print: plate 2 of `cad/mount/mycobot-base_P1S_5.0mm.3mf`, two identical halves (sliced estimate: 6 h 24 min, 177 g).
  - Join: four M3 × 25 mm socket-head bolts and four M3 nuts. Flip one half end to end, so that every bolt hole has a round
    recess on one side and a hexagon on the other. The user has not confirmed having the bolts; epoxy on the posts is the
    fallback.
  - Attach: push LEGO Technic friction pins in from the side with the shallow rings, at least 8 of them including the grid's
    corners. Use real pins, not printed ones.
  - Clamp the bottom plate to the desk. The gap between the plates is 24 mm high.
  - Check that the power socket, the USB-C port and the M5Stack buttons are reachable.
  - Done when: the arm is fixed down and does not lift or flex when moved slowly to full reach in several directions,
    and the test is recorded in environment_setup.md section 9.
- [ ] **Design and print an end-effector pointer tip (user).** A pointed tip on the joint 6 flange gives the reach task
  a well-defined target point, and pointing it at a printed grid on the desk measures the real reach error (the
  sim-to-real gap). The user does the CAD (2026-12-18). What the simulation needs from it:
  - the mesh as STL or OBJ, with its units stated (URDFs use metres)
  - the tip point's offset (x, y, z) from the centre of the flange face: this becomes the end-effector frame
  - its printed mass (slicer estimate), well under the arm's 250 g payload
  - a mounting with no play, since play becomes reach error. The flange has 4 brass threaded inserts around its rim and
    a 3 × 3 grid of Technic holes (environment_setup.md section 9). The inserts' holes measure about 1.8 mm across
    (the user's calipers, 2026-12-18), and the user thinks they take M2 screws. That reading falls between the inner
    thread diameters of M2 (about 1.6 mm) and M2.5 (about 2.0 mm) (inference). **Test-fit an M2 screw first and do not
    force it**; if it does not bite, try M2.5. Also measure the insert circle: centre to centre across two opposite inserts.
  - Suggestion: put the tip point on joint 6's axis (the centre of the flange), so turning joint 6 does not move it.
    Then the reach policy can leave joint 6 fixed.
  - Save the design in `cad/tip/` ([cad/README.md](cad/README.md)).
  - Done when: the tip is printed and fitted, and its STL, units, mass, tip offset and screw size are recorded in
    environment_setup.md section 9.
- [ ] **Get a joint 3 servo for arm A and fit it (user).** Contact Elephant Robotics support with the photos of the
  burst capacitor and arm A's serial number, and ask for a **joint 3** servo for the **280 M5** (whether they sell
  spares is untested here). On arm B, joints 1–3 run at about 12 V and joints 4–6 at about 7.5 V, so the two groups
  are probably different servo types (hypothesis): order the one for joint 3. Replace the whole servo, not only the
  capacitor: the heat and smell suggest more damage on its board (hypothesis).
  - Done when: the new servo is fitted, and its source and part number are recorded in environment_setup.md section 9.
- [ ] **Power arm A up again after the repair (user + agent).** Use the same checks and menu steps as arm B
  (environment_setup.md section 9): stay at the wall plug, select USB UART, then run `hardware/mycobot/read_arm_state.py`.
  - Done when: arm A powers on with no heat and `read_arm_state.py` reports six joint angles, all servo temperatures
    and voltages, and error information 0, recorded in environment_setup.md section 9.
- [ ] **Record both arms' serial numbers (user).** Read them from the base labels.
  - Done when: they are in environment_setup.md section 9.
- [ ] **Optional: read the voltage printed on arm A's burst capacitor (user).** It would confirm the classified cause.
  A rating of 16 V or more fits a servo fault; 10 V or less would contradict it.
  - Done when: the rating is recorded in environment_setup.md section 9.

## P1: Isaac Lab (installed 2026-12-18; see Done)

- [ ] **(Optional, low priority) Verify Isaac Sim 6.2 starts on this GPU.** D-005 leaves Isaac Sim out unless a need
  appears; it lists 16 GB VRAM as its minimum.
  - Done when: the result (works or fails, with the error) is recorded in environment_setup.md section 7.

## P2: Stock Franka reach test (build step 2, a one-time pipeline test; D-008)

The user runs these; the agent walks them through each command and its output.

- [ ] **Train the Franka reach once in full, as EXP-007 (user).** This is the first task for the next session. The commands
  were given on 2026-12-18 and explained again on 2026-12-26; it has not been run. Plug the laptop in, keep it from sleeping, and close
  SolidCraft, which uses the GPU.
  - Window 1, from `C:\dev\IsaacLab`:
    `uv run --locked isaaclab train --rl_library rsl_rl --task=Isaac-Reach-Franka --num_envs 4096 --max_iterations 1000 --seed 42 --run_name exp007_full physics=newton_mjwarp`
  - Window 2, from `C:\dev\IsaacLab`: `uv run --locked tensorboard --logdir logs/rsl_rl/reach_franka`, then
    http://localhost:6006
  - Estimated at about 13.4 minutes (training_protocol.md section 5). Stopping early with Ctrl+C is fine once the reward is
    flat, but not before about iteration 250: the penalties jump at about iteration 188, so the reward may dip there
    (training_protocol.md section 4).
  - Done when: an EXP entry has status `trained-not-evaluated` or better, with the reward curve described from the
    TensorBoard events and the checkpoint paths.
- [ ] **Read through the Franka reach task's design with the agent (user).** The agent recorded it in training_protocol.md
  sections 3 to 6 on 2026-12-18. It is the template for the myCobot task.
  - Done when: the user has gone through the observations, actions, rewards and terminations, and any questions are answered.
- [ ] **Watch and measure the trained Franka policy (user).** `uv run --locked isaaclab play --rl_library rsl_rl
  --task=Isaac-Reach-Franka --viz newton_gl` (untested here; check how it picks the checkpoint with `--help` first). Read its position-error metric.
  - Done when: the EXP entry records the play command, what was seen, and the metric with its source.
- [ ] **Define the evaluation metrics and success thresholds for D-012** (reach error and collision rate) before the
  first myCobot evaluation.
  - Done when: training_protocol.md section 12 is no longer Tentative.

## P3: myCobot 280 environment and real arm (build steps 3 and 4)

- [ ] **Get the myCobot 280 URDF and import it into Isaac Lab 3.0.** Record its source and revision, and check its joint
  limits against Elephant Robotics' specifications for the user's variant.
  - Proposal (2026-12-18, not yet a decision): start from Elephant Robotics' official 280 M5 URDF rather than
    building one from CAD, and add the pointer tip as one fixed link. The desk mount does not go in the URDF: in
    simulation the base is fixed to the world.
  - **Found and read (2026-12-18):** `mycobot_description/urdf/mycobot_280_m5/mycobot_280_m5.urdf` in
    `elephantrobotics/mycobot_ros2` (branch `humble`, commit `98fe056bdb9c`). Before importing, fix: no masses or
    inertias; placeholder `velocity="0"` limits; the G Base mesh on the root link; Collada meshes with `package://`
    paths. The joint names are offset by one. Details are in environment_setup.md section 9. Convert with the
    `importers` extra (no Isaac Sim needed, per the 3.0.0 docs).
  - Check each joint's zero and direction against arm B with small moves (needs the mount): the firmware's angles may
    not match the URDF's convention.
  - Done when: the arm loads in simulation, its joints move within their limits, and the import steps are recorded.
- [ ] **Scaffold the custom task package in this repo.** Check whether Isaac Lab 3.0 still provides an external-project
  template, and decide where its logs go (not OneDrive).
  - Done when: the task registers, a smoke test runs, and the result is recorded.
- [ ] **Write the pointing-around-a-box environment and reward (D-012), train and evaluate in simulation.** Same
  evidence standard as P2.
  - Include a switch that removes the box, and train with it removed first, as a pipeline check.
  - The desk mount raises the arm by 32 mm, so in the arm's base frame the desk is at z = −0.032 m (from the mount design;
    measure it once assembled). Place the desk and the box accordingly.
  - The target's and the box's positions and the box's size are in the observation, randomized every episode.
  - Evaluation reports a collision rate as well as the reach error.
  - Done when: an EXP entry has status `evaluated`, with both metrics for the box-removed and box-present settings.
- [ ] **Measure the real arm from Python** (arm B, `pymycobot` 4.0.8 in `C:\dev\mycobot-venv`, D-011): the command
  rate it accepts, the delay between command and motion, and how repeatably it reaches the same position. Reading the
  state and moving joint 6 already work (2026-12-16, training_protocol.md section 17). Anything beyond joint 6 needs
  the desk mount (P0-hardware).
  - First, optional and allowed before the mount: repeat the joint 6 move of `hardware/mycobot/nudge_j6.py` five times,
    with the user present, and report the mean and spread of the error. One move stopped 0.60° and 0.70° short.
  - Done when: the measurements and the commands used are in training_protocol.md section 17.
- [ ] **Run a simulation-trained policy on the real arm**, slowly, inside safe joint and workspace limits.
  - Done when: an EXP entry records the real-arm test with its conditions and measured reach error.

## P4: Research question (build step 5)

- [ ] **Confirm the question and write the experiment design before running anything.** Proposed (D-008): does domain
  randomization reduce the sim-to-real gap, measured as reach error on the real arm? The fallback, if the hardware is not
  ready: a simulation-only reward-shaping or sample-efficiency study. The design needs a hypothesis, conditions, seeds per
  condition, a metric and a stopping rule.
  - Done when: a design section exists in [docs/experiment_log.md](docs/experiment_log.md) and a decision entry exists.
- [ ] **Run, analyze and write up the measured finding.**

## Backlog / later

- [ ] Set up a Linux dual boot only if a D-009 trigger occurs, and before the first baseline training run.
- [ ] Decide whether to use Weights & Biases (needs an API key kept in an ignored `.env`) or TensorBoard only.
- [ ] Decide whether to move this repo out of OneDrive.
- [ ] Decide how to publish the final policy (Git LFS for one small exported policy, or a GitHub Release asset).
- [ ] Later tasks on the arm, such as grasping or lifting. These would need a gripper, which the user does not have and
  considers too expensive for now (2026-12-07).
  - Idea (the user, 2026-12-18): a 3D-printed gripper driven by joint 6. The flange spins a gear that opens and closes
    the fingers. Notes from the discussion (untested):
    - The gripper body must be fixed to the part that does not spin, the wrist housing behind the flange. Otherwise
      the whole gripper just turns with the flange.
    - The arm loses wrist rotation.
    - Holding a grip pushes the small wrist servo against a stall, which heats it. Use springy fingers and watch
      `get_servo_temps`.
    - In simulation the fingers would need joints tied to joint 6 by the gear ratio (mimic joints; support in
      Isaac Lab 3.0 is untested here).
    - Grasping is much harder RL than reaching (contacts and objects), so it comes after the reach task works on the real arm.
- [ ] Optional: use the user's **Arduino Mega 2560** (stated 2026-12-18). It is not needed for D-012's task. Real-arm
  collisions with the box will be counted by eye (the user, 2026-12-18), so a contact sensor is not planned. Possible use:
  - driving a separate hobby servo for a future gripper, so that joint 6 keeps its wrist rotation (power the servo
    from its own supply, not the Arduino's 5 V pin)
  - Do not wire it to the arm's M5Stack bus header (SCK, MI, MO, SCL, SDA, G, 3V3, 5V): the Mega's pins are 5 V
    logic, and M5Stack (ESP32) pins are 3.3 V and not 5 V tolerant (general knowledge, untested here).
- [ ] Optional: sim-to-real on the mecanum robot (Project 1). Building a physical legged robot (the brief's original
  Phase 2) is dropped under D-008.

## Done

- [x] 2026-10-29: Git repo initialized; private GitHub repo `isaac-sim-rl` created and set as `origin`.
- [x] 2026-10-29: handoff documentation created from verified machine facts and the original brief.
- [x] 2026-10-29: `/catchup` and `/wrap` skills and their helper scripts implemented and tested (see the session log).
- [x] 2026-10-29: initial setup committed (`f23eb58`) and pushed by the user. Evidence: `git_sync.sh` on 2026-11-17
  reported ahead 0 and behind 0, and `gh repo view` reported pushedAt 2026-10-29T15:16:31Z.
- [x] 2026-11-17: docs updated for the GitHub account rename (`nuhshaheer-2007` → `nuhshaheer`).
- [x] 2026-11-17: project switched from legged locomotion to the myCobot 280 arm (D-008).
- [x] 2026-11-17: the 2026-11-17 session committed (`4f59560`) and pushed by the user. Evidence: `git_sync.sh` on
  2026-12-07 reported ahead 0 and behind 0, and `git branch -r --contains 4f59560` lists `origin/main`.
- [x] 2026-12-07: **identified the myCobot 280 variant and checked for a gripper (user).** It is the 280 M5; the base
  label reads "12V 60W"; there is no gripper and no other kit accessory. Evidence: the user's statements, recorded in
  [docs/environment_setup.md](docs/environment_setup.md) section 9.
- [x] 2026-12-07: chose the arm's power supply: a 12 V 5 A wall adapter rather than the Talentcell battery pack the
  user had found (D-010). The user ordered an adapter.
- [x] 2026-12-12: the 12 V adapter arrived: SANSUN brand, 12V 5A (the user's statement). Its model number, polarity
  and plug size are not recorded yet (see the P0-hardware tasks).
- [x] 2026-12-16: **found why arm A's servo capacitor burst (user + agent).** Classified as **most likely a fault
  inside arm A's joint 3 servo**, not the adapter. Evidence, in environment_setup.md section 9 and PROJECT_STATUS
  section 11: the adapter measured +12.24 V unloaded; arm B, the same model, runs normally on it; the failed joint 3
  is a 12 V servo on arm B. The capacitor's printed voltage is still unread (optional task above).
- [x] 2026-12-16: **powered a myCobot up safely and got a USB-C data cable (user).** Done on arm B, a second
  280 M5 given to the user. Evidence: no heat and a steady adapter light (the user); it appears as COM5 (CH9102,
  `Get-CimInstance Win32_PnPEntity`); with a USB-C cable the user already had, `hardware/mycobot/read_arm_state.py`
  read all six joint angles, servo temperatures and voltages, and error information 0. Recorded in
  environment_setup.md section 9.
- [x] 2026-12-18: **organized the repo for GitHub (user's request).** Added `cad/` with a README; moved the user's
  STLs to `cad/lego/` with descriptive names; moved the three photos to `hardware/mycobot/photos/`, which `.gitignore`
  now excludes. Evidence: `ls`, `git status`, and the audit's ARTIFACTS section after the move.
- [x] 2026-12-18: **NVIDIA driver: no update needed.** Isaac Lab 3.0.0 asks for 580.88 or newer on Windows (its
  installation docs at the tag), and EXP-001 trained on 592.15. Evidence: `audit_project.sh` "PASS: NVIDIA driver
  592.15 meets the documented minimum 580.88", and EXP-001. Update only on a CUDA or driver error; 592.15 is the
  rollback version.
- [x] 2026-12-18: **chose the task (user): D-012.** Point a tip at a target while avoiding a box, with the positions
  given as numbers. Grasping, a wrist camera and an Arduino contact sensor were deferred.
- [x] 2026-12-18: **Cartpole smoke test passed (EXP-001).** 10 of 10 iterations, exit code 0, 111 s, with
  checkpoints, TensorBoard events and the config written to
  `C:\dev\IsaacLab\logs\rsl_rl\cartpole_direct\2026-12-18_19-44-22_exp001_smoke`. Peak whole-GPU VRAM was 1286 MiB.
  Attempt 1 failed on a text-encoding error (output redirected to a file); setting `PYTHONUTF8=1` fixed it.
  Recorded in docs/experiment_log.md.
- [x] 2026-12-18: **cloned Isaac Lab (user)** at `C:\dev\IsaacLab`, `release/3.0.0` at `0e073af84d22`
  (`v3.0.0-10-g0e073af84`), set `ISAACLAB_PATH`, and ran `uv run --locked isaaclab train --help` (156 packages,
  `.venv` 4.4 GB). Evidence: the user's terminal output, and `audit_project.sh` ENV with `ISAACLAB_PATH` set.
- [x] 2026-12-18: **installed uv 0.14.0 (user)**, with the official installer. Evidence: `uv --version` in a new
  terminal (the user), and `%USERPROFILE%\.local\bin\uv.exe --version` run by the agent. Recorded in
  environment_setup.md section 1.
- [x] 2026-12-18: **decided D-005, D-006, D-008's build order and D-009 (user).** Isaac Lab `release/3.0.0` pinned
  at a recorded commit, with Newton and no Isaac Sim; installed at `C:\dev\IsaacLab`; Windows 11 first; the stock
  Franka reach task trained once as a pipeline test. All four are `Accepted` in DECISIONS.md.
- [x] 2026-12-18: **re-checked the current Isaac Lab release and requirements** (read-only, `gh api`). The release
  to install is 3.0.0, still the newest. Its Windows driver minimum is 580.88, not 595.97. The `importers` extra
  converts URDFs without Isaac Sim, and `Isaac-Reach-Franka` exists with a Newton default. The official 280 M5 URDF
  was found and read. Recorded in environment_setup.md sections 2 and 9.
- [x] 2026-12-16: **first commanded motion of a real arm.** `hardware/mycobot/nudge_j6.py` turned arm B's joint 6 by
  10° and back at speed 15; the arm's readings and the user's eyes agree. Recorded in training_protocol.md section 17.
- [x] 2026-12-18: **Franka reach speed and memory test (user).** 512, 1024, 2048 and 4096 environments, 20 iterations
  each (EXP-002 to EXP-005). 4096 gave 122,990 steps/s at a peak of 792 MiB. Estimated full run: about 13.4 minutes.
  Evidence: the table in training_protocol.md section 5 and the experiment entries.
- [x] 2026-12-18: **restarted VS Code (user).** Evidence: `ISAACLAB_PATH` was set in the agent's shell, and the audit found the
  checkout without it being passed by hand.
- [x] 2026-12-18: **took the two downloaded LEGO STLs off GitHub (user).** Evidence: after a fetch, `git ls-tree -r
  origin/main cad` and GitHub's API list only `cad/README.md`, and no commit on `origin/main` touches `cad/lego`.
- [x] 2026-12-18: **recorded the Franka reach task's design (agent)** in training_protocol.md sections 3 to 6, from the config
  files at `0e073af84`. The user still has to read through it (P2).
- [x] 2026-12-25: **designed the desk mount (agent, at the user's request).** Two identical halves, 150 × 110 × 32 mm assembled,
  with a 5 × 5 pin grid at 8 mm. Evidence: the CAD checks and slicing results in the 2026-12-25 session log. On 2026-12-26 the
  user chose 5.0 mm pin holes.

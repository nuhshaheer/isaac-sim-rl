# Environment Setup

How to reproduce the development and simulation environment. Every value is marked as either
**verified on this machine** (with the date and command) or **from official docs, untested here**.

**Status (2026-10-29): Isaac Lab, Isaac Sim and the RL libraries are NOT installed.** Section 5 is the planned,
untested procedure. Replace it with the verified procedure as each step is performed.

## 1. Machine (verified 2026-10-29)

| Item | Value | How verified |
|---|---|---|
| Computer | Lenovo 83LY (laptop) | `Get-CimInstance Win32_ComputerSystem` |
| OS | Windows 11 Home, version 10.0.26200 (build 26200) | `Get-CimInstance Win32_OperatingSystem` |
| CPU | Intel Core i9-14900HX, 24 cores / 32 threads | `Get-CimInstance Win32_Processor` |
| RAM | 31.7 GB visible to Windows | `Win32_ComputerSystem.TotalPhysicalMemory` |
| Discrete GPU | NVIDIA GeForce RTX 5070 Laptop GPU, 8151 MiB VRAM, compute capability 12.0 (Blackwell) | `nvidia-smi --query-gpu=name,memory.total,driver_version,compute_cap --format=csv` |
| Integrated GPU | Intel UHD Graphics (driver 32.0.101.7076) | `Get-CimInstance Win32_VideoController` |
| NVIDIA driver | 592.15 (`nvidia-smi` reports CUDA driver API 13.1); Windows driver package version 32.0.15.9215 | `nvidia-smi` |
| Disk | C: 952 GB total, 278 GB free | `df -h` |
| Windows long paths | enabled (`LongPathsEnabled = 1`) | registry `HKLM\SYSTEM\CurrentControlSet\Control\FileSystem` |
| Git / Git LFS / GitHub CLI | 2.54.0.windows.1 / 3.7.1 / 2.97.0 (logged in to the account now named `nuhshaheer`; on 2026-11-17 `gh auth status` still showed the old name `nuhshaheer-2007`, which the CLI caches locally) | `git --version`, `git lfs version`, `gh --version`, `gh auth status` |
| Pythons present | 3.10.11, 3.11.0, 3.12.2 (python.org); 3.13.9 (Anaconda base); 3.14.3 (py launcher default) | each interpreter's `--version` |
| conda | 25.11.1 (envs: `base`, `rena-viz`) | `conda --version`, `conda env list` |
| pixi | installed (`~/.pixi/bin/pixi.exe`) | `ls ~/.pixi/bin` |
| uv | **not installed** | `which uv` |
| PyTorch | only `torch 2.13.0+cpu` in Python 3.11 (CPU build, `torch.cuda.is_available() == False`); none elsewhere | import check in each interpreter |
| Isaac Sim / Isaac Lab / omni | **not installed**: `isaacsim`, `isaaclab`, `omni` are not importable from any interpreter above, and none of `C:\isaacsim`, `C:\isaac-sim`, `C:\IsaacLab`, `~\isaacsim`, `~\IsaacLab` or the Omniverse folders exist | `importlib.util.find_spec`; `ls` |
| RL libraries | **none**: `rsl_rl`, `skrl`, `rl_games`, `stable_baselines3`, `gymnasium` are not importable anywhere | `importlib.util.find_spec` |
| Claude Code | 2.1.312 (VS Code extension) | `CLAUDE_CODE_EXECPATH` |

To refresh this table, run `bash .claude/scripts/audit_project.sh` (ENV section) and copy any values that changed.

**Re-checked 2026-11-17** with `audit_project.sh` and `ls`: the driver is still 592.15, `uv` is still not installed,
`ISAACLAB_PATH` is unset, and `C:\dev` exists but `C:\dev\IsaacLab` does not. The other rows were not re-checked.

## 2. Target software stack (from official docs, untested here)

Isaac Lab **v3.0.0** (GA; GitHub release dated 20 Oct 2026) is the current release and NVIDIA's recommended baseline for new projects.
The choice is still Open in D-005.

| Component | Version stated by Isaac Lab 3.0.0 | Source |
|---|---|---|
| Isaac Lab | 3.0.0 (tag `v3.0.0`, branch `release/3.0.0`) | GitHub README / releases |
| Python | 3.12 (uv manages it) | installation docs |
| PyTorch | 2.11.0 with CUDA 13.0 (`torchvision 0.26.0`) | installation docs, release notes |
| NVIDIA Warp | 1.17 | release notes |
| Newton (physics) | 1.6.1; the default backend; no Isaac Sim needed | release notes, installation docs |
| RSL-RL | 5.5.1 | release notes |
| Isaac Sim (optional) | 6.2.0, installed through the `isaacsim` extra from pypi.nvidia.com | installation docs |
| Supported OS | Ubuntu 22.04+ x86_64, Linux aarch64, **Windows 11 x86_64** | installation docs |
| GPU | Turing or newer (compute capability 7.5+) | installation docs |
| NVIDIA driver | **Windows x86_64: 595.97**; Linux x86_64: 595.58.03 | installation docs |
| Isaac Sim hardware | minimum RTX 4080 with 16 GB VRAM and 32 GB RAM; Windows 10 not supported | Isaac Sim 6.2 requirements |

## 3. Gaps between this machine and the target stack

| Gap | Severity | Action |
|---|---|---|
| Driver 592.15 is older than the required 595.97 | **Blocks installation** | Update with the NVIDIA app or from nvidia.com (user). Record the old version (592.15) for rollback |
| 8 GB VRAM is below Isaac Sim's 16 GB minimum | Risk | Prefer headless Newton training. Measure the VRAM use against the number of environments. Treat Isaac Sim GUI and rendering as optional |
| RAM is 31.7 GB against a 32 GB minimum | Minor | Close heavy apps during simulation |
| `uv` is not installed | Easy | Section 5, step 3 |
| The repo is in OneDrive and its path has spaces | Risk | Install Isaac Lab at `C:\dev\IsaacLab` (D-006, Tentative) |
| Windows rather than Linux | Proposed as acceptable | Windows 11 first; a Linux dual boot only if a D-009 trigger occurs (D-009, Tentative) |
| The myCobot 280 has no power adapter or cables | **Blocks hardware work** (not installation) | Section 9 (user) |

## 4. Python environment manager

- **Planned:** uv, managed by Isaac Lab's checkout (`uv run ...` creates and uses `.venv` inside the checkout).
  The existing conda, pixi and python.org interpreters are not used for this project. Do not install Isaac packages into
  them, to avoid breaking other projects.

## 5. Installation procedure (PLANNED, UNTESTED; run in PowerShell)

Each step lists what it does. After each step, record the outcome here and in the session log.

1. **Update the NVIDIA driver to 595.97 or later** (user). Use the NVIDIA app, or download the driver from nvidia.com.
   Then check with `nvidia-smi`.
2. **Long paths:** already enabled (verified). No action is needed.
3. **Install uv:** run `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`,
   open a new terminal, then run `uv --version`.
4. **Clone Isaac Lab outside OneDrive** (D-006):
   ```powershell
   New-Item -ItemType Directory -Force C:\dev
   git clone --branch v3.0.0 https://github.com/isaac-sim/IsaacLab.git C:\dev\IsaacLab
   setx ISAACLAB_PATH C:\dev\IsaacLab   # used by audit_project.sh; takes effect in new terminals
   ```
5. **Check the train CLI before running anything:**
   ```powershell
   cd C:\dev\IsaacLab
   uv run isaaclab train --help
   ```
   The first `uv run` downloads Python 3.12, PyTorch and the other dependencies, which takes several GB and some time.
   Record the flags for environment count, iteration limit, seed, headless mode, resume and checkpoint selection in
   [training_protocol.md](training_protocol.md) section 2.
6. **Cartpole smoke test** (from the Isaac Lab docs; add an iteration limit using the flag found in step 5):
   ```powershell
   uv run isaaclab train --rl_library rsl_rl --task Isaac-Cartpole-Direct physics=newton_mjwarp
   ```
   Record it as EXP-001 in [experiment_log.md](experiment_log.md), whether it succeeds or fails.
7. **Optional: Isaac Sim 6.2** (only if D-005 needs it):
   ```powershell
   uv sync --extra isaacsim
   uv run --extra isaacsim python scripts/tutorials/00_sim/create_empty.py --viz kit
   ```
   The Isaac Sim install may require accepting the NVIDIA Omniverse EULA, for example by setting `OMNI_KIT_ACCEPT_EULA=YES`.
   This is unverified for 6.2.
8. **Record versions:** in Git Bash, run `bash .claude/scripts/audit_project.sh`, then copy the Isaac Lab revision and
   the package versions into sections 1 and 2.

## 6. Environment variables

| Variable | Purpose | Status |
|---|---|---|
| `ISAACLAB_PATH` | Location of the Isaac Lab checkout, read by `audit_project.sh` | Planned (`C:\dev\IsaacLab`) |
| `OMNI_KIT_ACCEPT_EULA` | May be needed for a non-interactive Isaac Sim EULA acceptance | Unverified |
| `WANDB_API_KEY` | Only if Weights & Biases is adopted. Keep it in an ignored `.env` file or the user environment; **never commit it** | Not used |

Never put tokens or credentials in this repository. `.gitignore` excludes `.env*`, and `audit_project.sh` scans for credentials.

## 7. Known compatibility issues and workarounds

| Issue | Source | Status here |
|---|---|---|
| Isaac Sim versions before 5.1 have problems on Blackwell (RTX 50) GPUs. A forum answer recommends 5.1 or later | NVIDIA forum (RTX 5050 laptop thread) | Not tested. Isaac Lab 3.0 uses Isaac Sim 6.2 |
| One user reports Isaac Sim 5.1 GUI crashes (access violation) on an RTX 5070 Ti with driver 595.79, fixed by downgrading to 591.74 | NVIDIA forum, single report | Not tested. If the GUI crashes after the driver update, record the driver version and see this thread |
| `isaaclab.sh` is deprecated in 3.0; use the `isaaclab` CLI through `uv run` | Isaac Lab 3.0 release notes | Not tested |
| Quaternions are XYZW in 3.0 (they were WXYZ in 2.x); asset `.data.*` returns ProxyArray (`.torch` / `.warp`) | Isaac Lab 3.0 release notes | Applies when porting 2.x code |
| Windows needs long-path support before cloning | Isaac Lab installation docs | Already enabled (verified) |

Forum threads:
https://forums.developer.nvidia.com/t/isaac-sim-4-5-freezing-not-responding-on-rtx-5050-laptop-gpu-iray-photoreal-unsupported/345928 ·
https://forums.developer.nvidia.com/t/isaac-sim-5-1-gui-crash-access-violation-on-rtx-5070-ti-blackwell-fixed-by-driver-downgrade-to-591-74/365335

## 8. Launch commands

None are verified yet. The planned training and evaluation entry points are in [training_protocol.md](training_protocol.md) section 2.

## 9. Robot hardware: Elephant Robotics myCobot 280

| Item | Value | Source |
|---|---|---|
| Robot | Elephant Robotics myCobot 280, a 6-DOF desktop arm | the user, 2026-11-17 |
| Variant (M5Stack, Raspberry Pi, Jetson Nano or Arduino) | **unknown**; printed on the base or its label | to be checked by the user |
| Gripper | **unknown** | to be checked by the user |
| Power adapter and cables | **none**; the user has the arm only | the user, 2026-11-17 |
| Power rating | **unknown**; read it from the base or from Elephant Robotics' docs for the variant. Do not guess | to be checked by the user |
| Control software | `pymycobot` (Elephant Robotics' Python library) over USB serial, or the network for the Raspberry Pi variant | general knowledge, untested here |
| Simulation model | a URDF from Elephant Robotics | general knowledge, untested here |

Some variants may need a firmware flash before Python control works (general knowledge, untested here). Record the
firmware version and the tool used if that happens. The measurements to take once it runs are in
[training_protocol.md](training_protocol.md) section 17.

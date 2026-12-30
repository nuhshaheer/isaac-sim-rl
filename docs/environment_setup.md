# Environment Setup

How to reproduce the development and simulation environment. Every value is marked as either
**verified on this machine** (with the date and command) or **from official docs, untested here**.

**Status (2026-12-29): Isaac Lab 3.0 is installed and trains this repo's own tasks** (EXP-008 to EXP-022). It is at `C:\dev\IsaacLab` (`release/3.0.0` at
`0e073af84`, Newton physics). **Isaac Sim is not installed** (D-005). Steps 1–6 of section 5 are Verified; step 7
(Isaac Sim) is optional and untested.

## 1. Machine (verified 2026-10-29)

| Item | Value | How verified |
|---|---|---|
| Computer | Lenovo 83LY (laptop) | `Get-CimInstance Win32_ComputerSystem` |
| OS | Windows 11 Home, version 10.0.26200 (build 26200) on 2026-10-29; **10.0.26300** on 2026-12-07 and 2026-12-12 (`cmd /c ver` gave 10.0.26300.9974 on 2026-12-07) | `Get-CimInstance Win32_OperatingSystem`; later the audit ENV section |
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
| uv | **0.14.0** (`5fa93ac02 2026-12-17 x86_64-pc-windows-msvc`), installed 2026-12-18 by the user with the official installer (`irm https://astral.sh/uv/install.ps1 \| iex`) into `%USERPROFILE%\.local\bin`, which the installer added to the user PATH. Not installed before 2026-12-18 | the user's `uv --version`; the agent ran `uv.exe --version` by full path and read the user PATH, 2026-12-18 |
| PyTorch | in the Isaac Lab environment (2026-12-18): **`2.11.0+cu130`**, CUDA 13.0, `torch.cuda.is_available()` True, device "NVIDIA GeForce RTX 5070 Laptop GPU" with capability (12, 0); a 1024 × 1024 matrix multiply on the GPU gave finite values. Elsewhere only `torch 2.13.0+cpu` in Python 3.11 (2026-10-29) | `uv run --locked python -c "import torch; ..."` in `C:\dev\IsaacLab`; import checks on 2026-10-29 |
| Isaac Lab (2026-12-18) | **installed** at `C:\dev\IsaacLab`: branch `release/3.0.0` at `0e073af84d22439a71dcbb5078d37e354673c058` (`v3.0.0-10-g0e073af84`, commit date 2026-12-02), cloned by the user. Its uv environment `.venv` (Python 3.12.16, 4.4 GB) holds `isaaclab` 28.0.2, `isaaclab_rl` 1.5.1, `isaaclab_tasks` 25.2.0, `newton` 1.6.1, `warp-lang` 1.17.0 (CUDA Toolkit 12.9 inside its wheel; it sees `cuda:0`, sm_120), `rsl-rl-lib` 5.5.1 and `tensorboard` 2.21.0. Not installed: `isaacsim`, `skrl`, `rl-games`, `stable-baselines3`, `wandb` | the user's terminal output; `audit_project.sh` ENV with `ISAACLAB_PATH` set; `wp.init()` output |
| Isaac Sim / omni | **not installed** (D-005); before 2026-12-18 none of `C:\isaacsim`, `C:\isaac-sim`, `C:\IsaacLab`, `~\isaacsim`, `~\IsaacLab` or the Omniverse folders existed | audit ENV; `importlib.util.find_spec`; `ls` (2026-10-29) |
| RL libraries | in the Isaac Lab environment only: `rsl-rl-lib` 5.5.1. None in the other interpreters (2026-10-29) | audit ENV; `importlib.util.find_spec` |
| Claude Code | 2.1.312 (VS Code extension) | `CLAUDE_CODE_EXECPATH` |
| Real-arm control venv (2026-12-16) | `C:\dev\mycobot-venv`, created with `py -3.12 -m venv` (Python 3.12.2); `pip install pymycobot` installed `pymycobot` 4.0.8, `pyserial` 3.5, `numpy` 2.5.5, `bleak` 3.1.0, `requests` 2.34.2 and `winrt-*` Bluetooth packages. D-011 (Tentative) | pip output |
| myCobot USB-serial driver (2026-12-16) | already installed: "USB-Enhanced-SERIAL CH9102 (COM5)", manufacturer wch.cn, status OK, device ID `USB\VID_1A86&PID_55D4\5901000968` (arm B) | `Get-CimInstance Win32_PnPEntity` |

To refresh this table, run `bash .claude/scripts/audit_project.sh` (ENV section) and copy any values that changed.

**Re-checked 2026-11-17** with `audit_project.sh` and `ls`: the driver is still 592.15, `uv` is still not installed,
`ISAACLAB_PATH` is unset, and `C:\dev` exists but `C:\dev\IsaacLab` does not. The other rows were not re-checked.

**Re-checked 2026-12-07, 2026-12-12 and 2026-12-16** with `audit_project.sh` (and on the first two dates also
`nvidia-smi`, `which uv` and `ls`). Unchanged: the driver (592.15), `uv` (not installed), `ISAACLAB_PATH` (unset) and
`C:\dev\IsaacLab` (does not exist). Changed: the Windows build, now 10.0.26300.

**2026-12-18:** uv and Isaac Lab were installed (rows above). Before that: long paths still enabled
(`LongPathsEnabled` = 1), C: had 281 GB free (`df -h` at the wrap) and `git` was 2.54.0.windows.1 (`git --version`). `ISAACLAB_PATH` was set
to `C:\dev\IsaacLab` for the user with `setx`; the agent's shell, started earlier, did not see it.

## 2. Target software stack (from official docs; installed versions are in section 1)

Isaac Lab **v3.0.0** (GA; GitHub release dated 20 Oct 2026) is the current release and NVIDIA's recommended baseline for new projects.
It was chosen and installed on 2026-12-18 (D-005, Accepted).

**Re-checked 2026-12-18** (read-only, with `gh api` against `isaac-sim/IsaacLab`; nothing installed):

- **Release to install: Isaac Lab 3.0.0.** It is still the newest release. The list of releases shows `v3.0.0`
  (published 2026-10-20, tag commit `e3f7d9ff1f5d`), then `v3.0.0-EA`, betas and a prerelease demo, and no
  3.0.1 or later.
- **The branch `release/3.0.0` has bug fixes after the tag**, with no new tag. Its head on 2026-12-18 was `0e073af84`
  (2026-12-03). The backports include "Fix MJWarp resets with sparse state imports" (`fe9e1121d`, 2026-11-10), which
  is in the Newton MuJoCo-Warp solver this project plans to use, "Fix sensor timing drift" (`3dd3aa09d`) and two PhysX
  fixes. The choice between the tag and this branch, pinned at a recorded commit, belongs to D-005.
- **The driver minimum for 3.0.0 is lower than these docs said.** `docs/source/isaaclab/installation.rst` at tag
  `v3.0.0` gives "580.65.06 or newer on Linux; 580.88 or newer on Windows" for the default Newton install, set by
  PyTorch's CUDA 13.0 build. The same file on `main` gives 595.97 for Windows x86_64. The 595.97 in the table below
  came from the docs website, which shows `main`, read on 2026-10-29. `main` has since moved well past 3.0.0. For
  example, it dropped the `isaacsim` extra on 2026-12-12 and removed the `isaacsim_physx` selector on 2026-12-07,
  per its commit log. **Read the docs at the tag, not the website.** The machine's driver 592.15 reports CUDA 13.1
  (`nvidia-smi`), so it meets the 3.0.0 minimum (inference from the docs; untested here).
- **Memory:** the 3.0.0 docs say "Isaac Sim's workstation memory requirements do not apply to a Newton-only
  installation". The 16 GB VRAM and 32 GB RAM figures apply only to the optional `isaacsim` extra.
- **URDF import without Isaac Sim:** the `importers` extra (`isaacsim-asset-isolated==6.2.0.0`) provides "Standalone
  URDF and MJCF conversion without Isaac Sim" (installation.rst, optional extras table). `UrdfConverter`
  (`source/isaaclab/isaaclab/sim/converters/urdf_converter.py`) uses it when Isaac Sim is absent, and
  `scripts/tools/convert_urdf.py` converts from the command line. Untested here, including whether its wheel installs
  on Windows.
- **Stock reach task:** `Isaac-Reach-Franka` (no `-v0`) and `Isaac-Reach-Franka-OSC` are registered in
  `source/isaaclab_tasks/isaaclab_tasks/core/reach/config/franka/__init__.py`. Its config has Newton presets and makes
  the Newton MuJoCo solver the default physics variant (`franka_reach_env_cfg.py`). A UR10 reach config sits beside it.
  Read from source only; not run.
- The Windows steps at the tag match section 5: enable long paths, install uv, clone, then
  `uv run isaaclab train --rl_library rsl_rl --task Isaac-Cartpole-Direct physics=newton_mjwarp`.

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
| NVIDIA driver | **Windows: 580.88 or newer; Linux: 580.65.06 or newer** (at tag `v3.0.0`). The 595.97 (Windows) and 595.58.03 (Linux) recorded on 2026-10-29 are the `main` branch's values, not 3.0.0's | `docs/source/isaaclab/installation.rst` at `v3.0.0` and at `main`, read 2026-12-18 |
| Isaac Sim hardware | minimum RTX 4080 with 16 GB VRAM and 32 GB RAM; Windows 10 not supported | Isaac Sim 6.2 requirements |

## 3. Gaps between this machine and the target stack (updated 2026-12-28)

| Gap | Severity | Action |
|---|---|---|
| Driver 592.15 vs the driver minimum | **Resolved for 3.0.0:** 592.15 is above 3.0.0's 580.88, and EXP-001 to EXP-022 trained on it. It is below the 595.97 that `main` lists | Update only after a CUDA or driver error, or before moving to a later release. 592.15 is the rollback version |
| 8 GB VRAM is below Isaac Sim's 16 GB minimum | **Not a limit for the Franka reach:** 4096 environments peaked at 792 MiB (EXP-005) | The buzz wire game also trains with 4096 (3146 MiB in one start-up sample, EXP-010); record its peak once. Treat Isaac Sim GUI and rendering as optional |
| RAM is 31.7 GB against a 32 GB minimum | Minor | Close heavy apps during simulation |
| `uv` | **Resolved:** 0.14.0 installed 2026-12-18 | None |
| The repo is in OneDrive and its path has spaces | Mitigated | Isaac Lab and its logs are at `C:\dev\IsaacLab` (D-006, Accepted) |
| Windows rather than Linux | Accepted | Windows 11 first; a Linux dual boot only if a D-009 trigger occurs (D-009, Accepted) |
| Arm B is on its desk mount, tested for slow moves in front of the arm (2026-12-26); two policy runs in the air followed (EXP-023, EXP-024); arm A has a failed joint 3 servo | Limits other real-arm motion to slow moves over the table | Section 9 |

## 4. Python environment manager

- **Verified 2026-12-18:** uv, managed by Isaac Lab's checkout (`uv run --locked ...` from `C:\dev\IsaacLab` creates
  and uses `C:\dev\IsaacLab\.venv`). The existing conda, pixi and python.org interpreters are not used for this project.
  Do not install Isaac packages into them, to avoid breaking other projects. `pip` in those interpreters still works as
  before; uv does not replace it.

## 5. Installation procedure (steps 1–6 verified 2026-12-18; run in PowerShell)

Each step lists what it does. After each step, record the outcome here and in the session log. On 2026-12-18 the user
ran steps 3–5 in their own PowerShell and the agent ran step 6 (EXP-001).

1. **NVIDIA driver:** 3.0.0 needs 580.88 or newer on Windows (section 2). The installed 592.15 meets that, so no
   update is planned. Update with the NVIDIA app only if a later step fails with a CUDA or driver error, and record
   the before and after versions.
2. **Long paths:** already enabled (verified). No action is needed.
3. **Install uv:** run `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`,
   open a new terminal, then run `uv --version`. **Verified 2026-12-18:** `uv 0.14.0 (5fa93ac02 2026-12-17
   x86_64-pc-windows-msvc)`, installed to `C:\Users\nuhbm\.local\bin`. Isaac Lab's `pyproject.toml` pins no uv version.
4. **Clone Isaac Lab outside OneDrive** (D-006), on the `release/3.0.0` branch (D-005):
   ```powershell
   New-Item -ItemType Directory -Force C:\dev
   git clone --branch release/3.0.0 https://github.com/isaac-sim/IsaacLab.git C:\dev\IsaacLab
   git -C C:\dev\IsaacLab rev-parse HEAD   # record this commit; it was 0e073af84d22 on 2026-12-18
   setx ISAACLAB_PATH C:\dev\IsaacLab   # used by audit_project.sh; takes effect in new terminals
   ```
   Do not `git pull` the checkout later without recording the new commit. For URDF conversion without Isaac Sim, add
   the `importers` extra when it is first needed: `uv run --extra importers ...` (section 2; untested here).
   **Verified 2026-12-18:** the clone succeeded, HEAD `0e073af84d22439a71dcbb5078d37e354673c058`, `setx` printed
   SUCCESS.
5. **Check the train CLI before running anything:**
   ```powershell
   cd C:\dev\IsaacLab
   uv run --locked isaaclab train --help
   ```
   The first `uv run` downloads Python 3.12, PyTorch and the other dependencies, which takes several GB and some time.
   Record the flags for environment count, iteration limit, seed, headless mode, resume and checkpoint selection in
   [training_protocol.md](training_protocol.md) section 2. `--locked` makes uv use `uv.lock` exactly and fail rather
   than change it. **Verified 2026-12-18:** CPython 3.12.16, `.venv` created, 156 packages installed in 10.37 s, top-level
   usage printed; `uv.lock` was unchanged afterwards. The flags are recorded in training_protocol.md section 2.
6. **Cartpole smoke test** (a 10-iteration test of the training pipeline on Isaac Lab's simplest task):
   ```powershell
   $env:PYTHONUTF8 = "1"; $env:PYTHONIOENCODING = "utf-8"
   uv run --locked isaaclab train --rl_library rsl_rl --task Isaac-Cartpole-Direct --num_envs 64 --max_iterations 10 --seed 42 --run_name exp001_smoke physics=newton_mjwarp
   ```
   **Verified 2026-12-18 as EXP-001** (run by the agent from Git Bash, output redirected to a log). The UTF-8 variables
   are needed only when the output is redirected to a file; see [experiment_log.md](experiment_log.md) EXP-001.
7. **Optional: Isaac Sim 6.2** (only if D-005 needs it):
   ```powershell
   uv sync --extra isaacsim
   uv run --extra isaacsim python scripts/tutorials/00_sim/create_empty.py --viz kit
   ```
   The Isaac Sim install may require accepting the NVIDIA Omniverse EULA, for example by setting `OMNI_KIT_ACCEPT_EULA=YES`.
   This is unverified for 6.2.
8. **Record versions:** in Git Bash, run `bash .claude/scripts/audit_project.sh`, then copy the Isaac Lab revision and
   the package versions into sections 1 and 2. **Done 2026-12-18** (section 1).

## 6. Environment variables

| Variable | Purpose | Status |
|---|---|---|
| `ISAACLAB_PATH` | Location of the Isaac Lab checkout, read by `audit_project.sh` | Set 2026-12-18 for the user (`setx ISAACLAB_PATH C:\dev\IsaacLab`). VS Code's shells see it since its restart (checked 2026-12-18) |
| `PYTHONUTF8`, `PYTHONIOENCODING` | Set to `1` and `utf-8` before redirecting Isaac Lab output to a file; otherwise start-up fails with `UnicodeEncodeError` (EXP-001) | Verified 2026-12-18; set per command, not globally |
| `OMNI_KIT_ACCEPT_EULA` | May be needed for a non-interactive Isaac Sim EULA acceptance | Unverified |
| `WANDB_API_KEY` | Only if Weights & Biases is adopted. Keep it in an ignored `.env` file or the user environment; **never commit it** | Not used |

Never put tokens or credentials in this repository. `.gitignore` excludes `.env*`, and `audit_project.sh` scans for credentials.

## 7. Known compatibility issues and workarounds

| Issue | Source | Status here |
|---|---|---|
| Isaac Sim versions before 5.1 have problems on Blackwell (RTX 50) GPUs. A forum answer recommends 5.1 or later | NVIDIA forum (RTX 5050 laptop thread) | Not tested. Isaac Lab 3.0 uses Isaac Sim 6.2 |
| One user reports Isaac Sim 5.1 GUI crashes (access violation) on an RTX 5070 Ti with driver 595.79, fixed by downgrading to 591.74 | NVIDIA forum, single report | Not tested. If the GUI crashes after the driver update, record the driver version and see this thread |
| `isaaclab.sh` is deprecated in 3.0; use the `isaaclab` CLI through `uv run` | Isaac Lab 3.0 release notes | `uv run --locked isaaclab train ...` verified 2026-12-18 (EXP-001) |
| Isaac Lab start-up crashes with `UnicodeEncodeError: 'charmap' codec` when stdout is redirected on Windows | EXP-001 attempt 1 | Worked around with `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8` (section 6) |
| Quaternions are XYZW in 3.0 (they were WXYZ in 2.x); asset `.data.*` returns ProxyArray (`.torch` / `.warp`) | Isaac Lab 3.0 release notes | Applies when porting 2.x code |
| `quat_from_matrix` returns NaN for slightly inexact rotations, and `isaaclab train` switches on TF32, which makes GPU matrix products inexact | EXP-011, 2026-12-27 | Worked around: `sim/ring_task/arm_errors.py` uses quaternions, and `sim/check_track_game.py` tests with TF32 |
| With Newton, only what a scene config (`InteractiveSceneCfg`) declares is simulated; prims spawned by hand are not | `joint_range_test.py`, first attempt, 2026-12-27 | Our scripts use a scene config (section 8) |
| Windows needs long-path support before cloning | Isaac Lab installation docs | Already enabled (verified) |

Forum threads:
https://forums.developer.nvidia.com/t/isaac-sim-4-5-freezing-not-responding-on-rtx-5050-laptop-gpu-iray-photoreal-unsupported/345928 ·
https://forums.developer.nvidia.com/t/isaac-sim-5-1-gui-crash-access-violation-on-rtx-5070-ti-blackwell-fixed-by-driver-downgrade-to-591-74/365335

## 8. Launch commands

**Isaac Lab training (verified 2026-12-18, EXP-001),** from `C:\dev\IsaacLab`:

```powershell
cd C:\dev\IsaacLab
uv run --locked isaaclab train --rl_library rsl_rl --task Isaac-Cartpole-Direct --num_envs 64 --max_iterations 10 --seed 42 --run_name exp001_smoke physics=newton_mjwarp
```

Runs are headless unless `--viz` is given. The viewer, `--viz newton_gl`, works on this laptop (EXP-006). The Franka reach task
also trains (EXP-002 to EXP-007). `play` works for watching a trained policy (EXP-007). All flags are in
[training_protocol.md](training_protocol.md) section 2.

**myCobot URDF import (verified 2026-12-27, run by the user).** It installs the `importers` extra (9 packages in a
dry run), writes a USD to `C:\dev\mycobot-usd` and opens a still preview without physics. `--help` was checked:

```powershell
cd C:\dev\IsaacLab
uv run --locked --extra importers python scripts/tools/convert_urdf.py "C:\Users\nuhbm\OneDrive\Desktop\nuhs projects\3 - RL in Isaac Lab\assets\mycobot_280_m5\mycobot_280_m5.urdf" C:\dev\mycobot-usd --fix_base --viz newton_gl
```

The viewer showed the arm upright and in one piece (the user's screenshot). The USD holds 0.85 kg, the URDF's joint, speed and torque limits
and one convex hull per link (read with `pxr`, 2026-12-27).

**Joint range test (verified 2026-12-27, run by the user).** The arm stands on the desk mount and table, and each joint swings through most
of its range. `sim/route_check.py` checks the route for collisions without a simulator:

```powershell
cd C:\dev\IsaacLab
uv run --locked python "C:\Users\nuhbm\OneDrive\Desktop\nuhs projects\3 - RL in Isaac Lab\sim\joint_range_test.py" --viz newton_gl
```

- Result with the converter's default gains (stiffness 100 N·m/rad, damping 1 N·m·s/rad; not matched to arm B): every joint reached every
  target. The largest errors at rest were 0.00, 0.36, 0.13, 0.03, 0.00 and 0.00 degrees (joints 1 to 6), and at most 0.67 degrees while moving.
- The first attempt failed with "No articulations matching pattern". With Newton, Isaac Lab 3.0 simulates only what is declared in a scene
  config (`InteractiveSceneCfg`); prims spawned by hand are not imported.

**Our own tasks (verified 2026-12-27, EXP-008 to EXP-015).** The training commands are in [training_protocol.md](training_protocol.md) section 3 and
the scoring command in its section 12. The random goals and tracks are not in Git. Make them once, from the repository root (fixed seeds):

```powershell
C:\dev\IsaacLab\.venv\Scripts\python.exe sim\make_goals.py
C:\dev\IsaacLab\.venv\Scripts\python.exe sim\make_tracks.py
```

**Track-following test (verified 2026-12-27, run by the user).** The arm replays joint angles calculated in advance and carries the ring
along the buzz wire track (D-014) and back at 20 mm/s. This is a fixed plan, not a trained policy. `sim/buzz_track.py` designs the track and
the plan:

```powershell
cd C:\dev\IsaacLab
uv run --locked python "C:\Users\nuhbm\OneDrive\Desktop\nuhs projects\3 - RL in Isaac Lab\sim\follow_track_test.py" --viz newton_gl
```

- Result, the same in both directions: 0 touches, smallest gap 20.6 mm. The largest joint error was 0.34 degrees going and 0.35 coming back.
  The fastest joint speeds were 26, 26, 43, 50, 25 and 54 degrees/s (joints 1 to 6; limit 180).
- The simulator's flange position matched `sim/arm_model.py` to 0.00 mm.
- Touches are calculated from the ring-to-track distance; the ring and track do not collide in the simulator. The motors use the same
  unmatched default gains as above, so this does not show how closely arm B would follow the track.

The URDF itself is rebuilt and checked with the two scripts in [assets/mycobot_280_m5/](../assets/mycobot_280_m5/README.md) (verified
2026-12-26, with Isaac Lab's Python).

**Real arm (verified on arm B, 2026-12-16), from PowerShell at the repository root,** with the arm powered and its
base menu set to USB UART (section 9):

```powershell
# list serial ports (arm B appears as COM5; Windows may assign another number)
[System.IO.Ports.SerialPort]::GetPortNames()
# read-only state check: firmware versions, power, joint angles, servo temperatures and voltages, errors
C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\read_arm_state.py COM5
# first-motion test: turns joint 6 by +10 degrees at speed 15, then back (only joint 6; COM5 is hard-coded)
C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\nudge_j6.py
# mount test (verified 2026-12-26): --plan prints the route without moving; no option runs it; --fold folds from upright
C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\mount_reach_test.py --plan
# delay tests (run on arm B, 2026-12-28; results in section 9): the first never moves the arm, the second turns joint 6
C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\read_speed_test.py COM5
C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\delay_test.py COM5
```

On 2026-12-16 the first two scripts were run from their scratchpad copies, which are identical to the files in
`hardware/mycobot/`.

## 9. Robot hardware: Elephant Robotics myCobot 280

| Item | Value | Source |
|---|---|---|
| Robots | **two** Elephant Robotics myCobot 280 arms, 6-DOF desktop arms. **Arm A**: the user's first (2026-11-17). **Arm B**: given to the user on 2026-12-16 ("they said i could have it"); the user wants to avoid damaging it. Serial numbers not recorded | the user |
| Variant | both **myCobot 280 M5** (M5Stack) | the user: arm A 2026-12-07, arm B 2026-12-16 |
| Power rating on the base label | arm A **"12V 60W"**; arm B **"DC 12 V 60 W"**. Both imply 5 A and match Elephant Robotics' M5 spec sheet (DC 12V, 5A, 60W) | the user read the labels, 2026-12-07 and 2026-12-16 |
| Polarity symbol on the arms' labels | **not reported** for either. Center-positive is supported for arm B by its working on an adapter measured at +12.24 V | the user; inference |
| DC power socket size | **not measured.** The SANSUN plug powers arm B, so it makes contact; its fit was not described. Most guides give 5.5 × 2.1 mm; Elephant Robotics' parameters page gives 6.5 mm outer and 2.0 mm inner | sources below |
| Kit accessories | **none**: no power adapter, no cables, no base and no gripper | the user, 2026-12-07 |
| Gripper | **none.** Not needed for the buzz wire game; the user considers one too expensive for now | the user, 2026-12-07 |
| Servos | **Arm A:** the **joint 3** servo failed on the first power-up (2026-12-12): it overheated and a capacitor inside it burst; the other five are untested. **Arm B:** all six enabled and healthy (2026-12-16); joints 1–3 read 12.3, 12.2, 12.2 V and joints 4–6 read 7.4, 7.5, 7.6 V | the user (joint 3: 2026-12-16); `get_servo_voltages` on arm B |
| Power adapter | **SANSUN brand, label 12V 5A**, arrived 2026-12-12. Measured **+12.24 V** unloaded with the user's multimeter (2026-12-16; probe orientation not stated). Powers arm B normally with a steady light. Model number, polarity symbol and safety marks not read. Recommended spec: 12V DC, 5A (60W), 5.5 × 2.1 mm, center-positive, UL or ETL listed (D-010) | the user: ordered 2026-12-07; arrived 2026-12-12 (the user wrote "san sun"); measured 2026-12-16 |
| USB cable | **solved:** a USB-C cable the user already had carries data (the user was unsure; COM5 appearing proved it). It goes into the USB-C port on the base | `GetPortNames()` before and after connecting, 2026-12-16 |
| Serial port | arm B: **COM5**, "USB-Enhanced-SERIAL CH9102 (COM5)", wch.cn driver already installed, `VID_1A86&PID_55D4`. Windows may assign another number to another arm or USB port | `Get-CimInstance Win32_PnPEntity`, 2026-12-16 |
| Firmware | arm B: `get_system_version` 7.2, `get_basic_version` 2.4, `get_transponder_mode` 0 | `read_arm_state.py`, 2026-12-16 |
| Firmware joint limits | arm B: J1 ±168°, J2 ±140°, J3 ±150°, J4 ±150°, J5 ±165°, J6 ±180° | `get_joint_min_angle` / `get_joint_max_angle` for joints 1–6, 2026-12-16 |
| Mount | **Assembled and tested slowly at full reach in front of the arm, 2026-12-26** ("Mount test" below; D-010). A 3D-printed base in two identical halves, 150 × 110 × 32 mm, with a 5 × 5 grid of 5.0 mm holes for the user's blue LEGO Technic friction pins, joined by four M3 × 25 mm bolts. Files, parameters and assembly: [cad/README.md](../cad/README.md) | `cad/mount/`; the user reported it printing, 2026-12-26 |
| Base underside | a 5 × 5 grid of Technic pin holes in the middle; 8 plain round holes, two near each corner, at about ±22.2 mm and ±28.2 mm from the centre and about 4.9 mm across (**estimated** from the photo, scaled by the 8 mm pin pitch; not measured with calipers); the M5Stack bus header at the back edge, labelled SCK, MI, MO, SCL, SDA, G, 3V3, 5V | the user's photo, 2026-12-18 (`hardware/mycobot/photos/2026-12-18_base-underside.jpeg`, kept locally and ignored by Git; which arm was not stated) |
| End flange (joint 6) | a 3 × 3 grid of Technic holes; 4 small Phillips screws between them, which probably hold the flange to the servo (hypothesis; do not remove); 4 brass threaded inserts around the rim, about 90° apart, whose holes measure **about 1.8 mm** across. Thread size not confirmed: the user thinks M2. The reading falls between the inner thread diameters of M2 (about 1.6 mm) and M2.5 (about 2.0 mm) (inference). Test-fit an M2 screw first, without forcing it | the user's photo, 2026-12-18 (`hardware/mycobot/photos/2026-12-18_end-flange.jpeg`, kept locally and ignored by Git); the user's calipers |
| LEGO reference parts | `cad/lego/technic-friction-pin.stl`, a Technic friction pin, 6.1 × 6.2 × 15.9 mm; `cad/lego/technic-beam-1x5.stl`, a 1 × 5 Technic beam, 39.4 × 7.4 × 7.9 mm (about 8 mm hole pitch). Both binary STL in mm. The user added them as `connector.stl` and `1x5 piece.stl` on 2026-12-18; they were moved and renamed at the user's request ("make a cad folder"). The user downloaded them and did not make them, so they are kept locally and ignored by Git | the user; bounding boxes measured with a standard-library STL reader |
| Reference photos | `hardware/mycobot/photos/`, ignored by Git: `2026-12-16_armB_base-menu.jpeg` (was `WhatsApp Image 2026-12-16 at 22.44.06.jpeg`), `2026-12-18_base-underside.jpeg` (was `... 2026-12-18 at 18.26.24.jpeg`) and `2026-12-18_end-flange.jpeg` (was `... 18.26.33.jpeg`). Moved from the repo root on 2026-12-18 | `mv`, sizes unchanged (49,001, 359,319 and 408,641 bytes) |
| Control software | **verified on arm B:** `pymycobot` 4.0.8, class `MyCobot280(port, 115200)`, over USB serial through the base's USB-C port, from `C:\dev\mycobot-venv` (D-011). Opening the port sends nothing; `get_*` and `is_*` calls only query | 2026-12-16; library source read with `inspect.getsource` |
| Simulation model | **Found (2026-12-18):** Elephant Robotics' official `mycobot_280_m5.urdf` in [`elephantrobotics/mycobot_ros2`](https://github.com/elephantrobotics/mycobot_ros2), branch `humble`, path `mycobot_description/urdf/mycobot_280_m5/`. The file was last changed in commit `98fe056bdb9c` (2026-01-21, "updated motion range parameters for all 280 series URDF files"). The same folder has Collada meshes (`joint1.dae` to `joint7.dae`, `G_base.dae`), a `mycobot_step.STEP` CAD file, and variants with the adaptive gripper, camera flange and pump. **A corrected copy was imported on 2026-12-27** (section 8, D-013). What the original contains, and what had to be fixed: see the note below this table | `gh api` tree and file download, 2026-12-18; the agent read the 207-line file |

**The mount's place on the table (the user, 2026-12-27):** "now its on the table in the middle of the longer side". The table is 18.2 mm thick. The
simulation places the arm's centre 55 mm from the clamped edge (`sim/arm_model.py`; calculated, not measured). The mount test below was done in the
earlier place, on the short side. On 2026-12-30 the user said that it had been repeated in the new place; the output was not seen.

**Delay of arm B, measured 2026-12-28** (run by the user; console output; first version of `delay_test.py`, 5 turns there and back):

- **Reading speed** (`read_speed_test.py`, arm standing still, 200 readings): median 13.0 ms, 95% within 13.3 ms, slowest 79.3 ms, about 75 per second,
  none failed. The angles did not change at all (spread 0.00 degrees on every joint).
- **From order to movement** (`delay_test.py`, joint 6, 10 degrees, speed 15, which gave 26 to 27 degrees per second): the movement began after a
  median of 125 ms (92 to 177 ms, 7 turns, calculated from a line through the readings). It was clearly seen (0.5 degrees) after a median of 237 ms
  (157 to 874 ms, 8 turns).
- **Odd turns:** turn 3 showed no movement in either direction (the order was lost, or never sent because the reading before it failed: that
  version did not tell the two apart), and one turn was seen only after 874 ms.
- Joint 6 ended 0.61 degrees from where it started.
- Motor temperatures 22 to 23 degrees C.

**Second delay test, 2026-12-28** (run by the user; 10 turns there and back; every reading is in
`hardware/mycobot/measurements/delay_test_2026-12-28_00-42-20.csv`, 4138 readings; the numbers below were calculated from that file):

- **Order to first visible movement:** median 146 ms, 140 to 225 ms (18 turns; for turns whose start was not watched, found by matching the curve of
  the 6 that were). That is 4 to 7 decisions of the policy. It includes about 13 ms for the reading itself. Measured with single orders from
  standing still; a stream of 30 orders per second may behave differently (not measured).
- **Lost questions:** in 13 of 20 turns a question sent within 70 ms of the order got no answer. The library waits about 215 ms before it asks
  again, so the program was blind for that time. This explains why the movement was "clearly seen" so late. An own reader with a shorter wait
  should avoid most of it (not tried).
- **While moving**, the angles were new at every reading, 13 ms apart. The earlier idea that the arm refreshes its angles in steps was wrong.
- **It stops short:** every turn that could be read ended 0.59 to 0.62 degrees before its target, in both directions. So the miss depends on the
  direction of the movement. The simulation uses a random miss that stays the same during a try.
- **One silence:** in the last turn the arm answered nothing for 3.0 s, although it did complete the movement. Not explained. A program that plays
  the game must stop the arm when readings stay away.

**Stream test at 30 orders a second, 2026-12-28** (run by the user: `stream_test.py COM5`, first version; joint 6, 10 degrees, speed 15, refresh mode
already on; 4 waves of 4 s, then 8 waves of 2 s; every message is in `hardware/mycobot/measurements/stream_test_2026-12-28_17-19-59.csv`; the
numbers below were calculated from that file). **Arm B cannot keep up with 30 orders and 30 questions a second:**

- **Messages:** of the 30 orders a second, 17 to 18 got a receipt (41 to 43% did not). Of the 30 questions a second, 15 to 16 got an answer, a third
  of them after more than 25 ms (47 to 49% never did). The longest time without an answer was 234 ms. No long silence.
- **Probable cause (inference):** the arm handles one message at a time and drops what arrives meanwhile. After an order with a receipt, 51 to 54% of
  the next questions were answered; after one without, 78 to 80%.
- **Lag:** an angle seen in an answer had been ordered 287 ms earlier (median, slow waves; 8 out of 10 between 214 and 380 ms) or 234 ms (quicker
  waves; 187 to 333 ms). That is about 7 to 9 decisions, and it includes the 0.6 degrees that the joint stays behind. The two "FOLLOWS" numbers that the
  program printed (107 and 179 ms) are not reliable: the delay was not constant, and the answers were 0.42 and 0.91 degrees off the fitted wave.
- **Frozen readings:** 35 to 43% of the answers repeated the one before, followed by jumps such as 1.75 degrees in 14 ms. Either the arm reported old
  angles or it moved in jerks; not settled. It did not happen at 20 orders a second (next test).

**Stream test at 10, 15 and 20 orders a second, 2026-12-28** (run by the user: `stream_test.py COM5`; joint 6 only, 8 waves of 2 s at each pace; the
program's output; messages in `hardware/mycobot/measurements/stream_test_2026-12-28_17-28-24.csv`). **All three paces work:** every question was
answered in time, and at most 1% of the orders had no receipt.

| Orders a second | Seen late (median) | 8 out of 10 | Shifted wave | Stays behind | Fit error |
|---|---|---|---|---|---|
| 10 | 197 ms | 182 to 261 ms | 155 ms | 0.51 degrees | 0.12 degrees |
| 15 | 176 ms | 161 to 231 ms | 134 ms | 0.53 degrees | 0.10 degrees |
| 20 | 155 ms | 144 to 216 ms | 103 ms | 0.68 degrees | 0.08 degrees |

"Seen late" includes what the joint stays behind; "shifted wave" is the delay without it. At 20 a second the speeds seen while moving were 5.5 to
17.2 degrees a second (8 out of 10; at most 23.4), against up to 131 at 30 a second.

**The same with all six joints in every order, 2026-12-28** (run by the user: `stream_test.py COM5 15 20 24 all`; the other five joints were told to stay
where they were; messages in `hardware/mycobot/measurements/stream_test_2026-12-28_17-33-01.csv`). **20 a second works, 24 is too fast:**

| Orders a second | No receipt | Never answered | Seen late (median; 8 out of 10) | Shifted wave | Stays behind | Fit error |
|---|---|---|---|---|---|---|
| 15 | 0% | 0% | 177 ms; 161 to 234 | 135 ms | 0.53 degrees | 0.10 degrees |
| 20 | 0% | 0% | 158 ms; 144 to 219 | 107 ms | 0.65 degrees | 0.08 degrees |
| 24 | 1% | 5% | 153 ms; 135 to 210 | not reliable | not reliable | 0.21 degrees |

**Where the limit is, 2026-12-28** (run by the user on their own initiative: `stream_test.py COM5 21 22 23 all`; messages in
`hardware/mycobot/measurements/stream_test_2026-12-28_17-34-45.csv`). **23 a second still works**, so the limit is between 23 and 24:

| Orders a second | No receipt | Never answered | Seen late (median; 8 out of 10) | Shifted wave | Stays behind | Fit error |
|---|---|---|---|---|---|---|
| 21 | 0% | 0% | 153 ms; 138 to 214 | 100 ms | 0.66 degrees | 0.05 degrees |
| 22 | 0% | 0% | 152 ms; 140 to 208 | 101 ms | 0.66 degrees | 0.08 degrees |
| 23 | 0% | 0% | 150 ms; 138 to 210 | 101 ms | 0.65 degrees | 0.10 degrees |

A receipt came 7 to 8 ms after the order (median; 95% within 8 ms). The game now makes 20 decisions a second (D-016). Not measured: joints 1 to 5 while moving,
several joints moving at once, and speed settings above 15.

**Faster waves, 2026-12-28** (run by the user: `stream_test.py COM5 fast`; joint 6, 20 orders a second to all six joints, speed setting 35 instead of 15;
8 waves of 2 s of each size; messages in `hardware/mycobot/measurements/stream_test_2026-12-28_18-23-31.csv`). **The arm keeps up with 47 degrees a second,
and the delay that a policy would notice does not grow:**

| Wave | Fastest asked / seen | No receipt | Never answered | Seen late (median; 8 out of 10) | Shifted wave | Stays behind | Fit error |
|---|---|---|---|---|---|---|---|
| 10 degrees | 16 / 19 degrees/s | 0% | 0% | 157 ms; 145 to 228 | 106 ms | 0.69 degrees | 0.11 degrees |
| 20 degrees | 31 / 33 degrees/s | 0% | 0% | 142 ms; 136 to 165 | 122 ms | 0.51 degrees | 0.11 degrees |
| 30 degrees | 47 / 48 degrees/s | 0% | 0% | 148 ms; 139 to 156 | 141 ms | 0.21 degrees | 0.20 degrees |

In fast waves the program cannot separate the delay from the staying behind well: on a pretend arm with a limited top speed it also gave a longer delay
and a smaller miss than the true ones. So use "seen late" here. The simulated delay (1 to 3 decisions, about 110 to 210 ms in all) still covers it.
Speed setting 35 is enough for at least 47 degrees a second; its top speed is not measured. Whether the plate moved smoothly was not reported.

**The official URDF, read 2026-12-18** (`mycobot_280_m5.urdf` at commit `98fe056bdb9c`; only our corrected copy was imported, section 8):

- **Structure:** a fixed root link `g_base`, carrying the official G Base clamp mesh (which the user does not have),
  then links `joint1` to `joint6` and `joint6_flange`, joined by six revolute joints. The robot is named
  "firefighter", an apparent copy-paste. The joint names are offset by one: `joint2_to_joint1` is the firmware's
  joint 1, and so on to `joint6output_to_joint6`, which is joint 6. In the simulation the
  ring's stick points straight out of this flange (D-014).
- **Joint limits match arm B's firmware** (the "Firmware joint limits" row of the table above) for joints 1–4 and 6: ±2.9321 rad (±168.0°),
  ±2.4434 (±140.0°), ±2.6179 (±150.0°), ±2.6179 (±150.0°) and ±3.14159 (±180°). **Joint 5 differs:** the URDF allows
  −2.7052 / +2.7925 rad (−155.0° / +160.0°), and the firmware ±165°. The URDF's range is the tighter one.
- **Corrected on 2026-12-26** in [assets/mycobot_280_m5/](../assets/mycobot_280_m5/README.md) (D-013). One more problem was found then:
  six of the seven link meshes are tagged `Y_UP`, but fit together only if the tag is ignored. The list below describes the official file.
- **Must be fixed or checked before training:**
  - **No link has an `<inertial>` element**, so the file has no masses or inertias. The whole arm weighs 800–850 g
    (spec sheet), so per-link masses must be estimated and added, or set through the importer's density option.
  - Every joint has `effort="1000.0"` and `velocity="0"`, which look like placeholders. A zero velocity limit could be
    read as "cannot move", so set the actuator limits in the Isaac Lab config.
  - The collision shapes are the full visual meshes. Check what the importer turns them into (for example convex
    hulls).
  - The meshes are Collada (`.dae`) with `package://mycobot_description/...` paths. Whether the importer reads them
    and resolves those paths is untested; converting the meshes to STL or OBJ with relative paths is the fallback.
  - The file declares a `xacro` namespace and one unused `<xacro:property>`, but is otherwise plain URDF. Parsers
    usually ignore unknown elements (untested).
  - The zero pose and each joint's direction must be compared with the firmware's angles on arm B (TODO P3).

**First power-up of arm A, 2026-12-12 (failed).** From the user's reports in the 2026-12-12 session, in order:

1. The user connected the newly arrived SANSUN adapter to the arm. Whether the adapter's label and the plug fit had
   been checked first was not reported.
2. The M5Stack screen in the base stayed black. Whether its side power button was pressed was not reported.
3. The adapter's green light began blinking once it was connected to the arm, according to the user. A green light
   also blinked near the end-effector flange (probably the Atom module; not confirmed).
4. One motor got hot, and there was a smell of hot plastic. The agent told the user to unplug at the wall.
5. The user opened that link's cover. Their photos, seen by the agent, show a servo with brown fibrous debris around
   its white connector, and a small silver electrolytic capacitor with its can split open, which the user removed.
   The debris is most likely the paper from inside the capacitor (hypothesis).
6. The user reads the capacitor's marking as "25 or 250" µF. Because 250 µF is not a standard value, "25" is probably
   the voltage rating, 25 V (hypothesis; a close-up photo would confirm it).

On 2026-12-12 the cause was not determined. The candidates, and how to tell them apart (the 2026-12-16
classification follows below):

| Finding | Likely cause | Consequence |
|---|---|---|
| Capacitor rated 16 V or more, adapter center-positive 12 V | a defect or earlier damage in that servo | replace that servo; the other five are probably fine |
| Capacitor rated 10 V or less | the servo was not built for 12 V | stop: check the arm's real supply voltage before powering it with any adapter |
| Adapter center-negative | reversed polarity | the adapter caused it; the other servos may also be damaged |

A blinking light on a switch-mode adapter under load often means its overload or short-circuit protection is cutting
out and retrying, which would fit a shorted capacitor (general knowledge, untested here). The user believed only that
servo was damaged. Arm A stays **unpowered** until its joint 3 servo is replaced.

How the 280 M5 powers on: arm B turned on as soon as the adapter was plugged in, with a click (2026-12-16); no button
press was reported. M5Stack Basic modules also have a power button on their left side (general knowledge).

**Cause of arm A's failure (classified 2026-12-16): most likely a fault inside the joint 3 servo.** This is the first
row of the table above, except that the capacitor's rating is still unread. Evidence:

- The SANSUN adapter reads +12.24 V with nothing connected (the user's multimeter). That rules out overvoltage.
  Together with arm B's positive servo voltages below, it also rules out reversed polarity (inference).
- Arm B, the same model with the same rating, runs normally on the same adapter. Its servos report a positive
  12.2–12.3 V (joints 1–3), stay at 26–31 °C, and report error information 0.
- The failed joint is joint 3 (the user). On arm B, joint 3 is one of the 12 V servos, so arm A's joint 3 was most
  likely fed its normal voltage.

Not confirmed: the capacitor's printed voltage, the multimeter probe orientation, and that arm A is wired like arm B.
Arm A stays unpowered until a joint 3 servo is fitted. The user believes the servo was already faulty before it
reached them (2026-12-16); the evidence fits that.

**Second arm (arm B), first power-up and USB connection, 2026-12-16 (worked).** In order:

1. The user plugged the SANSUN adapter into arm B. There was a click, then the screen turned on (the user). The click
   is probably the servos switching on (hypothesis). Over the next minutes it stayed cool and the adapter light
   stayed steady (the user).
2. The screen showed it trying to connect to Wi-Fi, then that the Wi-Fi connection failed. The user pressed Exit.
3. The screen then showed the **"MyCobot / Basic Transponder"** menu: **USB UART**, **WLAN Server** (selected),
   **Bluetooth**, **EXIT**, with the three buttons labelled **DOWN**, **UP**, **OK** (the user's photo, seen by the
   agent).
4. Before the cable: `[System.IO.Ports.SerialPort]::GetPortNames()` listed no ports. After the user connected a USB-C
   cable to the base: COM5, "USB-Enhanced-SERIAL CH9102 (COM5)", status OK.
5. With **WLAN Server** still selected, every `pymycobot` query returned −1. With `debug=True` the library wrote
   `fe fe 02 20 fa` (the get-angles request) three times and read nothing back; `in_waiting` was 0.
6. The user pressed **UP** (to USB UART), then **OK**. The screen showed "connect test Atom:ok" and an exit button,
   which was left alone.
7. `hardware/mycobot/read_arm_state.py COM5` then returned: system version 7.2, basic version 2.4, transponder mode 0,
   power on 1, all servos enabled 1, angles [47.37, -137.28, 136.66, 42.89, 152.75, 63.54], servo temperatures
   [26, 28, 27, 31, 28, 27] °C, servo voltages [12.3, 12.2, 12.2, 7.4, 7.5, 7.6] V, error information 0.
8. `hardware/mycobot/nudge_j6.py` moved joint 6 by 10° and back. Results are in
   [training_protocol.md](training_protocol.md) section 17.

**Procedure for the next power-up** (from the above): plug in the adapter and stay at the wall plug; press Exit on
the Wi-Fi screen; press UP until the cursor is on USB UART, then OK, and wait for "Atom:ok"; connect the USB-C cable;
check the port with `GetPortNames()`; run `read_arm_state.py` before any motion.

**Power-off procedure** (suggested by the agent on 2026-12-16; not confirmed that the user did it this way): fold the
arm, rest a hand on it, unplug the adapter at the wall, then unplug the USB-C cable. If the screen stays on, a quick
double-press of the M5Stack's left power button turns it off (general M5Stack knowledge, untested here).

**From Elephant Robotics' documentation** (read 2026-12-07, untested here):

- [M5 product parameters](https://docs.elephantrobotics.com/docs/mycobot_280_m5_en/1-ProductInformation/2.ProductParameter/2-ProductParameters.html):
  - The specs table gives "Power Input | 12V, 5A", "Weight | 800g" and "Communication | Type-C".
  - The text on the DC socket gives 6.5 mm outer and 2.0 mm inner, and says "the 8.4V 5A DC power adapter provided by
    the manufacturer can be used". This contradicts the table. The user's label says 12V, so the 8.4 V figure does not
    apply to this unit.
  - The base Type-C port "can be used to connect and communicate with the PC. When this interface is used, the G1 and
    G3 interfaces are occupied."
  - The Type-C port at the end of the arm can be used for PC communication and firmware updates.
- [M5 spec sheet](https://www.elephantrobotics.com/en/mycobot-280-m5-new-specificatons-en/) (2023 model, judging by its links):
  - "Power Input | DC 12V, 5A 60W", "Weight | 850g" and "Interfaces | Type-C *1".
  - Payload 250 g, working radius 280 mm, positioning accuracy ±0.5 mm, working temperature −5 °C to 45 °C.
- The "Unpacking and first use" page did not load (two timeouts). Third-party guides, such as
  [this Hackster guide](https://www.hackster.io/Elephant-Robotics-Official/compact-6-dof-robot-arm-mycobot-280-pi-setup-guide-user-case-cc2499)
  (written for the Pi variant), give a 5.5 × 2.1 mm plug and 12 V at 3–5 A.

**Rejected power option:** the Talentcell 12V 6000mAh Li-ion pack (YB1206000). According to the manufacturer's answer
on a seller page, its 12 V output is limited to 3 A, which is below the arm's 5 A rating, and its output falls from
12.6 V to 9.0 V as it discharges. See D-010.

**CAD and printing tools (2026-12-25):** SolidCraft v0.64.0 for the design, and Bambu Studio 02.07.01.62 with the user's Bambu
Lab P1S (0.4 mm nozzle) for the print. SolidCraft's agent connection can save only to its own temporary folder unless it is
started with `--allow-path DIR`, so the agent copied the files into `cad/mount/`,
and on 2026-12-28 into `cad/ring/` and `cad/track/`. Bambu Studio also works from a command line (`bambu-studio.exe --slice 0`, verified 2026-12-29); the agent
used that to make and slice `cad/track/buzz-wire_P1S.3mf`. It cannot start a print this way, and nothing was sent to the printer.

**The official G Base, measured from its mesh (2026-12-25):** `G_base.dae` at commit `98fe056bdb9c` (the same folder as the
URDF above) is 150 × 110 × 32 mm, in two 16 mm halves with 2.5 mm plates and 10 mm corner radii. It has:

- a 5 × 5 pin grid at 8.0 mm pitch, with holes of about 4.75 mm and 6.5 mm recesses about 0.7 mm deep
- bolts at (±61, ±38) mm, and inserts at (±65, ±46), (±47, ±40) and (±22, ±22) mm
- four small holes at (±35, 0) and (−23.4, ±14.5) mm, whose purpose is not known

The product page gives 174.8 × 166 × 31 mm instead. That size may include the clamps or packaging (a guess).

**Mount test on arm B, 2026-12-26 (run by the user, slow moves only).** `hardware/mycobot/mount_reach_test.py`, speed 15, one joint
at a time in steps of at most 20°.

- **Setup (the user):** the two halves are bolted, with 8 LEGO pins; whether the grid's corners are filled was not stated. The
  base is flush with a short side of a 30 × 15 in (762 × 381 mm) table and centred on it, held by two clamps on that side (photo).
  The arm's centre is therefore 190.5 mm from each long edge and about 55 mm from the clamped edge, if the base's 150 mm side
  runs along that edge (calculated, not measured). The table stands on carpet.
- **Route:** upright, full reach forward (joint 2 at −90°, flange 280 mm out), joint 1 to +45° (left) and −25° (right), and back.
  All moves completed; `--fold` then returned the arm to its rest pose.
- **Observed (the user):** "the grey part is secure" before the test; afterwards "the table shook very slightly on one move. we
  should be good". The user may add weights to the bottom of the table.
- **Readings:** servos 25–29 °C; voltages 12.2–12.3 V (joints 1–3) and 7.4–7.6 V (joints 4–6).
- **Joint error at rest (reported − target), single readings:** joint 1 +0.61° at 0°, −0.53° at 45°, +0.75° at −25°; joint 2 −0.79°
  at −90°. After the fold, up to 0.88° (joint 3).
- **Model check:** the firmware's flange position and the URDF's agreed within 6.2 mm (folded) and 9.7 mm (upright). At
  upright nearly all of it was height (420.3 against 410.6 mm); the cause is not known. Joint 1 positive turns left and joint 2 negative
  leans forward, as in the URDF.
- **Full-speed games, 2026-12-30:** the mount, in the middle of the longer side and with the new bottom half and the track's legs, held through 31 laps of the real game (EXP-025 to EXP-029).
- **Joint 6, 2026-12-30: on the real arm the ring sits about 45 degrees away from where the simulation has it**, turned about its own stick (EXP-025). The holes in the end plate only allow quarter
  turns, so `play_policy.py` corrects it: joint 6 turns 45 degrees further (`RING_TURN_DEG`). This is right only while the ring's plate stays in the holes it was in that night, or half a turn away. Why it is off is not known.
- **End plate height, measured by the user on 2026-12-30** at the start of the Easy track, where the plate faces straight down: **186.7 mm** from the table to
  its underside (ruler 180 mm, plus 6.7 mm of blank ruler below the 0). From the joint angles that the arm reported there, our model gives 187.4 to 188.1 mm
  (`hardware/mycobot/measurements/play_policy_2026-12-30_00-38-11.csv`, calculated with `sim/arm_model.py`). So the model is right to about 1 mm in this pose, and the
  printed legs (`track_h` 110) need no correction. One reading, one pose. The upright difference above is not explained: the user's estimate there was 450 mm, with a
  ruler too short for it, and the firmware's height at the start of the track was not read.
- **Error information 2** means joint 2 is past its limit (`pymycobot` docstring). The arm had been folded to −141.76° (limit ±140°).
  The code stayed at 2 after the joint was back in range and did not block any move.
- **Error information 16 to 19** means collision protection (`pymycobot` docstring). Seen as 19 on 2026-12-28, when the end plate was folded back
  against the upper arm (joint 4 at −136.4°, joint 2 at 7.1°) and joint 2 was told to turn 3.5°. It did not move (PROJECT_STATUS.md section 11).
- **Not tested:** straight sideways (±90°), backwards over the clamps, higher speeds, or a payload.

**Mount references** (untested here): Elephant Robotics' Flat Base and G Base attach to the arm with LEGO connectors
in its underside. A community design, the
[myCobot Lego Base Plate](https://stlfinder.com/model/mycobot-lego-base-plate-6dBzxhvR/4921688) on Thingiverse, is an
11 × 11 plate whose listing mentions four M4 nuts. Its fit with the 280 M5 has not been checked.

Some variants may need a firmware flash before Python control works (general knowledge, untested here). Record the
firmware version and the tool used if that happens. The measurements to take once it runs are in
[training_protocol.md](training_protocol.md) section 17.

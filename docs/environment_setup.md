# Environment Setup

How to reproduce the development and simulation environment. Every value is marked as either
**verified on this machine** (with the date and command) or **from official docs, untested here**.

**Status (still true on 2026-12-16): Isaac Lab, Isaac Sim and the RL libraries are NOT installed.** Section 5 is the planned,
untested procedure. Replace it with the verified procedure as each step is performed.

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
| uv | **not installed** | `which uv` |
| PyTorch | only `torch 2.13.0+cpu` in Python 3.11 (CPU build, `torch.cuda.is_available() == False`); none elsewhere | import check in each interpreter |
| Isaac Sim / Isaac Lab / omni | **not installed**: `isaacsim`, `isaaclab`, `omni` are not importable from any interpreter above, and none of `C:\isaacsim`, `C:\isaac-sim`, `C:\IsaacLab`, `~\isaacsim`, `~\IsaacLab` or the Omniverse folders exist | `importlib.util.find_spec`; `ls` |
| RL libraries | **none**: `rsl_rl`, `skrl`, `rl_games`, `stable_baselines3`, `gymnasium` are not importable anywhere | `importlib.util.find_spec` |
| Claude Code | 2.1.312 (VS Code extension) | `CLAUDE_CODE_EXECPATH` |
| Real-arm control venv (2026-12-16) | `C:\dev\mycobot-venv`, created with `py -3.12 -m venv` (Python 3.12.2); `pip install pymycobot` installed `pymycobot` 4.0.8, `pyserial` 3.5, `numpy` 2.5.5, `bleak` 3.1.0, `requests` 2.34.2 and `winrt-*` Bluetooth packages. D-011 (Tentative) | pip output |
| myCobot USB-serial driver (2026-12-16) | already installed: "USB-Enhanced-SERIAL CH9102 (COM5)", manufacturer wch.cn, status OK, device ID `USB\VID_1A86&PID_55D4\5901000968` (arm B) | `Get-CimInstance Win32_PnPEntity` |

To refresh this table, run `bash .claude/scripts/audit_project.sh` (ENV section) and copy any values that changed.

**Re-checked 2026-11-17** with `audit_project.sh` and `ls`: the driver is still 592.15, `uv` is still not installed,
`ISAACLAB_PATH` is unset, and `C:\dev` exists but `C:\dev\IsaacLab` does not. The other rows were not re-checked.

**Re-checked 2026-12-07, 2026-12-12 and 2026-12-16** with `audit_project.sh` (and on the first two dates also
`nvidia-smi`, `which uv` and `ls`). Unchanged: the driver (592.15), `uv` (not installed), `ISAACLAB_PATH` (unset) and
`C:\dev\IsaacLab` (does not exist). Changed: the Windows build, now 10.0.26300.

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
| Arm B (the second myCobot 280 M5) works but has no desk mount; arm A has a failed joint 3 servo | **Blocks real-arm motion beyond joint 6** (not installation) | Section 9 (user) |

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

No Isaac Lab command is verified yet. The planned training and evaluation entry points are in
[training_protocol.md](training_protocol.md) section 2.

**Real arm (verified on arm B, 2026-12-16), from PowerShell at the repository root,** with the arm powered and its
base menu set to USB UART (section 9):

```powershell
# list serial ports (arm B appears as COM5; Windows may assign another number)
[System.IO.Ports.SerialPort]::GetPortNames()
# read-only state check: firmware versions, power, joint angles, servo temperatures and voltages, errors
C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\read_arm_state.py COM5
# first-motion test: turns joint 6 by +10 degrees at speed 15, then back (only joint 6; COM5 is hard-coded)
C:\dev\mycobot-venv\Scripts\python.exe -I hardware\mycobot\nudge_j6.py
```

On 2026-12-16 both scripts were run from their scratchpad copies, which are identical to the files in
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
| Gripper | **none.** Not needed for the reach task; the user considers one too expensive for now | the user, 2026-12-07 |
| Servos | **Arm A:** the **joint 3** servo failed on the first power-up (2026-12-12): it overheated and a capacitor inside it burst; the other five are untested. **Arm B:** all six enabled and healthy (2026-12-16); joints 1–3 read 12.3, 12.2, 12.2 V and joints 4–6 read 7.4, 7.5, 7.6 V | the user (joint 3: 2026-12-16); `get_servo_voltages` on arm B |
| Power adapter | **SANSUN brand, label 12V 5A**, arrived 2026-12-12. Measured **+12.24 V** unloaded with the user's multimeter (2026-12-16; probe orientation not stated). Powers arm B normally with a steady light. Model number, polarity symbol and safety marks not read. Recommended spec: 12V DC, 5A (60W), 5.5 × 2.1 mm, center-positive, UL or ETL listed (D-010) | the user: ordered 2026-12-07; arrived 2026-12-12 (the user wrote "san sun"); measured 2026-12-16 |
| USB cable | **solved:** a USB-C cable the user already had carries data (the user was unsure; COM5 appearing proved it). It goes into the USB-C port on the base | `GetPortNames()` before and after connecting, 2026-12-16 |
| Serial port | arm B: **COM5**, "USB-Enhanced-SERIAL CH9102 (COM5)", wch.cn driver already installed, `VID_1A86&PID_55D4`. Windows may assign another number to another arm or USB port | `Get-CimInstance Win32_PnPEntity`, 2026-12-16 |
| Firmware | arm B: `get_system_version` 7.2, `get_basic_version` 2.4, `get_transponder_mode` 0 | `read_arm_state.py`, 2026-12-16 |
| Firmware joint limits | arm B: J1 ±168°, J2 ±140°, J3 ±150°, J4 ±150°, J5 ±165°, J6 ±180° | `get_joint_min_angle` / `get_joint_max_angle` for joints 1–6, 2026-12-16 |
| Mount | **none yet.** Planned: a 3D-printed plate with the user's blue LEGO Technic friction pins, fixed to the desk (D-010, Tentative) | the user, 2026-12-07 |
| Control software | **verified on arm B:** `pymycobot` 4.0.8, class `MyCobot280(port, 115200)`, over USB serial through the base's USB-C port, from `C:\dev\mycobot-venv` (D-011). Opening the port sends nothing; `get_*` and `is_*` calls only query | 2026-12-16; library source read with `inspect.getsource` |
| Simulation model | a URDF from Elephant Robotics | general knowledge, untested here |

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

**Mount references** (untested here): Elephant Robotics' Flat Base and G Base attach to the arm with LEGO connectors
in its underside. A community design, the
[myCobot Lego Base Plate](https://stlfinder.com/model/mycobot-lego-base-plate-6dBzxhvR/4921688) on Thingiverse, is an
11 × 11 plate whose listing mentions four M4 nuts. Its fit with the 280 M5 has not been checked.

Some variants may need a firmware flash before Python control works (general knowledge, untested here). Record the
firmware version and the tool used if that happens. The measurements to take once it runs are in
[training_protocol.md](training_protocol.md) section 17.

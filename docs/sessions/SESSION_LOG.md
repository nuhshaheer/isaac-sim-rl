# Session Log Index

One row per AI work session, newest first. Each session has its own file in this folder, named `YYYY-MM-DD-topic.md`,
created from [the template](../../.claude/skills/wrap/session-log-template.md). `/wrap` adds the row for its session,
or updates that row in place on a rerun. It never adds a second row for the same log.

For the current state of the project, read [PROJECT_STATUS.md](../../PROJECT_STATUS.md), not these logs.

| Date | Session log | Topic | Outcome |
|---|---|---|---|
| 2026-12-16 | [2026-12-16-second-mycobot-bring-up-and-first-motion.md](2026-12-16-second-mycobot-bring-up-and-first-motion.md) | Catch-up; second myCobot 280 M5 (arm B) power-up, USB connection and first motion | SANSUN adapter measured +12.24 V and powered arm B cool. Arm B on COM5 answered pymycobot 4.0.8 once set to USB UART (D-011 venv); joint 6 moved 10 deg and back. Arm A failure classified as most likely a joint 3 servo fault. hardware/mycobot/ scripts added. No install or training; driver still 592.15 |
| 2026-12-12 | [2026-12-12-mycobot-first-power-up-servo-failure.md](2026-12-12-mycobot-first-power-up-servo-failure.md) | Catch-up; the 12 V adapter arrived; first power-up of the myCobot 280 M5 | SANSUN 12V 5A adapter arrived. On the first power-up one servo overheated and a capacitor in it burst; cause not determined, arm kept unpowered. Stale commit references fixed. No install or training; driver still 592.15 |
| 2026-12-12 | [2026-12-12-mycobot-power-and-mount.md](2026-12-12-mycobot-power-and-mount.md) | Catch-up (2026-12-07); myCobot 280 M5 power supply, cables and mount | Arm identified as the 280 M5, label "12V 60W". Battery pack rejected; 12 V 5 A adapter ordered; 3D-printed LEGO Technic mount planned (D-010). Stale commit references fixed. No install or training; driver still 592.15 |
| 2026-11-17 | [2026-11-17-catchup-and-mycobot-arm-pivot.md](2026-11-17-catchup-and-mycobot-arm-pivot.md) | Catch-up, GitHub account rename, myCobot 280 arm, Linux dual boot, effort estimate | Docs fixed for the rename; project switched from legged locomotion to the myCobot 280 arm (D-008); Windows-first proposed (D-009). No install or training yet; driver and adapter still needed |
| 2026-10-29 | [2026-10-29-project-setup-and-handoff-workflow.md](2026-10-29-project-setup-and-handoff-workflow.md) | Git and GitHub setup, handoff documentation, `/catchup` and `/wrap` | Repo initialized; private GitHub repo created (nothing pushed); docs built from verified facts; skills and scripts implemented and tested. Isaac Lab not installed yet |

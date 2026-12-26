# Session: desk mount for the myCobot 280, designed and set up for printing

**Date:** 2026-12-25 to 2026-12-26 (it ran past midnight)
**Session ID:** 278cc6f8-0747-483e-8878-1cb58b229b36
**Agent:** Claude Code (claude-opus-5-6), VS Code extension
**Starting commit:** c328a22 Speed-test the Franka reach task up to 4096 environments (EXP-002 to EXP-006) and record its design
**Ending commit:** uncommitted: see Commit section

## Starting state and objective

- `/catchup` on 2026-12-25: `git_sync.sh` reported `up-to-date`; `check_docs.sh` and `audit_project.sh` had 0 failures and 0
  warnings. The recommended next task was EXP-007, the full Franka reach training run.
- The user asked instead for the desk base that arm B needs before larger motions (D-010). They sent a photo of Elephant
  Robotics' G Shape Base V2.0, its specification table, and a sketch of two options: holes for separate LEGO pins, or pins
  printed as part of the base.

## Work completed

1. Catch-up. Two stale items were found that the scripts do not check: PROJECT_STATUS.md named `7b6df14` as the current
   revision, and the 2026-12-18 speed-test log still said "uncommitted". Both are fixed.
2. Gave the user an estimate for the whole project: about 50 to 100 more hours of their time. This is a guess, not a plan.
3. Measured the official `G_base.dae` mesh (`mycobot_ros2`, commit `98fe056bdb9c`), the local LEGO reference parts, and the
   photo of the arm's underside.
4. Designed the mount in SolidCraft: two identical halves, a 5 × 5 pin grid, four M3 bolts, and a strip for testing pin holes.
5. Built a Bambu Studio project for the user's P1S with two plates (the test strip, and both halves).
6. Changed the pin holes from 4.9 to 5.0 mm after the user wrote "id say we go 5.0", then re-exported the half and rebuilt the
   project.
7. Explained the two halves, the assembly, the hardware and which side the pins go in.
8. Suggested videos on RL and Isaac Lab, chosen by title and description only (not watched), and explained each part of the
   EXP-007 command.
9. `/wrap`.

## Files changed

Created by the agent, in `cad/mount/`:

- `mycobot-base.sc`: the parametric design
- `base-half_print-2x.stl`: one half, to print twice
- `pin-fit-test.stl`: the test strip (4.8, 4.9, 5.0 and 5.1 mm holes)
- `mycobot-base_P1S_5.0mm.3mf`: the Bambu Studio project

Documentation:

- `PROJECT_STATUS.md`, `TODO.md`: the mount's new state, its risks and the remaining steps
- `DECISIONS.md`: a follow-up in D-010
- `docs/environment_setup.md`: the mount row, the G Base measurements, estimated hole positions under the arm, and the CAD tools
- `cad/README.md`: a `mount/` section with files, parameters, print settings and assembly
- `README.md`, `CLAUDE.md`, `PROJECT_BACKGROUND.md`: the mount's status, who does the CAD, and one lesson
- `docs/training_protocol.md`: larger arm motion now waits for a mount that is "built and tested", not one that "exists"
- `docs/sessions/SESSION_LOG.md`: this session's row
- `docs/sessions/2026-12-18-franka-reach-speed-test.md`: **Ending commit** backfilled to `c328a22` (the only change)
- this log

No uncommitted changes by anyone else were found.

## Code and configuration changes

None in code, task configs, rewards or hyperparameters. CAD parameter changed: `pin_d` from 4.9 to 5.0 mm. All parameters are in
[cad/README.md](../../cad/README.md).

## Training and evaluation commands executed

None. No command was sent to either arm.

## Tests, training runs and outcomes

**CAD checks, first version (4.9 mm pin holes):**

| Check | Result |
|---|---|
| One half | 110,772.14 mm³ against 110,772 expected; 150 × 110 × 16 mm; one closed body |
| Assembled size | 150 × 110 × 32 mm |
| Overlap between the two halves | none |
| Trial M3 × 25 bolt, nut and LEGO pin in the model | no overlaps |
| Hole positions | 25 pin holes at 8 mm pitch; bolts at (±61, ±38); the rest as designed |
| Rebuild with `pin_d` from 4.8 to 5.1 mm | 5 of 5 rebuilt |
| Thinnest real wall | 1.5 mm, between neighbouring recesses (calculated) |
| STL files | no open edges; volumes 110,773.6 and 3,430.1 mm³ |

**After the change to 5.0 mm:** total volume 224,731.99 mm³ against 224,732 expected; no overlap between the halves; the STL has
no open edges, and all 25 pin holes measure 5.00 mm. The trial bolt and pin were not repeated.

**Slicing (Bambu Studio command line, no warnings):**

| Plate | Estimated time | Filament |
|---|---|---|
| Test strip | 14.9 min | 3.7 g |
| Both halves, 5.0 mm holes | 383.8 min (about 6 h 24 min) | 177.0 g |

**Not tested:** how the pins fit in the printed holes, how the arm fits the grid, the bolts and nuts, the mount's strength, and the
real print time. The user reported the print as started; whether it finished is not known.

**Wrap checks:** `git_sync.sh --check-only`: `RESULT: up-to-date`, ahead 0, behind 0. `check_docs.sh` and `audit_project.sh` were
rerun after the documentation updates: 0 failures and 0 warnings each. No Python, task or config file changed, so no syntax check or smoke test was
needed.

## Checkpoints and artifacts

No runs or checkpoints. The four files in `cad/mount/` (about 5 MB in total) are meant to be committed: they were made for this
project, not downloaded. A search of them for the user's name, email address and folder paths found nothing.

## Bugs, failed approaches and troubleshooting

- **SolidCraft would not save into the repository:** its agent connection may write only to its own temporary folder ("allow another
  folder with `--allow-path DIR`"). The files were saved there and copied into `cad/mount/`. The SolidCraft tab from this session is
  tied to the temporary copy, so open `cad/mount/mycobot-base.sc` for later edits.
- **Large STL:** the first export was 9.4 MB; a chord tolerance of 0.01 and compact flat faces brought it to 2.4 MB.
- **Bambu Studio command line:** it prints nothing on Windows and writes `result.json` in the output folder or the current one.
  - Return code −50: the strip was off the bed, because an STL keeps its original coordinates. Fixed by setting its position.
  - Return code −52: placing two copies with `count: 2` failed. Fixed by listing each half as its own object.
  - Part names contained the full folder path, including the user name. Fixed by using relative file names.
  - Working form: `bambu-studio.exe --load-settings "machine.json;process.json" --load-filaments filament.json --curr-bed-type
    "Textured PEI Plate" --load-assemble-list list.json --slice 0 --export-3mf out.3mf --outputdir DIR`, with each JSON profile
    flattened from Bambu's system profiles.
- The agent deleted two files of its own: a stray `result.json` in the repository root, and the 4.9 mm version of the `.3mf`.

## Decisions

- **D-010 follow-up** (the mount stays Tentative until it is tested on the arm):
  - separate LEGO pins, not printed ones
  - two identical halves that follow the official G Base, with 4 mm plates
  - 5.0 mm pin holes (the user)

## Unresolved issues and blockers

- The mount is not assembled or tested. Arm B must not make motions larger than turning joint 6 until it is (D-010).
- The user has not said whether they have four M3 × 25 mm bolts and four M3 nuts.
- The four small holes in the official base, at (±35, 0) and (−23.4, ±14.5) mm, were left out because their purpose is not known.
- Arm A's joint 3 servo is still broken (unchanged).

## Remaining tasks

See [TODO.md](../../TODO.md): assemble and test the mount (P0-hardware), design the pointer tip (user), and EXP-007 (P2).

## Recommended first task for the next agent

Walk the user through **EXP-007**, the full Franka reach training run: 4096 environments, 1000 iterations, about 13.4 minutes
(estimated). The commands are in TODO.md, P2. Done when its "Done when" line there is met and the run is in the experiment log.

If the print has finished, help the user assemble and test the mount first if they prefer. Ask about the bolts.

## Commit

Uncommitted when this log was written, and nothing was staged. The files prepared for the user's manual commit are the ones listed
under "Files changed". Suggested message:

`Design the myCobot 280 desk mount (two printed halves, LEGO Technic pin grid) and its Bambu P1S print project`

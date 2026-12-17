# Experiment Log

This is an index and record of every significant training and evaluation run. It is separate from the AI session logs:
a session log says what an agent did, while this file says what each run was and what it showed.

**Rules**

- Every run that produced checkpoints or TensorBoard events gets an entry, including failed, interrupted and abandoned runs.
  Put the run-folder name in the entry: `audit_project.sh` warns about any run folder this file does not mention.
- Never record a number you did not read from a log, file or command output. Name the source.
- Keep **training metrics** (from training logs) separate from **evaluation results** (from a documented evaluation run).
- Update an existing entry by its ID. Never create a second entry for the same run.
- `check_docs.sh` requires each entry to have a unique `### EXP-NNN` ID, a valid `**Status:**`, the reproducibility
  fields marked "required" in the template, and a row in the index table.

**Status values:** `planned` · `running` · `interrupted` · `failed` · `trained-not-evaluated` · `evaluated` · `abandoned`

## Index

| ID | Date | Objective | Status | Run folder | Headline result (source) |
|---|---|---|---|---|---|

*No experiments have been run as of 2026-12-16. The next one is planned as EXP-001: the Isaac Lab Cartpole smoke test (see [TODO.md](../TODO.md)). The real-arm hardware checks of 2026-12-16 (state readout and a joint 6 move, no policy) are not experiments; they are recorded in [training_protocol.md](training_protocol.md) section 17 and [environment_setup.md](environment_setup.md) section 9.*

## Entry template

Copy this block into the Entries section below, then replace `NNN` with the next number (EXP-001, EXP-002, ...)
and fill in every field. Write "n/a" or "unknown" rather than leaving a field out.

```markdown
### EXP-NNN: <short title>
- **Status:** planned | running | interrupted | failed | trained-not-evaluated | evaluated | abandoned   (required)
- **Dates:** started YYYY-MM-DD HH:MM; ended YYYY-MM-DD HH:MM (or "still running")
- **Objective:** the question this run answers (required)
- **Code revision:** isaac-sim-rl <commit> (dirty? yes/no); Isaac Lab <tag/commit> (required)
- **Task / environment:** task ID, number of environments, physics backend, terrain
- **Config:** config files or classes, every override compared with the defaults, and the dumped config path in the run folder
- **Algorithm and hyperparameters:** library and version; PPO settings that differ from the task defaults (or "task defaults, see <file>")
- **Command:** the exact command, and the directory it was run from (required)
- **Seed(s):** (required)
- **Compute:** GPU, driver, peak VRAM, wall-clock time, steps per second (if logged)
- **Duration:** iterations or environment steps completed, out of the number planned
- **Run folder:** absolute path (outside Git)
- **Checkpoint location:** paths of the final and best checkpoints, or "none" (required)
- **Training metrics:** values read from the training logs, with the iteration and the source file
- **Evaluation:** command, checkpoint, episodes, seeds and conditions, or "not evaluated"
- **Results:** evaluation metrics with their source, or "none: not evaluated" (required)
- **Failures / anomalies:** errors, warnings, instability, NaNs, crashes
- **Interpretation and limitations:** what this does and does not show
- **Follow-up:** the recommended next experiment
```

## Entries

*(none yet)*

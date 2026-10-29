---
name: wrap
description: End-of-session wrap-up for the isaac-sim-rl Isaac Lab RL project. Audits the whole project (git diff, code, configs, training runs, checkpoints, running jobs), updates PROJECT_STATUS, TODO, the experiment log, the decisions and the other docs from evidence, writes or updates this session's log, validates, and prepares the local changes with exact manual commit and push commands. Never pushes; commits only if the user explicitly authorized it. Use when the user says "wrap up", "end the session", or "/wrap".
argument-hint: "[optional: session topic, e.g. reward-function-debugging]"
---

# /wrap: audit, document, validate, and hand off

Session topic hint (may be empty): $ARGUMENTS

`/wrap` audits the **complete project**, not just this conversation. It brings the documentation in line with the
evidence, records this session, validates, and prepares the local changes so the user can commit and push manually.
It is safe to rerun.

**Hard rules**

- **Never push.** Never run `git push` in any form, and never upload to GitHub by any other route. No force, and no
  `git reset --hard`, `git clean`, `git checkout -- <file>`, `git restore` on others' changes, `git stash drop` or rebase.
- Do not stage or commit unless the user explicitly authorized a local commit in this session. The default is to leave
  every change unstaged and print the commands.
- Never invent numbers. Every metric, step count, duration or result written into the docs must come from a log, file
  or command output you actually saw, and the docs must name its source. If you could not read it, write "not extracted".
- Do not launch long training to validate a small change. Never stop a running training or simulation process without
  the user's authorization. Report it instead.
- Run the helper scripts with the **Bash** tool (Git Bash on Windows), from the repository root, and quote paths.

## Step 0: Identify this session (rerun-safe)

1. Get the date with `date +%F` and the session ID with `echo "${CLAUDE_CODE_SESSION_ID:-unknown}"`.
2. Look for an existing log for this session with `grep -l "Session ID:\*\* <id>" docs/sessions/*.md`.
   - **If one is found:** read it first. It is a true rerun only if the log describes work done in **this**
     conversation. A Claude session launched from inside another session inherits the parent's
     `CLAUDE_CODE_SESSION_ID`, so a match on the ID alone is not proof.
     - If the log describes this conversation's work: this is a rerun. Update that file in place, and update its
       existing row in `docs/sessions/SESSION_LOG.md`. Do not create a new file or a new row.
     - If the log describes work this conversation did not do: the ID is inherited. Do **not** edit that log.
       Treat the session as new, with the Session ID `unknown`, and mention the inherited ID in the **Agent** line.
   - **If none is found:** create `docs/sessions/<date>-<topic>.md` from
     `.claude/skills/wrap/session-log-template.md`. Take the topic from `$ARGUMENTS`, or use a short kebab-case
     description of the session's main work. If that filename already exists for a different session, add a distinguishing suffix.
   - **If the session ID is `unknown`:** match on the same date and topic, and ask the user if it is ambiguous.
3. Take the starting commit from the `/catchup` output earlier in the conversation if it is there. Otherwise determine it
   from `git reflog`, or write "not recorded".

## Step 1: Audit the entire project

1. Read the Git state:
   - `git status --porcelain=v1 --untracked-files=all`
   - `git diff --stat`, then read `git diff` for every changed file
   - `git diff --cached`
   - `git log --oneline -15`
2. Run `bash .claude/scripts/audit_project.sh`. Read every section: GIT, ENV, JOBS, RUNS, ARTIFACTS and SECRETS.
3. Review this conversation for every command run and its real output, every error, every approach that failed, every
   decision, and every file changed.
4. Classify each run touched this session, and each run folder in RUNS, from evidence:
   - Is the process still running (JOBS)?
   - What is the latest checkpoint iteration, compared with the planned limit?
   - When was the newest TensorBoard event? What do the last lines of the run's log say, and are there errors?
   - Assign the experiment-log status: `running`, `interrupted`, `failed`, `trained-not-evaluated` or `evaluated`.
     A launched run is not a finished run, and a finished run is not a successful policy.
5. Find older accomplishments that are missing from the docs: commits since the newest session log, and run folders
   the experiment log does not record.
6. List contradictions between the docs and reality: claimed features, versions, paths and statuses.
7. Identify changes this agent did not make, whether pre-existing or concurrent edits by the user. Never revert them.
   Mention them, and keep them out of the suggested staging list unless the user wants them included.

## Step 2: Update the documentation

Update every document whose content is now wrong or incomplete. Do not touch documents that are still accurate.

| File | Update when | What |
|---|---|---|
| `PROJECT_STATUS.md` | every wrap | The whole snapshot: stage, implementation, environment, runs, evaluations, bugs, blockers, artifacts, next steps. Set `**Last updated:**` to today. Use the status labels |
| `TODO.md` | every wrap | Tick finished items (with date and evidence) and add newly discovered tasks with a "Done when" line. Re-prioritize, and set `**Last updated:**` |
| `docs/experiment_log.md` | any run was started, finished, failed or evaluated, or an unrecorded run was found | Add or update `EXP-NNN` entries by ID, using the template and its required fields. Keep the index table in sync |
| `DECISIONS.md` | a significant choice was made or changed | Add `D-NNN` with the next free number. Change the status of existing entries, and never delete one. Mark a replaced decision `Superseded` |
| `docs/training_protocol.md` | the pipeline, task config, algorithm, hyperparameters, evaluation or the verified CLI flags changed | Replace Planned text with what was Verified, citing EXP IDs |
| `docs/environment_setup.md` | an install, version, driver, environment variable or launch command changed | Move items from "untested" to "verified", with the date and command |
| `PROJECT_BACKGROUND.md` | a durable lesson, constraint or reference emerged | Add it, labeled as fact or hypothesis |
| `CLAUDE.md`, `README.md` | only if the instructions, layout or workflow changed | Keep them accurate |
| Session log (Step 0 file) | every wrap | Fill **every** template section from what actually happened. Write "None" where nothing applies. Distinguish code inspected, simulation tested, training completed and policy evaluated |
| `docs/sessions/SESSION_LOG.md` | every wrap | Exactly one row for this session, newest first: date, a relative link to the log file, topic, outcome |

Also update earlier session logs that are marked "uncommitted" whose work has since been committed: set
**Ending commit** to the hash from `git log -1 --format=%h -- <that log>`. This is the only change allowed to an older
log. Never rewrite its history.

## Step 3: Validate

Run the checks relevant to what changed, and record each exact command and its outcome in the session log:

- **Always:** `bash .claude/scripts/check_docs.sh` and `bash .claude/scripts/audit_project.sh`, rerun after the doc
  updates. Fix every FAIL, or explain why it remains.
- **Python files changed:** run a syntax check with `"<isaac python>" -m py_compile <files>`, using the Isaac Lab
  environment's interpreter from the audit ENV section, or any Python 3.12 if none exists. Run the unit tests if any exist.
- **Task, config or reward changed:** if Isaac Lab is installed and no GPU job is running, run a smoke test within the
  budget in CLAUDE.md: headless, few environments, few iterations, about 5 minutes or less. Anything larger needs the
  user's approval.
- **Checkpoint or resume or evaluation code changed:** load or resume a checkpoint briefly, if that is cheap.
- **Long run in progress:** leave it running. Record its status, PID and log path. Do not stop it.

State clearly what was **not** validated and why.

## Step 4: Preserve reproducibility

For every run that is new or changed, the experiment entry must include:

- this repo's commit and Isaac Lab's revision
- the exact command and the directory it was run from
- the task, number of environments, backend and seed(s)
- the config overrides and the dumped-config path
- package versions and the driver
- the duration, out of the planned length
- the run folder and checkpoint paths

Checkpoints live outside Git (D-003). Never claim one is preserved on GitHub. Record where it is and how to regenerate it.

## Step 5: Consistency check

Confirm each of these, and fix what fails:

- [ ] PROJECT_STATUS.md matches the code, the run folders and the experiment log
- [ ] TODO.md reflects the current state; no finished item is still open, and no open item is marked done
- [ ] Every result in the docs is backed by evidence and names its source
- [ ] Every important run can be reproduced from its entry
- [ ] The session log describes what actually happened, including failures
- [ ] Known bugs and unresolved issues appear in PROJECT_STATUS section 11 and in TODO
- [ ] A new agent could continue from the docs alone
- [ ] `check_docs.sh` reports 0 failures, and `audit_project.sh` reports no secrets and no large or model files to publish

## Step 6: Prepare the local Git changes

1. Run `bash .claude/scripts/git_sync.sh --check-only`. This fetches but never pulls. Use it to learn whether `main` is
   ahead of, behind or diverged from GitHub.
2. Sort every changed or untracked file into three groups:
   - **(a) this session's intended changes**
   - **(b) pre-existing or user changes**, which are listed and left alone unless the user wants them
   - **(c) excluded**: secrets, generated files, large artifacts and unrelated files. Say why, and suggest a
     `.gitignore` entry if one is missing.
3. Leave everything unstaged, unless the user explicitly authorized a commit in this session. In that case, stage only
   group (a) by name and commit locally. **Never push.**

## Step 7: Exact commands for the user

Print copy-paste-ready commands built from the real state. Use the real file list, branch and sync state, not placeholders:

- **Where:** the repository root,
  `C:\Users\nuhbm\OneDrive\Desktop\nuhs projects\3 - RL in Isaac Lab`.
- **Terminal:** Git Bash, PowerShell, or the VS Code terminal opened at that folder. The commands are the same in each.
  Quote the path. Put every command on **one line**: a trailing `\` continues a line only in Bash, and breaks in
  PowerShell. For a long file list, use several `git add -- <files>` lines.
- **Sequence**, with one comment per command saying what it does:
  1. `cd` to the root
  2. `git status`
  3. `git diff -- <files>`
  4. `git add -- <group (a) files>`
  5. `git diff --cached --stat`, then `git diff --cached`
  6. `git commit -m "<specific message>"`
  7. Push: `git push -u origin main` for the first push (no upstream yet); otherwise `git push origin main`.
- **If behind:** `git pull --ff-only origin main` before pushing.
- **If diverged:**
  1. `git fetch origin`
  2. `git log --oneline --graph --all -15`, to inspect
  3. Then either `git pull --rebase origin main` (if conflicts appear, fix the files, then `git add <file>` and
     `git rebase --continue`, or back out with `git rebase --abort`), or a merge with `git pull --no-rebase origin main`.
- **Never** suggest `--force`, `reset --hard` or deleting branches.

## Step 8: Rerun safety

On a rerun:

- Reuse the same session log and the same index row.
- Update EXP and D entries by ID; never add duplicates.
- Never rewrite older session logs, except to backfill **Ending commit**.
- Never create an empty or meaningless commit.
- If any step fails, leave the working tree as it is, report the failure, and do not try to "clean up" with destructive commands.

## Step 9: Final hand-off report

End with this structure:

1. **Current project state**: two or three lines, with status labels
2. **Accomplished this session**
3. **Documentation updated**: each file, and the change in one line
4. **Validation performed**: each command and its outcome. Say plainly what was inspected only, what was tested in
   simulation, what was trained, and what was evaluated
5. **Training results and what remains unverified**
6. **Known bugs and blockers**
7. **Next recommended tasks**, with the first one for the next agent
8. **Local Git status**: branch, ahead or behind, and files in groups (a), (b) and (c)
9. **Commands to run manually**, from Step 7
10. **Remaining manual actions for the user**, such as driver updates, approvals or decisions

State "Nothing has been pushed to GitHub" only after checking that it is true. For example, `git status -sb` shows no
upstream or shows the branch ahead, and you ran no push.

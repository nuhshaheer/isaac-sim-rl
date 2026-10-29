---
name: catchup
description: Start-of-session handoff for the isaac-sim-rl Isaac Lab RL project. Safely syncs from GitHub (fetch plus fast-forward only, never pushes), reads the project documentation, checks it against the code, training runs, checkpoints and running jobs, and summarizes the current state and the next task. Use at the start of a session, or when the user says "catch up", "where are we", or "/catchup".
argument-hint: "[optional: the task to work on after catching up]"
---

# /catchup: restore project context

User's follow-up request (may be empty): $ARGUMENTS

Goal: a new agent, with no access to earlier conversations, ends this command knowing the following:

- what the RL agent is learning, and what pipeline exists
- what has been implemented and tested
- which runs finished, and which checkpoints exist and what they are
- what has been evaluated
- what is broken
- what changed on GitHub
- what to do next

**Hard rules for this command**

- Never push. Never run `git push`, `git reset`, `git clean`, `git stash`, `git checkout -- <file>`, `git restore` or a
  rebase. The only change to the repository allowed here is the fast-forward that `git_sync.sh` performs when it is safe.
- Do not edit documentation during /catchup. Note discrepancies; they are fixed during the session and recorded by `/wrap`.
- Do not start training, evaluation or simulation, and do not stop any running process.
- Run the helper scripts with the **Bash** tool (Git Bash on Windows), from the repository root. The repo path contains
  spaces, so quote it.

## Step 1: Verify the repository

1. Run `git rev-parse --show-toplevel` and `git remote get-url origin`. The remote must end in `isaac-sim-rl.git`. If it
   does not, or this is not a Git repo, stop and tell the user.
2. Run `git status -sb` and `git log --oneline -5`. Note the starting commit; `/wrap` records it as **Starting commit**.
   Any uncommitted change belongs to the user: preserve it and mention it in the summary.

## Step 2: Retrieve updates from GitHub safely

Run `bash .claude/scripts/git_sync.sh`, then act on its `RESULT` line:

| RESULT | Meaning | What to do |
|---|---|---|
| `up-to-date`, `ahead`, `remote-branch-missing`, `no-commits-anywhere` | nothing to pull | Continue. Unpushed local commits are the user's to push |
| `pulled` | fast-forwarded safely | Read `INCOMING_COMMITS` / `INCOMING_FILES`. These are what changed on GitHub; read the changed docs first |
| `behind` (with `--check-only`) | not pulled on purpose | Continue |
| `diverged`, `behind-blocked-by-local-changes`, `behind-unsafe-conflicts`, `local-unborn-remote-has-history`, `operation-in-progress`, `detached-head`, `pull-failed`, `no-remote` (exit 3) | needs the user | Nothing was changed. Explain the situation and the safe options. Do not resolve it yourself. Continue catching up from local files |
| `fetch-failed` (exit 5) | offline or an authentication problem | Continue from local files, and say the sync was skipped |

## Step 3: Run the read-only checks

1. Run `bash .claude/scripts/check_docs.sh`. It checks documentation consistency.
2. Run `bash .claude/scripts/audit_project.sh`, which takes about 10 seconds and is read-only. It reports:
   - **GIT:** the repository state
   - **ENV:** GPU, driver, uv, Isaac Lab revision and package versions
   - **JOBS:** running training or simulation processes
   - **RUNS:** run folders and checkpoints, and whether the experiment log records them
   - **ARTIFACTS:** large or model files that Git would publish
   - **SECRETS:** likely credentials

Keep every FAIL and WARN line for the summary.

## Step 4: Read the documentation, in this order

1. `PROJECT_STATUS.md`: the authoritative current state.
2. `TODO.md`
3. `docs/experiment_log.md`
4. `docs/sessions/SESSION_LOG.md`, then the **newest** session log in full. Read older logs only when a question needs them.
5. `docs/training_protocol.md`
6. `docs/environment_setup.md`
7. `DECISIONS.md`
8. `PROJECT_BACKGROUND.md`

`CLAUDE.md` is already loaded. Re-read it only if it changed in the pull.

## Step 5: Check the documents against reality

Documentation can be stale, and evidence wins. Check at least these:

- **Commits:** compare `git log --oneline` since the newest session log's date with what the logs describe. Note any work
  that is not documented.
- **Code and config:** run `git ls-files`, and open the files that PROJECT_STATUS claims are implemented. Confirm they
  exist and do what is claimed.
- **Runs and checkpoints:** compare the audit's RUNS section with the experiment log.
  - Run folders the log does not record are undocumented work.
  - Recorded runs whose folders are missing are moved or deleted artifacts.
  - A run recorded as `running` with no matching process in JOBS has finished, crashed or been killed. Look at its run
    folder: compare the latest checkpoint iteration with the planned limit, check the time of the newest TensorBoard
    event, and read the last lines of its log. Do not assume it succeeded.
- **Environment:** compare the audit's ENV section with `docs/environment_setup.md`: the driver, the Isaac Lab revision
  and the package versions.

Never start a run to "see what happens".

## Step 6: Hand-off summary

Reply with this structure, in at most about 40 lines, with every claim backed by a file, log or command output:

```
## Catch-up summary: <YYYY-MM-DD>
- Repository / sync: <branch, HEAD, sync RESULT, what came from GitHub, uncommitted local work>
- Stage: <build step and overall state>
- RL task & pipeline: <task, robot, algorithm/library, backend, or "not built yet">
- Implemented / verified: <items, with status labels from PROJECT_STATUS.md>
- Training runs & checkpoints: <EXP IDs with status; running jobs; unrecorded runs>
- Latest verified results: <evaluation numbers with their EXP ID, or "none">
- Environment: <driver, Isaac Lab version, notable gaps>
- Blockers / bugs / risks: <...>
- Documentation problems found: <check_docs / audit FAIL and WARN lines, and discrepancies from Step 5>
- Next task: <the top TODO item, or the user's request, with its "Done when" criterion>
```

## Step 7: Continue

- If `$ARGUMENTS` names a task, start on it now, following CLAUDE.md, especially the compute and Git rules.
- Otherwise, ask the user whether to begin the recommended next task. Tasks marked "(user)" in TODO.md need the
  user's own action, so say exactly what they need to do.
- Remind the user to run `/wrap` before ending the session.

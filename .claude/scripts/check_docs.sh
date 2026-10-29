#!/usr/bin/env bash
# check_docs.sh - Consistency checks for the isaac-sim-rl handoff documentation.
# /catchup runs it to flag problems; /wrap runs it to validate before handing off.
#
# Checks:
#   - required documentation and workflow files exist and are not empty
#   - PROJECT_STATUS.md and TODO.md have a "Last updated: YYYY-MM-DD" line that is not older
#     than the newest session log
#   - every session log is listed exactly once in docs/sessions/SESSION_LOG.md, every index
#     link points to an existing log, and every log has the header fields and sections of
#     .claude/skills/wrap/session-log-template.md
#   - every DECISIONS.md entry has a unique ID and a valid status
#   - every docs/experiment_log.md entry has a unique ID, a valid status, the required
#     reproducibility fields, and a row in the experiment index table
#   - relative Markdown links in the docs point to files that exist
#
# Usage: bash .claude/scripts/check_docs.sh [REPO_ROOT]
# Output: PASS / WARN / FAIL lines and a summary. Exit 0 when there is no FAIL, 1 otherwise.

set -u

root="${1:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "$root" || { echo "FAIL: cannot enter $root"; exit 1; }

fails=0
warns=0
pass() { echo "PASS: $*"; }
warn() { echo "WARN: $*"; warns=$((warns + 1)); }
fail() { echo "FAIL: $*"; fails=$((fails + 1)); }

decision_statuses="accepted tentative open superseded rejected"
experiment_statuses="planned running interrupted failed trained-not-evaluated evaluated abandoned"
experiment_fields=("**Status:**" "**Objective:**" "**Code revision:**" "**Command:**" "**Seed(s):**"
                   "**Checkpoint location:**" "**Results:**")
template=.claude/skills/wrap/session-log-template.md

# First alphabetic word after "**Status:**" on the first Status line of each "### <ID>" entry.
# Hyphens are kept so "Trained-not-evaluated" stays one word.
statuses_of() {  # $1 = heading regex (e.g. D-[0-9]+), $2 = file
  awk -v pat="^### $1" '
    $0 ~ pat { if (id != "") print id "|" st; id = $2; sub(/:$/, "", id); st = ""; next }
    /^(#|##|###) / { if (id != "") print id "|" st; id = ""; next }
    id != "" && st == "" && /\*\*Status:\*\*/ {
      line = $0; sub(/.*\*\*Status:\*\*[[:space:]]*/, "", line)
      n = split(line, w, /[^A-Za-z-]+/)
      for (i = 1; i <= n; i++) if (w[i] != "") { st = tolower(w[i]); break }
    }
    END { if (id != "") print id "|" st }
  ' "$2"
}

# --- Required files -------------------------------------------------------------------------
for f in CLAUDE.md README.md PROJECT_STATUS.md PROJECT_BACKGROUND.md DECISIONS.md TODO.md .gitignore \
         docs/environment_setup.md docs/training_protocol.md docs/experiment_log.md \
         docs/sessions/SESSION_LOG.md "$template" \
         .claude/skills/catchup/SKILL.md .claude/skills/wrap/SKILL.md; do
  if [ -s "$f" ]; then pass "exists: $f"; else fail "missing or empty: $f"; fi
done

# --- Session logs <-> index ---------------------------------------------------------------
session_fields=()
session_sections=()
if [ -s "$template" ]; then
  while IFS= read -r h; do session_fields+=("$h"); done < <(grep -oE '^\*\*[^*]+:\*\*' "$template")
  while IFS= read -r h; do session_sections+=("$h"); done < <(grep -E '^## ' "$template" | sed 's/[[:space:]]*$//')
fi

index=docs/sessions/SESSION_LOG.md
logs=()
for f in docs/sessions/[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]-*.md; do
  [ -e "$f" ] && logs+=("$f")
done
echo "INFO: ${#logs[@]} session log(s) found"

newest_log_date=""
declare -A seen_session=()
for f in "${logs[@]}"; do
  name=$(basename "$f")
  log_date=${name:0:10}
  [[ "$log_date" > "$newest_log_date" ]] && newest_log_date=$log_date

  if [ -s "$index" ]; then
    count=$(grep -oF "]($name)" "$index" | wc -l | tr -d ' ')
    case "$count" in
      1) pass "indexed once: $name" ;;
      0) fail "session log not listed in $index: $name" ;;
      *) fail "session log listed $count times in $index: $name" ;;
    esac
  fi

  missing=()
  for h in "${session_fields[@]}"; do grep -qF "$h" "$f" || missing+=("$h"); done
  for h in "${session_sections[@]}"; do grep -qxF "$h" "$f" || missing+=("$h"); done
  if [ ${#missing[@]} -eq 0 ]; then
    pass "all required fields and sections present: $name"
  else
    for h in "${missing[@]}"; do fail "$name is missing '$h'"; done
  fi

  sid=$(grep -m1 -F "**Session ID:**" "$f" | sed 's/.*\*\*Session ID:\*\*[[:space:]]*//; s/[[:space:]]*$//')
  if [ -n "$sid" ] && [ "$sid" != "unknown" ] && [ -n "${seen_session[$sid]+x}" ]; then
    fail "$name and ${seen_session[$sid]} have the same Session ID ($sid); /wrap must update one log per session"
  fi
  [ -n "$sid" ] && seen_session["$sid"]=$name
done

if [ -s "$index" ]; then
  while IFS= read -r target; do
    [ -e "docs/sessions/$target" ] || fail "$index links to a missing log: $target"
  done < <(grep -oE '\]\([0-9]{4}-[0-9]{2}-[0-9]{2}-[^)]+\.md\)' "$index" | sed 's/^](//; s/)$//' | sort -u)
fi

# --- Freshness of the current-state documents ---------------------------------------------
for doc in PROJECT_STATUS.md TODO.md; do
  [ -s "$doc" ] || continue
  doc_date=$(grep -m1 -E 'Last updated:' "$doc" | grep -oE '[0-9]{4}-[0-9]{2}-[0-9]{2}' | head -n1)
  if [ -z "$doc_date" ]; then
    fail "$doc has no 'Last updated: YYYY-MM-DD' line"
  elif [ -n "$newest_log_date" ] && [[ "$doc_date" < "$newest_log_date" ]]; then
    fail "$doc (last updated $doc_date) is older than the newest session log ($newest_log_date)"
  else
    pass "$doc last updated $doc_date"
  fi
done

# --- DECISIONS.md -------------------------------------------------------------------------
if [ -s DECISIONS.md ]; then
  ids=$(grep -oE '^### D-[0-9]+' DECISIONS.md | sed 's/^### //')
  dupes=$(printf '%s\n' "$ids" | sort | uniq -d)
  if [ -n "$dupes" ]; then
    for d in $dupes; do fail "DECISIONS.md: duplicate decision ID $d"; done
  else
    pass "DECISIONS.md: $(printf '%s\n' "$ids" | grep -c . | tr -d ' ') decision(s) with unique IDs"
  fi
  while IFS='|' read -r id status; do
    if [ -z "$status" ]; then
      fail "DECISIONS.md: $id has no '**Status:**' line"
    elif [[ " $decision_statuses " != *" $status "* ]]; then
      fail "DECISIONS.md: $id has invalid status '$status' (allowed: $decision_statuses)"
    fi
  done < <(statuses_of 'D-[0-9]+' DECISIONS.md)
fi

# --- docs/experiment_log.md ---------------------------------------------------------------
elog=docs/experiment_log.md
if [ -s "$elog" ]; then
  ids=$(grep -oE '^### EXP-[0-9]+' "$elog" | sed 's/^### //')
  n_exp=$(printf '%s\n' "$ids" | grep -c . | tr -d ' ')
  dupes=$(printf '%s\n' "$ids" | sort | uniq -d)
  if [ -n "$dupes" ]; then
    for d in $dupes; do fail "$elog: duplicate experiment ID $d"; done
  else
    pass "$elog: $n_exp experiment(s) with unique IDs"
  fi
  while IFS='|' read -r id status; do
    if [ -z "$status" ]; then
      fail "$elog: $id has no '**Status:**' line"
    elif [[ " $experiment_statuses " != *" $status "* ]]; then
      fail "$elog: $id has invalid status '$status' (allowed: $experiment_statuses)"
    fi
  done < <(statuses_of 'EXP-[0-9]+' "$elog")
  for id in $ids; do
    body=$(awk -v id="$id" '
      $0 ~ "^### " id "([^0-9]|$)" { on = 1; next }
      on && /^(#|##|###) / { exit }
      on { print }
    ' "$elog")
    for fld in "${experiment_fields[@]}"; do
      grep -qF "$fld" <<<"$body" || fail "$elog: $id is missing '$fld'"
    done
    grep -qE "^\|.*\b$id\b" "$elog" || fail "$elog: $id has no row in the experiment index table"
  done
fi

# --- Relative links in the docs ------------------------------------------------------------
doc_files=()
while IFS= read -r -d '' f; do doc_files+=("$f"); done < <(
  find . -path ./.git -prune -o -type f -name '*.md' -print0 2>/dev/null
)
broken=0
for f in "${doc_files[@]}"; do
  dir=$(dirname "$f")
  while IFS= read -r link; do
    target=${link#](}
    target=${target%)}
    target=${target%%#*}
    case "$target" in
      ''|http://*|https://*|mailto:*|*://*) continue ;;
    esac
    if [ ! -e "$dir/$target" ]; then
      fail "broken link in ${f#./}: $target"
      broken=$((broken + 1))
    fi
  done < <(grep -oE '\]\([^) ]+\)' "$f" 2>/dev/null)
done
[ $broken -eq 0 ] && pass "relative links resolve in ${#doc_files[@]} Markdown file(s)"

echo "SUMMARY: $fails failure(s), $warns warning(s)"
[ $fails -eq 0 ]

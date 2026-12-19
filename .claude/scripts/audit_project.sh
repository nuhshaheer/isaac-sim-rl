#!/usr/bin/env bash
# audit_project.sh - Read-only project audit used by /catchup and /wrap.
# It changes nothing, never contacts GitHub, and never stops a process.
#
# Sections:
#   GIT        branch, upstream, ahead/behind as of the last fetch, working tree, staged files
#   ENV        OS, GPU / driver / VRAM, uv, Isaac Lab checkout and package versions (metadata only,
#              nothing is imported, so no simulator starts)
#   JOBS       GPU compute processes and running Python / Isaac processes (training may be underway)
#   RUNS       training run folders with checkpoints under ./logs and $ISAACLAB_PATH/logs, and
#              whether each run folder is mentioned in docs/experiment_log.md
#   ARTIFACTS  files Git would publish that are large or are model / media / dataset files
#   SECRETS    likely credentials in files Git would publish (staged, modified or untracked)
#
# Usage:  bash .claude/scripts/audit_project.sh [--quick]    (--quick skips JOBS and RUNS)
# Env:    ISAACLAB_PATH  Isaac Lab checkout. Default: first that exists of C:/dev/IsaacLab, ~/IsaacLab.
# Output: "== SECTION" headers, then PASS / INFO / WARN / FAIL lines and a SUMMARY line.
# Exit:   0 when there is no FAIL, 1 otherwise.

set -u

quick=0
[ "${1:-}" = "--quick" ] && quick=1

# Minimum NVIDIA driver for Isaac Lab 3.0 with Newton (D-005), from docs/source/isaaclab/installation.rst at tag
# v3.0.0. The main branch asks for 595.97 / 595.58.03. Keep in sync with docs/environment_setup.md section 2.
MIN_DRIVER_WINDOWS=580.88
MIN_DRIVER_LINUX=580.65.06
WARN_MB=5     # publishable files larger than this are reported
FAIL_MB=50    # GitHub warns at 50 MB and rejects files over 100 MB

fails=0
warns=0
pass() { echo "PASS: $*"; }
info() { echo "INFO: $*"; }
warn() { echo "WARN: $*"; warns=$((warns + 1)); }
fail() { echo "FAIL: $*"; fails=$((fails + 1)); }

root=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "FAIL: not inside a Git repository"; exit 1; }
cd "$root" || exit 1
self=.claude/scripts/audit_project.sh

is_windows=0
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) is_windows=1 ;; esac

version_lt() {  # true when dotted version $1 < $2
  [ "$1" != "$2" ] && [ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | head -n1)" = "$1" ]
}

human_mb() { awk -v b="$1" 'BEGIN { printf "%.1f MB", b / 1048576 }'; }

# ============================================================================== GIT
echo "== GIT"
info "repo root: $root"
branch=$(git symbolic-ref --quiet --short HEAD) || branch="(detached HEAD)"
info "branch: $branch"
info "remote: $(git remote get-url origin 2>/dev/null || echo '(no origin remote)')"
if git rev-parse --verify --quiet HEAD >/dev/null; then
  info "HEAD: $(git log -1 --format='%h %ad %s' --date=short)"
  if upstream=$(git rev-parse --abbrev-ref '@{u}' 2>/dev/null); then
    info "upstream: $upstream (as of the last fetch): ahead $(git rev-list --count "$upstream..HEAD"), behind $(git rev-list --count "HEAD..$upstream")"
  else
    info "upstream: none set (first push not done yet, or branch not tracking)"
  fi
else
  info "HEAD: no commits yet"
fi
n_staged=$(git diff --cached --name-only | grep -c . | tr -d ' ')
n_modified=$(git diff --name-only | grep -c . | tr -d ' ')
n_untracked=$(git ls-files --others --exclude-standard | grep -c . | tr -d ' ')
info "working tree: $n_staged staged, $n_modified modified (unstaged), $n_untracked untracked (not ignored)"
if [ "$n_staged" -gt 0 ]; then
  info "staged files:"
  git diff --cached --name-status | sed 's/^/  /'
fi

# ============================================================================== ENV
echo "== ENV"
if [ $is_windows -eq 1 ] && command -v powershell.exe >/dev/null 2>&1; then
  os=$(powershell.exe -NoProfile -Command '$o = Get-CimInstance Win32_OperatingSystem; "$($o.Caption) $($o.Version)"' 2>/dev/null | tr -d '\r')
  info "OS: ${os:-$(uname -sr)}"
else
  info "OS: $(uname -sr)"
fi

if command -v nvidia-smi >/dev/null 2>&1; then
  gpu=$(nvidia-smi --query-gpu=name,memory.total,memory.used,driver_version,compute_cap,utilization.gpu \
        --format=csv,noheader 2>/dev/null | head -n1 | tr -d '\r')
  if [ -n "$gpu" ]; then
    info "GPU: $gpu  (name, VRAM total, VRAM used, driver, compute capability, utilization)"
    driver=$(printf '%s' "$gpu" | awk -F', ' '{ print $4 }')
    min=$MIN_DRIVER_LINUX
    [ $is_windows -eq 1 ] && min=$MIN_DRIVER_WINDOWS
    if version_lt "$driver" "$min"; then
      warn "NVIDIA driver $driver is older than $min, the version Isaac Lab 3.0.0 / Isaac Sim 6.2 list for this OS"
    else
      pass "NVIDIA driver $driver meets the documented minimum $min"
    fi
  else
    warn "nvidia-smi is installed but returned no GPU"
  fi
else
  warn "nvidia-smi not found: no NVIDIA driver visible from this shell"
fi

if command -v uv >/dev/null 2>&1; then
  info "uv: $(uv --version 2>/dev/null | tr -d '\r')"
else
  info "uv: not installed (Isaac Lab 3.0 recommends uv)"
fi

isaaclab=${ISAACLAB_PATH:-}
if [ -n "$isaaclab" ] && command -v cygpath >/dev/null 2>&1; then isaaclab=$(cygpath -u "$isaaclab"); fi
if [ -z "$isaaclab" ]; then
  for cand in /c/dev/IsaacLab "$HOME/IsaacLab"; do
    [ -d "$cand" ] && { isaaclab=$cand; break; }
  done
fi
if [ -n "$isaaclab" ] && [ -d "$isaaclab" ]; then
  info "Isaac Lab checkout: $isaaclab"
  if git -C "$isaaclab" rev-parse --git-dir >/dev/null 2>&1; then
    info "Isaac Lab revision: $(git -C "$isaaclab" describe --tags --always --dirty 2>/dev/null) ($(git -C "$isaaclab" log -1 --format='%h %ad' --date=short))"
  fi
  py=""
  for cand in "$isaaclab/.venv/Scripts/python.exe" "$isaaclab/.venv/bin/python" "$isaaclab/env_isaaclab/Scripts/python.exe" "$isaaclab/env_isaaclab/bin/python"; do
    [ -x "$cand" ] && { py=$cand; break; }
  done
  if [ -n "$py" ]; then
    "$py" -I - <<'PY' 2>&1 | tr -d '\r' | sed 's/^/INFO: /'
import sys
from importlib import metadata
print("Isaac Lab Python: " + sys.version.split()[0])
for dist in ("isaaclab", "isaaclab_rl", "isaaclab_tasks", "isaacsim", "torch", "warp-lang", "newton", "rsl-rl-lib", "skrl", "rl-games", "stable-baselines3", "tensorboard", "wandb"):
    try:
        print(f"  {dist}: {metadata.version(dist)}")
    except metadata.PackageNotFoundError:
        print(f"  {dist}: not installed")
PY
  else
    info "Isaac Lab Python environment: none found in $isaaclab (.venv or env_isaaclab)"
  fi
else
  info "Isaac Lab checkout: not found (set ISAACLAB_PATH, or not installed yet)"
fi

# ============================================================================== JOBS
if [ $quick -eq 0 ]; then
  echo "== JOBS"
  if command -v nvidia-smi >/dev/null 2>&1; then
    apps=$(nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader 2>/dev/null | tr -d '\r' | grep -v '^$')
    if [ -n "$apps" ]; then
      info "GPU compute processes:"
      printf '%s\n' "$apps" | sed 's/^/  /'
    else
      info "GPU compute processes: none reported"
    fi
  fi
  if [ $is_windows -eq 1 ] && command -v powershell.exe >/dev/null 2>&1; then
    procs=$(powershell.exe -NoProfile -Command \
      "Get-CimInstance Win32_Process | Where-Object { \$_.Name -match '^(python|pythonw|uv|kit|isaac)' -and \$_.CommandLine -match 'isaac|train|play|rsl_rl|skrl|rl_games|tensorboard|kit' } | ForEach-Object { '{0} | started {1:yyyy-MM-dd HH:mm} | {2}' -f \$_.ProcessId, \$_.CreationDate, \$_.CommandLine }" 2>/dev/null | tr -d '\r' | grep -v '^$')
  else
    procs=$(ps -eo pid,lstart,args 2>/dev/null | grep -E '[p]ython.*(isaac|train|play|rsl_rl|skrl|rl_games|tensorboard)|[k]it/kit' )
  fi
  if [ -n "${procs:-}" ]; then
    warn "training / simulation processes are running. Do not start another GPU job, and never stop these without the user's authorization:"
    printf '%s\n' "$procs" | cut -c1-300 | sed 's/^/  /'
  else
    pass "no training, evaluation or simulator processes running"
  fi
fi

# ============================================================================== RUNS
if [ $quick -eq 0 ]; then
  echo "== RUNS"
  elog=docs/experiment_log.md
  bases=()
  [ -d logs ] && bases+=("logs")
  [ -n "$isaaclab" ] && [ -d "$isaaclab/logs" ] && bases+=("$isaaclab/logs")
  if [ ${#bases[@]} -eq 0 ]; then
    info "no training log folders found (./logs, \$ISAACLAB_PATH/logs)"
  else
    n_runs=0
    while IFS= read -r -d '' dir; do
      n_runs=$((n_runs + 1))
      n_ckpt=$(find "$dir" -maxdepth 1 -type f \( -name '*.pt' -o -name '*.pth' -o -name '*.ckpt' \) | wc -l | tr -d ' ')
      latest=$(find "$dir" -maxdepth 1 -type f \( -name '*.pt' -o -name '*.pth' -o -name '*.ckpt' \) -printf '%f\n' | sort -V | tail -n1)
      size=$(du -sh "$dir" 2>/dev/null | cut -f1)
      when=$(date -r "$dir" '+%Y-%m-%d %H:%M' 2>/dev/null)
      run=$(basename "$dir")
      # Libraries such as skrl keep checkpoints in <run>/checkpoints/; name the run, not the subfolder.
      [ "$run" = "checkpoints" ] && run=$(basename "$(dirname "$dir")")
      line="$dir | $n_ckpt checkpoint(s), latest ${latest:-none} | $size | modified $when"
      if [ -s "$elog" ] && grep -qF "$run" "$elog"; then
        info "run (recorded in experiment log): $line"
      else
        warn "run NOT recorded in $elog: $line"
      fi
    done < <(
      find "${bases[@]}" -type f \( -name '*.pt' -o -name '*.pth' -o -name '*.ckpt' -o -name 'events.out.tfevents.*' \) \
        -not -path '*/exported/*' -printf '%h\0' 2>/dev/null | sort -zu
    )
    info "$n_runs run folder(s) with checkpoints or TensorBoard events"
  fi
fi

# ============================================================================== ARTIFACTS
echo "== ARTIFACTS"
# Files Git would publish: tracked files plus untracked files that are not ignored.
artifact_re='\.(pt|pth|ckpt|onnx|jit|safetensors|h5|hdf5|npz|npy|pkl|mp4|avi|mkv|mov|gif|jpg|jpeg|png|heic|webp|usd|usdc|usdz|zip|tar|gz|7z)$'
n_flagged=0
while IFS= read -r -d '' f; do
  [ -f "$f" ] || continue
  bytes=$(stat -c %s "$f" 2>/dev/null || wc -c <"$f")
  lfs=$(git check-attr filter -- "$f" | awk '{ print $NF }')
  if [ "$bytes" -gt $((FAIL_MB * 1048576)) ] && [ "$lfs" != "lfs" ]; then
    fail "$f is $(human_mb "$bytes") and not in Git LFS; it must not be committed as a normal file"
    n_flagged=$((n_flagged + 1))
  elif [ "$bytes" -gt $((WARN_MB * 1048576)) ]; then
    warn "$f is $(human_mb "$bytes") (LFS: ${lfs}); confirm it belongs in Git"
    n_flagged=$((n_flagged + 1))
  elif printf '%s' "$f" | grep -qiE "$artifact_re"; then
    warn "$f is a model/media/data file that Git would publish (LFS: ${lfs}); confirm it belongs in Git"
    n_flagged=$((n_flagged + 1))
  fi
done < <(git ls-files -z --cached --others --exclude-standard)
[ $n_flagged -eq 0 ] && pass "no large or model/media/data files would be published"
n_ignored=$(git ls-files --others --ignored --exclude-standard 2>/dev/null | grep -ciE "$artifact_re" | tr -d ' ')
info "$n_ignored model/media/data file(s) inside the repo are git-ignored (kept local; document them in the experiment log)"

# ============================================================================== SECRETS
echo "== SECRETS"
# Token formats are matched case-sensitively and must start at a word boundary, so ordinary
# hyphenated words ("task-specific-...") do not match; the generic key = "value" rule ignores case.
token_re='(^|[^A-Za-z0-9_])(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|xox[abprs]-[A-Za-z0-9-]{10,}|nvapi-[A-Za-z0-9_-]{20,})|-----BEGIN [A-Z ]*PRIVATE KEY-----|WANDB_API_KEY[[:space:]]*=[[:space:]]*[0-9a-f]{40}'
generic_re='(api[_-]?key|secret|passw(or)?d|token)[[:space:]]*[:=][[:space:]]*["'"'"'][^"'"'"'[:space:]]{12,}["'"'"']'
n_hits=0
while IFS= read -r -d '' f; do
  [ -f "$f" ] || continue
  [ "$f" = "$self" ] && continue
  while IFS= read -r lineno; do
    [ -z "$lineno" ] && continue
    fail "possible credential in $f line $lineno (value hidden). Remove it and keep secrets in an ignored .env file"
    n_hits=$((n_hits + 1))
  done < <({ grep -InE "$token_re" "$f"; grep -InEi "$generic_re" "$f"; } 2>/dev/null | cut -d: -f1 | sort -nu)
done < <({ git diff --cached --name-only -z; git diff --name-only -z; git ls-files -z --others --exclude-standard; } | sort -zu)
[ $n_hits -eq 0 ] && pass "no likely credentials in staged, modified or untracked files"

echo "SUMMARY: $fails failure(s), $warns warning(s)"
[ $fails -eq 0 ]

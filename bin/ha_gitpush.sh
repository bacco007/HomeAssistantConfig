#!/bin/bash
# Automated configuration backup. Run from the HA host/container with Bash,
# Git, Python 3, SSH and the existing repository credentials.
set -Eeuo pipefail
umask 077

CONFIG_DIR="${HA_CONFIG_DIR:-/config}"
REMOTE="origin"
BRANCH="master"
GIT_USER="Thomas Baxter"
GIT_EMAIL="thomas@thomasbaxter.info"

cd "$CONFIG_DIR"
CONFIG_DIR="$(pwd -P)"
GIT_DIR="$(git rev-parse --absolute-git-dir)"
LOG_FILE="$GIT_DIR/ha-autopush.log"
STATUS_FILE="$GIT_DIR/ha-autopush.json"
LOCK_DIR="$GIT_DIR/ha-autopush.lock"

# One lock shared by manual and automated invocations.
# An ungraceful shutdown may leave a stale lock; do not remove it blindly.
if ! mkdir "$LOCK_DIR" 2>/dev/null; then
    echo "ERROR: Backup lock exists: $LOCK_DIR" >&2
    exit 1
fi
# Install cleanup before any other operations.
trap 'rm -f "$LOCK_DIR/candidates"; rmdir "$LOCK_DIR" || true' EXIT
printf '%s\n' "$$" > "$LOCK_DIR/pid"
trap 'rm -f "$LOCK_DIR/candidates" "$LOCK_DIR/pid"; rmdir "$LOCK_DIR" || true' EXIT

command -v python3 >/dev/null || { echo 'ERROR: python3 is required'; exit 1; }

exec > >(tee "$LOG_FILE") 2>&1
START_EPOCH=$(date +%s)
PHASE="initialization"
RESULT_STATUS="failed"
ERROR_MESSAGE=""
REMOTE_CHECKED=0
PUSHED=0
COMMITTED=0
REMOTE_REF="refs/remotes/$REMOTE/$BRANCH"

write_status() {
    local status="$1" rc="$2" error="$3"
    python3 - "$STATUS_FILE" "$CONFIG_DIR" "$REMOTE_REF" "$START_EPOCH" \
        "$status" "$rc" "$error" "$REMOTE_CHECKED" "$PUSHED" "$COMMITTED" <<'PY'
import datetime as dt
import json
import os
import pathlib
import subprocess
import sys
import tempfile

path, root, remote_ref, start, status, rc, error, remote_checked, pushed, committed = sys.argv[1:]
path = pathlib.Path(path)
try:
    previous = json.loads(path.read_text())
    if not isinstance(previous, dict):
        previous = {}
except (OSError, ValueError):
    previous = {}
now = dt.datetime.now(dt.timezone.utc)
timestamp = now.isoformat(timespec="seconds")
began = dt.datetime.fromtimestamp(int(start), tz=dt.timezone.utc).isoformat(timespec="seconds")
finished = status != "running"
ok = status in ("success", "up_to_date")
data = {
    "status": status,
    "started_at": began,
    "finished_at": timestamp if finished else None,
    "last_success": timestamp if ok else previous.get("last_success"),
    "last_push": timestamp if pushed == "1" else previous.get("last_push"),
    "last_error": (error or "Backup failed") if status == "failed" else previous.get("last_error"),
    "last_error_at": timestamp if status == "failed" else previous.get("last_error_at"),
    "error": error if status == "failed" else None,
    "duration_seconds": max(0, int(now.timestamp()) - int(start)) if finished else None,
    "exit_code": int(rc) if finished else None,
    "uncommitted_files": None,
    "unpushed_commits": None,
    "behind_commits": None,
    "remote_checked": remote_checked == "1",
    "committed": committed == "1",
    "pushed": pushed == "1",
    "commit": None,
}
def git(*args):
    try:
        return subprocess.check_output(
            ["git", "--no-optional-locks", "-C", root, *args],
            stderr=subprocess.DEVNULL, timeout=15
        )
    except (OSError, subprocess.SubprocessError):
        return None

if finished:
    changes = git("status", "--porcelain=v1", "-z", "--no-renames", "--untracked-files=all")
    if changes is not None:
        data["uncommitted_files"] = sum(bool(x) for x in changes.split(b"\0"))
    head = git("rev-parse", "--short", "HEAD")
    if head is not None:
        data["commit"] = head.decode().strip()
    if remote_checked == "1":
        counts = git("rev-list", "--left-right", "--count", f"{remote_ref}...HEAD")
        if counts is not None:
            try:
                behind, ahead = map(int, counts.split())
                data["behind_commits"] = behind
                data["unpushed_commits"] = ahead
            except ValueError:
                pass

# Sensor readers see a complete old or new JSON document, never half a write.
fd, temporary = tempfile.mkstemp(prefix=".ha-autopush-", dir=path.parent)
try:
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        json.dump(data, out, indent=2)
        out.write("\n")
        out.flush()
        os.fsync(out.fileno())
    os.replace(temporary, path)
finally:
    if os.path.exists(temporary):
        os.unlink(temporary)
PY
}

finish() {
    local rc=$?
    trap - EXIT
    set +e
    if (( rc != 0 )); then
        RESULT_STATUS="failed"
        if [[ -z "$ERROR_MESSAGE" ]]; then
            ERROR_MESSAGE="Failed during $PHASE (exit $rc)"
        fi
        echo "ERROR: $ERROR_MESSAGE"
    fi
    if ! write_status "$RESULT_STATUS" "$rc" "$ERROR_MESSAGE"; then
        echo "ERROR: Unable to write backup status" >&2
        if (( rc == 0 )); then rc=1; fi
    fi
    if (( rc == 0 )); then
        echo "Backup completed: $RESULT_STATUS"
    else
        echo "Backup failed (exit $rc)"
    fi
    echo "Finished: $(date '+%Y-%m-%d %H:%M:%S %Z')"
    rm -f "$LOCK_DIR/candidates" "$LOCK_DIR/pid"
    rmdir "$LOCK_DIR" || true
    exit "$rc"
}
trap finish EXIT
trap 'ERROR_MESSAGE="Backup interrupted (SIGINT)"; exit 130' INT
trap 'ERROR_MESSAGE="Backup terminated (SIGTERM)"; exit 143' TERM
die() {
    ERROR_MESSAGE="$1"
    exit 1
}

echo "=========================================="
echo "Home Assistant Git backup"
echo "Started: $(date '+%Y-%m-%d %H:%M:%S %Z')"
echo "=========================================="
write_status running 0 ""

# Preserve the repository SSH identity (e.g. -i /config/.ssh/id_rsa -F /dev/null).
# Existing user-supplied GIT_SSH_COMMAND, if any, takes precedence.
PHASE="SSH setup"
if [[ -n "${GIT_SSH_COMMAND:-}" ]]; then
    SSH_COMMAND="$GIT_SSH_COMMAND"
elif SSH_COMMAND=$(git config --get core.sshCommand); then
    :
else
    SSH_COMMAND="ssh"
fi
export GIT_TERMINAL_PROMPT=0
export GIT_SSH_COMMAND="$SSH_COMMAND -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=15 -o ServerAliveInterval=15 -o ServerAliveCountMax=3"

PHASE="repository validation"
CURRENT_BRANCH="$(git symbolic-ref --quiet --short HEAD)" || die "HEAD is detached"
[[ "$CURRENT_BRANCH" == "$BRANCH" ]] || die "Expected branch $BRANCH, found $CURRENT_BRANCH"
for ongoing in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply; do
    [[ ! -e "$(git rev-parse --git-path "$ongoing")" ]] || die "Another Git operation is in progress ($ongoing)"
done
git config --local user.name "$GIT_USER"
git config --local user.email "$GIT_EMAIL"

check_sensitive() {
    local file blocked=0
    # Check currently indexed paths AND untracked nonignored candidates.
    # Staged removals are not indexed, so git rm --cached followed by an
    # appropriate ignore rule will pass. No file content is read.
    git ls-files -z --cached --others --exclude-standard > "$LOCK_DIR/candidates"
    while IFS= read -r -d '' file; do
        case "$file" in
            secrets.yaml|*/secrets.yaml|secrets.yml|*/secrets.yml|\
            .ssh|.ssh/*|*/.ssh|*/.ssh/*|.storage|.storage/*|*/.storage/*|\
            .cloud|.cloud/*|*/.cloud/*|.env|*/.env|.env.*|*/.env.*|\
            id_rsa|*/id_rsa|id_ed25519|*/id_ed25519|\
            *.pem|*.key|*.p12|*.pfx|\
            *.db|*.db-wal|*.db-shm|*.db-journal|\
            *.sqlite|*.sqlite-wal|*.sqlite-shm|*.sqlite-journal|\
            *.sqlite3|*.sqlite3-wal|*.sqlite3-shm|*.sqlite3-journal|\
            *.log|*.log.*|*_cred.json)
                printf 'ERROR: Sensitive or runtime file: %q\n' "$file"
                blocked=1
                ;;
        esac
    done < "$LOCK_DIR/candidates"
    (( blocked == 0 )) || die "Sensitive/runtime files detected; review tracked files and .gitignore"
}

PHASE="sensitive file precheck"
echo "-----> Checking for sensitive files"
check_sensitive

PHASE="fetch"
echo "-----> Checking remote repository"
git fetch --no-tags "$REMOTE" "refs/heads/$BRANCH:$REMOTE_REF"
REMOTE_CHECKED=1
PHASE="divergence check"
if ! git merge-base --is-ancestor "$REMOTE_REF" HEAD; then
    die "Local branch is behind or diverged; manual reconciliation required"
fi

PHASE="staging"
echo "-----> Staging configuration changes"
git add -A --
PHASE="sensitive file postcheck"
check_sensitive

PHASE="commit"
if git diff --cached --quiet --; then
    echo "-----> No configuration changes to commit"
else
    diff_rc=$?
    (( diff_rc == 1 )) || exit "$diff_rc"
    git diff --cached --stat
    git commit -m "Automated: HA Config as at $(date '+%d/%m/%Y %H:%M')"
    COMMITTED=1
fi

PHASE="push"
if [[ "$(git rev-parse HEAD)" == "$(git rev-parse "$REMOTE_REF")" ]]; then
    echo "-----> Repository already up to date"
    RESULT_STATUS="up_to_date"
else
    echo "-----> Pushing configuration to GitHub"
    git push "$REMOTE" "HEAD:refs/heads/$BRANCH"
    PUSHED=1
    RESULT_STATUS="success"
fi

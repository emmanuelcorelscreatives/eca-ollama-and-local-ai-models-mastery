#!/usr/bin/env bash
set -euo pipefail
export PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
BASE_DIR="$HOME/ai-ops"
LOCK_FILE="$BASE_DIR/.triage.lock"
LOG_FILE="$BASE_DIR/logs/cron-runner.log"
log() { printf "[%s] %s\n" "$(date "+%Y-%m-%d %H:%M:%S")" "$*" >> "$LOG_FILE"; }

exec 9>"$LOCK_FILE"
if ! flock -n 9; then
  log "SKIPPED: previous daily triage run still holds $LOCK_FILE"
  exit 0
fi

log "START: running local AI daily log triage"
set +e
python3 "$BASE_DIR/triage_digest.py" >> "$LOG_FILE" 2>&1
RC=$?
set -e
if [ "$RC" -eq 0 ]; then
  log "OK (exit 0): host HEALTHY - no alert dispatched"
elif [ "$RC" -eq 2 ]; then
  log "ALERT (exit 2): DEGRADED/CRITICAL - ready for webhook/email dispatch"
else
  log "ERROR (exit $RC): unexpected triage failure"
fi
find "$BASE_DIR/reports" -name "digest-*.md" -type f -mtime +14 -delete
log "DONE: retention cleanup complete (kept last 14 days)"

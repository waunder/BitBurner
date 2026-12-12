#!/bin/bash
# BitBurner check-in, run by LaunchAgent com.bitburner.checkin every 2 hours at :12 on odd hours.
# Replaces the desktop app's local task bitburner-bn10-checkin-mac (Ken, card 2026-12-11 ~04:30: "Runner LaunchAgent").
# Model ladder (AGENTS.md): check-ins on Haiku. The instructions are docs/mac-bn10-checkin-task.md (frontmatter stripped).
REPO=/Volumes/ExternalData/observatory-repos/BitBurner
MODEL="${BB_CHECKIN_MODEL:-haiku}"
export PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin
LOGDIR="$REPO/runtime/checkin-logs"; mkdir -p "$LOGDIR"
LOG="$LOGDIR/$(date +%Y%m%d-%H%M).log"
LOCK="$REPO/runtime/.checkin.lock"
if ! mkdir "$LOCK" 2>/dev/null; then echo "$(date '+%F %T') skipped: previous check-in still running" >> "$LOGDIR/skipped.log"; exit 0; fi
trap 'rmdir "$LOCK"' EXIT
[ -d "$REPO" ] || { echo "$(date '+%F %T') repo not reachable" >> "$LOGDIR/skipped.log"; exit 0; }
cd "$REPO"
PROMPT=$(awk 'BEGIN{f=0} /^---$/ && f<2 {f++; next} f>=2 {print}' docs/mac-bn10-checkin-task.md)
echo "check-in start $(date '+%F %T') model=$MODEL" > "$LOG"
perl -e 'alarm shift; exec @ARGV' 3000 claude -p "$PROMPT" --model "$MODEL" --permission-mode acceptEdits \
  --add-dir /Volumes/ExternalData/observatory-repos/IT/runner/requests \
  --allowedTools "Read" "Edit" "Write" "Bash(git:*)" "Bash(.venv/bin/python3:*)" "Bash(python3:*)" "Bash(/opt/homebrew/bin/node:*)" "Bash(node:*)" "Bash(ls:*)" "Bash(grep:*)" "Bash(cat:*)" "Bash(tail:*)" "Bash(head:*)" "Bash(sleep:*)" "Bash(date:*)" "Bash(ps:*)" "Bash(pgrep:*)" "Bash(launchctl kickstart:*)" "Bash(launchctl print:*)" >> "$LOG" 2>&1
rc=$?
echo "check-in end $(date '+%F %T') exit=$rc model=$MODEL" >> "$LOG"

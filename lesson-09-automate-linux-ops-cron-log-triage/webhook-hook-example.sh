#!/usr/bin/env bash
# Alert-fatigue-free notification hook (runs ONLY when triage_digest.py exits 2)
ALERT_JSON="$HOME/ai-ops/reports/latest-alert.json"

if [ "$RC" -eq 2 ]; then
  SUMMARY=$(python3 -c "import json; d=json.load(open('$ALERT_JSON')); print(d['overall_status'], '-', d['triage']['executive_summary'])")

  # Option A: Self-hosted ntfy or Slack/Discord webhook (store URL in env var)
  curl -fsS -X POST "$OPS_WEBHOOK_URL" \
    -H "Content-Type: application/json" \
    -d "$(python3 -c "import json,sys; print(json.dumps({'text': sys.argv[1]}))" "$SUMMARY")"

  # Option B: Local mailx alert
  # printf "%s\n" "$SUMMARY" | mail -s "[ALERT] Linux AI Ops Digest" admin@yourdomain.com
fi

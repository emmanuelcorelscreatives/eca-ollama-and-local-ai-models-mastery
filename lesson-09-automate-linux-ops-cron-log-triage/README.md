# Lesson 9: Automate Linux Operations with Local AI (Cron Jobs, Log Triage & Daily Health Digests)

**Ollama & Local AI Models Mastery Course** by **Emmanuel Corels** — Emmanuel Corels Academy ([www.emmanuelcorels.com](https://www.emmanuelcorels.com))

- 🎬 Watch the lesson: [https://youtu.be/jTBFdH-_v6s](https://youtu.be/jTBFdH-_v6s)
- 📚 Full course: [Ollama & Local AI Models Mastery Course](https://www.youtube.com/playlist?list=PLetjgWty7MmI)
- 📁 Resources folder: `lesson-09-automate-linux-ops-cron-log-triage/`
- ⬅️ Previous: [Lesson 8: Secure Ollama Behind an Authenticated Nginx Reverse Proxy & HTTPS](../lesson-08-secure-nginx-reverse-proxy-https/README.md)
- ➡️ Next: [Lesson 10: Build a Private Local AI Coding Assistant in the Terminal (Offline Code Review & Refactoring)](../lesson-10-private-local-ai-coding-assistant/README.md)


## Lesson Goal
Automate Linux operations with local AI: pre-filter a multi-service log, collect host metrics, ask Ollama for a structured triage, write a Markdown daily digest and JSON alert, schedule it with **cron**, prevent overlapping runs with **flock**, and follow production safety rules.

## Prerequisites
- Lessons 1–8 completed
- `cron`/`crontab`, `flock` (util-linux), Python 3

## Files in This Folder
| File | What it is |
|---|---|
| `triage_digest.py` | Metrics + log pre-filter + structured Ollama triage + reports (exit 0 healthy, 2 alert) |
| `run-daily-digest.sh` | Cron wrapper with `flock` lock, runner log, and 14-day retention cleanup |
| `logs/app.log` | Sample multi-service application log |
| `crontab.example` | Crontab template (daily at 07:00) |
| `webhook-hook-example.sh` | Alert-fatigue-free webhook/mail hook pattern (runs only on exit 2) |
| `ops-safety-checklist.txt` | 5 production safety rules |

## Commands Used in the Lesson
```bash
python3 --version && ollama list
which flock crontab

mkdir -p ~/ai-ops/logs ~/ai-ops/reports && chmod 700 ~/ai-ops ~/ai-ops/logs ~/ai-ops/reports
cp lesson-09-automate-linux-ops-cron-log-triage/{triage_digest.py,run-daily-digest.sh,webhook-hook-example.sh,ops-safety-checklist.txt} ~/ai-ops/
cp lesson-09-automate-linux-ops-cron-log-triage/logs/app.log ~/ai-ops/logs/
chmod +x ~/ai-ops/triage_digest.py ~/ai-ops/run-daily-digest.sh
ls -ld ~/ai-ops ~/ai-ops/logs ~/ai-ops/reports
wc -l ~/ai-ops/logs/app.log && cat ~/ai-ops/logs/app.log

nl -ba ~/ai-ops/triage_digest.py | sed -n '1,27p'
nl -ba ~/ai-ops/triage_digest.py | sed -n '28,55p'
nl -ba ~/ai-ops/triage_digest.py | sed -n '56,85p'
nl -ba ~/ai-ops/triage_digest.py | sed -n '86,135p'
python3 ~/ai-ops/triage_digest.py; echo "Exit code: $?"
cat ~/ai-ops/reports/digest-$(date +%F).md
cat ~/ai-ops/reports/latest-alert.json
ls -la ~/ai-ops/reports/

nl -ba ~/ai-ops/run-daily-digest.sh
~/ai-ops/run-daily-digest.sh
cat ~/ai-ops/logs/cron-runner.log
flock ~/ai-ops/.triage.lock sleep 3 & LPID=$!; sleep 0.3; ~/ai-ops/run-daily-digest.sh; wait $LPID
tail -n 3 ~/ai-ops/logs/cron-runner.log

(crontab -l 2>/dev/null | grep -v run-daily-digest.sh; echo "0 7 * * * $HOME/ai-ops/run-daily-digest.sh") | crontab -
crontab -l
cat ~/ai-ops/webhook-hook-example.sh
cat ~/ai-ops/ops-safety-checklist.txt
```

## Practice Lab
1. Set up `~/ai-ops` with the permissions above and run `python3 ~/ai-ops/triage_digest.py`.
2. Read the Markdown digest and `latest-alert.json`; confirm both are `chmod 600`.
3. Run `~/ai-ops/run-daily-digest.sh` and read `logs/cron-runner.log`.
4. Repeat the `flock` test — **expected:** the second run logs `SKIPPED: previous daily triage run still holds ...`.
5. Install the crontab entry (see `crontab.example`) and verify with `crontab -l`.
6. **Challenge:** remove the ERROR/CRITICAL lines from `app.log`, rerun, and see whether the status changes to HEALTHY.

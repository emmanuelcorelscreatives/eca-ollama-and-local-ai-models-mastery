# Lesson 12: End-to-End Private Local AI Pipeline & Production Deployment Checklist (Capstone)

**Ollama & Local AI Models Mastery Course** by **Emmanuel Corels** — Emmanuel Corels Academy ([www.emmanuelcorels.com](https://www.emmanuelcorels.com))

- 🎬 Watch the lesson: [https://youtu.be/_ETD4xaAQ94](https://youtu.be/_ETD4xaAQ94)
- 📚 Full course: [Ollama & Local AI Models Mastery Course](https://www.youtube.com/playlist?list=PLetjgWty7MmI)
- 📁 Resources folder: `lesson-12-production-local-ai-capstone-pipeline/`
- ⬅️ Previous: [Lesson 11: Benchmark, Quantize & Tune Ollama Models on Linux (RAM, Context Window & Speed)](../lesson-11-benchmark-quantize-and-tune-ollama/README.md)


## Lesson Goal
Capstone: combine everything into an **end-to-end private local AI pipeline**. `pipeline.py` embeds local SOP runbooks (RAG, Lesson 4), retrieves the best matches for an incident log, asks the tuned `qwen-fast` model (Lesson 11) for structured JSON (Lesson 7), writes `chmod 600` reports, and `prod_audit.sh` runs a 10-point production deployment checklist.

## Prerequisites
- Lessons 1–11 completed
- Models `qwen-fast` (Lesson 11) and `all-minilm` (Lesson 4)
- Python 3.9+ (standard library only)

## Files in This Folder
| File | What it is |
|---|---|
| `pipeline.py` | The 4-stage private incident pipeline |
| `prod_audit.sh` | 10-point production deployment audit |
| `incident.log` | Sample production incident (PgBouncer pool exhaustion, 502s) |
| `docs/db-failover-runbook.md` | Runbook: PostgreSQL & PgBouncer pool saturation |
| `docs/oncall-escalation.md` | Policy: severity levels & human approval |
| `docs/tls-rotation-policy.md` | Policy: Nginx TLS rotation |
| `sample-reports/` | The brief and audit JSON produced in the lesson |

## Commands Used in the Lesson
```bash
ss -tln | grep 11434 && ollama list
cat /etc/systemd/system/ollama.service.d/override.conf && ls -la /etc/nginx/sites-enabled/

mkdir -p ~/ai-capstone && chmod 700 ~/ai-capstone
cp -r lesson-12-production-local-ai-capstone-pipeline/{pipeline.py,prod_audit.sh,incident.log,docs} ~/ai-capstone/
chmod +x ~/ai-capstone/pipeline.py ~/ai-capstone/prod_audit.sh
ls -ld ~/ai-capstone ~/ai-capstone/docs && ls -la ~/ai-capstone/docs
cat ~/ai-capstone/docs/db-failover-runbook.md
cat ~/ai-capstone/incident.log

nl -ba ~/ai-capstone/pipeline.py | sed -n '1,24p'
nl -ba ~/ai-capstone/pipeline.py | sed -n '25,47p'
nl -ba ~/ai-capstone/pipeline.py | sed -n '48,71p'
nl -ba ~/ai-capstone/pipeline.py | sed -n '72,92p'
nl -ba ~/ai-capstone/pipeline.py | sed -n '93,118p'
nl -ba ~/ai-capstone/pipeline.py | sed -n '119,145p'
~/ai-capstone/pipeline.py; echo "Exit code: $?"
ls -la ~/ai-capstone/reports && cat ~/ai-capstone/reports/latest-brief.md
head -n 26 ~/ai-capstone/reports/latest-audit.json

nl -ba ~/ai-capstone/prod_audit.sh | sed -n '1,26p'
nl -ba ~/ai-capstone/prod_audit.sh | sed -n '27,50p'
nl -ba ~/ai-capstone/prod_audit.sh | sed -n '51,77p'
nl -ba ~/ai-capstone/prod_audit.sh | sed -n '78,105p'
~/ai-capstone/prod_audit.sh
ls -la ~/ai-capstone/backups
ollama ps && free -h
```

## Practice Lab
1. Set up `~/ai-capstone` with `chmod 700` and run `~/ai-capstone/pipeline.py`.
2. Inspect `reports/latest-brief.md` and `reports/latest-audit.json`; confirm both are `chmod 600` and the matched runbook is `db-failover-runbook.md`.
3. Run `~/ai-capstone/prod_audit.sh` and work through every PASS/WARN/FAIL line.
4. Check `backups/` for the exported `qwen-fast.Modelfile` and the backup tarball.
5. **Final challenge:** write your own incident log and runbook, and make the pipeline match the right runbook with a sensible severity.

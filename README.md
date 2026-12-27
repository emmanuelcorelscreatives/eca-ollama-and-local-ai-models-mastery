# Ollama & Local AI Models Mastery Course — Course Resources

> **Copy-Pasteable Commands & Line-by-Line Walkthrough Guide:** Read [COMMANDS_AND_CODE_GUIDE.md](./COMMANDS_AND_CODE_GUIDE.md) for every exact command, Modelfile, Nginx config, systemd unit, and Python script across all 12 lessons — with line-by-line explanations so you never have to retype from video.


**Instructor:** Emmanuel Corels · **Emmanuel Corels Academy** · [www.emmanuelcorels.com](https://www.emmanuelcorels.com)

Welcome! This repository holds the **downloadable resources for all 12 lessons** of the **Ollama & Local AI Models Mastery Course**: the exact commands, scripts, Modelfiles, configuration templates, sample logs, runbooks and hands-on practice labs used in each lesson. Everything runs **locally and privately** on your own Linux machine with [Ollama](https://ollama.com) — no cloud API keys required.

📺 **Watch the full course:** [Ollama & Local AI Models Mastery Course on YouTube](https://www.youtube.com/playlist?list=PLetjgWty7MmI)

## What You Will Build
- Run open AI models locally on Linux and talk to them from the terminal and the REST API
- Create custom assistants with Modelfiles and a ChatGPT-style interface with Open WebUI
- Chat privately with your own PDFs and documents (local RAG)
- Run Ollama as a hardened systemd service and secure it behind Nginx HTTPS with token authentication
- Build Python tools: a streaming CLI, structured JSON extractors, a tool-calling agent and an offline coding assistant
- Automate Linux operations with cron-based AI log triage and daily health digests
- Benchmark, quantize and tune models, then deploy an end-to-end private pipeline with a production audit (Capstone)

## Prerequisites
| Requirement | Notes |
|---|---|
| Linux | Ubuntu/Debian or similar (a VM or server is fine) |
| Basic Linux terminal skills | `cd`, `ls`, `cat`, `chmod`, pipes, `sudo` |
| Python 3 | 3.9+ recommended (3.11 for Open WebUI in Lesson 3); most tools use only the standard library |
| `curl` | API calls and the Ollama installer |
| Git | Clone this repo; Lesson 10 uses a Git demo repository |
| Ollama | Installed in Lesson 1 |
| Lesson-specific extras | `jq` (Lesson 1), `uv` (Lesson 3), `numpy` + `poppler-utils` (Lesson 4), `systemd` (Lesson 5), `nginx` + `openssl` (Lesson 8), `cron` + `flock` (Lesson 9) |

**Models used:** `qwen2.5:0.5b` (small and CPU-friendly), `linux-mentor` (Lesson 2), `all-minilm` embeddings (Lesson 4), `qwen-fast` (Lesson 11).

## Course Syllabus & Resources
| # | Lesson | Resources | Video | Key files |
|---|---|---|---|---|
| 1 | [Run AI Locally on Linux with Ollama](lesson-01-run-ollama-locally-on-linux/README.md) | [`lesson-01-run-ollama-locally-on-linux/`](lesson-01-run-ollama-locally-on-linux/) | [Watch](https://youtu.be/SfmQ3zR62p0) | `Modelfile`, `api-test.sh` |
| 2 | [Build Custom AI Assistants with Ollama Modelfiles](lesson-02-custom-ai-assistants-modelfiles/README.md) | [`lesson-02-custom-ai-assistants-modelfiles/`](lesson-02-custom-ai-assistants-modelfiles/) | [Watch](https://youtu.be/uK5bRdo3he0) | `Modelfile` (linux-mentor) |
| 3 | [Run Open WebUI on Linux for a ChatGPT-Style Local AI Interface](lesson-03-open-webui-chatgpt-style-interface/README.md) | [`lesson-03-open-webui-chatgpt-style-interface/`](lesson-03-open-webui-chatgpt-style-interface/) | [Watch](https://youtu.be/ejo9JxMSCjw) | `start-webui.sh` |
| 4 | [Chat with Your Own PDFs & Docs Locally on Linux (Local RAG with Ollama)](lesson-04-local-rag-chat-with-pdfs-and-docs/README.md) | [`lesson-04-local-rag-chat-with-pdfs-and-docs/`](lesson-04-local-rag-chat-with-pdfs-and-docs/) | [Watch](https://youtu.be/q6G99AjPj2w) | `rag.py`, `show_index.py`, sample `docs/` (PDF, TXT, MD) |
| 5 | [Run Ollama as a Background Linux Service with systemd](lesson-05-ollama-systemd-background-service/README.md) | [`lesson-05-ollama-systemd-background-service/`](lesson-05-ollama-systemd-background-service/) | [Watch](https://youtu.be/_8NumWJDWh8) | `ollama.service`, `override.conf`, `healthcheck.sh` |
| 6 | [Build a Python Local AI CLI Tool Using the Ollama REST API](lesson-06-python-local-ai-cli-rest-api/README.md) | [`lesson-06-python-local-ai-cli-rest-api/`](lesson-06-python-local-ai-cli-rest-api/) | [Watch](https://youtu.be/K6eZVpfM2aE) | `askai` CLI, `sample.log` |
| 7 | [Structured JSON Outputs & Tool Calling with Ollama on Linux](lesson-07-structured-json-and-tool-calling/README.md) | [`lesson-07-structured-json-and-tool-calling/`](lesson-07-structured-json-and-tool-calling/) | [Watch](https://youtu.be/Bam5V1Poyts) | `extract_incident.py`, `linux_agent.py`, `request_schema.json`, `sample.log` |
| 8 | [Secure Ollama Behind an Authenticated Nginx Reverse Proxy & HTTPS](lesson-08-secure-nginx-reverse-proxy-https/README.md) | [`lesson-08-secure-nginx-reverse-proxy-https/`](lesson-08-secure-nginx-reverse-proxy-https/) | [Watch](https://youtu.be/Oe6INt6CrpA) | `ollama-proxy.conf`, token template, cert script, hardening checklist, `client_example.py` |
| 9 | [Automate Linux Operations with Local AI (Cron Jobs, Log Triage & Daily Health Digests)](lesson-09-automate-linux-ops-cron-log-triage/README.md) | [`lesson-09-automate-linux-ops-cron-log-triage/`](lesson-09-automate-linux-ops-cron-log-triage/) | [Watch](https://youtu.be/jTBFdH-_v6s) | `triage_digest.py`, `run-daily-digest.sh`, `logs/app.log`, `crontab.example`, webhook example, safety checklist |
| 10 | [Build a Private Local AI Coding Assistant in the Terminal (Offline Code Review & Refactoring)](lesson-10-private-local-ai-coding-assistant/README.md) | [`lesson-10-private-local-ai-coding-assistant/`](lesson-10-private-local-ai-coding-assistant/) | [Watch](https://youtu.be/rcC2Y2FeQqE) | `codeai.py`, `demo_repo/` (billing samples), `pre-commit.example`, safety checklist |
| 11 | [Benchmark, Quantize & Tune Ollama Models on Linux (RAM, Context Window & Speed)](lesson-11-benchmark-quantize-and-tune-ollama/README.md) | [`lesson-11-benchmark-quantize-and-tune-ollama/`](lesson-11-benchmark-quantize-and-tune-ollama/) | [Watch](https://youtu.be/MCPprEbfcAo) | `bench_ollama.py`, `Modelfile.qwen-fast`, `tuning_rules.txt`, sample results |
| 12 | [End-to-End Private Local AI Pipeline & Production Deployment Checklist (Capstone)](lesson-12-production-local-ai-capstone-pipeline/README.md) | [`lesson-12-production-local-ai-capstone-pipeline/`](lesson-12-production-local-ai-capstone-pipeline/) | [Watch](https://youtu.be/_ETD4xaAQ94) | `pipeline.py`, `prod_audit.sh`, runbook `docs/`, `incident.log`, sample reports |

Each lesson folder has its own `README.md` with the lesson goal, prerequisites, the exact commands used in the lesson, and a hands-on **Practice Lab**.

## Quickstart
```bash
# 1. Clone the repository
git clone https://github.com/emmanuelcorelscreatives/eca-ollama-and-local-ai-models-mastery.git
cd eca-ollama-and-local-ai-models-mastery

# 2. Start with Lesson 1
cd lesson-01-run-ollama-locally-on-linux
less README.md
```
You can also download the entire repository as a ZIP from GitHub (**Code → Download ZIP**).

Work through the lessons in order: each lesson builds on the previous one, and the Lesson 12 capstone combines tools from Lessons 2, 4, 5, 7, 8, 9 and 11.

## Security & Privacy Notes
- **Keep Ollama private:** the course binds Ollama to the loopback address `127.0.0.1:11434` (Lesson 5) and only exposes it through the authenticated Nginx HTTPS proxy from Lesson 8.
- **Lock down files:** private workspaces use `chmod 700` for directories and `chmod 600` for reports, tokens and keys.
- **No secrets in this repository:** there are no real API keys, bearer tokens, private keys, certificates or password hashes here. Lesson 8 ships a token **template** with a placeholder; generate your own token on your server. The `.gitignore` excludes `.env`, `*.key`, `*.pem`, `.htpasswd` and generated reports/backups.
- **Human in the loop:** the automation and pipeline lessons use local AI as a read-only advisor; a human reviews and approves every production action.
- The sample documents use fictional lab data for teaching.

## License
Released under the [MIT License](LICENSE). Copyright © 2026 Emmanuel Corels — Emmanuel Corels Academy.

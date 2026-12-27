# Ollama & Local AI Models Mastery — Commands, Code & Line-by-Line Walkthrough Guide

> **How to use this guide:** Every command, Modelfile, Nginx config, systemd override, Bash script, and Python snippet below is extracted directly from the 12 hands-on Linux labs in this course and is **100% copy-pasteable** — never retype commands from video. Each key script and configuration includes a **Line-by-Line "How It Actually Works"** breakdown explaining *why* every line exists.

**Course Repository:** https://github.com/emmanuelcorelscreatives/eca-ollama-and-local-ai-models-mastery  
**Udemy Course ID:** `7515687`

---

## Lesson 1 — Run AI Locally on Linux with Ollama

### Copy-Pasteable Commands
```bash
# 1. Inspect hardware & available RAM (models run in system RAM/VRAM)
uname -sr && lscpu | grep "Model name" && free -h | head -n 2

# 2. Install Ollama and verify binary
curl -fsSL https://ollama.com/install.sh | sh
which ollama && ollama --version

# 3. Start local Ollama server in background (if not already managed by systemd)
nohup ollama serve >/tmp/ollama.log 2>&1 &

# 4. Pull and verify the starter model
ollama pull qwen2.5:0.5b
ollama list

# 5. Run interactive / one-shot local prompts
ollama run qwen2.5:0.5b "In two short sentences, why run AI models locally on Linux?"
ollama run qwen2.5:0.5b "Give me 3 essential Linux networking commands."

# 6. Smoke-test the local REST API
curl -s http://127.0.0.1:11434/api/version && echo
```

### Line-by-Line: How It Actually Works
| Command / Flag | What It Does & Why It Matters |
|---|---|
| `free -h | head -n 2` | Checks available RAM before pulling a model; a 0.5B–7B quantized model needs ~0.5–5 GB of free memory to avoid OOM kills or slow swap thrashing. |
| `curl -fsSL https://ollama.com/install.sh | sh` | `-f` fails fast on HTTP errors, `-sS` hides progress bar but keeps errors visible, `-L` follows redirects so the official installer runs cleanly. |
| `nohup ollama serve >/tmp/ollama.log 2>&1 &` | Detaches the Ollama daemon from terminal hangup signals (`SIGHUP`), merges stderr into stdout (`2>&1`), and writes logs to `/tmp/ollama.log`. |
| `http://127.0.0.1:11434/api/version` | Verifies Ollama is bound strictly to loopback (`127.0.0.1`) on its default port `11434`, proving no data leaves the host. |

---

## Lesson 2 — Build Custom AI Assistants with Ollama Modelfiles

### Copy-Pasteable Commands & Modelfile
```bash
mkdir -p ~/custom-ai && cd ~/custom-ai
ollama show qwen2.5:0.5b --modelfile | head -n 15

cat > Modelfile <<'EOF'
FROM qwen2.5:0.5b

PARAMETER temperature 0.2
PARAMETER num_ctx 4096

SYSTEM """
You are Linux Mentor for Emmanuel Corels Academy.
Answer every question with one exact Linux command followed by one short plain-English explanation.
Never invent flags or unsafe commands.
"""
EOF

ollama create linux-mentor -f Modelfile
ollama list
ollama run linux-mentor "How do I check free disk space on Linux?"
ollama run linux-mentor "How do I see which process is listening on port 80?"
ollama show linux-mentor --system
ollama show linux-mentor --parameters
```

### Line-by-Line: How the Modelfile Actually Works
| Directive | Why It Works This Way |
|---|---|
| `FROM qwen2.5:0.5b` | Inherits weights and tokenizer from the base model without duplicating the full GGUF blob on disk (Ollama stores layers by content digest). |
| `PARAMETER temperature 0.2` | Lowers sampling randomness so CLI flags and system commands stay deterministic and factual instead of creative. |
| `PARAMETER num_ctx 4096` | Allocates a 4,096-token KV-cache context window — large enough for multi-turn troubleshooting while keeping RAM footprint modest. |
| `SYSTEM """..."""` | Bakes a persistent system persona directly into the derived model so every `ollama run` or API call inherits the rule automatically. |
| `ollama create linux-mentor -f Modelfile` | Compiles the Modelfile into a first-class local model tag visible in `ollama list` and callable over `/api/chat`. |

---

## Lesson 3 — Run Open WebUI on Linux (ChatGPT-Style Local Interface)

### Copy-Pasteable Commands & `start-webui.sh`
```bash
# 1. Create isolated Python 3.11 virtual environment with uv
mkdir -p ~/open-webui-lab/data && cd ~/open-webui-lab
uv venv --python 3.11 .venv
source .venv/bin/activate
uv pip install open-webui

# 2. Launcher script (start-webui.sh)
cat > ~/open-webui-lab/start-webui.sh <<'EOF'
#!/usr/bin/env bash
export OLLAMA_BASE_URL="http://127.0.0.1:11434"
export DATA_DIR="$HOME/open-webui-lab/data"
export WEBUI_AUTH="False"
export ANONYMIZED_TELEMETRY="False"
export DEFAULT_MODEL_PARAMS='{"function_calling":"legacy"}'
exec "$HOME/open-webui-lab/.venv/bin/open-webui" serve --host 127.0.0.1 --port 8080
EOF
chmod +x ~/open-webui-lab/start-webui.sh

# 3. Launch & verify health
nohup ./start-webui.sh > ~/open-webui-lab/openwebui.log 2>&1 &
curl -s http://127.0.0.1:8080/health && echo
```

### Line-by-Line: How `start-webui.sh` Actually Works
| Line | Purpose & Security Rationale |
|---|---|
| `OLLAMA_BASE_URL="http://127.0.0.1:11434"` | Points Open WebUI strictly at the local loopback Ollama API. |
| `ANONYMIZED_TELEMETRY="False"` | Disables outbound usage telemetry so the stack remains 100% air-gapped/private. |
| `WEBUI_AUTH="False"` | Single-user local workstation mode — safe **only** because `--host 127.0.0.1` blocks LAN/WAN access. |
| `exec ... serve --host 127.0.0.1 --port 8080` | Replaces the bash wrapper PID with the Python server process so signals (`SIGTERM`) stop the server cleanly. |

---

## Lesson 4 — Local RAG: Chat with Your Own PDFs & Docs (`rag.py`)

### Copy-Pasteable Commands
```bash
sudo apt install -y poppler-utils python3-numpy
ollama pull all-minilm

mkdir -p ~/rag-lab && cp -r lesson-04-local-rag-chat-with-pdfs-and-docs/{rag.py,show_index.py,docs} ~/rag-lab/
cd ~/rag-lab

# Inspect source documents, build local embeddings index, search & ask
pdfinfo docs/lab-policy.pdf
python3 rag.py chunks
python3 rag.py build
python3 show_index.py
python3 rag.py search "When do the nightly backups start?"
python3 rag.py ask "What is the lab Wi-Fi password?"
```

### Line-by-Line: How Local RAG Works Inside `rag.py`
```python
def post(path, payload):
    req = urllib.request.Request(OLLAMA + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=1800) as r:
        return json.load(r)

def embed(texts):
    return np.array(post("/api/embed", {"model": EMBED_MODEL, "input": texts})["embeddings"])
```
| Component | How & Why It Works |
|---|---|
| `pdftotext path -` | Extracts the native text layer from PDFs to stdout without external heavyweight PDF libraries. |
| `HEADING = re.compile(r"^(\d+\.\s+\S.*|#{1,6}\s+\S.*)$")` | Splits docs on numbered/Markdown headings so each chunk keeps one coherent policy or runbook section instead of cutting mid-sentence. |
| `/api/embed` with `all-minilm` | Converts every text chunk and every user question into dense numerical vectors locally on CPU. |
| Cosine similarity (`dot(A, B) / (norm(A)*norm(B))`) | Ranks chunks by semantic meaning rather than exact keyword match, then injects only the top-K chunks into the prompt with a strict refusal rule if the answer isn't grounded in the retrieved text. |

---

## Lesson 5 — Run Ollama as a Background Linux Service with `systemd`

### Copy-Pasteable Commands & Drop-In Override
```bash
# 1. Inspect existing unit and listening sockets
pgrep -af "ollama serve"
ss -tulpn | grep 11434
cat /etc/systemd/system/ollama.service

# 2. Create systemd drop-in override (never edit vendor unit directly)
sudo mkdir -p /etc/systemd/system/ollama.service.d
sudo tee /etc/systemd/system/ollama.service.d/override.conf > /dev/null <<'EOF'
[Service]
Environment="OLLAMA_HOST=127.0.0.1:11434"
Environment="OLLAMA_KEEP_ALIVE=10m"
Environment="OLLAMA_MODELS=/usr/share/ollama/.ollama/models"
Environment="OLLAMA_MAX_LOADED_MODELS=2"
Environment="OLLAMA_NUM_PARALLEL=2"
EOF

# 3. Validate, reload, restart & verify
sudo systemd-analyze verify /etc/systemd/system/ollama.service
sudo systemctl daemon-reload
sudo systemctl enable --now ollama
sudo systemctl status ollama --no-pager
journalctl -u ollama -n 30 --no-pager
```

### Line-by-Line: Why Each `override.conf` Setting Matters
| Setting | Why It Matters in Production |
|---|---|
| `override.conf` drop-in | Survives `ollama` package upgrades; edits to `/etc/systemd/system/ollama.service` directly can be overwritten. |
| `OLLAMA_HOST=127.0.0.1:11434` | Hard-locks the API to loopback so no unauthenticated remote host can reach port 11434. |
| `OLLAMA_KEEP_ALIVE=10m` | Keeps active models warm in RAM for 10 minutes between requests, then automatically unloads them to reclaim memory. |
| `OLLAMA_MAX_LOADED_MODELS=2` | Caps concurrent resident models (e.g., 1 chat model + 1 embedding model) to prevent OOM crashes. |
| `OLLAMA_NUM_PARALLEL=2` | Allows two concurrent inference requests per loaded model without exploding KV-cache RAM. |

---

## Lesson 6 — Build a Python Local AI CLI Tool (`askai`) via REST API

### Copy-Pasteable Commands
```bash
mkdir -p ~/ai-cli && cp lesson-06-python-local-ai-cli-rest-api/{askai,sample.log} ~/ai-cli/
chmod +x ~/ai-cli/askai
mkdir -p ~/.local/bin && ln -sf ~/ai-cli/askai ~/.local/bin/askai
export PATH="$HOME/.local/bin:$PATH"

# Test direct prompt, custom model, system override, and Unix pipe mode
askai "Explain chmod 755 in two short sentences."
askai --model linux-mentor "How do I view the last 20 lines of a log file?"
cat ~/ai-cli/sample.log | askai "Summarize the errors in this log:"
```

### Line-by-Line: How `askai` Streams Tokens & Reads Stdin Pipes
```python
with urllib.request.urlopen(req, timeout=120) as resp:
    for line in resp:
        chunk = json.loads(line.decode("utf-8"))
        token = chunk.get("message", {}).get("content", "")
        if token:
            print(token, end="", flush=True)
```
| Code Pattern | How It Works |
|---|---|
| `"stream": True` + `for line in resp:` | Ollama returns newline-delimited JSON (NDJSON). Iterating line-by-line prints each token as soon as it is generated instead of blocking until completion. |
| `flush=True` | Forces stdout to flush immediately so tokens appear smoothly in real time instead of buffering until newline. |
| `if not sys.stdin.isatty():` | Detects when stdout of another command is piped in (`cat app.log | askai ...`), automatically appending piped data to the prompt while leaving interactive terminal calls untouched. |

---

## Lesson 7 — Structured JSON Outputs & Tool Calling

### Copy-Pasteable Commands & JSON Schema Request
```bash
mkdir -p ~/ai-tools && cp lesson-07-structured-json-and-tool-calling/* ~/ai-tools/
cd ~/ai-tools

# Enforce strict JSON Schema at the sampler level via /api/chat "format"
curl -s http://127.0.0.1:11434/api/chat -d @request_schema.json \
  | python3 -c 'import sys,json; print(json.load(sys.stdin)["message"]["content"])' \
  | python3 -m json.tool

# Run the Python incident extractor & read-only Linux tool-calling agent
chmod +x extract_incident.py linux_agent.py
./extract_incident.py "Dec 19 08:14:22 prod-web nginx[2419]: [error] upstream timed out while connecting to 127.0.0.1:8080"
./linux_agent.py "Check disk usage and current uptime."
```

### Line-by-Line: How Structured Outputs Prevent Parsing Failures
| Field in `request_schema.json` | Why It Works |
|---|---|
| `"stream": false` | Returns one complete JSON object so downstream parsers never receive partial tokens. |
| `"options": {"temperature": 0}` | Greedy decoding eliminates creative drift for deterministic SRE log classification. |
| `"format": { "type": "object", "properties": ..., "required": [...] }` | Uses grammar-constrained sampling inside Ollama so the model is mathematically prevented from emitting invalid JSON, markdown code fences, or out-of-enum severities. |
| Allowlisted tool dispatcher (`linux_agent.py`) | The model can only request predefined safe read-only functions (never arbitrary shell execution), eliminating command-injection risk. |

---

## Lesson 8 — Secure Ollama Behind an Authenticated Nginx Reverse Proxy & HTTPS

### Copy-Pasteable Commands
```bash
# 1. Generate a 192-bit random Bearer token stored root-only (0600)
OLLAMA_TOKEN=$(openssl rand -hex 24)
printf 'set $expected_auth "Bearer %s";\n' "$OLLAMA_TOKEN" \
  | sudo tee /etc/nginx/snippets/ollama-token.conf >/dev/null
sudo chmod 600 /etc/nginx/snippets/ollama-token.conf
sudo chown root:root /etc/nginx/snippets/ollama-token.conf

# 2. Generate TLS certificate and enable Nginx site
./generate-self-signed-cert.sh
sudo cp ollama-proxy.conf /etc/nginx/sites-available/ollama-proxy.conf
sudo ln -sf /etc/nginx/sites-available/ollama-proxy.conf /etc/nginx/sites-enabled/ollama-proxy.conf
sudo nginx -t && sudo systemctl reload nginx

# 3. Verify 401 without token and 200 with valid Bearer token
curl -sk -o /dev/null -w "%{http_code}\n" https://127.0.0.1:8443/api/tags
curl -sk -H "Authorization: Bearer $OLLAMA_TOKEN" https://127.0.0.1:8443/api/tags
```

### Line-by-Line: How `ollama-proxy.conf` Hardens the Endpoint
```nginx
limit_req_zone $binary_remote_addr zone=ollama_limit:10m rate=10r/s;
server {
    listen 8443 ssl;
    ssl_protocols TLSv1.2 TLSv1.3;
    include /etc/nginx/snippets/ollama-token.conf;
    location / {
        limit_req zone=ollama_limit burst=20 nodelay;
        if ($http_authorization != $expected_auth) { return 401; }
        proxy_pass http://127.0.0.1:11434;
        proxy_http_version 1.1;
        proxy_buffering off;
        proxy_read_timeout 300s;
    }
}
```
| Directive | Security / Performance Reason |
|---|---|
| `limit_req_zone ... rate=10r/s` + `burst=20 nodelay` | Prevents a runaway client or brute-force loop from saturating CPU/RAM with concurrent inference calls. |
| `include /etc/nginx/snippets/ollama-token.conf` | Keeps the secret Bearer token out of the main readable vhost file inside a `chmod 600 root:root` snippet. |
| `if ($http_authorization != $expected_auth) { return 401; }` | Rejects any unauthenticated request before it ever touches Ollama on `127.0.0.1:11434`. |
| `proxy_buffering off;` | Critical for streaming LLM tokens — without this, Nginx buffers the whole response until generation ends. |
| `proxy_read_timeout 300s;` | Raises the default 60s timeout so long CPU inference or RAG prompts don't drop with `504 Gateway Timeout`. |

---

## Lesson 9 — Automate Linux Operations (Cron Jobs, `flock` & Daily Log Triage)

### Copy-Pasteable Commands
```bash
mkdir -p ~/ai-ops/logs ~/ai-ops/reports && chmod 700 ~/ai-ops ~/ai-ops/logs ~/ai-ops/reports
cp lesson-09-automate-linux-ops-cron-log-triage/{triage_digest.py,run-daily-digest.sh,webhook-hook-example.sh} ~/ai-ops/
cp lesson-09-automate-linux-ops-cron-log-triage/logs/app.log ~/ai-ops/logs/
chmod +x ~/ai-ops/triage_digest.py ~/ai-ops/run-daily-digest.sh

# Run manually, then inspect exit code & generated report
~/ai-ops/run-daily-digest.sh
ls -la ~/ai-ops/reports/

# Schedule daily at 06:15 via crontab
(crontab -l 2>/dev/null; echo "15 6 * * * $HOME/ai-ops/run-daily-digest.sh") | crontab -
```

### Line-by-Line: How `run-daily-digest.sh` Prevents Overlapping Cron Runs
| Line | Why It Exists |
|---|---|
| `export PATH="/usr/local/sbin:/usr/local/bin:..."` | Cron runs with a minimal `PATH`; explicitly setting it prevents `command not found` failures at 06:15. |
| `exec 9>"$LOCK_FILE"` + `if ! flock -n 9; then exit 0; fi` | Acquires a non-blocking exclusive kernel file lock on FD 9; if yesterday's slow LLM job is still running, the new cron tick exits cleanly instead of piling up duplicate models in RAM. |
| `set +e; python3 triage_digest.py; RC=$?; set -e` | Captures structured exit codes (`0` = HEALTHY, `2` = DEGRADED/CRITICAL alert) without `set -e` aborting before alert handling runs. |
| `find "$BASE_DIR/reports" -name "digest-*.md" -mtime +14 -delete` | Enforces 14-day report retention so automated digests never fill disk space. |

---

## Lesson 10 — Private Local AI Coding Assistant & Git `pre-commit` Gate

### Copy-Pasteable Commands
```bash
mkdir -p ~/ai-coder && cp -r lesson-10-private-local-ai-coding-assistant/{codeai.py,pre-commit.example,demo_repo} ~/ai-coder/
chmod +x ~/ai-coder/codeai.py

# Initialize demo repo and run review, safe refactor, and diff-review
cd ~/ai-coder/demo_repo
git init -b main && git add billing.py && git commit -m "Initial billing module"
~/ai-coder/codeai.py review billing.py
~/ai-coder/codeai.py refactor billing.py
diff -u billing.py billing.py.refactored

# Install offline AI security gate as a Git pre-commit hook
cp ~/ai-coder/pre-commit.example .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

### Line-by-Line: Why the `pre-commit` Gate Is Safe & Non-Destructive
| Pattern | How It Works |
|---|---|
| `refactor` writes `billing.py.refactored` | Never overwrites your working source file in-place; you review `diff -u` first and accept changes explicitly. |
| `codeai.py diff-review` | Inspects only `git diff --cached` (staged lines) using deterministic static checks + structured JSON risk scoring (`CRITICAL`/`HIGH`/`MEDIUM`/`LOW`). |
| `if ! "$HOME/ai-coder/codeai.py" diff-review; then exit 1; fi` | Any non-zero exit code from `.git/hooks/pre-commit` blocks the commit locally before SQL injection, hardcoded secrets, or unsafe calls ever reach Git history. |

---

## Lesson 11 — Benchmark, Quantize & Tune Ollama Models on Linux

### Copy-Pasteable Commands & Tuned Modelfile
```bash
mkdir -p ~/ai-bench && cp lesson-11-benchmark-quantize-and-tune-ollama/{bench_ollama.py,Modelfile.qwen-fast,tuning_rules.txt} ~/ai-bench/
chmod +x ~/ai-bench/bench_ollama.py

# Sweep context windows and measure tokens/sec + RAM footprint
~/ai-bench/bench_ollama.py --models qwen2.5:0.5b --ctx 1024,2048,4096

# Build tuned fast variant from Modelfile.qwen-fast
ollama create qwen-fast -f ~/ai-bench/Modelfile.qwen-fast
ollama ps
```
```dockerfile
FROM qwen2.5:0.5b
PARAMETER num_ctx 2048
PARAMETER num_thread 8
PARAMETER num_predict 256
PARAMETER temperature 0.2
SYSTEM "You are a concise, accurate Linux systems assistant."
```

### Line-by-Line: Tuning Levers That Control Speed & RAM
| Parameter | Effect on Latency & Memory |
|---|---|
| `num_ctx 2048` | Halves KV-cache RAM versus 4096 while keeping enough room for log triage and short RAG prompts. |
| `num_thread 8` | Matches physical CPU cores (avoid oversubscribing hyperthreads, which increases cache contention and slows tokens/sec). |
| `num_predict 256` | Caps maximum output tokens per call so runaway generations cannot stall batch pipelines. |

---

## Lesson 12 — Production Local AI Capstone Pipeline & 10-Point Audit

### Copy-Pasteable Commands
```bash
mkdir -p ~/ai-capstone && chmod 700 ~/ai-capstone
cp -r lesson-12-production-local-ai-capstone-pipeline/{pipeline.py,prod_audit.sh,incident.log,docs} ~/ai-capstone/
chmod +x ~/ai-capstone/pipeline.py ~/ai-capstone/prod_audit.sh

# Run end-to-end RAG + structured triage pipeline and 10-point security audit
cd ~/ai-capstone
python3 pipeline.py --log incident.log --docs docs/
./prod_audit.sh
```

### Line-by-Line: What `prod_audit.sh` Verifies Before Go-Live
| Audit Check | Exact Verification Mechanism |
|---|---|
| **1. Localhost Binding** | `ss -tln | grep ":11434"` must contain `127.0.0.1:11434` and NEVER `0.0.0.0:11434`. |
| **2. Required Models** | Confirms both tuned chat model (`qwen-fast`) and embedding model (`all-minilm`) exist in `ollama list`. |
| **3. API Health & RAM** | Queries `/api/tags` and `/api/ps` and verifies `free -m` shows `>= 1024 MiB` available headroom. |
| **5. Private Permissions** | `stat -c "%a"` enforces `700` on `~/ai-capstone` and `600` on generated incident briefs. |
| **7. Backup & Modelfile Export** | Exports `ollama show --modelfile qwen-fast` and packages `docs`, `pipeline.py`, and `prod_audit.sh` into a `chmod 600` tarball. |
| **9. Zero-Leak Check** | Confirms `pipeline.py` targets `http://127.0.0.1:11434` and contains zero cloud API endpoints (`api.openai`, `api.anthropic`, `api.x.ai`). |

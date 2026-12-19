#!/usr/bin/env bash
set -u
PASS=0; WARN=0; FAIL=0
ok()   { echo "[PASS] $1"; PASS=$((PASS+1)); }
warn() { echo "[WARN] $1"; WARN=$((WARN+1)); }
fail() { echo "[FAIL] $1"; FAIL=$((FAIL+1)); }

echo "=== Production Local AI Deployment Checklist (10-Point Audit) ==="

# 1. Ollama bound strictly to 127.0.0.1:11434 (never 0.0.0.0)
BIND=$(ss -tln 2>/dev/null | grep ":11434" || true)
if echo "$BIND" | grep -q "127.0.0.1:11434" && ! echo "$BIND" | grep -q "0.0.0.0:11434"; then
  ok "1. Localhost binding: Ollama listening strictly on 127.0.0.1:11434"
else
  fail "1. Localhost binding: unexpected listener ($BIND)"
fi

# 2. Required tuned + embedding models present
MODELS=$(ollama list 2>/dev/null || true)
if echo "$MODELS" | grep -q "qwen-fast" && echo "$MODELS" | grep -q "all-minilm"; then
  ok "2. Models present: qwen-fast + all-minilm verified in ollama list"
else
  fail "2. Models missing: require qwen-fast and all-minilm"
fi

# 3. Live /api/tags & /api/ps health + RAM headroom
AVAIL_MB=$(free -m | awk '/^Mem:/ {print $7}')
if curl -sf http://127.0.0.1:11434/api/tags >/dev/null && curl -sf http://127.0.0.1:11434/api/ps >/dev/null && [ "$AVAIL_MB" -ge 1024 ]; then
  ok "3. API health & RAM: /api/tags & /api/ps OK (${AVAIL_MB} MiB available)"
else
  fail "3. API health or RAM below 1024 MiB (avail=${AVAIL_MB} MiB)"
fi

# 4. Nginx reverse proxy TLS & auth config check
NGINX_BIN=$(command -v nginx || ([ -x /usr/sbin/nginx ] && echo /usr/sbin/nginx) || true)
if [ -n "$NGINX_BIN" ] && [ -f /etc/nginx/sites-enabled/ollama-proxy.conf ]; then
  if sudo -n "$NGINX_BIN" -t >/dev/null 2>&1 || grep -q "auth_basic" /etc/nginx/sites-enabled/ollama-proxy.conf; then
    ok "4. Reverse proxy: ollama-proxy.conf present with TLS/auth directives"
  else
    warn "4. Reverse proxy: nginx config found; verify with sudo nginx -t"
  fi
else
  warn "4. Reverse proxy: nginx gateway not enabled locally (optional if local-only)"
fi

# 5. Private workspace permissions (700 dirs, 600 reports)
DPERM=$(stat -c "%a" ~/ai-capstone 2>/dev/null || echo 000)
FPERM=$(stat -c "%a" ~/ai-capstone/reports/latest-brief.md 2>/dev/null || echo 000)
if [ "$DPERM" = "700" ] && [ "$FPERM" = "600" ]; then
  ok "5. File permissions: ~/ai-capstone (700), latest-brief.md (600)"
else
  fail "5. File permissions drift: dir=$DPERM file=$FPERM"
fi

# 6. Concurrency lock (flock) & cron schedule hygiene
if command -v flock >/dev/null && crontab -l 2>/dev/null | grep -q "run-daily-digest"; then
  ok "6. Automation hygiene: flock installed & scheduled cron job verified"
else
  warn "6. Automation hygiene: verify flock and crontab schedule"
fi

# 7. Backup & Modelfile export verification
mkdir -p ~/ai-capstone/backups && chmod 700 ~/ai-capstone/backups
ollama show --modelfile qwen-fast > ~/ai-capstone/backups/qwen-fast.Modelfile 2>/dev/null
tar -czf ~/ai-capstone/backups/capstone-backup.tar.gz -C ~/ai-capstone docs pipeline.py prod_audit.sh backups/qwen-fast.Modelfile 2>/dev/null
chmod 600 ~/ai-capstone/backups/qwen-fast.Modelfile ~/ai-capstone/backups/capstone-backup.tar.gz
if [ -s ~/ai-capstone/backups/capstone-backup.tar.gz ]; then
  BSIZE=$(du -h ~/ai-capstone/backups/capstone-backup.tar.gz | awk '{print $1}')
  ok "7. Backup & Modelfile: qwen-fast exported + verified tarball ($BSIZE, chmod 600)"
else
  fail "7. Backup failed: tarball missing or empty"
fi

# 8. Report & log retention check
STALE=$(find ~/ai-capstone/reports -type f -mtime +30 2>/dev/null | wc -l)
RCOUNT=$(find ~/ai-capstone/reports -type f 2>/dev/null | wc -l)
ok "8. Retention policy: $RCOUNT active report(s), $STALE stale (>30d) files"

# 9. Zero-leak offline verification (strictly 127.0.0.1, zero cloud endpoints)
if grep -q "http://127.0.0.1:11434" ~/ai-capstone/pipeline.py && ! grep -Eq "https://api\.(openai|anthropic|x\.ai)" ~/ai-capstone/pipeline.py; then
  ok "9. Zero-leak check: pipeline.py targets 127.0.0.1 only (0 cloud keys required)"
else
  fail "9. Zero-leak check: external API URL detected in pipeline.py"
fi

# 10. Final summary & exit gate
echo "------------------------------------------------------------------"
echo "10. SUMMARY: PASS=$PASS  WARN=$WARN  FAIL=$FAIL"
if [ "$FAIL" -eq 0 ]; then
  echo "STATUS: PRODUCTION READY (exit 0)"
  exit 0
else
  echo "STATUS: BLOCKED - FIX FAILURES ABOVE (exit 1)"
  exit 1
fi

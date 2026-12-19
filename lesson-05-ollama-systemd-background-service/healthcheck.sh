#!/usr/bin/env bash
set -euo pipefail
HOST="http://127.0.0.1:11434"
echo "=== Ollama Service Health Check ==="
pgrep -af "ollama serve" | head -n 1
ss -tulpn | grep 11434
curl -sf "$HOST/api/tags" > /dev/null && echo "API Status: HEALTHY"
echo "Active models:"
ollama ps

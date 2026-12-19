#!/usr/bin/env bash
# Lesson 1: query the local Ollama REST API and check the network binding.
set -euo pipefail
curl -s http://127.0.0.1:11434/api/generate \
  -d '{"model":"qwen2.5:0.5b","prompt":"Explain localhost in one short sentence.","stream":false}' \
  | jq -r .response
ss -tulpn | grep 11434
curl -s http://127.0.0.1:11434 && echo ""

#!/usr/bin/env bash
# Lesson 8: create a self-signed TLS certificate for the local lab (ollama.local).
# For a public domain, replace this with: sudo certbot --nginx -d ai.yourdomain.com
set -euo pipefail
sudo mkdir -p /etc/nginx/ssl
sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout /etc/nginx/ssl/ollama.key \
  -out /etc/nginx/ssl/ollama.crt \
  -subj "/CN=ollama.local" \
  -addext "subjectAltName=DNS:ollama.local,IP:127.0.0.1"
sudo chmod 600 /etc/nginx/ssl/ollama.key
openssl x509 -in /etc/nginx/ssl/ollama.crt -noout -subject -dates

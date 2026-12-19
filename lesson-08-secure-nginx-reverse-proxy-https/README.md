# Lesson 8: Secure Ollama Behind an Authenticated Nginx Reverse Proxy & HTTPS

**Ollama & Local AI Models Mastery Course** by **Emmanuel Corels** — Emmanuel Corels Academy ([www.emmanuelcorels.com](https://www.emmanuelcorels.com))

- 🎬 Watch the lesson: [https://youtu.be/Oe6INt6CrpA](https://youtu.be/Oe6INt6CrpA)
- 📚 Full course: [Ollama & Local AI Models Mastery Course](https://www.youtube.com/playlist?list=PLetjgWty7MmI)
- 📁 Resources folder: `lesson-08-secure-nginx-reverse-proxy-https/`
- ⬅️ Previous: [Lesson 7: Structured JSON Outputs & Tool Calling with Ollama on Linux](../lesson-07-structured-json-and-tool-calling/README.md)
- ➡️ Next: [Lesson 9: Automate Linux Operations with Local AI (Cron Jobs, Log Triage & Daily Health Digests)](../lesson-09-automate-linux-ops-cron-log-triage/README.md)


## Lesson Goal
Put Ollama behind an **Nginx reverse proxy** with **HTTPS** and **Bearer-token authentication**, rate limiting, and streaming support, then test the 401/200 behaviour and review a production hardening checklist.

## Prerequisites
- Lessons 1–7 completed; Ollama bound to `127.0.0.1:11434` (Lesson 5)
- `sudo` access, `nginx`, `openssl` (`sudo apt install nginx openssl`)

> 🔒 **Secrets:** this folder contains **no** real token, private key or certificate. Generate your own with the commands below. Never commit `ollama-token.conf`, `*.key` or `*.pem` files.

## Files in This Folder
| File | What it is |
|---|---|
| `ollama-proxy.conf` | The Nginx site config from the lesson (TLS on 8443, token check, rate limit, streaming) |
| `ollama-token.conf.template` | Template for `/etc/nginx/snippets/ollama-token.conf` with a placeholder token |
| `generate-self-signed-cert.sh` | Creates the self-signed lab certificate for `ollama.local` |
| `ollama-proxy-hardening.txt` | Production hardening checklist (UFW, loopback, Certbot, token hygiene) |
| `client_example.py` | Python client that reads the token from `OLLAMA_API_TOKEN` |

## Commands Used in the Lesson
```bash
ss -tulpn | grep 11434
sudo nginx -v && openssl version

# Generate the bearer token and store it root-only
OLLAMA_TOKEN=$(openssl rand -hex 24)
printf 'set $expected_auth "Bearer %s";\n' "$OLLAMA_TOKEN" | sudo tee /etc/nginx/snippets/ollama-token.conf >/dev/null
sudo chmod 600 /etc/nginx/snippets/ollama-token.conf && sudo chown root:root /etc/nginx/snippets/ollama-token.conf
sudo ls -l /etc/nginx/snippets/ollama-token.conf

# TLS certificate
./generate-self-signed-cert.sh

# Install the site config
sudo cp ollama-proxy.conf /etc/nginx/sites-available/ollama-proxy.conf
nl -ba /etc/nginx/sites-available/ollama-proxy.conf | sed -n '1,16p'
nl -ba /etc/nginx/sites-available/ollama-proxy.conf | sed -n '17,35p'
sudo rm -f /etc/nginx/sites-enabled/default
sudo ln -sf /etc/nginx/sites-available/ollama-proxy.conf /etc/nginx/sites-enabled/ollama-proxy.conf
sudo nginx -t
sudo nginx && sudo ss -tulpn | grep -E "11434|8443"

# Test 1: no auth -> 401
curl -sk -i https://127.0.0.1:8443/api/tags
# Test 2: wrong token -> 401
curl -sk -i -H "Authorization: Bearer wrong-token-123" https://127.0.0.1:8443/api/tags
# Test 3: valid token -> 200 OK
curl -sk -H "Authorization: Bearer $OLLAMA_TOKEN" https://127.0.0.1:8443/api/tags | python3 -m json.tool | head -n 20
# Test 4: live streaming over HTTPS
curl -sk -N -H "Authorization: Bearer $OLLAMA_TOKEN" https://127.0.0.1:8443/api/generate -d '{"model":"qwen2.5:0.5b","prompt":"In one short sentence, why put Ollama behind Nginx HTTPS?","stream":true,"options":{"num_predict":24}}'

sudo tail -n 6 /var/log/nginx/ollama-access.log
cat ollama-proxy-hardening.txt
cat client_example.py
```

## Practice Lab
1. Generate your own token and certificate, install `ollama-proxy.conf`, and pass `sudo nginx -t`.
2. Run the four tests. **Expected:** 401, 401, 200 with the model list, and streamed JSON lines.
3. Check `sudo ls -l /etc/nginx/snippets/ollama-token.conf` shows `-rw------- root root`.
4. Run the Python client: `export OLLAMA_API_TOKEN="$OLLAMA_TOKEN"; python3 client_example.py` (point `ollama.local` to 127.0.0.1 in `/etc/hosts`; self-signed certificates are not trusted by default, which is why the tests use `curl -k`).
5. Review `ollama-proxy-hardening.txt` and apply the UFW rules that fit your server.
6. **Challenge:** rotate the token, reload Nginx, and confirm the old token now returns 401.

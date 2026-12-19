# Lesson 5: Run Ollama as a Background Linux Service with systemd

**Ollama & Local AI Models Mastery Course** by **Emmanuel Corels** — Emmanuel Corels Academy ([www.emmanuelcorels.com](https://www.emmanuelcorels.com))

- 🎬 Watch the lesson: [https://youtu.be/_8NumWJDWh8](https://youtu.be/_8NumWJDWh8)
- 📚 Full course: [Ollama & Local AI Models Mastery Course](https://www.youtube.com/playlist?list=PLetjgWty7MmI)
- 📁 Resources folder: `lesson-05-ollama-systemd-background-service/`
- ⬅️ Previous: [Lesson 4: Chat with Your Own PDFs & Docs Locally on Linux (Local RAG with Ollama)](../lesson-04-local-rag-chat-with-pdfs-and-docs/README.md)
- ➡️ Next: [Lesson 6: Build a Python Local AI CLI Tool Using the Ollama REST API](../lesson-06-python-local-ai-cli-rest-api/README.md)


## Lesson Goal
Run Ollama as a reliable background **systemd** service, tune it with a drop-in `override.conf` (localhost binding, keep-alive, model limits), validate the unit, and build a small health-check script.

## Prerequisites
- Lessons 1–4 completed
- `sudo` access on a Linux system using systemd

## Files in This Folder
| File | What it is |
|---|---|
| `ollama.service` | The base systemd unit file inspected in the lesson |
| `override.conf` | The drop-in override written in the lesson |
| `healthcheck.sh` | The production health-check script built in the lesson |

## Commands Used in the Lesson
```bash
pgrep -af "ollama serve"
ss -tulpn | grep 11434

ls -la /etc/systemd/system/ollama.service
cat /etc/systemd/system/ollama.service

sudo mkdir -p /etc/systemd/system/ollama.service.d
# In the lesson the drop-in was written with a heredoc:
sudo tee /etc/systemd/system/ollama.service.d/override.conf > /dev/null <<'EOF'
[Service]
Environment="OLLAMA_HOST=127.0.0.1:11434"
Environment="OLLAMA_KEEP_ALIVE=10m"
Environment="OLLAMA_MODELS=/usr/share/ollama/.ollama/models"
Environment="OLLAMA_MAX_LOADED_MODELS=2"
Environment="OLLAMA_NUM_PARALLEL=2"
EOF
cat /etc/systemd/system/ollama.service.d/override.conf

sudo systemd-analyze verify /etc/systemd/system/ollama.service
echo "Exit code: $?"
ls -la /etc/systemd/system/ollama.service.d/

# Apply the drop-in
sudo systemctl daemon-reload
sudo systemctl restart ollama
systemctl status ollama --no-pager

curl -s http://127.0.0.1:11434/api/tags | python3 -m json.tool | head -n 14
ollama ps

sudo journalctl -u ollama -n 20 --no-pager

mkdir -p ~/ollama-service && cd ~/ollama-service
# healthcheck.sh from this folder contains exactly what was typed in the lesson
cp lesson-05-ollama-systemd-background-service/healthcheck.sh .
chmod +x healthcheck.sh && ./healthcheck.sh

ss -tulpn | grep 11434
ls -la /etc/systemd/system/ollama.service.d/override.conf healthcheck.sh
```

## Practice Lab
1. Inspect your `ollama.service` and create the drop-in directory.
2. Install `override.conf` from this folder, run `sudo systemd-analyze verify /etc/systemd/system/ollama.service`, then `sudo systemctl daemon-reload && sudo systemctl restart ollama`.
3. Confirm `systemctl is-enabled ollama` returns `enabled` and the API answers on `127.0.0.1:11434`.
4. Run `./healthcheck.sh` — **expected:** `API Status: HEALTHY` and the list of active models.
5. **Challenge:** change `OLLAMA_KEEP_ALIVE` to `30m`, reload, and use `systemctl show ollama -p Environment` to confirm the new value.

# Lesson 3: Run Open WebUI on Linux for a ChatGPT-Style Local AI Interface

**Ollama & Local AI Models Mastery Course** by **Emmanuel Corels** — Emmanuel Corels Academy ([www.emmanuelcorels.com](https://www.emmanuelcorels.com))

- 🎬 Watch the lesson: [https://youtu.be/ejo9JxMSCjw](https://youtu.be/ejo9JxMSCjw)
- 📚 Full course: [Ollama & Local AI Models Mastery Course](https://www.youtube.com/playlist?list=PLetjgWty7MmI)
- 📁 Resources folder: `lesson-03-open-webui-chatgpt-style-interface/`
- ⬅️ Previous: [Lesson 2: Build Custom AI Assistants with Ollama Modelfiles](../lesson-02-custom-ai-assistants-modelfiles/README.md)
- ➡️ Next: [Lesson 4: Chat with Your Own PDFs & Docs Locally on Linux (Local RAG with Ollama)](../lesson-04-local-rag-chat-with-pdfs-and-docs/README.md)


## Lesson Goal
Install **Open WebUI** in an isolated Python 3.11 virtual environment and connect it to your local Ollama server to get a private, ChatGPT-style browser interface on `127.0.0.1:8080`.

## Prerequisites
- Lessons 1–2 completed (Ollama running on `127.0.0.1:11434`)
- Python 3.11 and [`uv`](https://docs.astral.sh/uv/) (`curl -LsSf https://astral.sh/uv/install.sh | sh`)

## Files in This Folder
| File | What it is |
|---|---|
| `start-webui.sh` | The launcher script written in the lesson (binds Open WebUI to `127.0.0.1:8080`, stores data locally, disables telemetry) |

## Commands Used in the Lesson
```bash
# 1. Verify the Ollama backend
ollama list
curl -s http://127.0.0.1:11434/api/version && echo

# 2. Workspace and Python 3.11 virtual environment
mkdir -p ~/open-webui-lab && cd ~/open-webui-lab && pwd
uv venv --python 3.11 .venv
source .venv/bin/activate && python --version

# 3. Install Open WebUI
uv pip install open-webui | tail -n 10
which open-webui

# 4. Launcher script (copy start-webui.sh from this folder)
cp lesson-03-open-webui-chatgpt-style-interface/start-webui.sh ~/open-webui-lab/
chmod +x start-webui.sh && cat start-webui.sh

# 5. Launch and health check
mkdir -p ~/open-webui-lab/data
nohup ./start-webui.sh > ~/open-webui-lab/openwebui.log 2>&1 &
curl -s http://127.0.0.1:8080/health && echo
curl -s http://127.0.0.1:8080/api/version && echo

# 6. Open http://127.0.0.1:8080 in your browser, pick a model, and chat

# 7. Localhost binding, data and logs
ss -tlnp | grep -E "11434|8080"
ls -lh ~/open-webui-lab/data
tail -n 6 ~/open-webui-lab/openwebui.log
```

## Practice Lab
1. Set up `~/open-webui-lab` exactly as above and start Open WebUI.
2. In the browser, chat with `qwen2.5:0.5b`, then switch to `linux-mentor` from Lesson 2.
3. Run `ss -tlnp | grep -E "11434|8080"` and confirm both services listen on `127.0.0.1` only.
4. Inspect `~/open-webui-lab/data` to see where your chats are stored locally.
5. Stop it with `pkill -f "open-webui serve"` and restart it with `./start-webui.sh`.
6. **Note:** `WEBUI_AUTH="False"` is fine for a single-user localhost lab. If other people can reach the machine, enable authentication.

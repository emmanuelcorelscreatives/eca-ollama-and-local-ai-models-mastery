# Lesson 1: Run AI Locally on Linux with Ollama

**Ollama & Local AI Models Mastery Course** by **Emmanuel Corels** — Emmanuel Corels Academy ([www.emmanuelcorels.com](https://www.emmanuelcorels.com))

- 🎬 Watch the lesson: [https://youtu.be/SfmQ3zR62p0](https://youtu.be/SfmQ3zR62p0)
- 📚 Full course: [Ollama & Local AI Models Mastery Course](https://www.youtube.com/playlist?list=PLetjgWty7MmI)
- 📁 Resources folder: `lesson-01-run-ollama-locally-on-linux/`
- ➡️ Next: [Lesson 2: Build Custom AI Assistants with Ollama Modelfiles](../lesson-02-custom-ai-assistants-modelfiles/README.md)


## Lesson Goal
Install Ollama on Linux, load the lightweight `qwen2.5:0.5b` model, chat with it in the terminal, query it through its local REST API, and verify it only listens on `127.0.0.1:11434`.

## Prerequisites
- A Linux machine (Ubuntu/Debian or similar) with internet access for the install
- `curl`, `jq`, and basic terminal skills

## Files in This Folder
| File | What it is |
|---|---|
| `Modelfile` | The Lesson 1 Modelfile (Qwen 2.5 chat template and stop tokens), adapted to start `FROM qwen2.5:0.5b` |
| `api-test.sh` | Calls the local `/api/generate` endpoint and checks the port binding |

## Commands Used in the Lesson
```bash
# 1. Inspect your machine first (models live in RAM)
uname -sr && lscpu | grep "Model name" && free -h | head -n 2
ollama --version

# 2. Install Ollama
curl -fsSL https://ollama.com/install.sh | sh
which ollama && ollama --version

# 3. Start the local Ollama server (if it is not already running as a service)
nohup ollama serve >/tmp/ollama.log 2>&1 &

# 4. Get the model (students: pull it; the recorded lesson built it from a local GGUF with the Modelfile)
ollama pull qwen2.5:0.5b
# recorded lesson equivalent: ollama create qwen2.5:0.5b -f Modelfile
ollama list

# 5. Chat in the terminal
ollama run qwen2.5:0.5b "In two short sentences, why run AI models locally on Linux?"
ollama run qwen2.5:0.5b "Give me 3 essential Linux networking commands with one-line explanations."

# 6. Query the local REST API
curl -s http://127.0.0.1:11434/api/generate -d '{"model":"qwen2.5:0.5b","prompt":"Explain localhost in one short sentence.","stream":false}' | jq -r .response

# 7. Verify it is bound to localhost only
ss -tulpn | grep 11434
curl -s http://127.0.0.1:11434 && echo ""
ollama list
```

## Practice Lab
1. Run the system inspection commands and write down your CPU model and total RAM.
2. Install Ollama, pull `qwen2.5:0.5b`, and ask it one Linux question of your own.
3. Run `./api-test.sh` from this folder and confirm the API answers.
4. Check `ss -tulpn | grep 11434`. **Expected:** the listener shows `127.0.0.1:11434`, not `0.0.0.0:11434`.
5. **Challenge:** ask the model the same question twice and compare the answers. What parameter controls randomness? (You will tune it in Lesson 2.)

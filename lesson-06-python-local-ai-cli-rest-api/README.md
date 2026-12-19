# Lesson 6: Build a Python Local AI CLI Tool Using the Ollama REST API

**Ollama & Local AI Models Mastery Course** by **Emmanuel Corels** — Emmanuel Corels Academy ([www.emmanuelcorels.com](https://www.emmanuelcorels.com))

- 🎬 Watch the lesson: [https://youtu.be/K6eZVpfM2aE](https://youtu.be/K6eZVpfM2aE)
- 📚 Full course: [Ollama & Local AI Models Mastery Course](https://www.youtube.com/playlist?list=PLetjgWty7MmI)
- 📁 Resources folder: `lesson-06-python-local-ai-cli-rest-api/`
- ⬅️ Previous: [Lesson 5: Run Ollama as a Background Linux Service with systemd](../lesson-05-ollama-systemd-background-service/README.md)
- ➡️ Next: [Lesson 7: Structured JSON Outputs & Tool Calling with Ollama on Linux](../lesson-07-structured-json-and-tool-calling/README.md)


## Lesson Goal
Build `askai`, a zero-dependency Python command-line tool that talks to the Ollama REST API (`/api/chat`), streams responses token by token, supports `--model` and `--system`, and accepts piped input from stdin.

## Prerequisites
- Lessons 1–5 completed
- Python 3 (standard library only)

## Files in This Folder
| File | What it is |
|---|---|
| `askai` | The Python CLI built in the lesson |
| `sample.log` | Sample log used for the stdin piping demo |

## Commands Used in the Lesson
```bash
python3 --version && ollama list
mkdir -p ~/ai-cli && cd ~/ai-cli && pwd

# Quick raw API test with curl
curl -s http://127.0.0.1:11434/api/generate -d '{"model":"qwen2.5:0.5b","prompt":"What does HTTP status code 200 mean in one short sentence?","stream":false}' | head -c 360; echo

cp lesson-06-python-local-ai-cli-rest-api/{askai,sample.log} ~/ai-cli/
nl -ba askai | sed -n "1,24p"
nl -ba askai | sed -n "25,48p"
chmod +x ~/ai-cli/askai

mkdir -p ~/.local/bin && ln -sf ~/ai-cli/askai ~/.local/bin/askai
export PATH="$HOME/.local/bin:$PATH"
which askai && askai --help

askai "Explain chmod 755 in two short sentences."
askai --model linux-mentor "How do I view the last 20 lines of a log file?"
askai --system "Answer in one short sentence." "What does grep -i do?"
cat sample.log
cat sample.log | askai "Summarize the errors in this log in three short bullet points."
grep ERROR sample.log | askai "Summarize these errors in one short sentence."

ls -la ~/ai-cli/askai ~/.local/bin/askai
wc -l ~/ai-cli/askai
```

## Practice Lab
1. Copy `askai` and `sample.log` into `~/ai-cli`, make it executable, and link it into `~/.local/bin`.
2. Run `askai --help` and try all three modes: plain prompt, `--model`, `--system`.
3. Pipe `sample.log` into `askai` and compare the summary with `grep ERROR sample.log`.
4. Stop Ollama temporarily and run `askai "hi"` — **expected:** a clean `Error: cannot reach Ollama (...)` message and exit code 1.
5. **Challenge:** add a `--no-stream` option that sets `"stream": false` and prints the full reply at once.

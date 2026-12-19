# Lesson 7: Structured JSON Outputs & Tool Calling with Ollama on Linux

**Ollama & Local AI Models Mastery Course** by **Emmanuel Corels** — Emmanuel Corels Academy ([www.emmanuelcorels.com](https://www.emmanuelcorels.com))

- 🎬 Watch the lesson: [https://youtu.be/Bam5V1Poyts](https://youtu.be/Bam5V1Poyts)
- 📚 Full course: [Ollama & Local AI Models Mastery Course](https://www.youtube.com/playlist?list=PLetjgWty7MmI)
- 📁 Resources folder: `lesson-07-structured-json-and-tool-calling/`
- ⬅️ Previous: [Lesson 6: Build a Python Local AI CLI Tool Using the Ollama REST API](../lesson-06-python-local-ai-cli-rest-api/README.md)
- ➡️ Next: [Lesson 8: Secure Ollama Behind an Authenticated Nginx Reverse Proxy & HTTPS](../lesson-08-secure-nginx-reverse-proxy-https/README.md)


## Lesson Goal
Make local models return **structured JSON** that matches a schema, validate it in Python, and build a **tool-calling** Linux agent that lets the model request safe, read-only tools (`check_disk_usage`, `check_ollama_health`, `count_log_errors`) and then answers with the real results.

## Prerequisites
- Lessons 1–6 completed
- Python 3 (standard library only)

## Files in This Folder
| File | What it is |
|---|---|
| `request_schema.json` | Raw `/api/chat` request with a JSON `format` schema |
| `extract_incident.py` | Turns one Linux log line into validated incident JSON |
| `linux_agent.py` | Tool-calling agent with three allow-listed read-only tools |
| `sample.log` | Sample multi-service log for the agent demo |

## Commands Used in the Lesson
```bash
python3 --version && ollama list
mkdir -p ~/ai-tools && cd ~/ai-tools && pwd
cp lesson-07-structured-json-and-tool-calling/{extract_incident.py,linux_agent.py,request_schema.json,sample.log} ~/ai-tools/
cat sample.log
cat request_schema.json
curl -s http://127.0.0.1:11434/api/chat -d @request_schema.json | python3 -c "import sys,json; print(json.load(sys.stdin)[\"message\"][\"content\"])" | python3 -m json.tool

nl -ba extract_incident.py | sed -n '1,27p'
nl -ba extract_incident.py | sed -n '28,58p'
nl -ba extract_incident.py | sed -n '59,76p'
chmod +x extract_incident.py
./extract_incident.py "Dec 19 08:14:22 prod-web nginx[2419]: [error] upstream timed out while connecting to 127.0.0.1:8080"
./extract_incident.py "Dec 19 09:02:11 db-node postgres[1104]: [CRITICAL] disk space exhausted on /var/lib/postgresql, writes halted"

nl -ba linux_agent.py | sed -n '1,26p'
nl -ba linux_agent.py | sed -n '27,52p'
nl -ba linux_agent.py | sed -n '53,79p'
nl -ba linux_agent.py | sed -n '80,104p'
nl -ba linux_agent.py | sed -n '105,132p'
nl -ba linux_agent.py | sed -n '133,157p'
chmod +x linux_agent.py
./linux_agent.py "Check disk space on this Linux server."
./linux_agent.py "Check the local Ollama server health."
./linux_agent.py "Count the errors in the log file path sample.log."

ls -la ~/ai-tools
wc -l extract_incident.py linux_agent.py
```

## Practice Lab
1. Copy this folder's files into `~/ai-tools` (the agent only reads log files inside `~/ai-tools`).
2. Send `request_schema.json` with `curl` and confirm the reply is valid JSON with the four required fields.
3. Run both `extract_incident.py` examples and check `severity` is one of `INFO`, `WARNING`, `ERROR`, `CRITICAL`.
4. Run the three `linux_agent.py` questions and watch the `[Tool Call]`, `[Tool Result]` and `[Answer]` lines.
5. Ask the agent to count errors in `/etc/passwd` — **expected:** the path guard only allows filenames inside `~/ai-tools`.
6. **Challenge:** add a fourth read-only tool, e.g. `check_memory_usage`, using `free -m`.

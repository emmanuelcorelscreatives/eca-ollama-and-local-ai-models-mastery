# Lesson 2: Build Custom AI Assistants with Ollama Modelfiles

**Ollama & Local AI Models Mastery Course** by **Emmanuel Corels** — Emmanuel Corels Academy ([www.emmanuelcorels.com](https://www.emmanuelcorels.com))

- 🎬 Watch the lesson: [https://youtu.be/uK5bRdo3he0](https://youtu.be/uK5bRdo3he0)
- 📚 Full course: [Ollama & Local AI Models Mastery Course](https://www.youtube.com/playlist?list=PLetjgWty7MmI)
- 📁 Resources folder: `lesson-02-custom-ai-assistants-modelfiles/`
- ⬅️ Previous: [Lesson 1: Run AI Locally on Linux with Ollama](../lesson-01-run-ollama-locally-on-linux/README.md)
- ➡️ Next: [Lesson 3: Run Open WebUI on Linux for a ChatGPT-Style Local AI Interface](../lesson-03-open-webui-chatgpt-style-interface/README.md)


## Lesson Goal
Turn a base model into a custom assistant, **Linux Mentor**, using an Ollama `Modelfile` with a system prompt and tuned parameters.

## Prerequisites
- Lesson 1 completed (Ollama installed, `qwen2.5:0.5b` available)

## Files in This Folder
| File | What it is |
|---|---|
| `Modelfile` | The exact `linux-mentor` Modelfile written in the lesson |

## Commands Used in the Lesson
```bash
ollama list
mkdir -p ~/custom-ai && cd ~/custom-ai && pwd
ollama show qwen2.5:0.5b --modelfile | head -n 15

cat > Modelfile <<'EOF'
FROM qwen2.5:0.5b

PARAMETER temperature 0.2
PARAMETER num_ctx 4096

SYSTEM """
You are Linux Mentor for Emmanuel Corels Academy.
Answer every question with one exact Linux command followed by one short plain-English explanation.
Never invent flags or unsafe commands.
"""
EOF
cat Modelfile

ollama create linux-mentor -f Modelfile
ollama list

ollama run linux-mentor "How do I check free disk space on Linux?"
ollama run linux-mentor "How do I see which process is listening on port 80?"

ollama show linux-mentor --system
ollama show linux-mentor --parameters
ls -la ~/custom-ai/Modelfile
```

## Practice Lab
1. Copy this folder's `Modelfile` into `~/custom-ai/` and run `ollama create linux-mentor -f Modelfile`.
2. Ask Linux Mentor three Linux questions and check that each answer starts with one exact command.
3. Run `ollama show linux-mentor --parameters` and confirm `temperature 0.2` and `num_ctx 4096`.
4. **Challenge:** create a second assistant, e.g. `bash-tutor`, that always explains a command flag by flag. Change only the `SYSTEM` block.
5. Remove a custom model when finished experimenting: `ollama rm bash-tutor`.

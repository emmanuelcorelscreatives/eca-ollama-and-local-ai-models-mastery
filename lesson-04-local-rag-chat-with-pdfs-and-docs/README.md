# Lesson 4: Chat with Your Own PDFs & Docs Locally on Linux (Local RAG with Ollama)

**Ollama & Local AI Models Mastery Course** by **Emmanuel Corels** — Emmanuel Corels Academy ([www.emmanuelcorels.com](https://www.emmanuelcorels.com))

- 🎬 Watch the lesson: [https://youtu.be/q6G99AjPj2w](https://youtu.be/q6G99AjPj2w)
- 📚 Full course: [Ollama & Local AI Models Mastery Course](https://www.youtube.com/playlist?list=PLetjgWty7MmI)
- 📁 Resources folder: `lesson-04-local-rag-chat-with-pdfs-and-docs/`
- ⬅️ Previous: [Lesson 3: Run Open WebUI on Linux for a ChatGPT-Style Local AI Interface](../lesson-03-open-webui-chatgpt-style-interface/README.md)
- ➡️ Next: [Lesson 5: Run Ollama as a Background Linux Service with systemd](../lesson-05-ollama-systemd-background-service/README.md)


## Lesson Goal
Build a small **local RAG** (Retrieval-Augmented Generation) tool in Python that reads your own PDFs, text and Markdown files, indexes them with a local embedding model, retrieves the best-matching chunks with cosine similarity, and answers with a citation — or refuses when the answer is not in your documents.

## Prerequisites
- Lessons 1–3 completed
- Python 3 with `numpy` (`pip install numpy` or `sudo apt install python3-numpy`)
- `poppler-utils` for `pdftotext` and `pdfinfo` (`sudo apt install poppler-utils`)
- The local embedding model: `ollama pull all-minilm`

## Files in This Folder
| File | What it is |
|---|---|
| `rag.py` | The local RAG tool (`chunks`, `build`, `search`, `ask`) |
| `show_index.py` | Prints embedding model, chunk count and a sample vector from `index.json` |
| `Modelfile.embed` | How the embedding model was created in the lesson from a local GGUF |
| `docs/lab-policy.pdf` | Sample Emmanuel Corels Academy lab policy (PDF) |
| `docs/onboarding-notes.txt` | Sample onboarding notes |
| `docs/server-runbook.md` | Sample server runbook |

## Commands Used in the Lesson
```bash
mkdir -p ~/rag-lab && cp -r lesson-04-local-rag-chat-with-pdfs-and-docs/{rag.py,show_index.py,docs} ~/rag-lab/
cd ~/rag-lab
ls -lh docs

ollama list
curl -s http://127.0.0.1:11434/api/tags | python3 -m json.tool | head -n 12

pdfinfo docs/lab-policy.pdf
pdftotext docs/lab-policy.pdf -
cat docs/onboarding-notes.txt
cat docs/server-runbook.md

sed -n "6,10p" rag.py
sed -n "21,30p" rag.py
sed -n "49,58p" rag.py
python3 rag.py chunks

sed -n "69,78p" rag.py
python3 rag.py build
ls -lh index.json
python3 show_index.py

sed -n "80,88p" rag.py
python3 rag.py search "When do the nightly backups start?"

# Hook shown at the start of the lesson (run it after build)
python3 rag.py ask "What is the lab Wi-Fi password?"

sed -n "97,103p" rag.py
python3 rag.py ask "Where are the office hours held?"
python3 rag.py ask "What is the capital of France?"

ls -lh
ls -lh docs
```

## Practice Lab
1. Copy the files into `~/rag-lab`, run `python3 rag.py chunks` and see how the documents are split.
2. Run `python3 rag.py build` and inspect `index.json` with `python3 show_index.py`.
3. Ask `python3 rag.py ask "When do the nightly backups start?"` — **expected:** an answer citing `server-runbook.md`.
4. Ask `python3 rag.py ask "What is the capital of France?"` — **expected:** the model says it could not find that in your documents.
5. **Challenge:** add your own `.md` or `.pdf` file to `docs/`, rebuild the index, and ask a question only that file can answer.

#!/usr/bin/env python3
"""Local RAG demo for Emmanuel Corels Academy: chat with private PDFs and docs using Ollama."""
import json, os, re, subprocess, sys, textwrap, urllib.request
import numpy as np

OLLAMA = "http://127.0.0.1:11434"
EMBED_MODEL = "all-minilm"
CHAT_MODEL = "qwen2.5:0.5b"
DOCS = "docs"
INDEX = "index.json"

def post(path, payload):
    req = urllib.request.Request(OLLAMA + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=1800) as r:
        return json.load(r)

def embed(texts):
    return np.array(post("/api/embed", {"model": EMBED_MODEL, "input": texts})["embeddings"])

def load_documents():
    docs = {}
    for name in sorted(os.listdir(DOCS)):
        path = os.path.join(DOCS, name)
        if name.endswith(".pdf"):
            # pdftotext (poppler-utils) extracts the text layer of the PDF
            docs[name] = subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True).stdout
        elif name.endswith((".md", ".txt")):
            docs[name] = open(path, encoding="utf-8").read()
    return docs

HEADING = re.compile(r"^(\d+\.\s+\S.*|#{1,6}\s+\S.*)$")

def split_sections(text):
    """Split on blank lines, and also before numbered headings (1. ...) or Markdown headings (## ...)."""
    sections, current = [], []
    for line in text.replace("\f", "\n").splitlines():
        if not line.strip():
            if current:
                sections.append(" ".join(current)); current = []
            continue
        if HEADING.match(line.strip()) and current:
            sections.append(" ".join(current)); current = []
        current.append(line.strip())
    if current:
        sections.append(" ".join(current))
    return [re.sub(r"\s+", " ", s).strip() for s in sections]

def chunk_documents(docs):
    chunks = []
    for name, text in docs.items():
        n = 0
        for p in split_sections(text):
            if len(p.split()) < 8:      # skip titles and bare headings
                continue
            n += 1
            chunks.append({"id": len(chunks) + 1, "source": name, "part": n, "text": p})
    return chunks

def show_chunks():
    docs = load_documents()
    chunks = chunk_documents(docs)
    print("Chunking: split each document into sections (paragraphs and headings).")
    print(f"{len(docs)} documents split into {len(chunks)} chunks:")
    for c in chunks:
        print(f"[{c['id']:2d}] {c['source']} | part {c['part']} | {len(c['text'].split())} words")
        print(textwrap.fill(c["text"], width=112, initial_indent=" " * 5, subsequent_indent=" " * 5))

def build():
    docs = load_documents()
    chunks = chunk_documents(docs)
    vectors = embed([c["text"] for c in chunks])
    for c, v in zip(chunks, vectors):
        c["embedding"] = [round(float(x), 6) for x in v]
    json.dump({"embed_model": EMBED_MODEL, "chunks": chunks}, open(INDEX, "w"), indent=1)
    print(f"Indexed {len(chunks)} chunks from {len(docs)} documents.")
    print(f"Embedding model: {EMBED_MODEL}, vector size: {vectors.shape[1]} numbers per chunk.")
    print(f"Saved the local index to {INDEX}.")

def cosine(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

def retrieve(question, k=3):
    index = json.load(open(INDEX))
    q = embed([question])[0]
    scored = [(cosine(q, np.array(c["embedding"])), c) for c in index["chunks"]]
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:k]

def show(question, k=3):
    print(f"Question: {question}")
    print("Top matching chunks by cosine similarity:")
    for rank, (score, c) in enumerate(retrieve(question, k), 1):
        print(f"  {rank}. score {score:.3f}  [{c['source']} | part {c['part']}]")
        print(textwrap.fill(c["text"], width=112, initial_indent=" " * 5, subsequent_indent=" " * 5))

def ask(question, k=3):
    top = retrieve(question, k)
    context = "\n\n".join(f"[Source: {c['source']}]\n{c['text']}" for _, c in top)
    system = ("You answer questions using only the context below. "
              "If the answer is not in the context, say: I could not find that in your documents. "
              "Answer in one short sentence and end with the source file in square brackets.\n\n"
              f"Context:\n{context}")
    resp = post("/api/chat", {"model": CHAT_MODEL, "stream": False,
                             "options": {"temperature": 0},
                             "messages": [{"role": "system", "content": system},
                                          {"role": "user", "content": question}]})
    print(f"Question: {question}")
    print("Retrieved sources: " + ", ".join(f"{c['source']} (score {s:.3f})" for s, c in top))
    answer = resp["message"]["content"].strip()
    print("Answer: " + answer)
    if "could not find" in answer.lower():
        print("Citation: none (the answer is not in your documents)")
    else:
        print("Citation: " + top[0][1]["source"] + " (best matching chunk)")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "chunks":
        show_chunks()
    elif cmd == "build":
        build()
    elif cmd == "search":
        show(sys.argv[2])
    elif cmd == "ask":
        ask(sys.argv[2])
    else:
        print("Usage: python3 rag.py chunks | build | search \"question\" | ask \"question\"")

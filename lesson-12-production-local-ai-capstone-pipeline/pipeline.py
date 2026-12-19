#!/usr/bin/env python3
"""End-to-End Private Local AI Pipeline (Capstone - Pure Python Stdlib)."""
import argparse, json, math, os, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

OLLAMA_URL = "http://127.0.0.1:11434"
EMBED_MODEL = "all-minilm:latest"
CHAT_MODEL = "qwen-fast:latest"

SCHEMA = {
    "type": "object",
    "properties": {
        "severity": {"type": "string", "enum": ["P1", "P2", "P3"]},
        "root_cause": {"type": "string"},
        "matched_runbook": {"type": "string"},
        "remediation_steps": {"type": "array", "items": {"type": "string"}},
        "requires_human_approval": {"type": "boolean"},
    },
    "required": [
        "severity", "root_cause", "matched_runbook",
        "remediation_steps", "requires_human_approval",
    ],
}

def post_json(endpoint: str, payload: dict) -> dict:
    req = urllib.request.Request(
        f"{OLLAMA_URL}{endpoint}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))

def embed_texts(texts: list[str]) -> list[list[float]]:
    data = post_json("/api/embed", {"model": EMBED_MODEL, "input": texts})
    return data["embeddings"]

def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0

def load_runbook_chunks(docs_dir: Path) -> list[dict]:
    chunks = []
    for path in sorted(docs_dir.glob("*.md")):
        raw = path.read_text(encoding="utf-8").strip()
        for part in raw.split("\n## "):
            text = part if part.startswith("#") else "## " + part
            chunks.append({"source": path.name, "text": text.strip()})
    return chunks

def write_secure(path: Path, content: str) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(content)

def main() -> int:
    ap = argparse.ArgumentParser(description="Private Local AI Incident Pipeline")
    ap.add_argument("--docs", default=str(Path.home() / "ai-capstone/docs"))
    ap.add_argument("--log", default=str(Path.home() / "ai-capstone/incident.log"))
    ap.add_argument("--out", default=str(Path.home() / "ai-capstone/reports"))
    ap.add_argument("--top-k", type=int, default=3)
    args = ap.parse_args()

    t0 = time.perf_counter()
    docs_dir, log_path, out_dir = Path(args.docs), Path(args.log), Path(args.out)
    out_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(out_dir, 0o700)

    # Stage 1: Ingest & Embed local SOP runbooks
    chunks = load_runbook_chunks(docs_dir)
    chunk_vecs = embed_texts([c["text"] for c in chunks])
    print(f"[Stage 1] Embedded {len(chunks)} runbook chunks via {EMBED_MODEL}")

    # Stage 2: Embed incident log & retrieve top-K matches
    incident_text = log_path.read_text(encoding="utf-8").strip()
    query_vec = embed_texts([incident_text])[0]
    scored = sorted(
        [(cosine(query_vec, v), c) for v, c in zip(chunk_vecs, chunks)],
        key=lambda x: x[0], reverse=True,
    )[: args.top_k]
    print("[Stage 2] Top retrieved runbook sections:")
    for rank, (score, c) in enumerate(scored, 1):
        title = c["text"].splitlines()[0].lstrip("# ")
        print(f"   #{rank}  score={score:.3f}  [{c['source']}] {title}")

    # Stage 3: Structured JSON Analysis via tuned local qwen-fast
    context = "\n\n".join(f"[{c['source']}]\n{c['text']}" for _, c in scored)
    prompt = (
        "Analyze this Linux production incident using ONLY the retrieved runbooks.\n"
        f"--- RETRIEVED RUNBOOKS ---\n{context}\n\n"
        f"--- INCIDENT LOG ---\n{incident_text}\n"
    )
    resp = post_json("/api/chat", {
        "model": CHAT_MODEL,
        "stream": False,
        "format": SCHEMA,
        "options": {"temperature": 0.1, "num_ctx": 2048},
        "messages": [
            {"role": "system", "content": "You are a senior SRE. Return strict JSON matching the schema."},
            {"role": "user", "content": prompt},
        ],
    })
    analysis = json.loads(resp["message"]["content"])
    eval_n = resp.get("eval_count", 0)
    eval_ns = resp.get("eval_duration", 1)
    tok_s = eval_n / (eval_ns / 1e9) if eval_ns else 0.0
    total_s = time.perf_counter() - t0
    print(f"[Stage 3] Structured JSON via {CHAT_MODEL}: severity={analysis['severity']}  ({eval_n} tok @ {tok_s:.1f} tok/s, {total_s:.2f}s total)")

    # Stage 4: Write chmod 600 Markdown brief & JSON audit trail
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    steps_md = "\n".join(f"{i}. {s}" for i, s in enumerate(analysis["remediation_steps"], 1))
    brief = (
        f"# Private Local AI Incident Brief\n"
        f"- **Generated (UTC):** {ts}\n"
        f"- **Severity:** {analysis['severity']} | **Human Approval Required:** {analysis['requires_human_approval']}\n"
        f"- **Matched Runbook:** {analysis['matched_runbook']}\n"
        f"- **Telemetry:** {eval_n} tokens @ {tok_s:.1f} tok/s ({total_s:.2f}s end-to-end)\n\n"
        f"## Root Cause\n{analysis['root_cause']}\n\n"
        f"## Recommended Remediation Steps (Human Review)\n{steps_md}\n"
    )
    brief_path = out_dir / "latest-brief.md"
    audit_path = out_dir / "latest-audit.json"
    write_secure(brief_path, brief)
    write_secure(audit_path, json.dumps({
        "timestamp_utc": ts,
        "models": {"embed": EMBED_MODEL, "chat": CHAT_MODEL},
        "retrieved": [{"source": c["source"], "score": round(s, 4)} for s, c in scored],
        "analysis": analysis,
        "telemetry": {"eval_count": eval_n, "tok_per_sec": round(tok_s, 2), "total_sec": round(total_s, 2)},
    }, indent=2) + "\n")
    print(f"[Stage 4] Saved chmod 600 brief -> {str(brief_path).replace(str(Path.home()), "~")}")
    return 2 if analysis["severity"] in ("P1", "P2") else 0

if __name__ == "__main__":
    sys.exit(main())

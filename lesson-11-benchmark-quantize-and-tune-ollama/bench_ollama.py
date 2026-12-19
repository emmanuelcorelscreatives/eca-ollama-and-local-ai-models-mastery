#!/usr/bin/env python3
"""Zero-dependency Ollama benchmark tool (telemetry + live memory)."""
import argparse, csv, json, os, sys, urllib.request

OLLAMA_URL = "http://127.0.0.1:11434"
DEFAULT_PROMPT = (
    "Explain in 4 concise bullet points how Linux virtual memory, "
    "page cache, and swap affect local LLM inference speed."
)


def api_post(path, payload, timeout=180):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA_URL}{path}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_loaded_mem_mb(model_name):
    with urllib.request.urlopen(f"{OLLAMA_URL}/api/ps", timeout=15) as r:
        models = json.loads(r.read().decode("utf-8")).get("models", [])
    for m in models:
        name = m.get("name", "")
        if name == model_name or name.startswith(model_name + ":"):
            return round(m.get("size", 0) / (1024 * 1024), 1), m.get("context_length", 0)
    if models:
        return round(models[0].get("size", 0) / (1024 * 1024), 1), models[0].get("context_length", 0)
    return 0.0, 0


def run_one(model, num_ctx, num_thread, num_predict, prompt, use_defaults=False):
    opts = {"num_predict": num_predict}
    if not use_defaults:
        opts.update({"num_ctx": num_ctx, "num_thread": num_thread, "temperature": 0.2})
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "keep_alive": "5m",
        "options": opts,
    }
    res = api_post("/api/generate", payload)
    load_ms = res.get("load_duration", 0) / 1e6
    p_cnt = res.get("prompt_eval_count", 0)
    p_dur = res.get("prompt_eval_duration", 1) / 1e9
    e_cnt = res.get("eval_count", 0)
    e_dur = res.get("eval_duration", 1) / 1e9
    tot_s = res.get("total_duration", 0) / 1e9
    mem_mb, live_ctx = get_loaded_mem_mb(model)
    return {
        "model": model,
        "num_ctx": live_ctx if use_defaults else num_ctx,
        "num_thread": "def" if use_defaults else num_thread,
        "eval_tokens": e_cnt,
        "load_ms": round(load_ms, 1),
        "prompt_tok_s": round(p_cnt / p_dur, 1) if p_dur > 0 else 0.0,
        "gen_tok_s": round(e_cnt / e_dur, 1) if e_dur > 0 else 0.0,
        "total_s": round(tot_s, 2),
        "mem_mb": mem_mb,
    }


def main():
    ap = argparse.ArgumentParser(description="Benchmark Ollama models.")
    ap.add_argument("--models", default="qwen2.5:0.5b")
    ap.add_argument("--ctx", default="2048")
    ap.add_argument("--threads", default="8")
    ap.add_argument("--predict", type=int, default=100)
    ap.add_argument("--use-defaults", action="store_true")
    ap.add_argument("--csv", default="")
    ap.add_argument("--json", dest="json_out", default="")
    args = ap.parse_args()

    models = [m.strip() for m in args.models.split(",") if m.strip()]
    ctxs = [0] if args.use_defaults else [int(x) for x in args.ctx.split(",") if x.strip()]
    thrs = [0] if args.use_defaults else [int(x) for x in args.threads.split(",") if x.strip()]

    hdr = f"{'MODEL':<14} {'CTX':>5} {'THR':>3} {'LOAD_ms':>8} {'P_TOK/S':>8} {'G_TOK/S':>8} {'TOT_s':>6} {'MEM_MB':>7}"
    print(hdr)
    print("-" * len(hdr))

    rows = []
    for idx, model in enumerate(models):
        for ctx in ctxs:
            for thr in thrs:
                row = run_one(model, ctx, thr, args.predict, DEFAULT_PROMPT, args.use_defaults)
                rows.append(row)
                print(
                    f"{row['model']:<14} {row['num_ctx']:>5} {str(row['num_thread']):>3} "
                    f"{row['load_ms']:>8.1f} {row['prompt_tok_s']:>8.1f} "
                    f"{row['gen_tok_s']:>8.1f} {row['total_s']:>6.2f} {row['mem_mb']:>7.1f}",
                    flush=True,
                )
        if idx < len(models) - 1:
            api_post("/api/generate", {"model": model, "keep_alive": 0})

    if args.csv:
        path = os.path.expanduser(args.csv)
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"Saved CSV: {path}")

    if args.json_out:
        path = os.path.expanduser(args.json_out)
        with open(path, "w") as f:
            json.dump(rows, f, indent=2)
        print(f"Saved JSON: {path}")


if __name__ == "__main__":
    sys.exit(main())

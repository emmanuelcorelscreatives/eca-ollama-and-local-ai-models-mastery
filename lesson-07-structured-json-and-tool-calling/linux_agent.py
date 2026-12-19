#!/usr/bin/env python3
"""Zero-dependency local Linux AI tool-calling agent powered by Ollama."""
import json
import os
import shutil
import sys
import urllib.error
import urllib.request

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen2.5:0.5b"
SAFE_LOG_DIR = os.path.realpath(os.path.expanduser("~/ai-tools"))


def check_disk_usage() -> dict:
    usage = shutil.disk_usage("/")
    gb = 1024 ** 3
    return {
        "mount": "/",
        "total_gb": round(usage.total / gb, 1),
        "used_gb": round(usage.used / gb, 1),
        "free_gb": round(usage.free / gb, 1),
    }


def check_ollama_health() -> dict:
    with urllib.request.urlopen("http://127.0.0.1:11434/api/version", timeout=5) as r:
        ver = json.loads(r.read().decode("utf-8"))
    with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=5) as r:
        tags = json.loads(r.read().decode("utf-8"))
    return {
        "status": "healthy",
        "version": ver.get("version", "unknown"),
        "models": [m["name"] for m in tags.get("models", [])],
    }


def count_log_errors(path: str = "sample.log") -> dict:
    filename = os.path.basename(path)
    target = os.path.realpath(os.path.join(SAFE_LOG_DIR, filename))
    if not target.startswith(SAFE_LOG_DIR + os.sep) or not os.path.isfile(target):
        return {"error": f"Log file not found in ~/ai-tools: {filename}"}
    errors = 0
    critical = 0
    with open(target, "r", encoding="utf-8") as fh:
        for line in fh:
            if "ERROR" in line:
                errors += 1
            if "CRITICAL" in line:
                critical += 1
    return {"file": filename, "error_lines": errors, "critical_lines": critical}


TOOL_MAP = {
    "check_disk_usage": check_disk_usage,
    "check_ollama_health": check_ollama_health,
    "count_log_errors": count_log_errors,
}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "check_disk_usage",
            "description": "Return total, used, and free gigabytes on /.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_ollama_health",
            "description": "Check local Ollama health, version, and models.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "count_log_errors",
            "description": "Count ERROR and CRITICAL lines in a log file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Log filename such as sample.log",
                    }
                },
                "required": ["path"],
            },
        },
    },
]


def call_ollama(messages: list, tools=None) -> dict:
    payload = {
        "model": MODEL,
        "stream": False,
        "options": {"temperature": 0, "num_predict": 140},
        "messages": messages,
    }
    if tools:
        payload["tools"] = tools
    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))["message"]


def run_agent(question: str) -> None:
    messages = [
        {
            "role": "system",
            "content": (
                "You are a concise Linux ops assistant. Call the matching "
                "tool, then answer in 1-2 plain sentences using exact numbers."
            ),
        },
        {"role": "user", "content": question},
    ]
    reply = call_ollama(messages, tools=TOOLS)
    tool_calls = reply.get("tool_calls") or []
    if not tool_calls:
        print("Answer:", reply.get("content", "").strip())
        return

    messages.append(reply)
    for tc in tool_calls:
        fn_name = tc["function"]["name"]
        fn_args = tc["function"].get("arguments") or {}
        print(f"[Tool Call]   {fn_name}({json.dumps(fn_args)})")
        fn = TOOL_MAP.get(fn_name)
        result = fn(**fn_args) if fn else {"error": f"Blocked tool: {fn_name}"}
        print(f"[Tool Result] {json.dumps(result)}")
        messages.append(
            {"role": "tool", "tool_name": fn_name, "content": json.dumps(result)}
        )

    final = call_ollama(messages)
    print(f"[Answer]      {final.get('content', '').strip()}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: ./linux_agent.py '<question>'", file=sys.stderr)
        sys.exit(1)
    try:
        run_agent(" ".join(sys.argv[1:]))
    except (urllib.error.URLError, json.JSONDecodeError, TypeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

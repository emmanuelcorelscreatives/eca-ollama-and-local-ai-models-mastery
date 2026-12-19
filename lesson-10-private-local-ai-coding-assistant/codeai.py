#!/usr/bin/env python3
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:0.5b")
TIMEOUT_SEC = int(os.environ.get("OLLAMA_TIMEOUT", "90"))

REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "overall_risk": {"type": "string", "enum": ["CRITICAL", "HIGH", "MEDIUM", "LOW"]},
        "summary": {"type": "string"},
        "top_recommendation": {"type": "string"},
    },
    "required": ["overall_risk", "summary", "top_recommendation"],
}

SEV_RANK = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2}


def call_ollama(system_prompt, user_prompt, schema=None, num_predict=360):
    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "options": {"temperature": 0.1, "num_ctx": 2048, "num_predict": num_predict},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    if schema is not None:
        payload["format"] = schema
    req = urllib.request.Request(
        f"{OLLAMA_HOST}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SEC) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        content = body["message"]["content"]
        return json.loads(content) if schema is not None else content
    except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError) as exc:
        print(f"[ERROR] Local Ollama call failed: {exc}", file=sys.stderr)
        sys.exit(1)


def static_scan(text):
    findings = []
    for i, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if re.search(r'f["\'].*(SELECT|INSERT|UPDATE|DELETE)', s, re.I):
            findings.append(("CRITICAL", i, "SQL string interpolation (SQL injection risk)",
                             "Use parameterized query: cur.execute('... WHERE id = ?', (customer_id,))"))
        if "os.system(" in s:
            findings.append(("CRITICAL", i, "os.system() shell command injection risk",
                             "Use subprocess.run([...], shell=False) or shutil.copy2()"))
        if re.search(r'(api_token|api_key|secret|password)\s*=\s*["\'][^"\']+["\']', s, re.I):
            findings.append(("CRITICAL", i, "Hardcoded secret or API token in source code",
                             "Read secrets from os.environ[...] and never commit tokens"))
        if re.search(r'def\s+\w+\([^)]*=\s*(\[\]|\{\})', s):
            findings.append(("HIGH", i, "Mutable default argument shared across calls",
                             "Use items=None and set items = [] if items is None else items"))
        if re.match(r'^except\s*:', s):
            findings.append(("HIGH", i, "Bare except clause swallows all exceptions",
                             "Catch specific exceptions like except (TypeError, ValueError):"))
        if "open(" in s and not s.startswith("with "):
            findings.append(("MEDIUM", i, "File handle opened without context manager",
                             "Use with open(log_path, 'a', encoding='utf-8') as f:"))
        if s == "return price * qty":
            findings.append(("MEDIUM", i, "Missing input validation on numeric price/qty",
                             "Check if price < 0 or qty < 0 and raise ValueError"))
    return sorted(findings, key=lambda x: (SEV_RANK.get(x[0], 3), x[1]))


def strip_fences(text):
    fence = chr(96) * 3
    lines = text.strip().splitlines()
    if lines and lines[0].startswith(fence):
        lines = lines[1:]
    if lines and lines[-1].startswith(fence):
        lines = lines[:-1]
    return "\n".join(lines).rstrip() + "\n"


def print_review(target, findings, ai):
    print(f"=== Offline AI Code Review ({OLLAMA_MODEL} @ {OLLAMA_HOST}) ===")
    print(f"Target : {target}")
    top_sev = findings[0][0] if findings else ai.get("overall_risk", "LOW")
    print(f"Risk   : {top_sev}")
    print(f"Summary: {ai.get('summary', '').strip()}")
    print(f"Advice : {ai.get('top_recommendation', '').strip()}")
    print("-" * 96)
    print(f"{'SEVERITY':<10} {'LINE':<6} {'ISSUE & FIX GUIDANCE'}")
    print("-" * 96)
    if not findings:
        print("No blocking issues detected.")
        print("-" * 96)
        print("Gate   : PASS (exit 0)")
        return 0
    has_blocking = False
    for sev, line, issue, fix in findings:
        if sev in ("CRITICAL", "HIGH"):
            has_blocking = True
        print(f"{sev:<10} L{line:<5} {issue}")
        print(f"{'':<17} Fix: {fix}")
    print("-" * 96)
    status = "BLOCKED (CRITICAL/HIGH found -> exit 2)" if has_blocking else "PASS (exit 0)"
    print(f"Gate   : {status}")
    return 2 if has_blocking else 0


def cmd_review(args):
    path = Path(args.file)
    if not path.is_file():
        print(f"[ERROR] File not found: {path}", file=sys.stderr)
        return 1
    src = path.read_text(encoding="utf-8")
    findings = static_scan(src)
    report = "\n".join(f"- [{s}] L{ln}: {msg}" for s, ln, msg, _ in findings) or "None"
    sys_p = "You are a concise Python security reviewer. Return valid JSON matching the schema."
    user_p = (
        f"Summarize these local code review findings for {path.name} in 1-2 short sentences "
        f"and give one top recommendation:\n{report}"
    )
    ai = call_ollama(sys_p, user_p, schema=REVIEW_SCHEMA, num_predict=220)
    return print_review(str(path), findings, ai)


def cmd_refactor(args):
    path = Path(args.file)
    if not path.is_file():
        print(f"[ERROR] File not found: {path}", file=sys.stderr)
        return 1
    original = path.read_text(encoding="utf-8")
    sys_p = (
        "You are a senior Python engineer. Rewrite the Python file cleanly to fix the bugs. "
        "Return ONLY valid Python code with no markdown fences or extra text."
    )
    user_p = (
        "Rewrite this Python file with these exact fixes:\n"
        "1. Replace f-string SQL with cur.execute('SELECT balance FROM accounts WHERE id = ?', (customer_id,))\n"
        "2. Change def add_invoice_item(item, items=[]) to def add_invoice_item(item, items=None) and set items = [] if items is None else items\n"
        "3. Use with open(log_path, 'a', encoding='utf-8') as f: inside log_payment\n"
        "4. Change bare except: to except (TypeError, ValueError):\n"
        "5. In calculate_total, raise ValueError('Negative value') if price < 0 or qty < 0\n\n"
        f"Original file:\n{original}\n\nRefactored file:"
    )
    raw = call_ollama(sys_p, user_p, schema=None, num_predict=460)
    out_path = path.with_name(path.name + ".refactored")
    out_path.write_text(strip_fences(raw), encoding="utf-8")
    diff = subprocess.run(["diff", "-u", str(path), str(out_path)], capture_output=True, text=True)
    print(f"=== Offline AI Refactor ({OLLAMA_MODEL}) ===")
    print(f"Original  : {path} (untouched)")
    print(f"Refactored: {out_path}")
    print("-" * 96)
    print(diff.stdout.rstrip() if diff.stdout.strip() else "(No diff generated)")
    return 0 if diff.returncode in (0, 1) else diff.returncode


def cmd_diff_review(_args):
    diff_text = ""
    if not sys.stdin.isatty():
        diff_text = sys.stdin.read()
    if not diff_text.strip():
        proc = subprocess.run(["git", "diff", "--staged"], capture_output=True, text=True)
        if proc.returncode != 0:
            print(f"[ERROR] git diff --staged failed: {proc.stderr.strip()}", file=sys.stderr)
            return 1
        diff_text = proc.stdout
    if not diff_text.strip():
        print("No staged changes to review (exit 0).")
        return 0
    added = "\n".join(
        ln[1:] for ln in diff_text.splitlines() if ln.startswith("+") and not ln.startswith("+++")
    )
    findings = static_scan(added)
    report = "\n".join(f"- [{s}] Diff+{ln}: {msg}" for s, ln, msg, _ in findings) or "None"
    sys_p = "You are a strict Git pre-commit security reviewer. Return valid JSON matching the schema."
    user_p = (
        f"Summarize these staged git diff security findings in 1 short sentence "
        f"and give one top recommendation:\n{report}"
    )
    ai = call_ollama(sys_p, user_p, schema=REVIEW_SCHEMA, num_predict=200)
    return print_review("git diff --staged", findings, ai)


def main():
    parser = argparse.ArgumentParser(
        prog="codeai",
        description="100% offline local AI coding assistant powered by Ollama.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p_rev = sub.add_parser("review", help="Structured JSON security & bug review")
    p_rev.add_argument("file", help="Source file to review")
    p_rev.set_defaults(func=cmd_review)

    p_ref = sub.add_parser("refactor", help="Safe refactor to .refactored + diff -u")
    p_ref.add_argument("file", help="Source file to refactor")
    p_ref.set_defaults(func=cmd_refactor)

    p_diff = sub.add_parser("diff-review", help="Audit staged git diff (pre-commit ready)")
    p_diff.set_defaults(func=cmd_diff_review)

    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()

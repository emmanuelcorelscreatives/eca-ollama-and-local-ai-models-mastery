#!/usr/bin/env python3
"""Daily Linux Operations Log Triage & Health Digest using Local Ollama."""
import datetime, json, os, subprocess, sys, urllib.error, urllib.request

BASE_DIR = os.path.expanduser("~/ai-ops")
LOG_FILE = os.path.join(BASE_DIR, "logs", "app.log")
REPORT_DIR = os.path.join(BASE_DIR, "reports")
OLLAMA_BASE = "http://127.0.0.1:11434"
MODEL = "qwen2.5:0.5b"

SCHEMA = {
    "type": "object",
    "properties": {
        "overall_status": {"type": "string", "enum": ["HEALTHY", "DEGRADED", "CRITICAL"]},
        "top_issues": {"type": "array", "items": {"type": "string"}},
        "recommended_actions": {"type": "array", "items": {"type": "string"}},
        "executive_summary": {"type": "string"},
    },
    "required": ["overall_status", "top_issues", "recommended_actions", "executive_summary"],
}

def run_cmd(cmd):
    return subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT).strip()

def collect_metrics():
    uptime = run_cmd(["uptime", "-p"])
    disk = run_cmd(["df", "-h", "/"]).splitlines()[-1].split()
    mem = run_cmd(["free", "-m"]).splitlines()[1].split()
    ollama_ok = "DOWN"
    try:
        with urllib.request.urlopen(f"{OLLAMA_BASE}/api/tags", timeout=5) as r:
            tags = json.loads(r.read().decode("utf-8"))
            ollama_ok = f"UP ({len(tags.get('models', []))} models)"
    except Exception:
        pass
    return {
        "uptime": uptime,
        "root_disk_used": f"{disk[2]}/{disk[1]} ({disk[4]})",
        "memory_used_mb": f"{mem[2]}/{mem[1]} MB",
        "ollama_api": ollama_ok,
    }

def prefilter_logs(path):
    counts = {"TOTAL": 0, "INFO": 0, "WARN": 0, "ERROR": 0, "CRITICAL": 0}
    important = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            counts["TOTAL"] += 1
            for lvl in ("CRITICAL", "ERROR", "WARN", "INFO"):
                if f" {lvl} " in s:
                    counts[lvl] += 1
                    if lvl != "INFO":
                        important.append(s)
                    break
    return counts, important

def analyze_with_ollama(metrics, counts, important_lines):
    prompt = (
        "Summarize these Linux server alerts for a morning SRE briefing.\n"
        f"Host Metrics: {json.dumps(metrics)}\n"
        f"Log Counts: {json.dumps(counts)}\n"
        "Filtered Events:\n" + "\n".join(important_lines) + "\n"
        "Rules: 1) executive_summary must be a 2-sentence plain-English overview without raw timestamps. "
        "2) top_issues must list each distinct service issue found in the filtered events. "
        "3) recommended_actions must list concise, safe Linux admin steps for human review."
    )
    payload = {
        "model": MODEL,
        "stream": False,
        "format": SCHEMA,
        "options": {"temperature": 0},
        "messages": [
            {"role": "system", "content": "Return valid JSON only. Never invent events not in the logs."},
            {"role": "user", "content": prompt},
        ],
    }
    req = urllib.request.Request(
        f"{OLLAMA_BASE}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        return json.loads(body["message"]["content"])
    except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError) as exc:
        return {
            "overall_status": "CRITICAL",
            "top_issues": [f"Local Ollama triage failed: {exc}"],
            "recommended_actions": ["Check local Ollama on 127.0.0.1:11434 and inspect raw logs."],
            "executive_summary": "AI triage fell back to alert mode because Ollama was unreachable.",
        }

def write_reports(metrics, counts, triage):
    os.makedirs(REPORT_DIR, exist_ok=True)
    today = datetime.date.today().isoformat()
    md_path = os.path.join(REPORT_DIR, f"digest-{today}.md")
    json_path = os.path.join(REPORT_DIR, "latest-alert.json")
    lines = [
        f"# Daily Linux Ops Health Digest ({today})",
        "",
        f"**Overall Status:** {triage['overall_status']}",
        "",
        "## Host Metrics",
        f"- Uptime: {metrics['uptime']}",
        f"- Root Disk: {metrics['root_disk_used']}",
        f"- Memory: {metrics['memory_used_mb']}",
        f"- Ollama API: {metrics['ollama_api']}",
        "",
        "## Pre-Filtered Log Summary",
        f"- Total: {counts['TOTAL']} | INFO skipped: {counts['INFO']} | "
        f"WARN: {counts['WARN']} | ERROR: {counts['ERROR']} | CRITICAL: {counts['CRITICAL']}",
        "",
        "## Executive Summary",
        triage["executive_summary"],
        "",
        "## Top Issues",
        *[f"- {item}" for item in triage["top_issues"]],
        "",
        "## Recommended Actions (Human Review Required)",
        *[f"- {item}" for item in triage["recommended_actions"]],
        "",
    ]
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    os.chmod(md_path, 0o600)
    alert_doc = {
        "date": today,
        "overall_status": triage["overall_status"],
        "metrics": metrics,
        "counts": counts,
        "triage": triage,
    }
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(alert_doc, f, indent=2)
    os.chmod(json_path, 0o600)
    return md_path, json_path

def main():
    metrics = collect_metrics()
    counts, important = prefilter_logs(LOG_FILE)
    triage = analyze_with_ollama(metrics, counts, important)
    md_path, json_path = write_reports(metrics, counts, triage)
    print(f"Status: {triage['overall_status']}")
    print(f"Markdown digest: {md_path}")
    print(f"JSON alert:      {json_path}")
    sys.exit(0 if triage["overall_status"] == "HEALTHY" else 2)

if __name__ == "__main__":
    main()

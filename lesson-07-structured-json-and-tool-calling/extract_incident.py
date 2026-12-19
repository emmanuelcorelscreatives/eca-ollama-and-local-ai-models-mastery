#!/usr/bin/env python3
"""Extract structured incident JSON from a Linux log line via local Ollama."""
import json
import sys
import urllib.error
import urllib.request

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen2.5:0.5b"
VALID_SEVERITIES = {"INFO", "WARNING", "ERROR", "CRITICAL"}
REQUIRED_FIELDS = ("service", "severity", "summary", "recommended_action")

INCIDENT_SCHEMA = {
    "type": "object",
    "properties": {
        "service": {"type": "string"},
        "severity": {
            "type": "string",
            "enum": ["INFO", "WARNING", "ERROR", "CRITICAL"],
        },
        "summary": {"type": "string"},
        "recommended_action": {"type": "string"},
    },
    "required": list(REQUIRED_FIELDS),
}


def extract_incident(log_line: str) -> dict:
    payload = {
        "model": MODEL,
        "stream": False,
        "options": {"temperature": 0, "num_predict": 160},
        "format": INCIDENT_SCHEMA,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a Linux SRE parser. Fill every JSON field "
                    "with a short, concrete phrase under 12 words."
                ),
            },
            {"role": "user", "content": log_line},
        ],
    }
    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = json.loads(resp.read().decode("utf-8"))

    incident = json.loads(body["message"]["content"])
    for key in REQUIRED_FIELDS:
        if key not in incident or not isinstance(incident[key], str):
            raise ValueError(f"Missing or invalid field: {key}")
    if incident["severity"] not in VALID_SEVERITIES:
        raise ValueError(f"Invalid severity: {incident['severity']}")
    return incident


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: ./extract_incident.py '<linux log line>'", file=sys.stderr)
        sys.exit(1)
    try:
        result = extract_incident(" ".join(sys.argv[1:]))
        print(json.dumps(result, indent=2))
    except (urllib.error.URLError, json.JSONDecodeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

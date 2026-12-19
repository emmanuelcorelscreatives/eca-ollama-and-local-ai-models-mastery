import os, json, urllib.request

URL = "https://ollama.local:8443/api/tags"
TOKEN = os.environ["OLLAMA_API_TOKEN"]  # never hardcode in source!

req = urllib.request.Request(
    URL,
    headers={"Authorization": f"Bearer {TOKEN}"},
)
with urllib.request.urlopen(req, timeout=30) as resp:
    data = json.loads(resp.read().decode("utf-8"))
    print([m["name"] for m in data["models"]])

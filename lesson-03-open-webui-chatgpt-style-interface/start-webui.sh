#!/usr/bin/env bash
export OLLAMA_BASE_URL="http://127.0.0.1:11434"
export DATA_DIR="$HOME/open-webui-lab/data"
export WEBUI_AUTH="False"
export ANONYMIZED_TELEMETRY="False"
export DEFAULT_MODEL_PARAMS='{"function_calling":"legacy"}'
exec "$HOME/open-webui-lab/.venv/bin/open-webui" serve --host 127.0.0.1 --port 8080

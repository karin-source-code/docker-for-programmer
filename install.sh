#!/usr/bin/env bash
set -e

if command -v python >/dev/null 2>&1; then
    PYTHON=python
elif command -v python3 >/dev/null 2>&1; then
    PYTHON=python3
else
    echo "Python 3 is required. Install it, then run this script again." >&2
    exit 1
fi

if ! command -v docker >/dev/null 2>&1 || ! docker compose version >/dev/null 2>&1; then
    echo "Docker with the Compose plugin is required. Install/start Docker, then run this script again." >&2
    exit 1
fi

"$PYTHON" -m venv .venv

if [[ -f .venv/Scripts/activate ]]; then
    source .venv/Scripts/activate
else
    source .venv/bin/activate
fi

python -m pip install --upgrade pip
python -m pip install -r app/requirements.txt

docker compose up -d database mail telemetry

echo "Setup complete. Start the app with: bash run.sh"

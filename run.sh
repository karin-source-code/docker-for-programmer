#!/usr/bin/env bash
set -e

if [[ -f .venv/Scripts/activate ]]; then
    source .venv/Scripts/activate
elif [[ -f .venv/bin/activate ]]; then
    source .venv/bin/activate
elif [[ -n "${VIRTUAL_ENV:-}" ]]; then
    : # Use the Python environment already configured by the Dev Container.
else
    echo "Development environment not found. Run: bash install.sh" >&2
    exit 1
fi

python -m flask --app app.app run --debug --host 127.0.0.1 --port 8000

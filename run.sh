#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
pip install -q -r backend/requirements.txt
if [ "${AAWAZ_WHISPER:-on}" != "off" ]; then pip install -q -r backend/requirements-speech.txt; fi
echo "AAWAZ is starting at http://localhost:8000"
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000

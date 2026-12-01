@echo off
cd /d "%~dp0"
if not exist .venv (
  echo Creating Python environment...
  python -m venv .venv
)
call .venv\Scripts\activate.bat
pip install -q -r backend\requirements.txt
if /I not "%AAWAZ_WHISPER%"=="off" pip install -q -r backend\requirements-speech.txt
echo.
echo AAWAZ is starting at http://localhost:8000
start "" http://localhost:8000
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000

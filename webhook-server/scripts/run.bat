@echo off
setlocal

set ROOT=%~dp0..
cd /d "%ROOT%"
set PYTHONPATH=%ROOT%

if not exist "%ROOT%\.venv" (
  python -m venv "%ROOT%\.venv"
)

"%ROOT%\.venv\Scripts\python.exe" -m pip install --upgrade pip
"%ROOT%\.venv\Scripts\python.exe" -m pip install -r "%ROOT%\requirements.txt"

REM opcional: set WEBHOOK_SECRET=seu-segredo

"%ROOT%\.venv\Scripts\python.exe" -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

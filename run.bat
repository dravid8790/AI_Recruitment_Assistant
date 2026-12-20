@echo off
cd /d "%~dp0"
if not exist venv\Scripts\python.exe (
  echo Creating virtual environment...
  py -m venv venv
)
echo Installing project dependencies...
venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (
  echo Dependency installation failed. Check your Python and network/policy settings.
  pause
  exit /b 1
)
echo Starting AI Recruitment Assistant...
venv\Scripts\python.exe app.py
pause

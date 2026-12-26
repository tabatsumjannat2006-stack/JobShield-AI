@echo off
cd /d "%~dp0"
echo JobShield AI - Starting...
where py >nul 2>&1
if errorlevel 1 (set "PY=python") else (set "PY=py -3")
if not exist ".venv\Scripts\python.exe" (
  %PY% -m venv .venv
  if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -c "import sklearn" >nul 2>&1
if errorlevel 1 (
  echo Installing machine learning library. Internet is required for the first setup.
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" app.py --open
pause
exit /b
:fail
echo Setup failed. Check Python and internet connection.
pause

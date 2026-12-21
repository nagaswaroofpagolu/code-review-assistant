@echo off
cd /d "%~dp0"
if not exist "static-react\app.js" (
  echo Build the React UI first with npm install and npm run build.
  pause
  exit /b 1
)
set "PORTFOLIO_REACT=1"
if defined PORTFOLIO_PYTHON if exist "%PORTFOLIO_PYTHON%" goto shared
if not exist ".venv\Scripts\python.exe" python -m venv .venv
if errorlevel 1 goto error
if not exist ".venv\dependencies-ready" (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 goto error
  echo ready>".venv\dependencies-ready"
)
echo Open http://127.0.0.1:8001 in your browser.
".venv\Scripts\python.exe" -m uvicorn app:app --host 127.0.0.1 --port 8001
goto end
:shared
echo Open http://127.0.0.1:8001 in your browser.
"%PORTFOLIO_PYTHON%" -m uvicorn app:app --host 127.0.0.1 --port 8001
goto end
:error
echo Setup failed. Install Python 3.10+ and check your internet connection.
:end
pause

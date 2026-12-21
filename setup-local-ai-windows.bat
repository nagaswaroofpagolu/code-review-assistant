@echo off
setlocal
cd /d "%~dp0"
where ollama >nul 2>&1
if errorlevel 1 (
  echo Ollama is not installed. Get the free Windows installer from https://ollama.com/download/windows
  echo Once installed and running, open a fresh terminal and run this file again.
  pause
  exit /b 1
)
echo This will download the Qwen2.5-Coder 1.5B model, approximately 1 GB.
echo No cloud API key or payment is required. Keep CodeLens running for an end-to-end check.
choice /c YN /m "Download the local model now"
if errorlevel 2 exit /b 0
ollama pull qwen2.5-coder:1.5b
if errorlevel 1 (
  echo Download failed. Open the Ollama application and try again.
  pause
  exit /b 1
)
python verify_ollama.py > ollama-verification-log.txt 2>&1
set "RESULT=%ERRORLEVEL%"
type ollama-verification-log.txt
echo Send ollama-verification-log.txt to verify actual inference on your laptop.
pause
exit /b %RESULT%

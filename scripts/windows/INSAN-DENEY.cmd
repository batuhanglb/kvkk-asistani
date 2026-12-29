@echo off
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
if not exist ".venv\Scripts\python.exe" (echo Once KUR.cmd calistirin. & pause & exit /b 1)
".venv\Scripts\python.exe" -m eval.run_eval --human
pause

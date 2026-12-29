@echo off
setlocal
set "PYTHONUTF8=1"
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (echo Once KUR.cmd calistirin. & pause & exit /b 1)
".venv\Scripts\python.exe" start.py
if errorlevel 1 pause

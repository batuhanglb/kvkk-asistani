@echo off
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
if not exist ".venv\Scripts\python.exe" (echo Once KUR.cmd calistirin. & pause & exit /b 1)
".venv\Scripts\python.exe" -m streamlit run eval\label_app.py --server.headless=false --server.port=8515
pause

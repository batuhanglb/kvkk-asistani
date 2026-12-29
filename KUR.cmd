@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto check
where py >nul 2>&1
if errorlevel 1 (
  python -m venv .venv || goto hata
) else (
  py -3.10 -m venv .venv || py -3.11 -m venv .venv || goto hata
)
:check
"%PY%" -c "import sys,struct;sys.exit(0 if sys.version_info[:2] in [(3,10),(3,11)] and struct.calcsize('P')==8 else 1)" || goto surum
"%PY%" -m pip install --upgrade pip || goto hata
"%PY%" -m pip install -r requirements.txt || goto hata
"%PY%" -m pip check || goto hata
"%PY%" -m scripts.prepare || goto hata
"%PY%" -m pytest -q || goto hata
echo Kurulum tamamlandi. BASLAT.cmd dosyasini acin.
pause
exit /b 0
:surum
echo Python 3.10 veya 3.11 x64 gerekiyor. README.md dosyasina bakin.
:hata
echo Kurulum tamamlanamadi. Yukaridaki iletileri kontrol edin.
pause
exit /b 1

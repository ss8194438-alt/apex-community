@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
set "PY=%USERPROFILE%\AppData\Local\Python\pythoncore-3.13-64\python.exe"
if exist "%PY%" (
  "%PY%" -I -B source\desk.py
) else (
  py -3.13 -I -B source\desk.py
)
if errorlevel 1 (
  echo Check Python 3.13 with Tkinter. See README.md
  pause
)

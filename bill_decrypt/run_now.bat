@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist data\python_path.txt (echo 請先執行 install.bat & pause & exit /b 1)
set /p PY=<data\python_path.txt
"%PY%" -X utf8 bill_sync.py
pause

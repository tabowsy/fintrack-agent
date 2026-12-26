@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist data mkdir data
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
pause

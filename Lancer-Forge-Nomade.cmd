@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0manager\Manager.ps1" -Portable
if errorlevel 1 pause

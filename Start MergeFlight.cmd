@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>&1
if errorlevel 1 (
 echo Install Python 3.10 or newer, then reopen this launcher.
 echo Use Install prerequisites.cmd to install it.
 pause
 exit /b 1
)
python bootstrap.py --open
if errorlevel 1 pause

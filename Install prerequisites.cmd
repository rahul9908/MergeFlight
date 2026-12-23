@echo off
setlocal
cd /d "%~dp0"
echo MergeFlight requires Python, Git, GitHub CLI and Docker Desktop.
echo This optional installer uses official packages from Windows Package Manager.
choice /M "Install missing prerequisites"
if errorlevel 2 exit /b 0
where winget >nul 2>&1 || (
 echo Windows Package Manager is unavailable. Install the prerequisites manually.
 pause
 exit /b 1
)
where python >nul 2>&1 || winget install --id Python.Python.3.12 -e
where git >nul 2>&1 || winget install --id Git.Git -e
where gh >nul 2>&1 || winget install --id GitHub.cli -e
where docker >nul 2>&1 || winget install --id Docker.DockerDesktop -e
echo Open Docker Desktop, then launch Start MergeFlight.cmd in a new terminal.
pause

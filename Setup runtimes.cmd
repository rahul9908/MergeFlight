@echo off
setlocal
cd /d "%~dp0"
docker info >nul 2>&1
if errorlevel 1 (
 echo Start Docker Desktop in Linux container mode first.
 goto :error
)
docker build --tag mergeproof-node:4 --file runtime/Node.Alpine.Dockerfile runtime || goto :error
docker build --tag mergeproof-python:3 --file runtime/Python.Alpine.Dockerfile runtime || goto :error
docker build --tag mergeproof-py:3 --file runtime/Pytest.Alpine.Dockerfile runtime || goto :error
docker build --tag mergeflight-browser:3 --file runtime/Browser.Alpine.Dockerfile runtime || goto :error
echo MergeFlight runtimes are ready.
pause
exit /b 0
:error
echo Build failed. Check Docker output and retry.
pause
exit /b 1

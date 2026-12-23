@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0"
runtime\python.exe -B -X utf8 start.py server %*
if errorlevel 1 pause
popd

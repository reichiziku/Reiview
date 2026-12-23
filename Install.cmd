@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0"
if "%~1"=="" (echo Drop a project folder on Install.cmd. & pause & popd & exit /b 1)
runtime\python.exe -B -X utf8 start.py install %*
pause
popd

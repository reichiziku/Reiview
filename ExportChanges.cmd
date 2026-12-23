@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0"
chcp 65001 >nul
set "py=runtime\python.exe"
if exist runtime-path.txt set /p py=<runtime-path.txt
"%py%" -B -X utf8 start.py history %*
pause
popd

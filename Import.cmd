@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0"
if "%~1"=="" (echo Drop a sequence folder or image here. & pause & popd & exit /b 1)
runtime\python.exe -B -X utf8 start.py publish --open %*
if errorlevel 1 pause
popd

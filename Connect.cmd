@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0"
if "%~1"=="" (echo Drop a project folder here. & pause & popd & exit /b 1)
runtime\python.exe -B -X utf8 start.py connect %*
if errorlevel 1 pause
popd

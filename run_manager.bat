@echo off
pushd "%~dp0" || exit /b 1
python server_manager.py
popd
pause

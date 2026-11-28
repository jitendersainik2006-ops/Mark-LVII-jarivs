@echo off
title J.A.R.V.I.S. MARK LVII
cd /d "%~dp0"
echo [JARVIS] Launching J.A.R.V.I.S. Mark LVII...
py main.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] J.A.R.V.I.S. exited with error code %ERRORLEVEL%.
    pause
)

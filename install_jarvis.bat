@echo off
title J.A.R.V.I.S. MARK LVII Setup Wizard
cd /d "%~dp0"
echo [JARVIS] Initializing J.A.R.V.I.S. Mark LVII Setup Wizard...
where py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    py installer\setup_wizard.py
) else (
    python installer\setup_wizard.py
)
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Setup encountered an issue (Code %ERRORLEVEL%).
    pause
) else (
    echo.
    echo Setup completed successfully. Press any key to finish.
    pause >nul
)

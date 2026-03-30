@echo off
REM ============================================
REM AI Employee - Quick Start Script
REM Bronze Tier - File System Watcher
REM ============================================

echo.
echo ========================================
echo   AI Employee - Bronze Tier Starter
echo ========================================
echo.

cd /d "%~dp0"

REM Check if vault exists
if not exist "AI_Employee_Vault" (
    echo Creating AI Employee Vault...
    mkdir "AI_Employee_Vault\Inbox"
    mkdir "AI_Employee_Vault\Needs_Action"
    mkdir "AI_Employee_Vault\Done"
    mkdir "AI_Employee_Vault\Pending_Approval"
    mkdir "AI_Employee_Vault\Plans"
    mkdir "AI_Employee_Vault\Logs"
)

REM Install dependencies
echo Installing Python dependencies...
pip install -r requirements.txt -q

echo.
echo Starting File System Watcher...
echo Watch Folder: AI_Employee_Vault\Inbox
echo.
echo Press Ctrl+C to stop the watcher
echo.

REM Start watcher
python filesystem_watcher.py r"AI_Employee_Vault" r"AI_Employee_Vault\Inbox"

pause

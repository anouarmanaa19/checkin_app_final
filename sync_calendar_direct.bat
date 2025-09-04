@echo off
REM Direct calendar sync batch file for Windows Task Scheduler
REM This downloads fresh calendar data and syncs to database

cd /d "C:\Users\Amatek\Documents\James Project"

echo =====================================
echo Direct Calendar Sync - %date% %time%
echo =====================================

python direct_calendar_sync.py

if %errorlevel% equ 0 (
    echo.
    echo ✅ Direct calendar sync completed successfully!
) else (
    echo.
    echo ❌ Direct calendar sync failed with error code %errorlevel%
)

echo =====================================
echo.
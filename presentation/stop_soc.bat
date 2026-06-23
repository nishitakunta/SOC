@echo off
REM Stop all AI-SOC services
REM This script terminates all running SOC processes

echo.
echo ========================================
echo Stopping AI-SOC Services...
echo ========================================
echo.

REM Kill Python processes running SOC components
echo [1/4] Stopping SOC Engine...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *SOC Engine*" 2>nul
if %ERRORLEVEL% EQU 0 echo   ✓ SOC Engine stopped
if %ERRORLEVEL% NEQ 0 echo   ✗ SOC Engine not running

echo.
echo [2/4] Stopping Log Streamer...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *Log Streamer*" 2>nul
if %ERRORLEVEL% EQU 0 echo   ✓ Log Streamer stopped
if %ERRORLEVEL% NEQ 0 echo   ✗ Log Streamer not running

echo.
echo [3/4] Stopping FastAPI Server...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *API*" 2>nul
if %ERRORLEVEL% EQU 0 echo   ✓ FastAPI Server stopped
if %ERRORLEVEL% NEQ 0 echo   ✗ FastAPI Server not running

echo.
echo [4/4] Stopping Streamlit Dashboard...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *Dashboard*" 2>nul
if %ERRORLEVEL% EQU 0 echo   ✓ Dashboard stopped
if %ERRORLEVEL% NEQ 0 echo   ✗ Dashboard not running

echo.
echo ========================================
echo All AI-SOC services stopped
echo ========================================
echo.
pause

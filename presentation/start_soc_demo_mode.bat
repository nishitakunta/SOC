@echo off
REM AI-SOC Demo Mode Startup
REM Uses auto-reset log streamer for continuous demos
REM Auto-resets when: log exceeds 50MB OR 1,000,000 logs generated

echo.
echo ========================================
echo AI-SOC Security Operations Center - DEMO MODE
echo ========================================
echo.
echo Features:
echo   • Auto-reset enabled (50MB logs or 1M entries)
echo   • Synthetic log generation
echo   • Real-time incident detection
echo   • Continuous operation until reset
echo.

REM Initialize database first
echo [1/5] Initializing database...
call .venv\Scripts\activate.bat
python database\init_db.py
if errorlevel 1 (
    echo ERROR: Database initialization failed!
    pause
    exit /b 1
)

echo [2/5] Starting log streamer with auto-reset...
start "AI-SOC Log Streamer (AUTO-RESET)" cmd /k "call .venv\Scripts\activate && python backend\log_streamer_with_reset.py"

echo [3/5] Starting SOC engine pipeline...
start "AI-SOC Engine" cmd /k "call .venv\Scripts\activate && python backend\soc_engine.py"

echo [4/5] Starting FastAPI server...
start "AI-SOC API" cmd /k "call .venv\Scripts\activate && python -m uvicorn backend.api:app --host 0.0.0.0 --port 8000 --reload"

echo [5/5] Starting Streamlit dashboard...
start "AI-SOC Dashboard" cmd /k "call .venv\Scripts\activate && streamlit run dashboard\app.py --logger.level=info"

echo.
echo ========================================
echo Demo Mode Active!
echo ========================================
echo.
echo Dashboard: http://localhost:8501
echo API: http://localhost:8000
echo.
echo Auto-Reset Triggers:
echo   • Log file exceeds 50MB
echo   • Generated over 1,000,000 logs
echo   • Manual reset via Dashboard sidebar (button: "Reset All")
echo.
echo To Stop: Press Ctrl+C in each window
echo To Manual Reset: Click "Reset All" in Dashboard sidebar
echo.
echo ========================================
echo.
pause

@echo off
REM AI-SOC Startup Script
REM Starts all required services for the Security Operations Center

echo ========================================
echo AI-SOC Security Operations Center Startup
echo ========================================

REM Initialize database first
echo.
echo [1/5] Initializing database...
call .venv\Scripts\activate.bat
python database\init_db.py
if errorlevel 1 (
    echo ERROR: Database initialization failed!
    pause
    exit /b 1
)

echo [2/5] Starting log streamer...
start "AI-SOC Log Streamer" cmd /k "call .venv\Scripts\activate && python backend\log_streamer.py"

echo [3/5] Starting SOC engine pipeline...
start "AI-SOC Engine" cmd /k "call .venv\Scripts\activate && python backend\soc_engine.py"

echo [4/5] Starting FastAPI server...
start "AI-SOC API" cmd /k "call .venv\Scripts\activate && python -m uvicorn backend.api:app --host 0.0.0.0 --port 8000 --reload"

echo [5/5] Starting Streamlit dashboard...
start "AI-SOC Dashboard" cmd /k "call .venv\Scripts\activate && streamlit run dashboard\app.py --logger.level=info"

echo.
echo ========================================
echo All services started!
echo Dashboard: http://localhost:8501
echo API: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo ========================================
echo.
pause
@echo off
REM Startup script for PR Bot (Windows)

echo PR Bot Startup Script
echo ====================
echo.

REM Check if Python virtual environment exists
if not exist "python-service\venv" (
    echo Creating Python virtual environment...
    python -m venv python-service\venv
    echo.
)

REM Activate virtual environment and install dependencies
echo Installing Python dependencies...
call python-service\venv\Scripts\activate.bat
pip install -r python-service\requirements.txt
echo.

REM Check if config exists
if not exist "%USERPROFILE%\.pr-bot\config.yaml" (
    echo Config file not found!
    echo Creating config directory and copying example config...
    mkdir "%USERPROFILE%\.pr-bot" 2>nul
    copy configs\config.example.yaml "%USERPROFILE%\.pr-bot\config.yaml"
    echo.
    echo Please edit %USERPROFILE%\.pr-bot\config.yaml with your credentials:
    echo   - GitHub token
    echo   - LLM provider API key
    echo.
    echo Then run this script again.
    pause
    exit /b 1
)

REM Build Go CLI
echo Building Go CLI...
go build -o pr-bot.exe cmd/pr-bot/main.go cmd/pr-bot/review.go
echo.

REM Start Python service
echo Starting Python FastAPI service...
cd python-service
start /b python main.py
cd ..
echo Python service started
echo.

REM Wait for service to be ready
echo Waiting for Python service to be ready...
timeout /t 5 /nobreak > nul
echo.

echo ====================
echo PR Bot is ready!
echo.
echo Usage:
echo   pr-bot.exe review https://github.com/owner/repo/pull/123
echo.
echo To stop the Python service, close the terminal or press Ctrl+C
echo.
pause

@echo off
REM Team Setup Script for Backend Environment (Windows)
REM Run this script to quickly set up your Python environment

echo 🚀 Setting up Python Backend Environment...

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8+ first.
    pause
    exit /b 1
)

REM Navigate to backend directory
cd /d "%~dp0"

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
) else (
    echo ✅ Virtual environment already exists
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install requirements
echo 📚 Installing Python packages...
pip install -r requirements.txt

REM Create .env file if it doesn't exist
if not exist ".env" (
    echo ⚙️ Creating .env file...
    copy .env.example .env
    echo.
    echo 🔑 IMPORTANT: Please edit the .env file and add your Gemini API key!
    echo    Get your key from: https://aistudio.google.com/app/apikey
    echo.
) else (
    echo ✅ .env file already exists
)

echo.
echo ✅ Backend setup complete!
echo.
echo Next steps:
echo 1. Add your Gemini API key to the .env file
echo 2. Run: venv\Scripts\activate.bat
echo 3. Run: python app.py
echo.
pause

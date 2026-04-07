@echo off
REM Start Both Frontend and Backend (Windows)
REM This script starts the Firebase Functions backend and React Native frontend simultaneously

echo 🚀 Starting Chatbot Application...

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0
set PROJECT_ROOT=%SCRIPT_DIR%

REM Check if Firebase CLI is installed
firebase --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Firebase CLI not found!
    echo Please install Firebase CLI first:
    echo   npm install -g firebase-tools
    echo Or run the setup:
    echo   make setup
    pause
    exit /b 1
)

REM Check if node_modules exists for frontend
if not exist "%PROJECT_ROOT%frontend\chatbot-app\node_modules" (
    echo ❌ Frontend node modules not found!
    echo Please install frontend dependencies first:
    echo   cd frontend\chatbot-app ^&^& npm install
    pause
    exit /b 1
)

echo 📡 Starting Backend Server (Firebase Functions Local)...

REM Start Firebase Functions emulator in new window
cd /d "%PROJECT_ROOT%"
start "Backend Server" cmd /k "firebase emulators:start --only functions"

REM Wait a moment for backend to start
timeout /t 5 /nobreak >nul

echo 🌐 Starting Frontend Server (React Native)...

REM Start frontend in new window
cd /d "%PROJECT_ROOT%frontend\chatbot-app"
start "Frontend Server" cmd /k "npm run web"

echo.
echo ✅ Both servers are starting in separate windows!
echo.
echo 🔗 URLs:
echo    Backend API: http://localhost:5002/terrain-6a837/us-central1
echo    Frontend: Check frontend terminal window for URL/QR code
echo.
echo 📡 API Endpoints:
echo    Health: http://localhost:5002/terrain-6a837/us-central1/health_check
echo    Chat: http://localhost:5002/terrain-6a837/us-central1/chat_message
echo.
echo 📱 For mobile development:
echo    Scan the QR code with Expo Go app
echo.
echo 💡 Close the terminal windows to stop the servers
echo.
pause

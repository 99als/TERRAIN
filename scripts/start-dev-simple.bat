@echo off
echo Starting TERRAIN Chatbot Development Environment...

cd backend
echo Starting Firebase Functions Backend...
start "Backend - Firebase Functions" cmd /k "firebase emulators:start --only functions"

timeout /t 5 /nobreak > nul

cd ../frontend/chatbot-app
echo Starting Frontend Development Server...
start "Frontend - React Native" cmd /k "npm run web"

echo.
echo Development servers are starting!
echo Backend URL: http://localhost:5002/terrain-6a837/us-central1
echo Frontend will open in your browser automatically
echo.
echo Close the command windows to stop the servers
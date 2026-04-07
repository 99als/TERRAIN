#!/bin/bash

# Health Check Script
# Verify that both frontend and backend are running properly

echo "🔍 Checking Chatbot Application Status..."
echo ""

# Check backend
echo "📡 Checking Backend (Flask API)..."
BACKEND_STATUS=$(curl -s http://localhost:8000/health 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "✅ Backend is running on http://localhost:8000"
    echo "   Response: $BACKEND_STATUS"
else
    echo "❌ Backend is not responding on http://localhost:8000"
    echo "   Make sure the backend is running with: make dev or npm run backend"
fi

echo ""

# Check frontend
echo "🌐 Checking Frontend (React Native Web)..."
FRONTEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8081 2>/dev/null)
if [ "$FRONTEND_STATUS" = "200" ]; then
    echo "✅ Frontend is running on http://localhost:8081"
else
    echo "❌ Frontend is not responding on http://localhost:8081"
    echo "   Make sure the frontend is running with: make dev or npm run frontend"
fi

echo ""

# Check Python environment
echo "🐍 Checking Python Environment..."
if [ -d "backend/venv" ] || [ -d ".venv" ]; then
    echo "✅ Python virtual environment found"
else
    echo "❌ Python virtual environment not found"
    echo "   Run: cd backend && ./setup.sh"
fi

echo ""

# Check Node dependencies
echo "📦 Checking Node Dependencies..."
if [ -d "frontend/chatbot-app/node_modules" ]; then
    echo "✅ Node modules installed"
else
    echo "❌ Node modules not found"
    echo "   Run: cd frontend/chatbot-app && npm install"
fi

echo ""

# Check environment file
echo "⚙️ Checking Environment Configuration..."
if [ -f "backend/.env" ]; then
    if grep -q "your_gemini_api_key_here" backend/.env; then
        echo "⚠️  .env file exists but API key needs to be set"
        echo "   Edit backend/.env and add your Gemini API key"
    else
        echo "✅ Environment file configured"
    fi
else
    echo "❌ .env file not found"
    echo "   Copy backend/.env.example to backend/.env and add your API key"
fi

echo ""
echo "🎯 Summary:"
echo "If everything shows ✅, your chatbot is ready!"
echo "If you see ❌, follow the instructions above to fix issues."

#!/bin/bash

# This script starts the React Native frontend for development
# Backend is expected to be deployed to Firebase Functions

echo "🚀 Starting Chatbot Frontend..."

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$SCRIPT_DIR"

# Function to cleanup background processes
cleanup() {
    echo ""
    echo "🛑 Shutting down frontend..."
    kill $(jobs -p) 2>/dev/null
    exit 0
}

# Trap Ctrl+C and call cleanup
trap cleanup SIGINT

# Check if node_modules exists for frontend
if [ ! -d "$PROJECT_ROOT/frontend/chatbot-app/node_modules" ]; then
    echo "❌ Frontend node modules not found!"
    echo "Please install frontend dependencies first:"
    echo "  cd frontend/chatbot-app && npm install"
    exit 1
fi

echo "🌐 Starting Frontend Server (React Native)..."

# Start frontend
cd "$PROJECT_ROOT/frontend/chatbot-app"
npm start

echo ""
echo "✅ Frontend is running!"
echo ""
echo "🔗 Backend API: https://us-central1-team89-chatbot-dev.cloudfunctions.net"
echo ""
echo "📱 API Endpoints:"
echo "   Health: https://us-central1-team89-chatbot-dev.cloudfunctions.net/health_check"
echo "   Chat: https://us-central1-team89-chatbot-dev.cloudfunctions.net/chat_message"
echo ""
echo "💡 Press Ctrl+C to stop the frontend"
echo ""

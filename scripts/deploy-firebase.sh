#!/bin/bash

# Firebase deployment script for the chatbot backend

echo "🚀 Starting Firebase Functions deployment..."

# Check if Firebase CLI is installed
if ! command -v firebase &> /dev/null; then
    echo "❌ Firebase CLI is not installed. Please install it first:"
    echo "   npm install -g firebase-tools"
    exit 1
fi

# Check if user is logged in
if ! firebase projects:list &> /dev/null; then
    echo "🔐 Please login to Firebase first:"
    firebase login
fi

# Install Python dependencies
echo "📦 Installing Python dependencies..."
cd backend
if [ -d "venv" ]; then
    source venv/bin/activate
    pip install -r requirements.txt
else
    echo "❌ Virtual environment not found. Please run 'make setup' first."
    exit 1
fi
cd ..

# Deploy functions
echo "🔥 Deploying Firebase Functions..."
firebase deploy --only functions

echo "✅ Deployment complete!"
echo ""
echo "Your functions will be available at:"
echo "  Health Check: https://your-region-your-project.cloudfunctions.net/health_check"
echo "  Chat Message: https://your-region-your-project.cloudfunctions.net/chat_message"
echo "  Conversations: https://your-region-your-project.cloudfunctions.net/chat_conversations"
echo "  Delete Conversation: https://your-region-your-project.cloudfunctions.net/chat_delete_conversation"

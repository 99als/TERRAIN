#!/bin/bash

# Deploy backend to Firebase Functions

echo "🔥 Deploying to Firebase Functions..."

# Check if Firebase CLI is installed
if ! command -v firebase &> /dev/null; then
    echo "❌ Firebase CLI not installed. Installing now..."
    npm install -g firebase-tools
fi

# Check if logged in to Firebase
if ! firebase projects:list >/dev/null 2>&1; then
    echo "❌ Please login to Firebase first:"
    echo "   firebase login"
    exit 1
fi

# Deploy functions
echo "🚀 Deploying functions to Firebase..."
firebase deploy --only functions

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Deployment successful!"
    echo "📡 Your API endpoints are available at:"
    echo "   Health: https://us-central1-team89-chatbot-dev.cloudfunctions.net/health_check"
    echo "   Chat: https://us-central1-team89-chatbot-dev.cloudfunctions.net/chat_message"
else
    echo ""
    echo "❌ Deployment failed!"
    echo "Please check the error messages above and try again."
    exit 1
fi

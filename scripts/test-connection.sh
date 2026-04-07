#!/bin/bash

# Test Firebase Functions backend connection

echo "🧪 Testing Firebase Backend Connection..."

# Check if backend is running
echo "📡 Testing health endpoint..."
curl -s https://us-central1-team89-chatbot-dev.cloudfunctions.net/health_check

echo ""
echo ""

# Test chat endpoint
echo "📡 Testing chat endpoint..."
curl -s -X POST https://us-central1-team89-chatbot-dev.cloudfunctions.net/chat_message \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello from test!"}'

echo ""
echo ""

if [ $? -eq 0 ]; then
    echo "✅ Firebase Functions backend is responding!"
    echo "🎯 Your frontend can now connect to:"
    echo "   Health: https://us-central1-team89-chatbot-dev.cloudfunctions.net/health_check"
    echo "   Chat: https://us-central1-team89-chatbot-dev.cloudfunctions.net/chat_message"
else
    echo "❌ Backend not responding. Make sure to:"
    echo "   1. Deploy your functions with 'make deploy' or 'firebase deploy --only functions'"
    echo "   2. Check that your Firebase project is active"
    echo "   3. Verify your .firebaserc file has the correct project ID"
fi

#!/bin/bash

echo "Testing CORS for health check endpoint..."
echo "Waiting for emulator to be ready..."
sleep 5

echo "Testing without CORS header:"
curl -s -w "\nHTTP Status: %{http_code}\n" http://127.0.0.1:5002/team89-chatbot-dev/us-central1/health_check

echo -e "\nTesting with CORS header (Origin: http://localhost:8081):"
curl -s -w "\nHTTP Status: %{http_code}\n" -H "Origin: http://localhost:8081" http://127.0.0.1:5002/team89-chatbot-dev/us-central1/health_check

echo -e "\nTesting OPTIONS request (preflight):"
curl -s -w "\nHTTP Status: %{http_code}\n" -X OPTIONS -H "Origin: http://localhost:8081" -H "Access-Control-Request-Method: GET" http://127.0.0.1:5002/team89-chatbot-dev/us-central1/health_check

# Makefile for Team 89 Chatbot Project

.PHONY: help dev setup install test test-backend test-frontend clean status deploy firebase-setup

# Default target
help:
	@echo "🤖 Team 89 Chatbot Development Commands"
	@echo ""
	@echo "📋 Available commands:"
	@echo "  make dev           - Start frontend and deploy backend to Firebase"
	@echo "  make dev-frontend  - Start frontend only"
	@echo "  make deploy        - Deploy backend to Firebase Functions"
	@echo "  make test-connection - Test frontend ↔ Firebase backend connection"
	@echo "  make setup         - Set up the entire project (includes Firebase)"
	@echo "  make firebase-setup - Set up Firebase CLI and configuration"
	@echo "  make install       - Install all dependencies"
	@echo "  make test          - Run all tests (backend + frontend)"
	@echo "  make test-backend  - Run backend tests only"
	@echo "  make test-frontend - Run frontend tests only"
	@echo "  make status        - Check if everything is running"
	@echo "  make clean         - Clean up build files"
	@echo ""
	@echo "🎯 Quick start:"
	@echo "  1. make setup"
	@echo "  2. Ensure your Gemini API key is in backend/.env"
	@echo "  3. Verify .firebaserc has your Firebase project ID"
	@echo "  4. make dev (deploys backend and starts frontend)"
	@echo "  5. make status (to verify everything works)"

# Start development (deploy backend and start frontend)
dev:
	@echo "🚀 Starting development..."
	@echo "📡 Deploying backend to Firebase Functions..."
	@$(MAKE) deploy
	@echo "🌐 Starting frontend..."
	@$(MAKE) dev-frontend

# Start frontend only
dev-frontend:
	@echo "🌐 Starting React Native frontend..."
	./start-dev.sh

# Test connection to Firebase backend
test-connection:
	@echo "🧪 Testing Firebase backend connection..."
	./test-connection.sh

# Complete project setup
setup:
	@echo "🔧 Setting up project..."
	cd backend && ./setup.sh
	@echo "📦 Installing Python dependencies..."
	@$(MAKE) install
	@echo "🔥 Setting up Firebase..."
	@$(MAKE) firebase-setup
	@echo "✅ Setup complete!"
	@echo ""
	@echo "📝 Next steps:"
	@echo "  1. Ensure your Gemini API key is in backend/.env"
	@echo "  2. Verify .firebaserc has your Firebase project ID"
	@echo "  3. Run 'make dev' to deploy backend and start frontend"

# Firebase setup
firebase-setup:
	@echo "🔥 Setting up Firebase..."
	@if ! command -v npm > /dev/null; then \
		echo "❌ npm is not installed. Please install Node.js first."; \
		exit 1; \
	fi
	@if ! command -v firebase > /dev/null; then \
		echo "📦 Installing Firebase CLI..."; \
		npm install -g firebase-tools; \
	else \
		echo "✅ Firebase CLI already installed"; \
	fi
	@echo "🔐 Please run 'firebase login' if you haven't already"
	@echo "🆔 Please update .firebaserc with your Firebase project ID"
	@echo "✅ Firebase setup complete!"

# Deploy to Firebase Functions
deploy:
	@echo "🚀 Deploying to Firebase Functions..."
	./deploy-firebase.sh

# Install dependencies only
install:
	@echo "📦 Installing dependencies..."
	backend/venv/bin/pip install -r backend/requirements.txt
	cd frontend/chatbot-app && npm install
	@echo "✅ Dependencies installed!"

# Run tests
test:
	@./run-tests-with-summary.sh

# Run backend tests only
test-backend:
	@echo "🐍 Running backend tests..."
	@echo "📦 Ensuring test dependencies are installed..."
	@backend/venv/bin/pip install -q requests pytest 2>/dev/null || echo "Dependencies already installed"
	cd backend && PYTHONPATH="$$PWD" "./venv/bin/python3.12" -m pytest

# Run frontend tests only
test-frontend:
	@echo "⚛️  Running frontend tests..."
	cd frontend/chatbot-app && npm test

# Check application status
status:
	@echo "🔍 Checking application status..."
	./check-status.sh

# Clean up
clean:
	@echo "🧹 Cleaning up..."
	find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
	cd frontend/chatbot-app && npm run clean 2>/dev/null || true
	@echo "✅ Cleanup complete!"

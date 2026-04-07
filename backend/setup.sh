#!/bin/bash

# Team Setup Script for Backend Environment
# Run this script to quickly set up your Python environment

echo "🚀 Setting up Python Backend Environment..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Navigate to backend directory  
cd "$(dirname "$0")"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "📚 Installing Python packages..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "⚙️ Creating .env file..."
    cp .env.example .env
    echo ""
    echo "🔑 IMPORTANT: Please edit the .env file and add your Gemini API key!"
    echo "   Get your key from: https://aistudio.google.com/app/apikey"
    echo ""
else
    echo "✅ .env file already exists"
fi

echo ""
echo "✅ Backend setup complete!"
echo ""
echo "Next steps:"
echo "1. Add your Gemini API key to the .env file"
echo "2. Run: source venv/bin/activate (from backend directory)"
echo "3. Run: make dev (to start both frontend and backend)"
echo ""

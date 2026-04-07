# Backend Setup Guide

Python-based Firebase Cloud Functions backend for the TERRAIN Internal Chatbot.

## 📋 Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running Locally](#running-locally)
- [Testing](#testing)
- [Deployment](#deployment)
- [API Endpoints](#api-endpoints)
- [Troubleshooting](#troubleshooting)

## 🔍 Overview

The backend provides:
- Firebase Cloud Functions for serverless execution
- Document processing (PDF, DOCX, TXT)
- Gemini AI integration for intelligent responses
- Chat message handling and storage
- Document upload and retrieval
- Conversation logging and analytics

**Tech Stack:**
- Python 3.12
- Firebase Admin SDK
- Google Gemini AI
- Flask (for local development)
- Functions Framework (for Firebase deployment)

## ✅ Prerequisites

Before setting up the backend, ensure you have:

- **Python 3.12 or higher** - [Download](https://www.python.org/)
  ```bash
  python3 --version  # Should be 3.12+
  ```

- **pip** (Python package manager)
  ```bash
  pip --version
  ```

- **Firebase CLI** - Install globally:
  ```bash
  npm install -g firebase-tools
  ```

- **Google Gemini API Key** - [Get it here](https://makersuite.google.com/app/apikey)

- **Firebase Project** - Access to the Firebase console for your project

## 🛠️ Installation

### 1. Navigate to Backend Directory

```bash
cd backend
```

### 2. Create Virtual Environment

Creating a virtual environment is **highly recommended** to avoid package conflicts:

```bash
# On macOS/Linux
python3 -m venv venv

# On Windows
python -m venv venv
```

### 3. Activate Virtual Environment

```bash
# On macOS/Linux
source venv/bin/activate

# On Windows (Command Prompt)
venv\Scripts\activate

# On Windows (PowerShell)
venv\Scripts\Activate.ps1
```

You should see `(venv)` in your terminal prompt when activated.

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages including:
- `firebase-admin` - Firebase SDK
- `google-generativeai` - Gemini AI SDK
- `functions-framework` - Local function testing
- `PyPDF2`, `python-docx`, `PyMuPDF` - Document processing
- `pytest` - Testing framework

### 5. Verify Installation

```bash
pip list
```

You should see all packages from `requirements.txt` installed.

## ⚙️ Configuration

### 1. Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

```bash
# Required: Google Gemini API Key
GEMINI_API_KEY=your_gemini_api_key_here

# Optional: OpenAI API Key (if using OpenAI features)
OPENAI_API_KEY=your_openai_api_key_here

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
PORT=5000

# CORS Configuration (add your frontend URLs)
CORS_ORIGINS=http://localhost:3000,http://localhost:19006
```

**Getting API Keys:**

1. **Gemini API Key:**
   - Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Sign in with your Google account
   - Click "Create API Key"
   - Copy the key to your `.env` file

### 2. Firebase Service Account

For local development, you need a Firebase service account key:

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Select your project (`team89-chatbot-dev`)
3. Click the gear icon → **Project Settings**
4. Navigate to **Service Accounts** tab
5. Click **Generate New Private Key**
6. Save the JSON file as `serviceAccountKey.json` in the backend directory

**⚠️ IMPORTANT:** Never commit `serviceAccountKey.json` to git! It's already in `.gitignore`.

### 3. Firebase Configuration

The backend uses Firebase for:
- **Firestore** - Database for conversations, logs, and metadata
- **Cloud Storage** - File storage for uploaded documents
- **Cloud Functions** - Serverless function execution

Firebase configuration is loaded automatically from:
- Service account key (local development)
- Default credentials (Firebase deployment)

## 🚀 Running Locally

### Method 1: Using Flask (Recommended for Development)

```bash
# Make sure venv is activated
python app.py
```

The server will start on `http://localhost:5000`

### Method 2: Using Functions Framework

To test as it would run in Firebase:

```bash
functions-framework --target=chat_message --debug
```

This emulates the Firebase Functions environment.

### Testing the Backend

Once running, you can test endpoints:

```bash
# Health check
curl http://localhost:5000/health

# Test chat (replace with actual request)
curl -X POST http://localhost:5000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello", "userId":"test-user"}'
```

## 🧪 Testing

### Run All Tests

```bash
pytest
```

### Run with Verbose Output

```bash
pytest -v
```

### Run with Coverage Report

```bash
pytest --cov=app --cov-report=html
```

Coverage report will be generated in `htmlcov/index.html`

### Run Specific Test File

```bash
pytest tests/test_chat.py
```

### Run Tests in Watch Mode

```bash
pytest-watch
```

## 📦 Deployment

### Deploy to Firebase

#### 1. Build Check

Ensure all dependencies are in `requirements.txt`:

```bash
pip freeze > requirements.txt
```

#### 2. Deploy Functions

From the **root directory** of the project:

```bash
firebase deploy --only functions
```

Or from the root using npm:

```bash
npm run deploy:functions
```

#### 3. Set Production Environment Variables

```bash
# Set Gemini API key
firebase functions:config:set gemini.api_key="YOUR_PRODUCTION_KEY"

# Set other config as needed
firebase functions:config:set cors.origins="https://team89-chatbot-dev.web.app"

# Deploy with new configuration
firebase deploy --only functions
```

#### 4. Verify Deployment

Check the Firebase Console:
- Functions → Dashboard
- View logs for any errors
- Test endpoints using the provided URLs

## 📡 API Endpoints

### Main Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check endpoint |
| `/chat` | POST | Send a chat message |
| `/upload` | POST | Upload a document |
| `/documents` | GET | List all documents |
| `/documents/:id` | GET | Get specific document |
| `/conversations` | GET | Get user conversations |
| `/logs` | GET | Get chat logs (admin) |

For detailed API documentation, see [API-DOCUMENTATION.md](../docs/API-DOCUMENTATION.md).

## 🔧 Troubleshooting

### Common Issues

#### Import Errors

**Problem:** `ModuleNotFoundError: No module named 'xxx'`

**Solution:**
```bash
# Ensure venv is activated
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Reinstall dependencies
pip install -r requirements.txt
```

#### Firebase Authentication Errors

**Problem:** `Could not automatically determine credentials`

**Solution:**
- Ensure `serviceAccountKey.json` exists in backend directory
- Check that the file is valid JSON
- Verify you're using the correct Firebase project

#### Gemini API Errors

**Problem:** `Invalid API key` or `Rate limit exceeded`

**Solution:**
- Verify `GEMINI_API_KEY` in `.env` is correct
- Check API key hasn't expired
- Verify billing is enabled for Gemini API
- Check quota limits in [Google Cloud Console](https://console.cloud.google.com/)

#### Port Already in Use

**Problem:** `Address already in use`

**Solution:**
```bash
# Find process using port 5000
lsof -i :5000  # macOS/Linux
netstat -ano | findstr :5000  # Windows

# Kill the process or change port in .env
PORT=5001
```

#### CORS Errors

**Problem:** `CORS policy: No 'Access-Control-Allow-Origin' header`

**Solution:**
- Add your frontend URL to `CORS_ORIGINS` in `.env`
- For production, update Firebase function configuration

#### Deployment Failures

**Problem:** Deployment fails with timeout or errors

**Solution:**
```bash
# Check Firebase login
firebase login --reauth

# Verify project selection
firebase use team89-chatbot-dev

# Check logs
firebase functions:log

# Try deploying a specific function
firebase deploy --only functions:chat_message
```

### Python Version Issues

**Problem:** Wrong Python version

**Solution:**
```bash
# Check version
python3 --version

# Use specific Python version for venv
python3.12 -m venv venv
```

### Virtual Environment Issues

**Problem:** Can't activate venv or packages not found

**Solution:**
```bash
# Delete and recreate venv
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 📚 Project Structure

```
backend/
├── app/                    # Application code
│   ├── __init__.py
│   ├── routes/            # API route handlers
│   ├── services/          # Business logic
│   └── utils/             # Utility functions
├── tests/                 # Test files
│   ├── test_chat.py
│   └── test_documents.py
├── scripts/               # Utility scripts
├── main.py               # Firebase function entry point
├── app.py                # Local development server
├── requirements.txt      # Python dependencies
├── .env.example         # Environment template
└── README.md            # This file
```

## 📝 Development Tips

1. **Always activate venv** before working:
   ```bash
   source venv/bin/activate
   ```

2. **Keep requirements.txt updated**:
   ```bash
   pip freeze > requirements.txt
   ```

3. **Test before deploying**:
   ```bash
   pytest && firebase deploy --only functions
   ```

4. **Monitor logs during development**:
   ```bash
   firebase functions:log --only chat_message
   ```

5. **Use environment variables** for all sensitive data (never hardcode API keys)

## 🔗 Additional Resources

- [Firebase Functions Documentation](https://firebase.google.com/docs/functions)
- [Gemini API Documentation](https://ai.google.dev/docs)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Main Project README](../README.md)

## 💡 Need Help?

- Check the [main README](../README.md) for general setup
- Review [API Documentation](../docs/API-DOCUMENTATION.md)
- Check Firebase logs: `firebase functions:log`
- Contact Team 89 for project-specific questions

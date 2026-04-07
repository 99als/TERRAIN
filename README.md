# TERRAIN Internal Chatbot

An AI-powered internal chatbot designed for TERRAIN employees to access company documentation and receive intelligent assistance. Built by Team 89 for real-world deployment in TERRAIN's internal systems.

## Table of Contents

- [Project Overview](#project-overview)
- [Key Features](#key-features)
- [Quick Start](#quick-start)
- [Application Screenshots](#application-screenshots)
- [Architecture](#architecture)
- [Technical Implementation](#technical-implementation)
- [Testing](#testing)
- [Feature Comparison](#feature-comparison)
- [Getting Started](#getting-started)
- [Prerequisites](#prerequisites)
- [Backend Setup](#backend-setup)
- [Frontend Setup](#frontend-setup)
- [Running the Application](#running-the-complete-application)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)
- [Additional Documentation](#additional-documentation)
- [Deployment Status](#deployment-status)
- [Cost Efficiency](#cost-efficiency)
- [Project Context](#project-context)

## Project Overview

This is a production-ready AI-powered internal chatbot application designed for TERRAIN employees to access company documentation and receive intelligent assistance. Built by Team 89 from the University of Melbourne as part of a real-world IT project.

This application provides TERRAIN employees with:
- Intelligent document search using natural language queries
- Document management capabilities (view, upload, manage)
- Conversation history tracking and review
- Multi-platform access (web and mobile)

### Key Features

**AI-Powered Chat**: Gemini Pro-based chatbot with RAG (Retrieval-Augmented Generation) for intelligent, context-aware responses

**Document Repository**: Centralized storage for company documentation (PDF, DOCX, TXT) with automatic text and image extraction

**Smart Search**: Semantic search using Gemini embeddings to find relevant information across all documents

**Cross-Platform**: React Native application works seamlessly on web browsers and mobile devices

**Secure Authentication**: Custom password-based authentication with role-based access control

**Role-Based Access**: Employee and admin roles with appropriate permissions and features

**Chat Analytics**: Admin access to conversation logs, usage statistics, and user activity monitoring

**Image Support**: Automatic image extraction from documents with AI-generated descriptions

**Conversation Management**: Persistent chat history with full conversation tracking and retrieval

**Real-time Processing**: Fast document processing and instant chat responses

## Quick Start

**Live Deployment**: https://team89-chatbot-dev.web.app

**Local Development**:
```bash
# Clone and install
git clone https://github.com/hughbuntine/TERRAIN-89.git
cd TERRAIN-89
npm install

# Set up backend (requires Python 3.12+)
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# Set up frontend (requires Node.js 18+)
cd ../frontend/chatbot-app
npm install

# Run the application (from root directory)
cd ../..
npm run dev  # Starts both frontend and backend
```

Visit `http://localhost:19006` to access the app locally.

Full setup instructions are available in the Getting Started section below.

## Application Screenshots

### Web Application - Complete Demo
![Web Application Full Demo](README-MEDIA/WEB-FULL-DEMO.gif)

Complete demonstration of the web application showing login, chat interface, document viewing, and admin features.

### Mobile Native App - Complete Demo
![Mobile Native App Full Demo](README-MEDIA/MOBILE-NATIVE-FULL-DEMO.gif)

Complete demonstration of the mobile native application with full navigation and features.

### Mobile PWA - Complete Demo
![Mobile PWA Full Demo](README-MEDIA/MOBILE-PWA-FULL-DEMO.gif)

Complete demonstration of the Progressive Web App (PWA) version on mobile devices.

## Architecture

### System Overview

![Backend Architecture Overview](docs/uml/UML/UML-images/Backend%20Architecture%20Overview.png)

High-level overview of the backend architecture showing the integration of Firebase services, AI processing, and document management.

### Technology Stack

**Frontend**: React Native 0.81 with Expo 54 (Web + Mobile)

**Backend**: Python 3.12 Firebase Cloud Functions

**Database**: Firebase Firestore for metadata, chat logs, and user data

**Storage**: Firebase Cloud Storage for document files and extracted images

**AI Engine**: Google Gemini Pro for chat responses and Gemini Vision for image descriptions

**Embeddings**: Gemini embeddings API for semantic search

**Authentication**: Custom password-based authentication with role-based access control

**Document Processing**: PyMuPDF and python-docx for text/image extraction

### Key Process Flows

#### Authentication Flow

![Authentication Flow](docs/uml/UML/UML-images/Authentication%20Flow.png)

Secure password-based authentication with role-based access control for employees and administrators.

#### Document Upload & Processing

![Document Upload Flow](docs/uml/UML/UML-images/Document%20Upload%20Flow.png)

Automated document processing pipeline: upload → text/image extraction → AI description → embedding generation → storage.

#### Chat & RAG System

![Chat and RAG Flow](docs/uml/UML/UML-images/Chat%20and%20RAG%20Flow.png)

Intelligent chat system with Retrieval-Augmented Generation (RAG): semantic search → context retrieval → AI response generation.

#### Data Storage Architecture

![Data Storage Architecture](docs/uml/UML/UML-images/Data%20Storage%20Architecture.png)

Comprehensive data organization across Firestore collections and Cloud Storage buckets.

## Technical Implementation

### Completed Features

**Authentication & Security**:
- Custom password-based authentication system
- Role-based access control (Employee & Admin roles)
- Session management with persistent login
- Secure password storage and validation

**Document Management**:
- Multi-format document upload (PDF, DOCX, TXT)
- Automatic text extraction and processing
- Image extraction from PDFs and DOCX files
- AI-powered image description generation using Gemini Vision
- Document storage in Firebase Cloud Storage
- Metadata and content indexing in Firestore
- Document viewing with embedded PDF/DOCX reader
- Document deletion (admin only)

**AI-Powered Chat**:
- Google Gemini Pro integration for intelligent responses
- RAG (Retrieval-Augmented Generation) implementation
- Semantic search using Gemini embeddings
- Context-aware responses based on uploaded documents
- Image reference support in chat responses
- Automatic image display in chat messages
- Multi-document context understanding

**Conversation Management**:
- Automatic conversation creation and tracking
- Message history persistence
- Conversation listing and retrieval
- Full conversation details with all messages
- Response time tracking
- Conversation deletion

**Admin Features**:
- Chat logs viewing for all users
- Analytics and usage statistics
- Document management dashboard
- Password management for user accounts
- User activity monitoring

**Cross-Platform Support**:
- React Native web application (fully responsive)
- Mobile-ready interface (iOS & Android compatible)
- Adaptive layouts for different screen sizes
- Platform-specific optimizations

## Testing

This project maintains a comprehensive testing strategy with 248 automated tests ensuring reliability and code quality.

### Test Coverage Summary

| Test Type | Count | Status |
|-----------|-------|--------|
| Backend Unit Tests | 155 | All Passing |
| Backend Integration Tests | 31 | All Passing |
| Frontend Unit Tests | 62 | All Passing |
| System Test Videos | 4 | Documented |
| **Total Automated Tests** | **248** | **All Passing** |

### Running Tests
```bash
# Run all tests (backend + frontend)
make test

# Run backend tests only
make test-backend
# or
cd backend && PYTHONPATH="$PWD" ./venv/bin/python3.12 -m pytest

# Run frontend tests only
make test-frontend
# or
cd frontend/chatbot-app && npm test

# Run tests with coverage report
cd backend && PYTHONPATH="$PWD" ./venv/bin/python3.12 -m pytest --cov=app --cov-report=html
```

### Test Categories

**Backend Tests (186 total)**:
- Authentication & Authorization (9 tests)
- Document Processing & Management (27 tests)
- Storage Service Operations (20 tests)
- Gemini AI Service Integration (22 tests)
- RAG Search & Embeddings (17 tests)
- Chat Logs & Conversations (14 tests)
- Image Processing & Extraction (14 tests)
- Firebase Integration (11 tests)
- End-to-End Workflows (31 tests)
- Multi-user & Concurrency Scenarios (21 tests)

**Frontend Tests (62 total)**:
- Chat Service API Integration (30 tests)
- Document Service API Integration (27 tests)
- Type Definitions & Validation (3 tests)
- Utility Functions (2 tests)

**System Tests (4 videos)**:
- Complete user authentication flow
- Document upload and management
- Chat with RAG context
- Admin features and conversation logs

### Key Testing Features

- 100% Critical Path Coverage: All essential user workflows tested
- Fast Execution: Complete test suite runs in < 7 seconds
- Continuous Integration: Automated testing on every commit
- Comprehensive Error Scenarios: Network failures, invalid inputs, edge cases
- Real-world Workflows: End-to-end scenarios matching actual usage

### Test Quality Metrics

- Backend tests: 186 tests in 2.83s
- Frontend tests: 62 tests in 3.66s
- Code coverage: High coverage across all critical modules
- Zero failing tests in production

For detailed testing documentation, see [TESTING.md](./docs/TESTING.md).

## Feature Comparison

This application goes beyond a basic chatbot. Here's what makes it production-ready:

| Feature | Basic Chatbot | TERRAIN Chatbot |
|---------|--------------|-----------------|
| AI Responses | Simple Q&A | Context-aware with RAG |
| Document Support | None | PDF, DOCX, TXT |
| Image Handling | None | Extract + AI descriptions |
| Semantic Search | Keyword only | Gemini embeddings |
| Authentication | None | Role-based access |
| Conversation History | Basic | Full tracking + analytics |
| Admin Dashboard | None | Logs, analytics, management |
| Cross-Platform | Web only | Web + Mobile |
| Cost Efficiency | Unknown | ~$0-0.50/month |
| Production Ready | Prototype | Deployed & documented |

### Architecture Details

**Frontend Stack**:
- React Native with Expo for cross-platform compatibility
- TypeScript for type safety
- Navigation using React Navigation
- State management with React hooks

![Frontend Architecture](docs/uml/UML/UML-images/Frontend%20Architecture.png)

Frontend component structure showing navigation, screens, and service integration.

**Backend Stack**:
- Python 3.12 Firebase Cloud Functions
- Firebase Firestore for data persistence
- Firebase Cloud Storage for file management
- Google Gemini Pro for intelligent chat responses
- Google Gemini Vision for image analysis
- Gemini Embeddings API for semantic search
- PyMuPDF (fitz) for PDF processing
- python-docx for DOCX processing
- Custom RAG (Retrieval-Augmented Generation) implementation

**Security Model**:

![Security Model](docs/uml/UML/UML-images/Security%20Model.png)

Multi-layer security implementation with authentication, authorization, and data protection.

**Data Flow**:
1. **User Authentication**: Password validation → Session creation → Role-based access
2. **Document Upload**: File upload → Text/image extraction → Storage (Firebase Storage) → Chunking → Embedding generation → Metadata storage (Firestore)
3. **Chat Processing**: User query → Semantic search → Context retrieval → Gemini AI processing → Response with image references → Display in chat
4. **Image Handling**: Extract from documents → AI description generation → Storage → Link to text chunks → Display in chat responses
5. **Conversation Management**: Message storage → Activity tracking → History retrieval → Analytics

## Getting Started

### Prerequisites

Before setting up the project, ensure you have the following installed:

- **Node.js** (v18 or higher) - [Download](https://nodejs.org/)
- **npm** (comes with Node.js) or **yarn**
- **Python** (v3.12 or higher) - [Download](https://www.python.org/)
- **pip** (comes with Python)
- **Firebase CLI** - Install globally:
```bash
npm install -g firebase-tools
```
- **Git** - [Download](https://git-scm.com/)
- **Google Gemini API Key** - [Get it here](https://makersuite.google.com/app/apikey)

### Project Setup

1. **Clone the repository**
```bash
git clone https://github.com/hughbuntine/TERRAIN-89.git
cd TERRAIN-89
```

2. **Install root dependencies**
```bash
npm install
```

3. **Firebase Setup**
```bash
# Login to Firebase
firebase login

# Select your Firebase project
firebase use team89-chatbot-dev
```

4. **Set up Backend** (see Backend Setup section below)

5. **Set up Frontend** (see Frontend Setup section below)

### Backend Setup

The backend is a Python-based Firebase Cloud Functions application.

#### Installation

1. **Navigate to the backend directory**
```bash
cd backend
```

2. **Create a virtual environment** (recommended)
```bash
# On macOS/Linux
python3 -m venv venv
source venv/bin/activate

# On Windows
python -m venv venv
venv\Scripts\activate
```

3. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

#### Environment Configuration

1. **Create environment file**
```bash
cp .env.example .env
```

2. **Configure environment variables** in `.env`:
```bash
# Required API Keys
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here  # Optional, if using OpenAI

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
PORT=5000

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:19006
```

3. **Set up Firebase Admin credentials**
- Download your Firebase service account key from [Firebase Console](https://console.firebase.google.com/)
- Project Settings → Service Accounts → Generate New Private Key
- Save the JSON file securely (DO NOT commit to git)

#### Running the Backend Locally
```bash
# Make sure you're in the backend directory with venv activated
python app.py

# Or use the Functions Framework
functions-framework --target=chat_message --debug
```

The backend will run on `http://localhost:5000` by default.

#### Backend Testing
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app
```

### Frontend Setup

The frontend is built with React Native and Expo, supporting both web and mobile platforms.

#### Installation

1. **Navigate to the frontend directory**
```bash
cd frontend/chatbot-app
```

2. **Install dependencies**
```bash
npm install
```

#### Configuration

1. **Update API endpoint** (if needed)
- Edit configuration files to point to your backend URL
- For local development: `http://localhost:5000`
- For production: `https://your-firebase-functions-url`

2. **Configure Firebase** (app.json or firebase config)
- Ensure Firebase configuration matches your project

#### Running the Frontend Locally
```bash
# Start the development server
npm start

# Run on web browser
npm run web

# Run on iOS simulator (macOS only)
npm run ios

# Run on Android emulator
npm run android
```

The web app will be available at `http://localhost:19006` (or the port shown in terminal).

#### Frontend Testing
```bash
# Run tests
npm test

# Run tests in watch mode
npm run test:watch
```

### Running the Complete Application

#### Quick Start (Development)

From the **root directory**, you can start both frontend and backend simultaneously:
```bash
# On macOS/Linux
npm run dev

# On Windows
npm run dev:win
```

This will start:
- Backend on `http://localhost:5000`
- Frontend on `http://localhost:19006`

#### Manual Start

**Terminal 1 - Backend**:
```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python app.py
```

**Terminal 2 - Frontend**:
```bash
cd frontend/chatbot-app
npm run web
```

## Deployment

### Deploying to Firebase

#### Deployment Architecture

![Deployment Architecture](docs/uml/UML/UML-images/Deployment%20Architecture.png)

Production deployment structure on Firebase with hosting, functions, and cloud services.

#### Full Deployment (Hosting + Functions)
```bash
# From root directory
npm run deploy
```

This will:
1. Build the frontend for production
2. Deploy to Firebase Hosting
3. Deploy Firebase Cloud Functions

#### Deploy Hosting Only
```bash
npm run deploy:hosting
```

#### Deploy Functions Only
```bash
npm run deploy:functions
```

#### Manual Deployment Steps

1. **Build the frontend**
```bash
cd frontend/chatbot-app
npm run build:web
```

2. **Deploy to Firebase**
```bash
cd ../..  # Back to root directory
firebase deploy
```

### Environment Variables for Production

For production deployment, set environment variables in Firebase:
```bash
# Set Gemini API key
firebase functions:config:set gemini.api_key="your_production_api_key"

# Deploy with new config
firebase deploy --only functions
```

### Deployment Checklist

- [ ] Update CORS origins in `firebase.json` to include production URLs
- [ ] Set production API keys in Firebase config
- [ ] Test all functions in Firebase console
- [ ] Verify Firestore security rules
- [ ] Verify Storage security rules
- [ ] Test frontend deployment on hosting URL
- [ ] Check Firebase quota and billing limits

## Technical Metrics

**Codebase**:
- Backend: ~1,800 lines of Python code
- Frontend: React Native + TypeScript application
- 10+ Firebase Cloud Functions
- Comprehensive test coverage
- Full API documentation

**Performance**:
- Document processing: < 30 seconds for typical documents
- Chat response time: 2-5 seconds average
- Supports documents up to 100 MB
- Handles 100+ page PDFs efficiently
- Semantic search across entire document library

**Scalability**:
- Serverless architecture (Firebase Functions)
- Auto-scaling based on demand
- CDN-backed file delivery
- Optimized database queries
- Efficient embedding storage

**Security**:
- Role-based access control (RBAC)
- CORS protection
- Firebase security rules
- API request validation

## Troubleshooting

### Common Issues

**Backend won't start**:
- Ensure virtual environment is activated
- Check Python version: `python --version` (should be 3.12+)
- Reinstall dependencies: `pip install -r requirements.txt`

**Frontend won't start**:
- Clear Expo cache: `expo start -c`
- Delete node_modules and reinstall: `rm -rf node_modules && npm install`
- Check Node version: `node --version` (should be 18+)

**Firebase deployment fails**:
- Ensure you're logged in: `firebase login`
- Check project selection: `firebase use`
- Verify billing is enabled for Firebase project

**CORS errors**:
- Update CORS_ORIGINS in backend `.env`
- For production, update `firebase.json` env config

## Additional Documentation

- [API Documentation](./docs/API-DOCUMENTATION.md) - Comprehensive API endpoints reference with examples
- [Backend Setup Guide](./backend/README.md) - Detailed backend installation and configuration
- [Frontend Setup Guide](./frontend/chatbot-app/README.md) - Detailed frontend installation and configuration
- [Ongoing Costs Analysis](./docs/ONGOING-COSTS.md) - Detailed Firebase and API cost breakdown
- [Testing Documentation](./docs/TESTING.md) - Test coverage and quality metrics
- [Deployment Summary](./docs/DEPLOYMENT-SUMMARY.md) - Deployment architecture and strategy
- [Handover Document](./docs/HANDOVER-DOCUMENT.md) - Complete client handover guide

### API Reference Overview

![API Reference](docs/uml/UML/UML-images/API%20Reference.png)

Complete API endpoint reference showing all available functions, their purposes, and interactions.

## Deployment Status

**Production Deployment**:
- **Live URL**: https://team89-chatbot-dev.web.app
- **Firebase Project**: team89-chatbot-dev
- **Region**: us-central1
- **Status**: Deployed and operational

**Backend Functions**:
- `upload_document` - Document upload with text/image extraction
- `process_document_images` - AI image description generation
- `reprocess_documents` - Batch document reprocessing
- `get_documents` - Document listing and retrieval
- `delete_document_endpoint` - Document deletion
- `chat_message` - AI chat with RAG
- `get_conversations` - Conversation history
- `get_conversation_details` - Full conversation data
- `get_all_user_conversations` - Admin conversation viewing
- `health_check` - API health monitoring

## Cost Efficiency

**Expected Monthly Costs: $0.00 - $0.50** (for TERRAIN's usage level)

The application is designed to operate almost entirely within Firebase and Google Cloud free tiers:
- Firebase Hosting: Free (within 10.8 GB/month limit)
- Firebase Functions: Free (within 2M invocations/month limit)
- Cloud Storage: Free (within 5 GB + 30 GB bandwidth limit)
- Firestore Database: Free (within 1 GB + 1.5M reads limit)
- Gemini AI: Free (within 1,500 requests/day + 30M tokens/month limit)
- Gemini Embeddings: Free (minimal usage)

See [ONGOING-COSTS.md](./ONGOING-COSTS.md) for detailed cost analysis.

## Team 89

Developed for TERRAIN's internal systems by University of Melbourne Team 89.

## Project Context

**Institution**: University of Melbourne
**Subject**: IT Project (COMP30022)
**Team**: Team 89
**Client**: TERRAIN
**Semester**: Semester 2, 2025
**Project Duration**: 12 weeks

**Deliverables**:
- Production-ready web application
- Cross-platform mobile-ready interface
- Complete API documentation
- Deployment to Firebase (https://team89-chatbot-dev.web.app)
- Comprehensive setup guides (root, backend, frontend)
- Cost analysis for ongoing operations
- Full test suite (248 automated tests) with documentation
- Image extraction and AI description features
- RAG implementation with semantic search

**Project Delivered**: October 2025

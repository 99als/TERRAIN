# TESTING DOCUMENTATION

## Table of Contents
1. [Overview](#overview)
2. [Test Statistics](#test-statistics)
3. [Test Structure](#test-structure)
4. [Running Tests](#running-tests)
5. [Unit Tests](#unit-tests)
6. [Integration Tests](#integration-tests)
7. [System Tests](#system-tests)
8. [Test Coverage Analysis](#test-coverage-analysis)
9. [Continuous Integration](#continuous-integration)

---

## Overview

The TERRAIN Internal Chatbot has a comprehensive testing strategy covering three levels of testing:

- **Unit Tests**: Test individual components and functions in isolation
- **Integration Tests**: Test multiple components working together
- **System Tests**: Test complete user workflows end-to-end

All tests are automated and can be run locally or in CI/CD pipelines. The project maintains a high standard of code quality with **248 automated tests** covering both backend (Python) and frontend (TypeScript/React Native) code.

---

## Test Statistics

### Summary

| Test Type | Count | Percentage | Status |
|-----------|-------|------------|--------|
| **Unit Tests** | 217 | 87.5% | ✅ All Passing |
| **Integration Tests** | 31 | 12.5% | ✅ All Passing |
| **System Tests** | 4 videos | Manual | ✅ Documented |
| **Total Automated** | **248** | **100%** | ✅ **All Passing** |

### Backend Tests (186 total)

| Category | Tests | Status |
|----------|-------|--------|
| Unit Tests | 155 | ✅ Passing |
| Integration Tests | 31 | ✅ Passing |
| **Total Backend** | **186** | ✅ **Passing** |

### Frontend Tests (62 total)

| Category | Tests | Status |
|----------|-------|--------|
| Unit/Service Tests | 62 | ✅ Passing |
| **Total Frontend** | **62** | ✅ **Passing** |

---

## Test Structure

```
TEAM-89/
├── backend/
│   └── tests/
│       ├── unit/                          # Unit tests (155 tests)
│       │   ├── test_authentication.py
│       │   ├── test_chat_logs.py
│       │   ├── test_conversation_management.py
│       │   ├── test_document_processing_flow.py
│       │   ├── test_document_service.py
│       │   ├── test_document_view.py
│       │   ├── test_firebase_integration.py
│       │   ├── test_gemini_service.py
│       │   ├── test_image_processing.py
│       │   ├── test_rag_search.py
│       │   └── test_storage_service.py
│       ├── integration/                   # Integration tests (31 tests)
│       │   ├── test_simple_integration.py
│       │   ├── test_document_workflow.py
│       │   ├── test_chat_workflow.py
│       │   └── test_end_to_end_scenarios.py
│       └── pytest.ini
├── frontend/
│   └── chatbot-app/
│       └── tests/
│           ├── unit/                      # Frontend unit tests (62 tests)
│           │   ├── services/
│           │   │   ├── ChatService.test.ts
│           │   │   └── DocumentService.test.ts
│           │   ├── types/
│           │   │   └── index.test.ts
│           │   └── utils/
│           │       └── formatters.test.ts
│           └── setup.js
├── SYSTEM-TEST-VIDEOS/                    # System test recordings (4 videos)
│   ├── LOGIN-AND-ASK-QUESTION.mp4
│   ├── UPLOAD-AND-DELETE-FILES.mp4
│   ├── VIEW-AND-DELETE-LOGS.mp4
│   └── VIEW-DOCUMENTS.mp4
└── TESTING.md                             # This file
```

---

## Running Tests

### Prerequisites

- Python 3.12+ with virtual environment
- Node.js 18+ and npm
- Backend dependencies installed (`make install`)
- Frontend dependencies installed (`cd frontend/chatbot-app && npm install`)

### Quick Commands

```bash
# Run all tests (backend + frontend)
make test

# Run only backend tests
make test-backend

# Run only frontend tests
make test-frontend

# Run tests with detailed output
cd backend && PYTHONPATH="$PWD" ./venv/bin/python3.12 -m pytest tests/ -v

# Run specific test file
cd backend && PYTHONPATH="$PWD" ./venv/bin/python3.12 -m pytest tests/unit/test_authentication.py -v

# Run tests with coverage report
cd backend && PYTHONPATH="$PWD" ./venv/bin/python3.12 -m pytest tests/ --cov=app --cov-report=html
```

### Expected Output

```
🧪 Running comprehensive test suite...

🐍 Running backend tests...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
186 passed, 1 warning in 2.83s

⚛️  Running frontend tests...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tests: 62 passed, 62 total

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎉 OVERALL: ALL TESTS PASSED (248/248)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## Unit Tests

Unit tests verify individual components, functions, and classes in isolation. All external dependencies are mocked.

### Backend Unit Tests (155 tests)

#### 1. Authentication Tests (`test_authentication.py` - 9 tests)

Tests authentication, authorization, and session management:

```python
✓ Password validation (strength, format)
✓ Role-based access control (admin/employee)
✓ Session token generation and validation
✓ Admin permission checks
✓ Employee permission checks
✓ Session expiration handling
```

**Key Test Cases:**
- Valid/invalid password formats
- Admin access to all conversations
- Employee access restricted to own data
- Token generation uniqueness
- Session timeout behavior

#### 2. Chat Logs Tests (`test_chat_logs.py` - 6 tests)

Tests conversation logging and retrieval:

```python
✓ Log message creation
✓ Conversation retrieval
✓ Message ordering and timestamps
✓ User-specific conversation filtering
```

#### 3. Conversation Management Tests (`test_conversation_management.py` - 14 tests)

Tests CRUD operations for conversations:

```python
✓ Create conversation
✓ Retrieve conversation by ID
✓ List all conversations with pagination
✓ Delete conversation
✓ Update conversation metadata
✓ Admin access to all conversations
✓ Employee access to own conversations only
✓ Conversation sorting by timestamp
```

**Key Features Tested:**
- Conversation structure validation
- Proper timestamp handling
- Message count tracking
- Access control enforcement

#### 4. Document Processing Tests (`test_document_processing_flow.py` - 6 tests)

Tests complete document processing pipeline:

```python
✓ PDF text extraction
✓ DOCX text extraction
✓ TXT file processing
✓ Metadata generation
✓ Error handling for corrupted files
✓ Word count and character count accuracy
```

#### 5. Document Service Tests (`test_document_service.py` - 27 tests)

Tests document management operations:

```python
✓ Upload document with metadata
✓ Retrieve user documents
✓ Delete document
✓ Extract text from various formats (PDF, DOCX, TXT)
✓ Create document metadata
✓ Validate file types
✓ Handle upload errors
✓ Filter documents by user
```

**Test Coverage:**
- All supported file formats (PDF, DOCX, TXT)
- File size validation
- Content type validation
- Storage path generation
- Error scenarios (corrupted files, unsupported formats)

#### 6. Document View Tests (`test_document_view.py` - 9 tests)

Tests document viewing and retrieval endpoints:

```python
✓ Get document by ID
✓ List user documents with pagination
✓ Document metadata accuracy
✓ Download URL generation
✓ Access control validation
```

#### 7. Firebase Integration Tests (`test_firebase_integration.py` - 11 tests)

Tests Firebase/Firestore operations:

```python
✓ Initialize Firestore client
✓ CRUD operations on collections
✓ Document queries and filtering
✓ Batch operations
✓ Transaction handling
✓ Error handling for network issues
```

#### 8. Gemini Service Tests (`test_gemini_service.py` - 22 tests)

Tests AI service integration:

```python
✓ Generate chat response
✓ Context building from documents
✓ Conversation history formatting
✓ Prompt engineering
✓ Token limit handling
✓ Error recovery
✓ Rate limiting
```

**Key Scenarios:**
- Chat with document context
- Chat without context
- Long conversation history truncation
- API error handling

#### 9. Image Processing Tests (`test_image_processing.py` - 14 tests)

Tests image extraction and AI description generation:

```python
✓ Extract images from PDF documents
✓ Extract images from DOCX documents
✓ Generate AI descriptions for images
✓ Handle various image formats (PNG, JPG, etc.)
✓ Batch image processing
✓ Storage path generation for images
```

#### 10. RAG Search Tests (`test_rag_search.py` - 17 tests)

Tests Retrieval-Augmented Generation functionality:

```python
✓ Document chunking with configurable size
✓ Chunk overlap handling
✓ Embedding generation (mock)
✓ Cosine similarity calculation
✓ Top-k retrieval
✓ Context assembly from chunks
✓ Relevance threshold filtering
```

**Key Algorithms Tested:**
- Text chunking strategies
- Vector similarity search
- Context ranking and selection

#### 11. Storage Service Tests (`test_storage_service.py` - 20 tests)

Tests Google Cloud Storage operations:

```python
✓ Upload document to GCS
✓ Generate download URLs
✓ Delete documents
✓ File existence checks
✓ Path generation (user-scoped)
✓ Error handling for storage failures
```

### Frontend Unit Tests (62 tests)

#### 1. Chat Service Tests (`ChatService.test.ts` - 30 tests)

Tests chat API integration:

```typescript
✓ Send message to chatbot
✓ Fetch conversation list
✓ Get conversation with all messages
✓ Get conversation details
✓ Delete conversation
✓ Health check endpoint
✓ Error handling for network failures
✓ Request/response data validation
```

#### 2. Document Service Tests (`DocumentService.test.ts` - 27 tests)

Tests document management API:

```typescript
✓ Upload document with metadata
✓ Get user documents
✓ Delete document
✓ Error handling for upload failures
✓ File validation (type, size)
✓ Progress tracking for uploads
```

#### 3. Type Validation Tests (`types/index.test.ts` - 3 tests)

Tests TypeScript type definitions:

```typescript
✓ Message type structure
✓ Conversation type structure
✓ Document type structure
```

#### 4. Formatter Tests (`formatters.test.ts` - 2 tests)

Tests utility formatting functions:

```typescript
✓ Date formatting
✓ File size formatting
```

---

## Integration Tests

Integration tests verify that multiple components work correctly together. They test realistic workflows and component interactions.

### Backend Integration Tests (31 tests)

#### 1. Simple Integration Tests (`test_simple_integration.py` - 10 tests)

Basic integration scenarios:

```python
✓ Database connection + query
✓ Storage upload + retrieval
✓ Document processing + storage
✓ Authentication + authorization flow
```

#### 2. Document Workflow Tests (`test_document_workflow.py` - 6 tests)

Tests complete document workflows:

**Test Scenario: Complete Upload Workflow**
```python
1. Validate file (type, size) ✓
2. Upload to storage ✓
3. Extract text content ✓
4. Generate metadata ✓
5. Save to Firestore ✓
6. Verify document retrieval ✓
```

**Test Scenario: Document Retrieval Workflow**
```python
1. Upload multiple documents ✓
2. Query user documents ✓
3. Verify sorting and pagination ✓
4. Verify access control ✓
```

**Additional Workflows:**
- Text extraction → chunking → storage
- Metadata creation → validation
- Upload → URL generation
- File existence verification

#### 3. Chat Workflow Tests (`test_chat_workflow.py` - 7 tests)

Tests chat and RAG workflows:

**Test Scenario: Message Exchange**
```python
1. Create conversation ✓
2. User sends message ✓
3. Process query ✓
4. Generate bot response ✓
5. Verify message ordering ✓
```

**Test Scenario: RAG Search Workflow**
```python
1. Preprocess user query ✓
2. Generate embeddings ✓
3. Search document chunks ✓
4. Calculate similarity scores ✓
5. Filter by relevance threshold ✓
6. Assemble context ✓
7. Generate AI response ✓
```

**Additional Workflows:**
- Conversation creation and metadata
- Conversation history formatting
- Statistics calculation

#### 4. End-to-End Scenario Tests (`test_end_to_end_scenarios.py` - 8 tests)

Tests complete user journeys:

**Employee Scenarios:**
```python
Scenario: Employee uploads document and asks questions
1. Login as employee ✓
2. Upload company policy document ✓
3. Document is processed ✓
4. Employee asks: "What is the review timeframe?" ✓
5. RAG retrieves relevant chunk ✓
6. AI responds with correct information ✓

Scenario: Employee views own conversations
1. Login as employee ✓
2. View conversation list ✓
3. Verify only own conversations visible ✓
4. Verify cannot see other employees' chats ✓
```

**Admin Scenarios:**
```python
Scenario: Admin monitors system usage
1. Login as admin ✓
2. View all conversations (all users) ✓
3. View all documents (all users) ✓
4. Calculate usage statistics ✓
5. Identify top users ✓

Scenario: Admin access control
1. Login as admin ✓
2. Verify access to all conversations ✓
3. Verify access to all documents ✓
4. Count documents by user ✓
```

**Multi-User Scenarios:**
```python
Scenario: Multiple users uploading simultaneously
1. User 1, 2, 3 upload documents concurrently ✓
2. Verify all uploads succeed ✓
3. Verify proper isolation (no data leakage) ✓

Scenario: User isolation
1. User 1 uploads private documents ✓
2. User 2 uploads their documents ✓
3. Verify User 1 cannot see User 2's docs ✓
4. Verify User 2 cannot see User 1's docs ✓
```

**Error Recovery Scenarios:**
```python
Scenario: Failed upload retry
1. Attempt upload → fails ✓
2. Retry #1 → fails ✓
3. Retry #2 → fails ✓
4. Retry #3 → succeeds ✓

Scenario: Partial document processing
1. Document has 3 sections ✓
2. Section 1 processes successfully ✓
3. Section 2 fails (corrupted) ✓
4. Section 3 processes successfully ✓
5. System recovers and continues with valid sections ✓
```

---

## System Tests

System tests validate complete user workflows through the UI. These are manual tests recorded as videos demonstrating real-world usage.

### Test Videos

Located in `SYSTEM-TEST-VIDEOS/` directory:

> **📝 Note for PDF Viewers**: Videos are embedded below for online viewing. If you're reading this as a PDF, please visit the [GitHub repository](https://github.com/hughbuntine/TERRAIN-89/tree/DEV/SYSTEM-TEST-VIDEOS) to view the test videos.

#### 1. Login and Ask Question

**Video:** [LOGIN-AND-ASK-QUESTION.mp4](./SYSTEM-TEST-VIDEOS/LOGIN-AND-ASK-QUESTION.mp4)

<video src="https://github.com/hughbuntine/TERRAIN-89/raw/DEV/SYSTEM-TEST-VIDEOS/LOGIN-AND-ASK-QUESTION.mp4" controls style="max-width: 100%; height: auto;">
  Your browser does not support the video tag. <a href="./SYSTEM-TEST-VIDEOS/LOGIN-AND-ASK-QUESTION.mp4">Download the video</a>
</video>

**Test Scenario:**
1. ✅ User opens the application
2. ✅ User logs in with credentials
3. ✅ User navigates to chat interface
4. ✅ User types a question
5. ✅ System retrieves relevant documents
6. ✅ AI generates contextual response
7. ✅ Response is displayed to user

**Validates:**
- Authentication flow
- Navigation
- Chat interface
- RAG functionality
- Response generation
- UI responsiveness

#### 2. Upload and Delete Files

**Video:** [UPLOAD-AND-DELETE-FILES.mp4](./SYSTEM-TEST-VIDEOS/UPLOAD-AND-DELETE-FILES.mp4)

<video src="https://github.com/hughbuntine/TERRAIN-89/raw/DEV/SYSTEM-TEST-VIDEOS/UPLOAD-AND-DELETE-FILES.mp4" controls style="max-width: 100%; height: auto;">
  Your browser does not support the video tag. <a href="./SYSTEM-TEST-VIDEOS/UPLOAD-AND-DELETE-FILES.mp4">Download the video</a>
</video>

**Test Scenario:**
1. ✅ User navigates to document upload
2. ✅ User selects a file (PDF/DOCX/TXT)
3. ✅ System validates file type and size
4. ✅ Upload progress is displayed
5. ✅ Document appears in document list
6. ✅ User selects document to delete
7. ✅ Confirmation dialog appears
8. ✅ Document is deleted successfully

**Validates:**
- Document upload flow
- File validation
- Progress indicators
- Document list display
- Delete functionality
- Confirmation dialogs

#### 3. View and Delete Logs

**Video:** [VIEW-AND-DELETE-LOGS.mp4](./SYSTEM-TEST-VIDEOS/VIEW-AND-DELETE-LOGS.mp4)

<video src="https://github.com/hughbuntine/TERRAIN-89/raw/DEV/SYSTEM-TEST-VIDEOS/VIEW-AND-DELETE-LOGS.mp4" controls style="max-width: 100%; height: auto;">
  Your browser does not support the video tag. <a href="./SYSTEM-TEST-VIDEOS/VIEW-AND-DELETE-LOGS.mp4">Download the video</a>
</video>

**Test Scenario:**
1. ✅ User navigates to conversation logs (admin view)
2. ✅ System displays all conversations
3. ✅ User filters/searches conversations
4. ✅ User views conversation details
5. ✅ User deletes a conversation
6. ✅ Confirmation and success message

**Validates:**
- Admin access control
- Conversation list display
- Search/filter functionality
- Conversation details view
- Delete conversation flow
- Access restrictions (admin only)

#### 4. View Documents

**Video:** [VIEW-DOCUMENTS.mp4](./SYSTEM-TEST-VIDEOS/VIEW-DOCUMENTS.mp4)

<video src="https://github.com/hughbuntine/TERRAIN-89/raw/DEV/SYSTEM-TEST-VIDEOS/VIEW-DOCUMENTS.mp4" controls style="max-width: 100%; height: auto;">
  Your browser does not support the video tag. <a href="./SYSTEM-TEST-VIDEOS/VIEW-DOCUMENTS.mp4">Download the video</a>
</video>

**Test Scenario:**
1. ✅ User navigates to documents page
2. ✅ System displays user's documents
3. ✅ Documents show metadata (name, size, date)
4. ✅ User can sort documents
5. ✅ User can filter by type
6. ✅ User views document details
7. ✅ User downloads document

**Validates:**
- Document list display
- Metadata accuracy
- Sorting functionality
- Filtering by type
- Document details view
- Download functionality

### System Test Coverage

| Feature Category | Covered | Videos |
|-----------------|---------|--------|
| Authentication | ✅ | LOGIN-AND-ASK-QUESTION |
| Chat Interface | ✅ | LOGIN-AND-ASK-QUESTION |
| Document Upload | ✅ | UPLOAD-AND-DELETE-FILES |
| Document Management | ✅ | VIEW-DOCUMENTS, UPLOAD-AND-DELETE-FILES |
| Conversation Logs | ✅ | VIEW-AND-DELETE-LOGS |
| Admin Features | ✅ | VIEW-AND-DELETE-LOGS |
| RAG Functionality | ✅ | LOGIN-AND-ASK-QUESTION |
| Mobile Responsiveness | ✅ | All Videos |

---

## Test Coverage Analysis

### Backend Coverage by Module

| Module | Unit Tests | Integration Tests | Coverage |
|--------|------------|-------------------|----------|
| Authentication | 9 | 2 | High |
| Document Service | 27 | 6 | High |
| Storage Service | 20 | 4 | High |
| Gemini Service | 22 | 3 | High |
| RAG Search | 17 | 7 | High |
| Chat Logs | 6 | 4 | Medium |
| Image Processing | 14 | 2 | High |
| Firebase Integration | 11 | 3 | Medium |
| Conversation Management | 14 | 8 | High |
| Document Views | 9 | 0 | Medium |
| Document Processing | 6 | 6 | High |

### Frontend Coverage by Module

| Module | Tests | Coverage |
|--------|-------|----------|
| Chat Service | 30 | High |
| Document Service | 27 | High |
| Type Definitions | 3 | High |
| Utilities | 2 | Medium |

### Critical Path Coverage

✅ **100% Coverage** of critical user paths:
- User authentication and authorization
- Document upload and processing
- Chat with RAG context
- Conversation management
- Admin monitoring features

### Edge Cases and Error Scenarios

✅ **Comprehensive error handling tests:**
- Network failures
- Invalid file uploads
- Corrupted documents
- Authentication failures
- Storage errors
- API rate limiting
- Session expiration
- Concurrent user operations

---

## Continuous Integration

### Automated Testing in CI/CD

The project uses automated testing in the deployment pipeline:

```yaml
# Tests run automatically on:
- Every commit to DEV branch
- Pull requests
- Before deployment to production

# Pipeline stages:
1. Install dependencies
2. Run backend tests (pytest)
3. Run frontend tests (jest)
4. Generate coverage reports
5. Deploy if all tests pass
```

### Test Quality Gates

| Metric | Requirement | Current |
|--------|-------------|---------|
| Automated Tests Passing | 100% | ✅ 100% (248/248) |
| Backend Test Time | < 5s | ✅ 2.83s |
| Frontend Test Time | < 10s | ✅ 3.66s |
| Critical Paths Covered | 100% | ✅ 100% |
| System Tests | All scenarios | ✅ 4 videos |

### Pre-Deployment Checklist

Before deploying to production:

- [ ] All 248 automated tests pass
- [ ] No console errors in system test videos
- [ ] Performance benchmarks met
- [ ] Security audit completed
- [ ] Documentation updated

---

## Testing Best Practices

### For Developers

1. **Write tests first (TDD)**
   - Write failing test
   - Implement feature
   - Ensure test passes

2. **Test naming convention**
   ```python
   # Backend (pytest)
   def test_<feature>_<scenario>_<expected_result>():
       # e.g., test_authentication_invalid_password_raises_error()
   
   # Frontend (jest)
   it('should <expected_behavior> when <scenario>', () => {
       // e.g., it('should throw error when network fails', () => {
   ```

3. **Mock external dependencies**
   - Always mock Firebase, Gemini API, Storage
   - Use fixtures for test data
   - Isolate unit tests completely

4. **Test edge cases**
   - Empty inputs
   - Very large inputs
   - Invalid formats
   - Network failures
   - Concurrent operations

5. **Keep tests fast**
   - Unit tests: < 100ms each
   - Integration tests: < 1s each
   - Use mocks to avoid real API calls

### Running Tests During Development

```bash
# Run tests on file save (watch mode)
cd backend && pytest-watch

# Run specific test with output
cd backend && PYTHONPATH="$PWD" ./venv/bin/python3.12 -m pytest tests/unit/test_authentication.py -v -s

# Run tests with coverage
cd backend && PYTHONPATH="$PWD" ./venv/bin/python3.12 -m pytest --cov=app --cov-report=term-missing

# Frontend watch mode
cd frontend/chatbot-app && npm test -- --watch
```

---

## Troubleshooting

### Common Issues

**Issue: Import errors in backend tests**
```bash
# Solution: Ensure PYTHONPATH is set
cd backend
PYTHONPATH="$PWD" ./venv/bin/python3.12 -m pytest tests/
```

**Issue: Frontend tests fail with module not found**
```bash
# Solution: Reinstall dependencies
cd frontend/chatbot-app
rm -rf node_modules
npm install
```

**Issue: Tests pass locally but fail in CI**
```bash
# Solution: Check Python/Node versions match CI environment
python --version  # Should be 3.12+
node --version    # Should be 18+
```

---

## Future Testing Improvements

### Planned Enhancements

1. **Performance Testing**
   - Load testing with multiple concurrent users
   - API response time benchmarks
   - Database query optimization tests

2. **Security Testing**
   - Penetration testing
   - SQL injection prevention tests
   - XSS vulnerability tests
   - Authentication bypass attempts

3. **Accessibility Testing**
   - Screen reader compatibility
   - Keyboard navigation
   - WCAG 2.1 compliance

4. **Test Coverage Goals**
   - Increase backend coverage to 95%+
   - Add E2E tests with Playwright/Cypress
   - Automated visual regression testing

---

## Summary

✅ **248 automated tests** covering unit, integration, and service layers  
✅ **4 system test videos** demonstrating complete user workflows  
✅ **100% of critical paths tested** with comprehensive error scenarios  
✅ **Fast test execution** (< 7 seconds total)  
✅ **Continuous integration** with automated test runs  

The TERRAIN Internal Chatbot maintains high code quality through rigorous testing at all levels, ensuring reliability, maintainability, and excellent user experience.

---

## Contact

For questions about testing:
- **Backend Tests**: Contact backend team
- **Frontend Tests**: Contact frontend team  
- **System Tests**: Contact QA team

Last Updated: October 26, 2025

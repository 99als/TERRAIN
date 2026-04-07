# TERRAIN Chatbot - API Documentation

## 📋 Overview

This document provides comprehensive documentation for all backend API endpoints in the TERRAIN Internal Chatbot application. All endpoints are deployed as Firebase Cloud Functions.

**Base URL (Production):**
```
https://us-central1-team89-chatbot-dev.cloudfunctions.net/
```

**CORS Policy:**
- Allowed Origins: `https://team89-chatbot-dev.web.app`, `https://team89-chatbot-dev.firebaseapp.com`
- Allowed Methods: `GET, POST, DELETE, OPTIONS`
- Allowed Headers: `Content-Type, Authorization`

### API Architecture Overview

<p align="center">
<img src="uml/UML/UML-images/API Reference.png" width="800" alt="API Reference"/>
</p>

*Complete API endpoint reference showing all available functions, their purposes, and interactions between frontend and backend services.*

---

## 🔐 Authentication

Currently, the application uses password-based authentication with role-based access control:
- **Employee Role**: Limited access to chat and document viewing
- **Admin Role**: Full access including document management, conversation logs, and password management

### User Roles & Permissions

<p align="center">
<img src="uml/UML/UML-images/Authentication Flow.png" width="700" alt="User Roles and Permissions"/>
</p>

*Role-based access control showing Employee and Admin permission levels and upgrade path.*

---

## 📚 API Endpoints

### 1. Health Check

**Endpoint:** `GET /health_check`

**Description:** Check if the API is running and healthy

**Request:**
```bash
curl -X GET https://us-central1-team89-chatbot-dev.cloudfunctions.net/health_check
```

**Response:**
```json
{
  "status": "healthy",
  "message": "API is running",
  "version": "1.0.0"
}
```

---

### 2. Upload Document

**Endpoint:** `POST /upload_document`

**Description:** Upload a document (PDF, DOCX, TXT) to the system. The document will be:
1. Stored in Firebase Storage
2. Metadata saved to Firestore
3. Text extracted and processed for RAG (Retrieval-Augmented Generation)
4. Images extracted (from PDFs and DOCX) with AI-generated descriptions
5. Content chunked for efficient retrieval

#### Document Upload Flow

<p align="center">
<img src="uml/UML/UML-images/Document Upload Flow.png" width="700" alt="Document Upload Flow"/>
</p>

*Complete document upload and processing pipeline showing file storage, text extraction, image processing, and RAG preparation.*

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "filename": "company-policy.pdf",
  "contentType": "application/pdf",
  "content": "base64_encoded_file_content",
  "userId": "user123"
}
```

**Parameters:**
- `filename` (string, required): Original filename with extension
- `contentType` (string, required): MIME type of the file
  - Supported: `application/pdf`, `application/vnd.openxmlformats-officedocument.wordprocessingml.document`, `text/plain`
- `content` (string, required): Base64-encoded file content
- `userId` (string, optional): User ID who uploaded the document (defaults to "anonymous")

**Response (201 Created):**
```json
{
  "message": "Document uploaded successfully",
  "document_id": "doc_abc123xyz",
  "filename": "company-policy.pdf",
  "file_size": 1048576,
  "word_count": 1250,
  "character_count": 7500,
  "upload_date": "2025-10-19T10:30:00Z",
  "download_url": "https://storage.googleapis.com/...",
  "rag_processing": "success",
  "has_text_content": true,
  "has_images": true,
  "image_count": 5
}
```

**Errors:**
- `400`: Missing required fields or invalid file type/size
- `500`: Upload or processing failed

**File Size Limit:** 100MB

---

### 3. Get Documents

**Endpoint:** `GET /get_documents`

**Description:** Retrieve a list of uploaded documents with metadata and statistics

**Query Parameters:**
- `userId` (string, optional): Filter documents by user ID
- `limit` (integer, optional): Maximum number of documents to return (default: 50)

**Request:**
```bash
curl -X GET "https://us-central1-team89-chatbot-dev.cloudfunctions.net/get_documents?userId=user123&limit=20"
```

**Response:**
```json
{
  "documents": [
    {
      "id": "doc_abc123",
      "filename": "company-policy.pdf",
      "content_type": "application/pdf",
      "file_size": 1048576,
      "word_count": 1250,
      "character_count": 7500,
      "upload_date": "2025-10-19T10:30:00Z",
      "user_id": "user123",
      "download_url": "https://storage.googleapis.com/...",
      "storage_path": "documents/user123/company-policy.pdf",
      "status": "completed",
      "is_taught": true,
      "has_images": true,
      "image_count": 5
    }
  ],
  "stats": {
    "total_documents": 15,
    "total_size": 52428800,
    "file_types": {
      "application/pdf": 10,
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document": 3,
      "text/plain": 2
    },
    "status_counts": {
      "processing": 0,
      "completed": 15,
      "failed": 0
    }
  }
}
```

---

### 4. Delete Document

**Endpoint:** `DELETE /delete_document_endpoint`

**Description:** Delete a document from both Storage and Firestore, including all associated chunks and images

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "document_id": "doc_abc123",
  "userId": "user123",
  "userRole": "admin"
}
```

**Parameters:**
- `document_id` (string, required): ID of the document to delete
- `userId` (string, optional): User ID requesting deletion
- `userRole` (string, optional): User's role (admin/employee)

**Response:**
```json
{
  "message": "Document deleted successfully",
  "document_id": "doc_abc123",
  "chunks_deleted": true
}
```

**Errors:**
- `404`: Document not found
- `500`: Deletion failed

---

### 5. Chat Message

**Endpoint:** `POST /chat_message`

**Description:** Send a message to the AI chatbot and receive a response. The chatbot uses RAG to provide accurate answers based on uploaded documents.

#### Chat and RAG Flow

<p align="center">
<img src="uml/UML/UML-images/Chat and RAG Flow.png" width="700" alt="Chat and RAG Flow"/>
</p>

*Intelligent chat system with Retrieval-Augmented Generation (RAG): semantic search → context retrieval → AI response generation using Gemini.*

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "message": "What is the company's vacation policy?",
  "userId": "user123",
  "conversation_id": "conv_abc123xyz"
}
```

**Parameters:**
- `message` (string, required): User's question or message
- `userId` (string, optional): User ID (defaults to "admin")
- `conversation_id` (string, optional): Conversation ID to continue an existing conversation. If not provided, a new conversation is created.

**Response:**
```json
{
  "response": "Based on the company policy document, employees receive 15 days of vacation per year...",
  "conversation_id": "conv_abc123xyz",
  "conversation": [
    {
      "role": "user",
      "content": "What is the company's vacation policy?"
    },
    {
      "role": "assistant",
      "content": "Based on the company policy document, employees receive 15 days of vacation per year..."
    }
  ],
  "timestamp": "2025-10-19T10:35:00Z",
  "image_references": [
    {
      "image_id": "page_1_img_0",
      "description": "Organization chart showing vacation approval hierarchy",
      "storage_url": "https://storage.googleapis.com/...",
      "page_number": 1
    }
  ]
}
```

---

### 6. Get Conversations

**Endpoint:** `GET /chat_message?action=get_conversations`

**Description:** Retrieve a list of recent conversations for a user

**Query Parameters:**
- `action` (string, required): Must be "get_conversations"
- `userId` (string, optional): User ID (defaults to "admin")
- `limit` (integer, optional): Maximum conversations to return (default: 50)
- `messageLimit` (integer, optional): Number of messages per conversation (default: 5, 0 for all)

**Request:**
```bash
curl -X GET "https://us-central1-team89-chatbot-dev.cloudfunctions.net/chat_message?action=get_conversations&userId=user123&limit=20"
```

**Response:**
```json
{
  "conversations": [
    {
      "id": "conv_abc123",
      "userId": "user123",
      "startTime": "2025-10-19T09:00:00Z",
      "lastActivity": "2025-10-19T10:35:00Z",
      "messageCount": 8,
      "status": "active",
      "summary": "What is the company's vacation policy?",
      "avgResponseTime": 1250,
      "messages": [
        {
          "id": "msg_001",
          "text": "What is the company's vacation policy?",
          "isUser": true,
          "timestamp": "2025-10-19T09:00:00Z",
          "responseTime": null
        },
        {
          "id": "msg_002",
          "text": "Based on the company policy document...",
          "isUser": false,
          "timestamp": "2025-10-19T09:00:02Z",
          "responseTime": 1250
        }
      ]
    }
  ],
  "total": 15
}
```

---

### 7. Get Full Conversation

**Endpoint:** `GET /chat_message?action=get_conversation_full`

**Description:** Get a single conversation with all messages

**Query Parameters:**
- `action` (string, required): Must be "get_conversation_full"
- `conversationId` (string, required): Conversation ID
- `userId` (string, optional): User ID (defaults to "admin")

**Request:**
```bash
curl -X GET "https://us-central1-team89-chatbot-dev.cloudfunctions.net/chat_message?action=get_conversation_full&conversationId=conv_abc123"
```

**Response:**
```json
{
  "id": "conv_abc123",
  "userId": "user123",
  "startTime": "2025-10-19T09:00:00Z",
  "lastActivity": "2025-10-19T10:35:00Z",
  "messageCount": 8,
  "status": "active",
  "summary": "What is the company's vacation policy?",
  "avgResponseTime": 1250,
  "messages": [
    // All messages in the conversation
  ]
}
```

---

### 8. Delete Conversation

**Endpoint:** `GET /chat_message?action=delete_conversation`

**Description:** Delete a specific conversation and all its messages

**Query Parameters:**
- `action` (string, required): Must be "delete_conversation"
- `conversationId` (string, required): Conversation ID to delete
- `userId` (string, optional): User ID (defaults to "admin")

**Request:**
```bash
curl -X GET "https://us-central1-team89-chatbot-dev.cloudfunctions.net/chat_message?action=delete_conversation&conversationId=conv_abc123"
```

**Response:**
```json
{
  "message": "Conversation deleted successfully"
}
```

---

### 9. Get All User Conversations (Admin)

**Endpoint:** `GET /get_all_user_conversations`

**Description:** Retrieve conversations from all users (admin only). Used for analytics and monitoring.

**Query Parameters:**
- `limit` (integer, optional): Maximum conversations to return (default: 50)
- `debug` (boolean, optional): Include debug information (default: false)

**Request:**
```bash
curl -X GET "https://us-central1-team89-chatbot-dev.cloudfunctions.net/get_all_user_conversations?limit=100"
```

**Response:**
```json
{
  "conversations": [
    // Array of conversations from all users
  ],
  "total": 150
}
```

---

### 10. Delete Conversations by Time

**Endpoint:** `DELETE /delete_conversations_by_time`

**Description:** Delete conversations older than a specified time period

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "timeValue": 30,
  "timePeriod": "day"
}
```

**Parameters:**
- `timeValue` (integer, required): Number of time periods (1-100)
- `timePeriod` (string, required): Time unit - "day", "week", "month", or "year"

**Response:**
```json
{
  "message": "Successfully deleted 25 conversations",
  "deletedCount": 25,
  "checkedCount": 150,
  "cutoffTime": "2025-09-19T10:00:00Z",
  "currentTime": "2025-10-19T10:00:00Z",
  "debugInfo": [
    {
      "id": "conv_001",
      "userId": "user123",
      "lastActivity": "2025-08-15T09:00:00Z",
      "ageDays": 65.04,
      "willDelete": true
    }
  ]
}
```

---

### 11. Delete All Conversations

**Endpoint:** `DELETE /delete_all_conversations`

**Description:** Delete all conversations from all users (use with caution!)

**Request:**
```bash
curl -X DELETE https://us-central1-team89-chatbot-dev.cloudfunctions.net/delete_all_conversations
```

**Response:**
```json
{
  "message": "Successfully deleted all 150 conversations",
  "deletedCount": 150
}
```

---

### 12. Get Passwords (Admin)

**Endpoint:** `GET /get_passwords`

**Description:** Retrieve current employee and admin passwords from Firestore

**Request:**
```bash
curl -X GET https://us-central1-team89-chatbot-dev.cloudfunctions.net/get_passwords
```

**Response:**
```json
{
  "employeePassword": "emp123",
  "adminPassword": "adm456",
  "lastModified": "2025-10-15T14:30:00Z",
  "modifiedBy": "admin-user"
}
```

---

### 13. Update Passwords (Admin)

**Endpoint:** `POST /update_passwords`

**Description:** Update employee and admin passwords

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "employeePassword": "new_emp_password",
  "adminPassword": "new_adm_password",
  "modifiedBy": "admin-user"
}
```

**Parameters:**
- `employeePassword` (string, required): New employee password (min 3 characters)
- `adminPassword` (string, required): New admin password (min 3 characters)
- `modifiedBy` (string, optional): Identifier of who made the change

**Response:**
```json
{
  "message": "Passwords updated successfully",
  "modifiedBy": "admin-user"
}
```

**Errors:**
- `400`: Passwords too short, missing, or identical

---

### 14. Reprocess Documents

**Endpoint:** `POST /reprocess_documents`

**Description:** Reprocess all documents for RAG (useful after system updates or to fix processing issues)

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "userId": "user123"
}
```

**Parameters:**
- `userId` (string, optional): Filter documents by user ID

**Response:**
```json
{
  "message": "Reprocessing complete. Processed: 10, Failed: 0",
  "processed_count": 10,
  "failed_count": 0,
  "total_documents": 15,
  "details": [
    {
      "document_id": "doc_abc123",
      "filename": "company-policy.pdf",
      "status": "success"
    },
    {
      "document_id": "doc_xyz789",
      "filename": "empty-doc.pdf",
      "status": "skipped",
      "reason": "No text content"
    }
  ]
}
```

---

### 15. Process Document Images (Background)

**Endpoint:** `POST /process_document_images`

**Description:** Background function to analyze images with AI and update document chunks with descriptions. This is automatically triggered during document upload but can be called manually.

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "document_id": "doc_abc123"
}
```

**Response:**
```json
{
  "message": "Image analysis completed",
  "images_processed": 5,
  "images_total": 5,
  "chunks_updated": 3
}
```

---

## 🗄️ Data Models

### Document Metadata
```typescript
interface Document {
  id: string;
  filename: string;
  content_type: string;
  file_size: number;
  word_count: number;
  character_count: number;
  upload_date: string; // ISO 8601
  user_id: string;
  download_url: string;
  storage_path: string;
  text_content: string;
  status: "processing" | "completed" | "failed";
  is_taught: boolean;
  has_images: boolean;
  image_count: number;
  updated_at?: string; // ISO 8601
}
```

### Conversation
```typescript
interface Conversation {
  id: string;
  userId: string;
  startTime: string; // ISO 8601
  lastActivity: string; // ISO 8601
  messageCount: number;
  status: "active" | "archived";
  summary: string;
  avgResponseTime: number; // milliseconds
  messages: Message[];
}
```

### Message
```typescript
interface Message {
  id: string;
  text: string;
  isUser: boolean;
  timestamp: string; // ISO 8601
  responseTime?: number; // milliseconds (only for bot messages)
}
```

---

## 🔧 Environment Variables

The backend requires the following environment variables:

```bash
# AI API Keys
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here

# Flask Configuration
FLASK_ENV=production
FLASK_DEBUG=False

# CORS Origins (comma-separated)
CORS_ORIGINS=https://team89-chatbot-dev.web.app,https://team89-chatbot-dev.firebaseapp.com
```

**Setting Environment Variables in Firebase Functions:**

1. Using `.env.yaml` file (for local development):
```yaml
GEMINI_API_KEY: "your_key_here"
OPENAI_API_KEY: "your_key_here"
```

2. Using Firebase Functions config (for production):
```bash
firebase functions:config:set gemini.api_key="YOUR_KEY"
firebase functions:config:set openai.api_key="YOUR_KEY"
```

3. Using Firebase Secrets (recommended for sensitive data):
```bash
firebase functions:secrets:set GEMINI_API_KEY
firebase functions:secrets:set OPENAI_API_KEY
```


---

## ⚠️ Error Handling

All endpoints return errors in the following format:

```json
{
  "error": "Description of the error",
  "details": "Additional error details (when available)"
}
```

**Common HTTP Status Codes:**
- `200`: Success
- `201`: Created (successful upload)
- `400`: Bad Request (invalid parameters)
- `404`: Not Found
- `405`: Method Not Allowed
- `500`: Internal Server Error

---

## 📚 Additional Resources

- [Firebase Cloud Functions Documentation](https://firebase.google.com/docs/functions)
- [Google Gemini AI Documentation](https://ai.google.dev/docs)
- [Firebase Storage Documentation](https://firebase.google.com/docs/storage)
- [Firestore Documentation](https://firebase.google.com/docs/firestore)

---

**Last Updated:** October 19, 2025  
**Version:** 1.0.0  
**Maintained by:** Team 89

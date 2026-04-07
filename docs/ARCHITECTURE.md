# TERRAIN Chatbot - System Architecture

## 📐 Overview

This document provides a comprehensive visual guide to the TERRAIN Internal Chatbot architecture. The system is built on Firebase serverless infrastructure with AI-powered document processing and intelligent chat capabilities.

**Technology Stack:**
- **Frontend:** React Native 0.81 + Expo 54 (Web/Mobile PWA)
- **Backend:** Python 3.12 Firebase Cloud Functions
- **Database:** Cloud Firestore (NoSQL)
- **Storage:** Firebase Cloud Storage
- **AI Services:** Google Gemini (chat + embeddings) + OpenAI GPT-4 Vision (image analysis)

---

## 🏗️ System Architecture

### Backend Architecture Overview

<p align="center">
<img src="uml/UML/UML-images/Backend Architecture Overview.png" width="900" alt="Backend Architecture Overview"/>
</p>

**Description:** High-level overview showing the complete backend system including:
- **Firebase Services:** Hosting, Cloud Functions, Firestore, Cloud Storage
- **AI Integration:** Google Gemini API for chat responses and embeddings, OpenAI API for image analysis
- **Document Processing Pipeline:** Upload → extraction → chunking → embedding generation
- **Security Layer:** Authentication, authorization, and role-based access control

**Key Components:**
- 15+ serverless Cloud Functions handling all backend operations
- Firestore collections for users, documents, conversations, and document chunks
- Cloud Storage buckets for original files and extracted images
- External API integrations with rate limiting and error handling

---

## 🔐 Security Architecture

### Security Model

<p align="center">
<img src="uml/UML/UML-images/Security Model.png" width="800" alt="Security Model"/>
</p>

**Description:** Multi-layer security implementation protecting the application at every level:

**Security Layers:**
1. **Authentication Layer:** Password-based login with session management
2. **Authorization Layer:** Role-based access control (Employee vs Admin roles)
3. **Data Access Layer:** Firestore security rules enforcing read/write permissions
4. **Storage Access Layer:** Cloud Storage rules protecting uploaded files
5. **Transport Layer:** HTTPS encryption for all communications
6. **API Security Layer:** CORS policies and request validation

**Security Features:**
- ✅ Password protection for all access
- ✅ Role-based permissions (Employee/Admin)
- ✅ Firestore security rules prevent unauthorized data access
- ✅ Storage rules prevent unauthorized file access
- ✅ HTTPS-only communication
- ✅ Environment variables for API keys (never exposed to client)

---

## 📊 Data Architecture

### Data Storage Architecture

<p align="center">
<img src="uml/UML/UML-images/Data Storage Architecture.png" width="800" alt="Data Storage Architecture"/>
</p>

**Description:** Complete data model showing all Firestore collections, Cloud Storage buckets, and their relationships.

**Firestore Collections:**
- **`users`** - User accounts with roles and authentication data
- **`documents`** - Document metadata (filename, upload date, user, status)
- **`conversations`** - Chat conversation metadata
- **`messages`** - Individual chat messages within conversations
- **`document_chunks`** - Processed text chunks with embeddings for RAG
- **`config`** - System configuration (passwords, settings)
- **`logs`** - Activity and error logs

**Cloud Storage Buckets:**
- **`uploads/`** - Original uploaded files (PDF, DOCX, TXT)
- **`extracted_images/`** - Images extracted from documents with AI descriptions

**Data Relationships:**
- Documents → Document Chunks (1:many)
- Users → Conversations (1:many)
- Conversations → Messages (1:many)
- Documents → Extracted Images (1:many)

---

## 🎨 Frontend Architecture

### Frontend Architecture

<p align="center">
<img src="uml/UML/UML-images/Frontend Architecture.png" width="800" alt="Frontend Architecture"/>
</p>

**Description:** Frontend component structure showing navigation flow, screen components, and service integrations.

**Architecture Patterns:**
- **Component-Based:** React Native components for reusability
- **Screen-Based Navigation:** React Navigation for multi-screen flows
- **Service Layer:** Centralized API communication layer
- **State Management:** React hooks (useState, useEffect) for local state

**Key Screens:**
- **Login Screen:** User authentication
- **Chat Screen:** AI conversation interface
- **Documents Screen:** View uploaded documents
- **Upload Screen:** Document upload interface (admin only)
- **Logs Screen:** Conversation history and analytics (admin only)

**Cross-Platform Support:**
- Web browsers (desktop/mobile)
- Progressive Web App (installable)
- Native mobile apps (future capability)

---

## 🔄 Process Flows

### User Roles & Permissions

<p align="center">
<img src="uml/UML/UML-images/Authentication Flow.png" width="800" alt="User Roles and Permissions"/>
</p>

**Description:** Role-based access control system showing the two-tier user structure and their respective permissions.

**User Roles:**

**Employee (General User):**
- ✅ Chat with AI assistant
- ✅ View uploaded documents
- ✅ Access document library
- ❌ Cannot upload/delete documents
- ❌ Cannot view conversation logs
- ❌ Cannot modify system settings

**Admin:**
- ✅ All Employee permissions
- ✅ Upload new documents (PDF, DOCX, TXT)
- ✅ Delete documents
- ✅ View all conversation logs
- ✅ Modify user passwords
- ✅ Access admin settings

**Upgrade Path:**
- Employees can upgrade to Admin by entering the admin password
- Admin password stored in Firestore `config` collection
- Password can be changed by existing admins

---

### Document Upload Flow

<p align="center">
<img src="uml/UML/UML-images/Document Upload Flow.png" width="800" alt="Document Upload Flow"/>
</p>

**Description:** Complete document upload and processing pipeline from upload to RAG-ready state.

**Processing Pipeline:**
1. **Upload:** Admin uploads file (PDF/DOCX/TXT) via frontend
2. **Storage:** File saved to Cloud Storage bucket
3. **Metadata:** Document record created in Firestore
4. **Text Extraction:** Extract text based on file type
   - PDF: PyMuPDF library
   - DOCX: python-docx library
   - TXT: Direct read
5. **Image Extraction:** Extract images from PDF/DOCX
   - Images saved to Cloud Storage
   - OpenAI GPT-4 Vision generates descriptions
   - Descriptions stored in Firestore
6. **Text Chunking:** Split text into semantic chunks (~1000 chars)
7. **Embedding Generation:** Generate embeddings using Gemini `text-embedding-004`
8. **Storage:** Chunks + embeddings saved to Firestore `document_chunks` collection
9. **Ready:** Document now searchable via RAG system

**File Support:**
- PDF: Full text + image extraction
- DOCX: Full text + image extraction
- TXT: Text only

---

### Chat and RAG Flow

<p align="center">
<img src="uml/UML/UML-images/Chat and RAG Flow.png" width="800" alt="Chat and RAG Flow"/>
</p>

**Description:** Intelligent chat system using Retrieval-Augmented Generation (RAG) to provide accurate, context-aware responses.

**RAG Process:**
1. **User Question:** User asks question via chat interface
2. **Question Embedding:** Generate embedding of question using Gemini
3. **Semantic Search:** Compare question embedding with document chunk embeddings
4. **Context Retrieval:** Retrieve top 5 most relevant chunks (cosine similarity)
5. **Context Assembly:** Combine retrieved chunks into context
6. **Prompt Construction:** Build prompt with:
   - System instructions
   - Retrieved context
   - User question
   - Conversation history
7. **AI Generation:** Send to Gemini `gemini-2.0-flash-exp` model
8. **Response:** AI generates contextual response based on documents
9. **Logging:** Save message and response to Firestore
10. **Display:** Show response to user with streaming support

**RAG Benefits:**
- ✅ Accurate answers based on actual documents
- ✅ No hallucination (grounded in uploaded content)
- ✅ Citations possible (knows which chunks were used)
- ✅ Updates automatically when new documents added

---

## 🚀 Deployment Architecture

### Deployment Architecture

<p align="center">
<img src="uml/UML/UML-images/Deployment Architecture.png" width="800" alt="Deployment Architecture"/>
</p>

**Description:** Production deployment structure on Firebase showing all services and their interactions.

**Deployment Components:**

**Firebase Hosting:**
- Static web assets (HTML, CSS, JS)
- Global CDN distribution
- Automatic HTTPS
- Custom domain support

**Cloud Functions:**
- 15+ Python functions
- Serverless execution
- Auto-scaling
- Regional deployment (us-central1)

**Firestore Database:**
- Multi-region replication
- Automatic backups
- Real-time sync capability
- Security rules enforcement

**Cloud Storage:**
- Multi-region redundancy
- CDN-backed file serving
- Security rules enforcement
- Direct upload/download support

**External Services:**
- **Google Gemini API:** Chat + embeddings (pay-per-token)
- **OpenAI API:** Image analysis (pay-per-request)

**Deployment Characteristics:**
- ✅ Zero-downtime deployments
- ✅ Automatic scaling (0 to thousands of users)
- ✅ Global CDN for fast loading
- ✅ 99.95% uptime SLA
- ✅ Automatic SSL/TLS certificates

---

## 📡 API Architecture

### API Reference

<p align="center">
<img src="uml/UML/UML-images/API Reference.png" width="900" alt="API Reference"/>
</p>

**Description:** Complete API endpoint reference showing all available backend functions and their purposes.

**API Categories:**

**Authentication & Health:**
- `health_check` - API status verification
- `check_password` - User authentication

**Document Management:**
- `upload_document` - Upload and process documents
- `get_documents` - List all documents
- `get_document` - Get single document details
- `delete_document` - Remove document and associated data

**Chat & RAG:**
- `chat_message` - Send message and get AI response
- `get_conversations` - List user conversations
- `get_messages` - Get messages in conversation
- `delete_conversation` - Remove conversation history

**Admin Functions:**
- `get_logs` - View activity logs
- `delete_log` - Remove log entries
- `modify_password` - Change user passwords
- `get_config` - Retrieve system configuration

**Image Management:**
- `get_images` - List images from documents
- `get_image_by_id` - Retrieve specific image

**API Design Principles:**
- RESTful endpoint structure
- JSON request/response format
- Consistent error handling
- CORS protection
- Rate limiting ready
- Comprehensive logging

---

## 🔄 Data Flow Summary

### Complete System Data Flow

**User Authentication:**
```
User → Login Screen → /check_password → Firestore users → Session Created
```

**Document Upload:**
```
Admin → Upload Screen → /upload_document → Cloud Storage → 
Text Extraction → Image Extraction → Chunking → Embeddings → 
Firestore (documents + document_chunks)
```

**Chat Question:**
```
User → Chat Screen → /chat_message → Question Embedding → 
Semantic Search → Context Retrieval → Prompt Assembly → 
Gemini API → AI Response → Firestore (messages) → Display
```

**Document Viewing:**
```
User → Documents Screen → /get_documents → Firestore query → 
List Display → Click Document → /get_document → Details Display
```

**Log Viewing (Admin):**
```
Admin → Logs Screen → /get_logs → Firestore logs collection → 
Filter & Display → Export Option
```

---

## 📈 Scalability Considerations

### Current Scale
- **Users:** Designed for 10-100 internal users
- **Documents:** Efficiently handles thousands of documents
- **Requests:** Firebase scales to millions of requests/day
- **Storage:** Unlimited practical storage capacity

### Scaling Paths

**Vertical Scaling (More Power):**
- Increase Cloud Function memory (512MB → 1024MB → 2048MB)
- Increase timeout limits (540s → 3600s max)
- Enable caching layers (Redis/Memcached)

**Horizontal Scaling (More Instances):**
- Firebase automatically scales function instances
- Multi-region deployment for global users
- Database sharding for very large datasets

**Cost-Optimized Scaling:**
- Current configuration stays in free tier for small usage
- Predictable scaling costs ($0.002/1000 requests)
- Can set budget limits to prevent overages

### Performance Targets
- **Chat Response:** 2-5 seconds (including RAG retrieval)
- **Document Upload:** <30 seconds for most files
- **Page Load:** <3 seconds initial, <1 second cached
- **API Latency:** <200ms for simple queries

---

## 🛡️ Disaster Recovery

### Backup Strategy
- **Firestore:** Automatic daily backups (7-day retention)
- **Cloud Storage:** Multi-region redundancy
- **Code:** Git repository on GitHub
- **Configuration:** Environment variables in Firebase

### Recovery Procedures
- **Database Restore:** Point-in-time recovery up to 7 days
- **Code Rollback:** Deploy previous version from Git
- **Storage Recovery:** Files replicated across regions
- **Complete Rebuild:** Can redeploy entire system from repository

---

## 📚 Related Documentation

For more detailed information, see:
- [API Documentation](./API-DOCUMENTATION.md) - Complete API endpoint reference
- [Deployment Summary](./DEPLOYMENT-SUMMARY.md) - Deployment strategy and rationale
- [Testing Documentation](./TESTING.md) - Test coverage and quality metrics
- [Ongoing Costs](./ONGOING-COSTS.md) - Cost analysis and projections
- [Handover Document](./HANDOVER-DOCUMENT.md) - Client handover guide

---

## 🎯 Architecture Principles

This architecture was designed following these key principles:

**Serverless-First:**
- No servers to manage or maintain
- Automatic scaling from zero to production
- Pay only for actual usage

**Security by Design:**
- Multiple security layers at every level
- Role-based access control throughout
- Security rules enforced at database/storage level

**Cost-Optimized:**
- Stays within free tiers for typical usage
- Predictable scaling costs
- No wasted resources

**Developer-Friendly:**
- Clear separation of concerns
- Well-documented codebase
- Easy to extend and modify

**Production-Ready:**
- 248 automated tests
- Comprehensive error handling
- Monitoring and logging built-in
- Disaster recovery capabilities

---

**Document Version:** 1.0  
**Last Updated:** October 27, 2025  
**Maintained by:** Team 89, University of Melbourne

---

*This architecture document provides a visual guide to understanding the TERRAIN Chatbot system. For implementation details, refer to the codebase and related documentation.*

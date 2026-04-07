# TERRAIN Chatbot - Ongoing Costs Analysis

## 📊 Overview

This document provides a comprehensive breakdown of all ongoing operational costs for running the TERRAIN Internal Chatbot. All prices are current as of **October 2025** and are based on standard pay-as-you-go pricing from Google Cloud Platform and OpenAI.

**Important:** Firebase offers generous free tiers that may cover light to moderate usage. Costs only apply when exceeding free tier limits.

---

## 📝 Summary (TLDR)

### ⭐ For TERRAIN (Expected Usage)

**Users:** 0-20 employees  
**Documents:** 1-2 PDFs/month (5 MB each, 5-10 images each)  
**Questions:** 0-25 per person per week (~500 questions/month total)

---

### 💰 **Estimated Monthly Cost: $0.00 - $0.50/month**

### 🎉 **YOU'LL PROBABLY STAY COMPLETELY WITHIN FREE TIERS!**

**Detailed Breakdown:**
- ✅ Firebase Hosting: **$0/month** (within 10.8 GB/month free tier)
- ✅ Firebase Functions: **$0/month** (within 2M invocations/month free tier)
- ✅ Cloud Storage: **$0/month** (within 5 GB storage + 30 GB bandwidth free tier)
- ✅ Firestore Database: **$0/month** (within 1 GB + 1.5M reads free tier)
- ✅ Gemini AI (chat): **$0/month** (within 1,500 requests/day + 30M tokens/month free tier)
- ✅ Gemini Embeddings: **$0/month** (minimal usage)
- ✅ OpenAI (images): **$0.03/month** (15 images × $0.002125)

**Total: ~$0.03/month** 

---

### Why It's Almost Free:

Your usage is **far below** all free tier limits:
- **Gemini requests:** 17/day vs 1,500/day limit (1% usage!)
- **Gemini tokens:** 1.2M/month vs 30M/month limit (4% usage!)
- **Storage:** 150 MB vs 5 GB limit (3% usage!)
- **Database:** 6 MB vs 1 GB limit (0.6% usage!)
- **Bandwidth:** 360 MB vs 30 GB limit (1.2% usage!)


---

## 💰 Cost Summary

### ⭐ TERRAIN's Expected Usage

**Users:** 0-20 employees  
**Document Uploads:** 1-2 PDFs per month (0-5 MB each)  
**Questions:** 0-25 questions per person per week = ~100-500 questions/month total  
**Images:** 0-10 images per document  

### **Estimated Monthly Cost: $0 - $2/month** ✅

**Good news:** Your usage will almost certainly stay **100% within Firebase and Gemini free tiers!**

---

### Estimated Monthly Costs by Usage Level

| Usage Level | Estimated Monthly Cost | Notes |
|-------------|------------------------|-------|
| **TERRAIN (expected)** (0-20 users, 1-2 docs/month, 100-500 queries/month) | **$0 - $2** | **Completely within free tiers!** ✅ |
| **Light** (5-10 employees, <100 queries/day) | **$0 - $10** | Likely within free tiers |
| **Moderate** (20-50 employees, 500 queries/day) | **$20 - $75** | Some API costs, storage fees |
| **Heavy** (100+ employees, 2000+ queries/day) | **$150 - $400** | Significant API usage, storage |

---

## 🔥 Firebase Costs

### 1. Firebase Hosting

**Service:** Static web hosting for the React Native web app

**Free Tier (Spark Plan):**
- 10 GB storage
- 360 MB/day bandwidth (~10.8 GB/month)
- Custom domain & SSL included

**Paid Tier Pricing (Blaze Plan):**
- Storage: **$0.026 per GB/month** (beyond 10 GB)
- Bandwidth: **$0.15 per GB** (beyond 10.8 GB/month)

**Expected Usage:**
- **Build size:** ~5-10 MB (React Native web bundle)
- **Monthly bandwidth (50 employees, moderate usage):** ~2-3 GB
- **Cost:** **$0/month** ✅ (within free tier)

**Cost Breakdown (if exceeding free tier):**
```
Light usage:   $0/month (within free tier)
Moderate:      $0-5/month
Heavy:         $10-20/month
```

---

### 2. Firebase Cloud Functions

**Service:** Backend API endpoints (Python functions)

**Free Tier (Spark Plan):**
- 2 million invocations/month
- 400,000 GB-seconds compute time
- 200,000 GHz-seconds compute time
- 5 GB outbound data transfer

**Paid Tier Pricing (Blaze Plan):**
- Invocations: **$0.40 per million** (beyond 2M)
- Compute time: **$0.0000025 per GB-second** (beyond 400K)
- Outbound data: **$0.12 per GB** (beyond 5 GB)

**Function Configuration:**
- Memory: 512 MB - 1 GB
- Timeout: 540 seconds (9 minutes)
- Region: us-central1

**Expected Usage:**
```
Assumptions (50 employees, moderate usage):
- Chat messages: 500/day × 30 = 15,000/month
- Document operations: 100/day × 30 = 3,000/month  
- Other endpoints: 2,000/month
- Total invocations: ~20,000/month

Average execution time: 2-3 seconds per request
Compute time: 20,000 × 1GB × 3s = 60,000 GB-seconds
```

**Cost Breakdown:**
```
Light (5-10 employees, 5,000 invocations/month):
  Invocations: $0 (within free tier)
  Compute: $0 (within free tier)
  Total: $0/month ✅

Moderate (50 employees, 20,000 invocations/month):
  Invocations: $0 (within free tier)
  Compute: $0 (within free tier)
  Total: $0-2/month ✅

Heavy (200 employees, 100,000 invocations/month):
  Invocations: $0 (within free tier)
  Compute: $0.50-2/month
  Total: $1-5/month
```

---

### 3. Cloud Storage (Firebase Storage)

**Service:** Document storage (PDF, DOCX, TXT files) and extracted images

**Free Tier:**
- 5 GB storage
- 1 GB/day download bandwidth (~30 GB/month)
- 20,000 upload operations/day
- 50,000 download operations/day

**Paid Tier Pricing:**
- Storage: **$0.026 per GB/month** (beyond 5 GB)
- Downloads: **$0.12 per GB** (beyond 30 GB/month)
- Upload operations: **$0.05 per 10,000 ops** (beyond 20K/day)
- Download operations: **$0.004 per 10,000 ops** (beyond 50K/day)

**Expected Usage:**
```
⭐ TERRAIN's Actual Usage (realistic estimate):
- Documents uploaded: 1-2 PDFs/month × 5 MB = 5-10 MB/month
- After 1 year: 12-24 documents × 5 MB = 60-120 MB total
- Images extracted: 5-10 per doc × 200 KB = 1-2 MB per doc
- Image storage after 1 year: 12-24 docs × 10 images × 200KB = 24-48 MB
- Total storage after 1 year: ~150 MB (well within 5 GB free tier!)

- Bandwidth (downloads):
  - Document views: 2/day × 5MB = 10 MB/day = 300 MB/month
  - Image loads: 10/day × 200KB = 2 MB/day = 60 MB/month
  - Total: ~360 MB/month (far below 30 GB free tier!)

Storage estimate (50 employees, 1 year - for comparison):
- Average document size: 2 MB
- Documents per employee: 20
- Total storage: 50 × 20 × 2MB = 2 GB

With images (extracted from PDFs):
- Images per document: 5
- Image size: 200 KB
- Additional storage: 50 × 20 × 5 × 200KB = 10 GB
- Total: 12 GB storage

Bandwidth (downloads):
- Document views: 100/day × 2MB = 200 MB/day = 6 GB/month
- Image loads: 200/day × 200KB = 40 MB/day = 1.2 GB/month
- Total: ~7-8 GB/month
```

**Cost Breakdown:**
```
⭐ TERRAIN (0-20 employees, 1-2 docs/month, 150 MB storage, 360 MB bandwidth):
  Storage: $0 (within 5 GB free tier) ✅
  Bandwidth: $0 (within 30 GB free tier) ✅
  Total: $0/month ✅

Light (5-10 employees):
  Storage: $0 (within free tier)
  Bandwidth: $0 (within free tier)
  Total: $0/month ✅

Moderate (20-50 employees, 12 GB storage, 8 GB bandwidth):
  Storage: (12GB - 5GB) × $0.026 = $0.18/month
  Bandwidth: $0 (within free tier)
  Total: $0.20/month

Heavy (100+ employees, 50 GB storage, 40 GB bandwidth):
  Storage: (50GB - 5GB) × $0.026 = $1.17/month
  Bandwidth: (40GB - 30GB) × $0.12 = $1.20/month
  Total: $2.40/month
```

---

### 4. Cloud Firestore (Database)

**Service:** Document metadata, chat logs, conversations, user data

**Free Tier:**
- 1 GB storage
- 50,000 document reads/day (~1.5M/month)
- 20,000 document writes/day (~600K/month)
- 20,000 document deletes/day

**Paid Tier Pricing:**
- Storage: **$0.18 per GB/month** (beyond 1 GB)
- Reads: **$0.06 per 100,000 reads** (beyond 1.5M/month)
- Writes: **$0.18 per 100,000 writes** (beyond 600K/month)
- Deletes: **$0.02 per 100,000 deletes** (beyond 600K/month)

**Expected Usage:**
```
⭐ TERRAIN's Actual Usage (realistic estimate):
- Documents metadata: 24 docs (1 year) × 50 KB = 1.2 MB
- Chat messages: 20 employees × 100 messages/year × 1 KB = 2 MB
- Conversations: 20 × 10 conversations × 2 KB = 0.4 MB
- Document chunks (RAG): 24 docs × 50 chunks × 2 KB = 2.4 MB
- Total after 1 year: ~6 MB (far below 1 GB free tier!)

Operations per month:
- Reads: ~15 chats/day × 50 reads = 750 reads/day = 22,500/month
- Writes: ~15 chats/day × 10 writes = 150 writes/day = 4,500/month
- Deletes: Minimal (document cleanup)

Database size estimate (50 employees, 1 year - for comparison):
- Documents metadata: 1,000 docs × 50 KB = 50 MB
- Chat messages: 50 employees × 500 messages × 1 KB = 25 MB
- Conversations: 50 × 100 conversations × 2 KB = 10 MB
- Document chunks (RAG): 1,000 docs × 50 chunks × 2 KB = 100 MB
- Total: ~200 MB

Operations per month:
- Reads: 500 chats/day × 50 reads = 25,000 reads/day = 750K/month
- Writes: 500 chats/day × 10 writes = 5,000 writes/day = 150K/month
- Deletes: Minimal (document cleanup)
```

**Cost Breakdown:**
```
⭐ TERRAIN (0-20 employees, 6 MB storage, 22.5K reads, 4.5K writes):
  Storage: $0 (within 1 GB free tier) ✅
  Reads: $0 (within 1.5M/month free tier) ✅
  Writes: $0 (within 600K/month free tier) ✅
  Total: $0/month ✅

Light (5-10 employees):
  Storage: $0 (within free tier)
  Reads: $0 (within free tier)
  Writes: $0 (within free tier)
  Total: $0/month ✅

Moderate (50 employees, 200 MB, 750K reads, 150K writes):
  Storage: $0 (within free tier)
  Reads: $0 (within free tier)
  Writes: $0 (within free tier)
  Total: $0/month ✅

Heavy (200 employees, 1.5 GB, 3M reads, 1M writes):
  Storage: (1.5GB - 1GB) × $0.18 = $0.09/month
  Reads: (3M - 1.5M) / 100K × $0.06 = $0.90/month
  Writes: (1M - 600K) / 100K × $0.18 = $0.72/month
  Total: $1.70/month
```

---

## 🤖 AI API Costs

### 1. Google Gemini AI

**Models Used:**
- **gemini-2.5-flash** (main chat responses)
- **text-embedding-004** (document embeddings for RAG)

#### Gemini 2.5 Flash Pricing (as of Oct 2025)

**Input Tokens:**
- Up to 128K context: **$0.075 per 1M tokens**
- 128K-1M context: **$0.15 per 1M tokens**

**Output Tokens:**
- Up to 128K context: **$0.30 per 1M tokens**
- 128K-1M context: **$0.60 per 1M tokens**

**Free Tier:**
- 1,500 requests per day
- 1 million tokens per day
- This is VERY generous for small deployments

#### Text Embedding Pricing

**text-embedding-004:**
- **$0.00001 per 1,000 characters** ($0.01 per 1M characters)
- Extremely cheap for embeddings

**Expected Usage:**
```
⭐ TERRAIN's Actual Usage (realistic estimate):
- Questions per month: 20 people × 25 questions/week × 4 weeks = 500 questions/month
- That's ~17 questions/day (far below 1,500/day free tier!)
- Average query: 50 tokens
- Average response: 300 tokens
- Document context included: 2,000 tokens/query
- Total per query: ~2,350 tokens (input) + 300 tokens (output)

Monthly usage:
- Input: 500 × 2,350 = 1,175,000 tokens/month = 1.2M tokens
- Output: 500 × 300 = 150,000 tokens/month = 150K tokens
- Both well within 30M tokens/month free tier!

Embeddings (document processing):
- Initial: 24 documents × 50 chunks × 500 chars = 600K chars (one-time)
- Ongoing: 1-2 documents/month × 50 chunks × 500 chars = 50K chars/month

Chat queries (500/day, 50 employees - for comparison):
- Average query: 50 tokens
- Average response: 300 tokens
- Document context included: 2,000 tokens/query
- Total per query: ~2,350 tokens (input) + 300 tokens (output)

Daily usage:
- Input: 500 × 2,350 = 1,175,000 tokens/day = 35M tokens/month
- Output: 500 × 300 = 150,000 tokens/day = 4.5M tokens/month

Embeddings (document processing):
- Initial: 1,000 documents × 50 chunks × 500 chars = 25M chars (one-time)
- Ongoing: 10 documents/day × 50 chunks × 500 chars = 250K chars/day = 7.5M chars/month
```

**Cost Breakdown:**
```
⭐ TERRAIN (0-20 users, 500 queries/month = ~17/day):
  Requests: 17/day (within 1,500/day free tier) ✅
  Input tokens: 1.2M/month × $0.075 / 1M = $0.09/month
  Output tokens: 150K/month × $0.30 / 1M = $0.05/month
  Embeddings: 50K chars/month × $0.01 / 1M = $0.0005/month
  Subtotal: $0.14/month
  BUT: Within 30M tokens/day free tier! ✅
  Actual cost: $0/month ✅

Light (5-10 employees, 50 queries/day):
  Input tokens: 2M/month × $0.075 / 1M = $0.15/month
  Output tokens: 300K/month × $0.30 / 1M = $0.09/month
  Embeddings: 1M chars/month × $0.01 / 1M = $0.01/month
  Total: $0.25/month (likely FREE with free tier) ✅

Moderate (50 employees, 500 queries/day):
  Input tokens: 35M/month × $0.075 / 1M = $2.63/month
  Output tokens: 4.5M/month × $0.30 / 1M = $1.35/month
  Embeddings: 7.5M chars/month × $0.01 / 1M = $0.08/month
  Total: $4.06/month

Heavy (200 employees, 2,000 queries/day):
  Input tokens: 140M/month × $0.075 / 1M = $10.50/month
  Output tokens: 18M/month × $0.30 / 1M = $5.40/month
  Embeddings: 30M chars/month × $0.01 / 1M = $0.30/month
  Total: $16.20/month
```

**Note:** Gemini's free tier of **1,500 requests/day AND 1M tokens/day** = 45,000 requests/month and 30M tokens/month means **TERRAIN's usage will likely be 100% FREE!** ✅

---

### 2. OpenAI API (GPT-4o-mini for Image Analysis)

**Model Used:**
- **gpt-4o-mini** (vision model for analyzing images extracted from documents)

**Pricing (as of Oct 2025):**
- Input: **$0.150 per 1M tokens**
- Output: **$0.600 per 1M tokens**
- Vision (images): **$0.002125 per image** (~512×512 size)

**Expected Usage:**
```
⭐ TERRAIN's Actual Usage (realistic estimate):
- Documents uploaded: 1-2 PDFs per month
- Images per document: 5-10 images
- Images analyzed per month: 10-20 images
- Images per year: 120-240 images

Token usage per image:
- Input (prompt + image): ~500 tokens
- Output (description): ~50 tokens

Monthly usage:
- Input tokens: 15 images × 500 = 7,500 tokens
- Output tokens: 15 images × 50 = 750 tokens
- Image processing fee: 15 × $0.002125 = $0.032/month

Image analysis occurs during document upload:
- Average images per document: 5
- Documents uploaded per day: 10
- Images analyzed per day: 50
- Images per month: 1,500

Token usage per image:
- Input (prompt + image): ~500 tokens
- Output (description): ~50 tokens

Monthly usage:
- Input tokens: 1,500 × 500 = 750K tokens
- Output tokens: 1,500 × 50 = 75K tokens
- Image processing fee: 1,500 × $0.002125 = $3.19
```

**Cost Breakdown:**
```
⭐ TERRAIN (1-2 docs/month, 10-20 images/month):
  Input tokens: 7.5K/month × $0.15 / 1M = $0.001/month
  Output tokens: 750/month × $0.60 / 1M = $0.0005/month
  Image fees: 15 images × $0.002125 = $0.032/month
  Total: $0.03/month 

Light (1-2 documents/day with images):
  Input tokens: 150K/month × $0.15 / 1M = $0.02/month
  Output tokens: 15K/month × $0.60 / 1M = $0.01/month
  Image fees: 300 images × $0.002125 = $0.64/month
  Total: $0.67/month

Moderate (10 documents/day with images):
  Input tokens: 750K/month × $0.15 / 1M = $0.11/month
  Output tokens: 75K/month × $0.60 / 1M = $0.05/month
  Image fees: 1,500 images × $0.002125 = $3.19/month
  Total: $3.35/month

Heavy (50 documents/day with images):
  Input tokens: 3.75M/month × $0.15 / 1M = $0.56/month
  Output tokens: 375K/month × $0.60 / 1M = $0.23/month
  Image fees: 7,500 images × $0.002125 = $15.94/month
  Total: $16.73/month
```

**Important Note:** Image analysis is ONLY performed once during document upload. Documents without images incur no OpenAI costs.

---




**Document Version:** 1.0  
**Last Updated:** October 19, 2025  
**Maintained by:** Team 89

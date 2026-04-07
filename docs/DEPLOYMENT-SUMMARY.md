# Deployment Summary

## Overview

TERRAIN Chatbot is deployed as a Progressive Web App (PWA) on Firebase, providing a cost-effective, cross-platform solution accessible via any modern web browser.

**Live URL:** https://team89-chatbot-dev.web.app

### Deployment Architecture

<p align="center">
<img src="uml/UML/UML-images/Deployment Architecture.png" width="800" alt="Deployment Architecture"/>
</p>

*Production deployment structure on Firebase showing hosting, functions, database, storage, and external AI service integrations.*

## Hosting Architecture

### Frontend Deployment
**Platform:** Firebase Hosting  
**Technology:** React Native Web (compiled to static web assets)  
**Distribution:** Global CDN with automatic HTTPS  

The frontend is deployed as a Progressive Web App, making it installable on mobile devices without requiring app store distribution. Users can access the chatbot through:
- Desktop web browsers
- Mobile web browsers
- Installed PWA (Add to Home Screen on iOS/Android)

### Backend Deployment
**Platform:** Firebase Cloud Functions  
**Runtime:** Python 3.12  
**Memory:** 512MB default, 1024MB for document uploads  
**Timeout:** 540 seconds (9 minutes)  
**Region:** Google Cloud (region not specified)

The backend consists of 15+ serverless functions handling chat, document processing, and admin operations.

### Backend Architecture

<p align="center">
<img src="uml/UML/UML-images/Backend Architecture Overview.png" width="800" alt="Backend Architecture Overview"/>
</p>

*High-level overview of the backend architecture showing Firebase services integration, AI processing pipeline, and document management system.*

### Database & Storage
**Database:** Cloud Firestore (NoSQL document database)  
**File Storage:** Firebase Cloud Storage  
**Security:** Custom Firestore and Storage security rules enforce role-based access control

### Data Storage Architecture

<p align="center">
<img src="uml/UML/UML-images/Data Storage Architecture.png" width="700" alt="Data Storage Architecture"/>
</p>

*Complete data storage architecture showing Firestore collections, Cloud Storage buckets, and data relationships.*

## Why Progressive Web App (PWA)?

The decision to deploy as a PWA instead of native mobile apps was driven by several key factors:

### Cost Efficiency
- **No App Store Fees:** Eliminates Apple's $99/year developer fee and avoids Google Play's $25 registration
- **Zero Distribution Costs:** Users can install directly from the website without app store approval or hosting fees
- **Single Codebase:** React Native Web allows one codebase to serve web, mobile web, and PWA with minimal platform-specific code

### Accessibility & Ease of Adoption
- **Frictionless Installation:** Users simply visit the website and tap "Add to Home Screen" - no app store navigation required
- **Instant Updates:** Changes deploy immediately to all users without requiring app store review or user updates
- **No Download Barriers:** Works immediately in browser without installation, lowering adoption barriers

### Technical Benefits
- **Cross-Platform Consistency:** Identical experience across iOS, Android, and desktop
- **Lower Maintenance:** One deployment pipeline instead of separate iOS/Android builds
- **Faster Iteration:** Deploy changes instantly without 1-3 day app store review cycles

### Future Flexibility
The React Native codebase is **fully capable of producing native iOS and Android apps** if requirements change. If the client wants native apps in the future (for features like push notifications or deeper OS integration), the existing code can be compiled to native apps with minimal modifications.

## Why Firebase?

Firebase was chosen as the deployment platform for several strategic reasons:

### Client Alignment
The client (TERRAIN) already uses Firebase for other internal systems, making this choice:
- **Familiar to their team:** Reduces onboarding and management overhead
- **Consolidated billing:** All services under one Google Cloud account
- **Existing expertise:** Client's IT staff already understand Firebase administration

### Generous Free Tier
Firebase's free "Spark" plan includes:
- 10GB hosting bandwidth per month
- 1GB Cloud Storage
- 50K Firestore document reads/day
- 20K document writes/day

This allows development and testing at zero cost, with easy upgrade to pay-as-you-go "Blaze" plan when usage grows.

### Integrated Services
Firebase provides a complete backend-as-a-service stack:
- **Hosting + CDN:** Global edge caching for fast load times
- **Serverless Functions:** No server management required
- **NoSQL Database:** Firestore scales automatically
- **File Storage:** Built-in CDN for document downloads
- **Security Rules:** Declarative access control without backend code

### Developer Experience
- **Simple Deployment:** Single command (`firebase deploy`) handles frontend, functions, and database rules
- **Local Development:** Firebase emulators allow full offline development and testing
- **Built-in Monitoring:** Cloud Console provides logs, metrics, and error tracking

## Deployment Process

### Current Workflow
Deployments occur **on-demand when changes are made**, following this process:

1. **Development & Testing:** Code changes tested locally using Firebase emulators
2. **Frontend Build:** React Native web build generates optimized static assets
3. **Deploy Command:** `firebase deploy` pushes both frontend and backend
4. **Automatic Rollout:** Changes are live within 1-2 minutes globally

### Deployment Components
Each deployment includes:
- **Frontend:** Static web assets to Firebase Hosting
- **Backend:** Python functions to Cloud Functions
- **Configuration:** Security rules, indexes, and function configs

### Zero-Downtime Updates
Firebase automatically handles:
- CDN cache invalidation for frontend changes
- Gradual rollout of function updates
- Automatic fallback if new functions fail

## External Dependencies

The application integrates with two external AI services:

### Google Gemini API
- **Models:** gemini-1.5-flash (chat), text-embedding-004 (embeddings)
- **Usage:** Chat responses and semantic search via RAG
- **Billing:** Pay-per-token through Google Cloud

### OpenAI Vision API
- **Model:** GPT-4 Vision
- **Usage:** Document image analysis and description generation
- **Billing:** Pay-per-request through OpenAI

Both APIs are called server-side only (keys never exposed to clients) and billing is predictable based on usage.

## Scalability & Performance

### Current Capacity
The Firebase Blaze plan scales automatically to handle:
- Thousands of concurrent users
- Millions of Firestore operations per day
- Terabytes of storage
- Any reasonable load for an internal company chatbot

### Performance Characteristics
- **Frontend Load Time:** ~2-3 seconds on 4G (cached: <1 second)
- **Chat Response Time:** 2-5 seconds depending on RAG retrieval and LLM generation
- **Document Upload:** <30 seconds for most documents (including processing)
- **Global Latency:** <100ms to nearest Firebase edge location

### Cost Optimization
To keep costs low:
- Functions use 512MB memory (sufficient for most operations)
- 540-second timeout prevents runaway costs
- Embeddings cached in Firestore (no re-computation)
- Images lazy-loaded to reduce bandwidth

## Future Considerations

### Native App Path
If TERRAIN decides native apps are needed, the transition would involve:
- **iOS Build:** Configure Xcode project, Apple Developer account, TestFlight beta
- **Android Build:** Configure Gradle, Google Play Console, internal testing
- **Estimated Timeline:** 2-4 weeks for first builds, 1-2 weeks for app store approval
- **Additional Costs:** $99/year (Apple) + $25 one-time (Google)

Native apps would enable:
- Push notifications for new documents or updates
- Offline mode with local document caching
- Deeper OS integration (Siri shortcuts, widgets, etc.)
- Potentially better performance on older devices

### Scaling Options
If usage grows significantly:
- **Regional Deployment:** Deploy functions to multiple regions for lower latency
- **CDN Optimization:** Use Firebase's premium tier for faster global distribution
- **Database Sharding:** Split Firestore collections by user groups if needed
- **Caching Layer:** Add Redis/Memcached for frequently-accessed data

## Summary

The current deployment architecture provides TERRAIN with a **production-ready, scalable, and cost-effective solution** that:
- ✅ Works on all devices (web, iOS, Android) without app store overhead
- ✅ Deploys instantly with zero downtime
- ✅ Scales automatically from 10 to 10,000 users
- ✅ Integrates seamlessly with client's existing Firebase infrastructure
- ✅ Maintains flexibility to add native apps if needed in the future

This pragmatic approach prioritizes **rapid deployment, low maintenance, and cost efficiency** while maintaining the technical foundation to evolve as requirements grow.

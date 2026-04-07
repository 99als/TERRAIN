# TERRAIN Chatbot - Client Handover Document

**Project:** TERRAIN Internal Chatbot  
**Developed by:** Team 89, University of Melbourne  
**Client:** TERRAIN  
**Handover Date:** October 2025  
**Document Version:** 1.0

---

## 📋 Table of Contents

1. [Executive Summary](#executive-summary)
2. [What You're Getting](#what-youre-getting)
3. [Access Information](#access-information)
4. [Technical Overview](#technical-overview)
5. [Licenses & Third-Party Services](#licenses--third-party-services)
6. [Ongoing Costs](#ongoing-costs)
7. [Account & Credentials Management](#account--credentials-management)
8. [Maintenance & Support](#maintenance--support)
9. [Future Enhancements](#future-enhancements)
10. [Troubleshooting & FAQs](#troubleshooting--faqs)
11. [Contact & Documentation](#contact--documentation)

---

## Executive Summary

### What is the TERRAIN Chatbot?

The TERRAIN Internal Chatbot is a **production-ready AI-powered assistant** designed specifically for TERRAIN employees/volunteers to access company documentation and receive intelligent responses to questions about company policies, procedures, and information.

### Key Capabilities

✅ **Intelligent Document Search** - Employees can ask questions in natural language and get accurate answers based on your uploaded documents  
✅ **Multi-Format Support** - Upload PDF, DOCX, and TXT files with automatic text and image extraction  
✅ **Image Understanding** - Automatically extracts images from documents and generates AI descriptions for enhanced search  
✅ **Cross-Platform** - Works on desktop browsers, mobile browsers, and can be installed as a Progressive Web App (PWA)  
✅ **Admin Dashboard** - View conversation logs, manage documents, and monitor usage  
✅ **Role-Based Access** - Separate employee and admin roles with appropriate permissions  
✅ **Secure & Private** - Password-protected access, data stored in your Firebase account

### Production Status

🚀 **Ready for Deployment:** Will be deployed to TERRAIN's Firebase project
✅ **Fully Tested:** 248 automated tests, all passing  
✅ **Production-Ready:** Configured for Firebase deployment with 99.95% uptime SLA  
✅ **Cost-Optimized:** Expected costs $0-$2/month for typical usage

---

## What You're Getting

### 1. Deployment to Your Firebase Project

**Production URL:** Will be deployed to your Firebase project (can use custom domain)

- ✅ Hosted on Firebase (Google Cloud Platform)
- ✅ Automatic HTTPS encryption
- ✅ Global CDN for fast loading worldwide
- ✅ Automatic backups and disaster recovery
- ✅ 99.95% uptime guarantee
- ✅ Deployed by Team 89 to TERRAIN's Firebase project

### 2. Complete Source Code

**GitHub Repository:** https://github.com/hughbuntine/TERRAIN-89

The repository includes:
- Complete frontend code (React Native/Expo)
- Complete backend code (Python Firebase Functions)
- All configuration files
- Deployment scripts
- Comprehensive test suite (248 tests)

### 3. Comprehensive Documentation

| Document | Description |
|----------|-------------|
| **README.md** | Complete setup and usage guide |
| **API-DOCUMENTATION.md** | Full API endpoint reference with examples |
| **ONGOING-COSTS.md** | Detailed cost analysis and estimates |
| **DEPLOYMENT-SUMMARY.md** | Deployment architecture and strategy |
| **TESTING.md** | Testing strategy and test coverage |
| **HANDOVER-DOCUMENT.md** | This document - everything you need to know |

### 4. Firebase Project Setup

**Project Owner:** TERRAIN (created by you)
**Deployment:** Team 89 will deploy to your project
**Recommended Region:** us-central1 (USA) or your preferred region

Will include:
- ✅ Hosting configuration
- ✅ 15+ Cloud Functions (backend API)
- ✅ Firestore database with security rules
- ✅ Cloud Storage with security rules
- ✅ All environment variables configured

### 5. Credentials & Access

You will provide:
- 🔑 Firebase project details (after you create it)
- 🔑 Deployment access for Team 89

You will set up:
- 🔑 Gemini API key in your Firebase project
- 🔑 OpenAI API key in your Firebase project
- 🔑 Admin passwords for the application
- 🔑 Gemini API key documentation
- 🔑 GitHub repository access (if desired)

---

## Access Information

### Application Access

**Live Application:** Will be available at your Firebase Hosting URL (can configure custom domain like chatbot.terrain.earth)

**Initial Admin Account:**
You will set up the admin username and password during deployment configuration.

**How Users Access:**
- Employees/volunteers create accounts automatically by entering their name when first logging in
- No pre-registration required

**Important:** Set a strong admin password during initial setup.

### Firebase Console Access

**Console URL:** https://console.firebase.google.com/project/YOUR-PROJECT-ID

You will have:
- Full project ownership
- Access to billing account (for usage monitoring)

Key sections to know:
- **Hosting:** View deployment history and rollback if needed
- **Functions:** Monitor backend API performance and logs
- **Firestore Database:** View stored data (documents, chat logs, users)
- **Storage:** View uploaded files and images
- **Analytics:** Usage statistics and metrics

### GitHub Repository

**Repository URL:** https://github.com/hughbuntine/TERRAIN-89

- Full source code access
- Deployment history
- Issue tracking
- Documentation

---

## Technical Overview

### Architecture Summary

The application uses a modern serverless architecture:

```
┌─────────────────┐
│   Web Browser   │ ← Users access via any device
│   Mobile Device │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│ Firebase Hosting│ ← Static web app (React Native)
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│ Cloud Functions │ ← Backend API (Python)
└────────┬────────┘
         │
    ┌────┴────┬────────────┐
    ↓         ↓            ↓
┌─────────┐ ┌───────┐ ┌──────────┐
│Firestore│ │Storage│ │Gemini AI │
│Database │ │Bucket │ │(Google)  │
└─────────┘ └───────┘ └──────────┘
```

### Technology Stack

**Frontend:**
- React Native 0.81 with Expo 54
- TypeScript for type safety
- Responsive design (works on all screen sizes)
- Progressive Web App (installable on mobile)

**Backend:**
- Python 3.12 Firebase Cloud Functions
- Firebase Firestore (database)
- Firebase Cloud Storage (file storage)
- Google Gemini AI (chat responses)
- Gemini Embeddings (semantic search)
- OpenAI GPT-4 Vision (image analysis)

**Security:**
- Password-based authentication
- Role-based access control (Employee/Admin)
- Firebase security rules
- HTTPS encryption
- CORS protection

### Data Storage

**Firestore Collections:**
- `users` - User accounts and roles
- `documents` - Document metadata
- `conversations` - Chat history
- `document_chunks` - Processed text for RAG search

**Cloud Storage Buckets:**
- `uploads/` - Original document files
- `extracted_images/` - Images from documents

---

## Licenses & Third-Party Services

### ⚖️ Your Project License

**License:** MIT License

**What this means:**
- ✅ You own the code and can modify it freely
- ✅ You can use it for commercial purposes
- ✅ You can distribute it as needed
- ✅ Very permissive with minimal restrictions

### 🔑 Required Third-Party Services

To run this application, you MUST have accounts and API keys for:

#### 1. Google Firebase (Essential)
**What it does:** Hosts the entire application (frontend, backend, database, storage)

- **Account Required:** Google Cloud Platform account
- **Billing:** Pay-as-you-go (Blaze Plan required for Cloud Functions)
- **Terms of Service:** https://firebase.google.com/terms

#### 2. Google Gemini API (Essential)
**What it does:** Powers the AI chat responses, embeddings, and search

**Three critical features depend on this:**
1. **Chat Responses** - Uses `gemini-2.0-flash-exp` model
2. **Document Embeddings** - Uses `text-embedding-004` for semantic search

- **Account Required:** Google AI Studio account
- **API Key Required:** Yes (currently configured)
- **Terms of Service:** https://ai.google.dev/gemini-api/terms
- **Free Tier:** 1,500 requests/day + 30M tokens/month
- **Billing:** Pay-per-token beyond free tier

**⚠️ CRITICAL:** The application WILL NOT WORK without a valid Gemini API key.

#### 3. OpenAI API (Used for Images)
**What it does:** Analyzes images extracted from PDF/DOCX documents

- **Account Required:** OpenAI account
- **API Key Required:** Yes 
- **Terms of Service:** https://openai.com/policies/terms-of-use
- **Billing:** Pay-per-request (~$0.002 per image)

**Note:** Currently used for image descriptions. 

### 📦 Open Source Dependencies

All code libraries use permissive open-source licenses:

**Frontend Libraries:**
- React & React Native - MIT License
- Expo - MIT License  
- Axios - MIT License
- Socket.io - MIT License

**Backend Libraries:**
- Flask/Firebase-admin - Apache 2.0 License
- Google Generative AI SDK - Apache 2.0 License
- PyPDF2, python-docx, PyMuPDF - Permissive licenses
- Pillow - HPND License (permissive)

**✅ No Restrictions:** All dependencies use business-friendly licenses with no copyleft requirements. You're free to use, modify, and distribute.

### 📝 License Summary

| Component | License | Cost | Required? |
|-----------|---------|------|-----------|
| Your Code | MIT | Free | N/A |
| Firebase | Google Cloud ToS | Pay-as-you-go | ✅ Yes |
| Gemini API | Google AI ToS | Pay-per-token | ✅ Yes |
| OpenAI API | OpenAI ToS | Pay-per-request | ⚠️ For images |
| Open Source Libraries | MIT/Apache 2.0 | Free | ✅ Yes |

### 🔐 API Keys You Need to Maintain

1. **Gemini API Key** - Get from https://makersuite.google.com/app/apikey
2. **OpenAI API Key** - Get from https://platform.openai.com/api-keys
3. **Firebase Service Account** - Automatically managed by Firebase

---

## Ongoing Costs

### 💰 Expected Monthly Costs: $0 - $2

For TERRAIN's expected usage (0-20 employees, 1-2 documents/month, 100-500 questions/month), you will likely stay **completely within free tiers** for all services.

### Detailed Cost Breakdown

#### Firebase Services (All FREE for your usage)

| Service | Free Tier | Your Expected Usage | Expected Cost |
|---------|-----------|---------------------|---------------|
| **Hosting** | 10 GB bandwidth/month | ~360 MB/month | **$0** ✅ |
| **Cloud Functions** | 2M invocations/month | ~20,000/month | **$0** ✅ |
| **Cloud Storage** | 5 GB storage + 30 GB bandwidth | 150 MB + 360 MB | **$0** ✅ |
| **Firestore Database** | 1 GB + 1.5M reads/month | 6 MB + 22.5K reads | **$0** ✅ |

#### AI API Costs

| Service | Free Tier | Your Expected Usage | Expected Cost |
|---------|-----------|---------------------|---------------|
| **Gemini AI** | 1,500 requests/day + 30M tokens/month | 17 requests/day + 1.2M tokens/month | **$0** ✅ |
| **Gemini Embeddings** | Included in token limit | 50K chars/month | **$0** ✅ |
| **OpenAI Images** | No free tier | 15 images/month | **~$0.03/month** |

### Why Costs Are So Low

✅ **1% of Gemini's free tier** - 17 requests/day vs 1,500/day limit  
✅ **4% of token allowance** - 1.2M tokens/month vs 30M/month limit  
✅ **3% of storage** - 150 MB vs 5 GB limit  
✅ **1% of bandwidth** - 360 MB vs 30 GB limit

**You'd need 100x more usage to start paying meaningful costs!**

### Cost Scaling

| Usage Level | Users | Docs/Month | Questions/Month | Estimated Cost |
|-------------|-------|------------|-----------------|----------------|
| **Current (TERRAIN)** | 0-20 | 1-2 | 100-500 | **$0-2** |
| **Light Growth** | 20-50 | 5-10 | 500-1000 | **$2-10** |
| **Moderate Growth** | 50-100 | 20-50 | 2000-5000 | **$20-75** |
| **Heavy Usage** | 100+ | 50+ | 5000+ | **$150-400** |

### Cost Monitoring

**How to monitor costs:**

1. **Firebase Console:** https://console.firebase.google.com/project/YOUR-PROJECT-ID/usage
   - Replace YOUR-PROJECT-ID with your actual project ID
   - View daily/monthly usage metrics
   - Set budget alerts
   - See per-service costs

2. **Google Cloud Console:** https://console.cloud.google.com/billing
   - Detailed billing reports
   - Set spending limits
   - Export to CSV for analysis

3. **OpenAI Usage Dashboard:** https://platform.openai.com/usage
   - View API usage and costs
   - Track image analysis requests
   - Set monthly spending limits
   - Download usage reports
   - Monitor token consumption

4. **Gemini API Usage:** https://aistudio.google.com/app/apikey (click on your key)
   - View request counts
   - Monitor quota usage
   - Check rate limits
   - Track daily/monthly token usage

5. **Recommended Budget Alerts:**
   - Alert at $5/month (conservative)
   - Alert at $20/month (warning)
   - Alert at $50/month (review needed)

### Complete Cost Documentation

For detailed cost analysis including pricing tiers, usage examples, and cost optimization strategies, refer to the **ONGOING-COSTS.md** document provided separately with full cost breakdown.

---

## Account & Credentials Management

### Firebase Project Setup

**Owner:** TERRAIN  
**Setup Process:**

1. **TERRAIN creates new Firebase project**
   - Log in to Firebase Console: https://console.firebase.google.com
   - Create new project with your preferred name (e.g., "terrain-chatbot")
   - Select region (recommended: us-central1 or closest to your location)
   - Enable billing (Blaze plan required for Cloud Functions)

2. **Grant Team 89 deployment access**
   - Add Team 89's deployment account as Editor in Firebase Console
   - Settings → Users and Permissions
   - This allows Team 89 to deploy the application

3. **Team 89 deploys application**
   - Deploy all services (Hosting, Functions, Firestore, Storage)
   - Configure security rules
   - Set up environment variables
   - Initialize admin account

4. **TERRAIN configures API keys**
   - Add Gemini API key via Firebase Console or CLI
   - Add OpenAI API key via Firebase Console or CLI
   - Team 89 will provide instructions

5. **Final handover**
   - Team 89's deployment access can be removed or downgraded to Viewer
   - TERRAIN has full ownership and control

**Advantages of This Approach:**
- ✅ TERRAIN has full ownership from day one
- ✅ Clean billing separation
- ✅ Custom project naming aligned with your organization
- ✅ All resources created under your Google Cloud account
- ✅ Complete control over access and permissions

### Application User Management

**How Users Work:**

**General Access:**
- Chatbot use
- View documents

**Admin Access:**
- As above, plus:
- Manage documents (upload and delete)
- View conversation logs
- Modify passwords

Users enter their name on log-in. This name is used when logging conversations.

**Changing Passwords:**

**Option 1: Via Admin Dashboard (Recommended)**
1. Log in as admin at your application URL
2. Go to "Modify Passwords" tab
3. Select user and enter new password

**Option 2: Via Firebase Console**
1. Go to Firestore database
2. Navigate to `config` collection
3. Find the password configuration
4. Update password values
5. Save changes

**Important:** Set a strong admin password during initial deployment setup.

### API Keys Management

#### Gemini API Key

**Setup During Deployment:** Team 89 will configure this in your Firebase project

**How to Update Later:**
```bash
# Using Firebase CLI
firebase functions:config:set gemini.api_key="your_new_key_here"
firebase deploy --only functions
```

**Where to Get:**
- https://makersuite.google.com/app/apikey
- Requires Google account
- Free tier: 1,500 requests/day

**Security Note:** Never commit API keys to GitHub. Always use Firebase config or environment variables.

#### OpenAI API Key

**Current Configuration:** Set in Firebase Functions config

**How to Update:**
```bash
firebase functions:config:set openai.api_key="your_new_key_here"
firebase deploy --only functions
```

#### OpenAI API Key

**Setup During Deployment:** Team 89 will configure this in your Firebase project

**How to Update Later:**
```bash
firebase functions:config:set openai.api_key="your_new_key_here"
firebase deploy --only functions
```

**Where to Get:**
- https://platform.openai.com/api-keys
- Requires OpenAI account with billing

### GitHub Repository Access

**Current Owner:** hughbuntine  
**Repository:** https://github.com/hughbuntine/TERRAIN-89

**Options:**
1. **Transfer Repository:** Transfer to TERRAIN GitHub organization
2. **Fork Repository:** Create a copy under TERRAIN's account
3. **Collaborator Access:** Add TERRAIN team members as collaborators
4. **Keep as Public/Private:** Repository can remain with Team 89 if preferred

**Recommended:** Transfer ownership to TERRAIN for full control.

---

## Maintenance & Support

### Routine Maintenance

#### Monthly Tasks (5-10 minutes)

✅ **Check Usage Metrics**
- Firebase Console → Usage tab
- Verify costs are within expected range
- Check for any errors in Functions logs

✅ **Review Conversation Logs**
- Admin dashboard → Chat Logs
- Ensure chatbot is providing accurate responses
- Identify common questions for documentation

✅ **Test Application**
- Try uploading a document
- Ask a few test questions
- Verify mobile access

#### Quarterly Tasks (30-60 minutes)

✅ **Update Dependencies**
- Review security advisories
- Update Python packages if needed
- Test after updates

✅ **Review User Feedback**
- Collect employee feedback
- Identify improvement areas
- Plan enhancements if needed

✅ **Backup Verification**
- Firebase automatically backs up data
- Verify backups are occurring (Console → Backups)

✅ **Cost Review**
- Analyze usage trends
- Adjust budget alerts if needed
- Optimize if costs increase

### Security Maintenance

#### Password Changes
**Recommended:** Change admin password every 3-6 months

#### API Key Rotation
**Recommended:** Rotate Gemini/OpenAI keys annually

#### Security Rules Review
**Recommended:** Review Firestore and Storage rules annually

### Monitoring & Alerts

#### Firebase Console Monitoring

**Functions Logs:** https://console.firebase.google.com/project/YOUR-PROJECT-ID/functions/logs
- Replace YOUR-PROJECT-ID with your actual project ID
- View all backend errors and warnings
- Search for specific issues
- Set up error alerts

**Performance Monitoring:** (Optional - can enable)
- Track page load times
- Monitor API response times
- Identify performance bottlenecks

#### Budget Alerts

Set up in Google Cloud Console:
1. Go to Billing → Budgets & Alerts
2. Create budget with thresholds:
   - 50% of budget ($10)
   - 90% of budget ($18)
   - 100% of budget ($20)
3. Get email notifications

### Backup & Disaster Recovery

#### Automatic Backups

Firebase automatically handles:
- ✅ Daily Firestore backups (point-in-time recovery)
- ✅ Storage redundancy (multiple data centers)
- ✅ Function deployment history (can rollback)

#### Manual Backup Procedures

**Export Firestore Data:**
```bash
# Using Firebase CLI
firebase firestore:export gs://YOUR-PROJECT-ID.appspot.com/backups/$(date +%Y%m%d)
```

Replace YOUR-PROJECT-ID with your actual Firebase project ID.

**Download All Documents:**
- Firebase Console → Storage
- Download `uploads/` folder periodically

#### Disaster Recovery

**Scenario: Accidental Data Deletion**
- Restore from Firestore backups (up to 7 days)
- Contact Firebase support for assistance

**Scenario: Function Errors After Deployment**
- Rollback to previous deployment
- Firebase Console → Functions → Deployment history

**Scenario: Complete Project Loss**
- Redeploy from GitHub source code
- Restore data from backups
- Reconfigure environment variables

### Who Can Help?

#### For Code/Technical Issues
**Team 89 Contact:** (Provided separately)
- GitHub issues for bug reports
- Email for urgent problems
- Expected response time: 24-48 hours

**Note:** After handover period (typically 30 days), ongoing support would need to be negotiated separately.

#### For Firebase/Google Cloud Issues
**Google Cloud Support:** https://cloud.google.com/support
- Firebase has community forums
- Paid support plans available if needed

#### For Gemini API Issues
**Google AI Support:** https://ai.google.dev/gemini-api/docs/troubleshooting

### Documentation for Developers

If you hire developers to maintain or enhance the application:

📄 **Essential Reading:**
1. [README.md](./README.md) - Setup and architecture overview
2. [API-DOCUMENTATION.md](./API-DOCUMENTATION.md) - Complete API reference
3. [backend/README.md](./backend/README.md) - Backend development guide
4. [frontend/chatbot-app/README.md](./frontend/chatbot-app/README.md) - Frontend guide
5. [TESTING.md](./TESTING.md) - How to run tests

**Code Comments:** The codebase includes extensive inline comments explaining complex logic.

---

## Future Enhancements

### Potential Improvements

The application is production-ready as-is, but here are enhancements you might consider:

#### Short-term (1-3 months of development)

**1. User Management Features**
- Self-service user registration
- Password reset via email
- User profile pages
- Activity tracking per user

**2. Enhanced Admin Dashboard**
- Usage analytics graphs
- Cost tracking dashboard
- Document engagement metrics
- Most-asked questions report

**3. Document Features**
- Document versioning (track updates)
- Document categories/tags
- Bulk upload
- Advanced search filters

**4. Chat Improvements**
- Conversation export (PDF/CSV)
- Feedback thumbs up/down on responses
- Follow-up question suggestions
- Citation of source documents

#### Medium-term (3-6 months of development)

**5. Native Mobile Apps**
- Convert to native iOS app (App Store)
- Convert to native Android app (Google Play)
- Offline document access
- Push notifications for new documents

**6. Advanced AI Features**
- Multi-language support
- Voice input/output
- Summarization of long documents
- Document comparison tool

**7. Integration Features**
- Single Sign-On (SSO) with existing TERRAIN auth
- Slack/Teams integration
- Email notifications
- Calendar integration for policy reminders

**8. Enterprise Features**
- Audit logging (who accessed what)
- Compliance reporting
- Data retention policies
- Advanced security rules

#### Long-term (6-12 months of development)

**9. Advanced Analytics**
- AI-powered usage insights
- Predictive document recommendations
- Knowledge gap analysis
- Employee training recommendations

**10. Workflow Automation**
- Scheduled document reviews
- Automatic policy updates notifications
- Document expiration warnings
- Approval workflows for sensitive documents

### Technical Improvements

**Performance Optimizations:**
- Implement caching layer (Redis)
- Optimize database queries
- Add service worker for offline support
- Image lazy loading improvements

**Security Enhancements:**
- Two-factor authentication (2FA)
- Single Sign-On (SSO)
- Enhanced audit logging
- Penetration testing

**Scalability:**
- Multi-region deployment
- Load balancing
- Database sharding
- CDN optimization

---

## Troubleshooting & FAQs

### Common Issues

#### "Unable to connect to backend"

**Symptoms:** Chat not responding, can't upload documents  
**Cause:** Backend Functions not running or network issue

**Solution:**
1. Check Functions status in your Firebase Console → Functions section
2. Look for errors in Functions logs
3. Verify Firebase billing is active (Blaze plan required)
4. Check if Gemini API key is valid

#### "Document upload fails"

**Symptoms:** Upload button doesn't work or shows error

**Possible Causes:**
- File too large (limit: 100 MB)
- Unsupported file format (must be PDF, DOCX, or TXT)
- Storage quota exceeded
- Backend timeout (for very large files)

**Solution:**
1. Check file size and format
2. Check Storage quota in Firebase Console
3. Check Functions logs for specific error
4. Try with smaller test file

#### "Chat responses are slow or timeout"

**Symptoms:** Responses take >30 seconds or fail

**Possible Causes:**
- Gemini API rate limiting
- Large document context
- Network latency
- Backend cold start

**Solution:**
1. Check Gemini API usage limits
2. Verify API key is active
3. Check Functions logs for timeout errors
4. Try again (cold starts resolve after first request)

#### "Can't log in"

**Symptoms:** Password not working

**Solution:**
1. Verify username is correct (case-sensitive)
2. Reset password using admin account
3. Check Firestore users collection for account
4. Clear browser cache and try again

#### "Images not displaying in chat"

**Symptoms:** Chat mentions images but they don't show

**Possible Causes:**
- Storage permissions issue
- Image extraction failed during upload
- CORS policy blocking request

**Solution:**
1. Check Storage rules in Firebase Console
2. Check Functions logs during document upload
3. Verify images exist in Storage bucket
4. Re-upload document if needed

### Performance Issues

#### "Application loads slowly"

**Common Causes:**
- First-time load (no cache)
- Slow network connection
- Large bundle size

**Solutions:**
- Enable browser caching
- Clear browser cache and reload
- Check Firebase Hosting CDN status
- Use incognito mode to test clean load

#### "Firebase costs are higher than expected"

**Steps to investigate:**
1. Check Firebase Console → Usage
2. Identify which service is over budget
3. Review Functions logs for excessive calls
4. Check for inefficient queries in code
5. Implement caching if needed

### Error Messages

| Error Message | Meaning | Solution |
|---------------|---------|----------|
| "Invalid API key" | Gemini/OpenAI key is wrong or expired | Update API key in Functions config |
| "Quota exceeded" | Hit free tier limit | Upgrade plan or wait for reset |
| "Permission denied" | Security rules blocking request | Check Firestore/Storage rules |
| "Function timeout" | Backend took too long | Check logs, increase timeout if needed |
| "Network error" | Can't reach Firebase | Check internet, Firebase status |

### FAQs

**Q: How many employees can use this?**  
A: Hundreds to thousands with current architecture. For 0-50 users, performance will be excellent.

**Q: Can we customize the AI responses?**  
A: Yes! You can adjust the system prompts in the backend code to change the chatbot's personality and response style.

**Q: Can we use our own AI model instead of Gemini?**  
A: Yes, but requires code changes. The backend is modular - you can swap Gemini for OpenAI, Claude, or custom models.

**Q: What happens if we exceed free tier limits?**  
A: Firebase automatically charges your credit card. You can set budget alerts to get notified before hitting limits.

**Q: Can employees access this outside the office?**  
A: Yes! It's a web app accessible from anywhere. You can restrict access by IP if needed using Firebase security rules.

**Q: How do we add new documents?**  
A: Admins can upload documents through the web interface. No coding or Firebase Console access needed.

**Q: What file types are supported?**  
A: Currently PDF, DOCX (Microsoft Word), and TXT. We can add more formats if needed (XLSX, PPTX, etc.).

**Q: Is our data secure?**  
A: Yes. Data is stored in your Firebase account (Google Cloud), which has enterprise-grade security. All traffic is encrypted (HTTPS). Only authorized users can access via password.

**Q: Can we integrate with Microsoft Teams or Slack?**  
A: Not currently, but this is possible as a future enhancement.

**Q: What happens if Team 89 is no longer available?**  
A: You have full source code access. Any Python/React developer can maintain and enhance the application using the documentation provided.

---

## Contact & Documentation

### Team 89 Contact Information

**Primary Contact:** 
Hugh Buntine
[hughbuntine@gmail.com](mailto:hughbuntine@gmail.com)

More than happy to help with any issues that arise :)


### External Resources

**Firebase Documentation:**
- Hosting: https://firebase.google.com/docs/hosting
- Cloud Functions: https://firebase.google.com/docs/functions
- Firestore: https://firebase.google.com/docs/firestore
- Storage: https://firebase.google.com/docs/storage

**AI APIs:**
- Gemini API: https://ai.google.dev/gemini-api/docs
- OpenAI API: https://platform.openai.com/docs

**Development:**
- React Native: https://reactnative.dev/docs/getting-started
- Expo: https://docs.expo.dev/
- Python: https://docs.python.org/3.12/


---


## Conclusion

Congratulations! You will soon have a **production-ready, AI-powered chatbot** that will help TERRAIN employees/volunteers access company information more efficiently.

### What You're Getting

✅ **Production-Ready Application** - Fully tested and ready to deploy  
✅ **Complete Source Code** - Full control and customization ability  
✅ **Comprehensive Documentation** - Everything needed to maintain and enhance  
✅ **Cost-Effective Solution** - Expected $0-2/month for typical usage  
✅ **Scalable Architecture** - Can grow with your needs  
✅ **Deployment Support** - Team 89 handles deployment to your Firebase project


### Our Commitment

Team 89 will deliver a robust, well-tested, and documented solution deployed to your Firebase infrastructure. We're proud of this work and confident it will serve TERRAIN well.

If you have any questions during the handover period, please don't hesitate to reach out.

**Thank you for the opportunity to work on this project!**

---

**Document Version:** 1.0  
**Last Updated:** October 27, 2025  
**Prepared by:** Team 89, University of Melbourne  
**For:** TERRAIN

---

*This document is part of the TERRAIN Internal Chatbot project deliverables.*

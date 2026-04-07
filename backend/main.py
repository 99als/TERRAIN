from firebase_functions import https_fn
from firebase_admin import initialize_app, firestore
import firebase_admin
import json
import logging
import google.generativeai as genai
from datetime import datetime, timezone
import os
import uuid
import base64
from dotenv import load_dotenv
from app.services.storage_service import StorageService
from app.services.document_service import DocumentService
from app.services.gemini_service import GeminiService

"""
Firebase Functions for Document Upload System

ARCHITECTURE OVERVIEW:
This system uses a dual-storage approach for uploaded documents:

1. FIREBASE STORAGE: Stores actual file content (PDF, DOCX, TXT)
   - Path: documents/{user_id}/{unique_filename}
   - Provides CDN download URLs
   - Handles large binary files efficiently

2. FIRESTORE DATABASE: Stores document metadata and extracted text
   - Collection: 'documents'
   - Enables fast queries, text search, file management
   - Powers chatbot with document content access

ENDPOINTS:
- upload_document: Handles file upload to both Storage + Database
- get_documents: Lists user's documents from Firestore (fast queries)
- delete_document_endpoint: Removes from both Storage + Database
- chat_message: Can reference document text stored in Firestore

USAGE:
- Upload: File → Storage (binary) + Database (metadata + text)
- List: Query Database only (fast)
- Download: Use Storage URL (CDN)
- Chat: Read extracted text from Database (no file download needed)
- Delete: Remove from both Storage + Database

make sure to run 'pip install google-generativeai' in the backend folder
"""

# Load environment variables
load_dotenv()

# Initialize Firebase Admin
initialize_app()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Gemini service
gemini_service = GeminiService()

def _cors_response(response_data, status=200):
    """Helper function to add CORS headers to responses"""
    return https_fn.Response(
        json.dumps(response_data),
        status=status,
        headers={
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': 'https://team89-chatbot-dev.web.app',
            'Access-Control-Allow-Methods': 'GET, POST, DELETE, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type, Authorization'
        }
    )

def _handle_preflight(req: https_fn.Request) -> https_fn.Response:
    """Handle preflight OPTIONS requests"""
    if req.method == 'OPTIONS':
        return https_fn.Response(
            '',
            status=200,
            headers={
                'Access-Control-Allow-Origin': 'https://team89-chatbot-dev.web.app',
                'Access-Control-Allow-Methods': 'GET, POST, DELETE, OPTIONS',
                'Access-Control-Allow-Headers': 'Content-Type, Authorization',
                'Access-Control-Max-Age': '3600'
            }
        )
    return None

def _generate_conversation_id():
    """Generate a unique conversation ID"""
    import uuid
    return f"conv_{uuid.uuid4().hex[:12]}"

def _save_message_to_firebase(user_id: str, conversation_id: str, message_text: str, is_user: bool, response_time: int = None):
    """Save a message to Firebase Firestore"""
    try:
        db = firestore.client()
        message_data = {
            'text': message_text,
            'isUser': is_user,
            'timestamp': datetime.now(timezone.utc),
            'messageId': f"msg_{datetime.now().timestamp()}_{is_user}"
        }

        if response_time is not None:
            message_data['responseTime'] = response_time

        # Save to users/{user_id}/conversations/{conversation_id}/messages/{message_id}
        db.collection('users').document(user_id).collection('conversations').document(conversation_id).collection('messages').add(message_data)

        # Update conversation metadata
        conversation_ref = db.collection('users').document(user_id).collection('conversations').document(conversation_id)
        conversation_doc = conversation_ref.get()

        current_time = datetime.now(timezone.utc)

        if not conversation_doc.exists:
            # Create new conversation with user's first message as summary
            summary = message_text if is_user else 'New conversation'
            conversation_data = {
                'userId': user_id,
                'startTime': current_time,
                'lastActivity': current_time,
                'messageCount': 1,
                'status': 'active',
                'summary': summary
            }
            conversation_ref.set(conversation_data)
        else:
            # Update existing conversation
            conversation_ref.update({
                'lastActivity': current_time,
                'messageCount': firestore.Increment(1)
            })

        logger.info(f"Successfully saved message to Firebase for user {user_id}, conversation {conversation_id}")
        return True

    except Exception as e:
        logger.error(f"Error saving message to Firebase: {str(e)}")
        return False

def _get_conversation_history(user_id: str, conversation_id: str):
    """Get conversation history from Firebase"""
    try:
        db = firestore.client()
        messages_ref = db.collection('users').document(user_id).collection('conversations').document(conversation_id).collection('messages')
        messages = messages_ref.order_by('timestamp').stream()

        conversation_history = []
        for msg in messages:
            msg_data = msg.to_dict()
            conversation_history.append({
                "role": "user" if msg_data['isUser'] else "assistant",
                "content": msg_data['text']
            })

        return conversation_history
    except Exception as e:
        logger.error(f"Error getting conversation history: {str(e)}")
        return []

@https_fn.on_request(memory=1024, timeout_sec=540, secrets=["OPENAI_API_KEY"])
def upload_document(req: https_fn.Request) -> https_fn.Response:
    """Handle document upload"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response
    
    if req.method != 'POST':
        return _cors_response({'error': 'Method not allowed'}, 405)
    
    try:
        data = req.get_json()
        if not data:
            return _cors_response({'error': 'No data provided'}, 400)
        
        # Validate required fields
        required_fields = ['filename', 'contentType', 'content']
        for field in required_fields:
            if field not in data:
                return _cors_response({'error': f'{field} is required'}, 400)
        
        filename = data['filename']
        content_type = data['contentType']
        file_data = data['content']  # Base64 encoded file data
        user_id = data.get('userId', 'anonymous')
        
        # Initialize services
        storage_service = StorageService()
        document_service = DocumentService()
        
        # Validate file type
        if not storage_service.validate_file_type(content_type):
            return _cors_response({'error': f'Unsupported file type: {content_type}'}, 400)
        
        # Decode and validate file size
        try:
            file_bytes = base64.b64decode(file_data)
        except Exception as e:
            return _cors_response({'error': f'Invalid base64 data: {str(e)}'}, 400)
        
        if not storage_service.validate_file_size(len(file_bytes)):
            return _cors_response({'error': 'File size exceeds 100MB limit'}, 400)
        
        # Upload to Firebase Storage
        try:
            storage_path, download_url = storage_service.upload_document(
                file_data, filename, content_type, user_id
            )
        except Exception as e:
            logger.error(f"Storage upload error: {str(e)}")
            return _cors_response({'error': f'Upload failed: {str(e)}'}, 500)
        
        # Parse document content - extract both text and images
        try:
            images = []  # Will hold extracted image metadata
            
            # Use new methods that extract images along with text
            if content_type == 'application/pdf':
                text_content, images = document_service.extract_images_and_text_from_pdf(file_bytes)
                logger.info(f"PDF: Extracted {len(text_content)} characters and {len(images)} images")
            elif content_type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
                text_content, images = document_service.extract_images_and_text_from_docx(file_bytes)
                logger.info(f"DOCX: Extracted {len(text_content)} characters and {len(images)} images")
            else:
                # For TXT and other formats, no images
                text_content = document_service.parse_document(file_bytes, content_type)
                images = []
                logger.info(f"Other format: Extracted {len(text_content)} characters")
        except Exception as e:
            logger.error(f"Document parsing error: {str(e)}", exc_info=True)
            text_content = ""  # Continue without parsed content
            images = []
        
        # Create document metadata
        metadata = document_service.create_document_metadata(
            filename, content_type, len(file_bytes), text_content, user_id
        )
        
        # Save metadata to Firestore FIRST to get document_id
        try:
            logger.info("Attempting to save document metadata to Firestore")
            document_id = document_service.save_document_metadata(
                metadata, storage_path, download_url
            )
            logger.info(f"Successfully saved document metadata with ID: {document_id}")
        except Exception as e:
            logger.error(f"Metadata save error: {str(e)}")
            logger.error(f"Error type: {type(e).__name__}")
            logger.error(f"Storage path: {storage_path}")
            logger.error(f"Download URL: {download_url}")
            logger.error(f"Metadata keys: {metadata.keys()}")
            # Try to delete the uploaded file since metadata save failed
            try:
                storage_service.delete_document(storage_path)
                logger.info("Cleaned up storage file after metadata save failure")
            except Exception as cleanup_error:
                logger.error(f"Failed to cleanup storage file: {str(cleanup_error)}")
            return _cors_response({'error': 'Failed to save document metadata'}, 500)
        
        # Upload extracted images to Firebase Storage with descriptions
        uploaded_images = []
        image_analysis_failed = False
        image_analysis_errors = []
        
        if images:
            logger.info(f"[UPLOAD {document_id}] Uploading {len(images)} images to Firebase Storage with OpenAI descriptions")
            
            from app.services.gemini_service import GeminiService
            import hashlib
            
            gemini_service = GeminiService()
            
            # Track unique images by hash to avoid analyzing duplicates
            image_hash_to_description = {}
            
            for idx, img in enumerate(images):
                try:
                    image_id = f"page_{img['page_number']}_img_{img['image_index']}"
                    storage_url = storage_service.upload_document_image(
                        img['data'],
                        document_id,
                        image_id,
                        img['format']
                    )
                    img['storage_url'] = storage_url
                    
                    # Generate hash of image data to detect duplicates
                    image_hash = hashlib.md5(img['data']).hexdigest()
                    
                    # Generate image description using OpenAI (fast, no rate limits)
                    # Use cached description if we've seen this image before
                    if image_hash in image_hash_to_description:
                        description = image_hash_to_description[image_hash]
                        img['description'] = description
                        logger.info(f"Reusing description for duplicate image {image_id}: {description[:80]}...")
                    else:
                        try:
                            description = gemini_service.generate_image_description(
                                img['data'],
                                img['format']
                            )
                            img['description'] = description
                            image_hash_to_description[image_hash] = description
                            logger.info(f"Generated description for {image_id}: {description[:80]}...")
                        except Exception as desc_error:
                            error_msg = str(desc_error)
                            logger.error(f"[UPLOAD {document_id}] ⚠️  IMAGE ANALYSIS FAILED for {image_id}: {error_msg}", exc_info=True)
                            img['description'] = f"Image from page {img['page_number']}"
                            image_analysis_failed = True
                            
                            # Track unique error types
                            if error_msg not in image_analysis_errors:
                                image_analysis_errors.append(error_msg)
                                logger.error(f"[UPLOAD {document_id}] New error type detected: {error_msg}")
                    
                    uploaded_images.append(img)
                    logger.info(f"Uploaded image {image_id} to {storage_url}")
                        
                except Exception as img_error:
                    logger.error(f"[UPLOAD {document_id}] ❌ CRITICAL: Failed to upload image {image_id}: {str(img_error)}", exc_info=True)
                    image_analysis_failed = True
                    error_msg = f"Failed to upload image: {str(img_error)}"
                    if error_msg not in image_analysis_errors:
                        image_analysis_errors.append(error_msg)
                    # Continue with other images even if one fails
                    continue
            logger.info(f"[UPLOAD {document_id}] Successfully uploaded {len(uploaded_images)} of {len(images)} images with descriptions")
        
        # Process document for RAG (chunking and embeddings)
        processing_success = False
        if text_content and text_content.strip():  # Only process if we have text content
            logger.info(f"[UPLOAD {document_id}] 🔄 Starting RAG processing ({len(text_content)} chars, {len(uploaded_images)} images)")
            try:
                from app.services.document_processor_service import DocumentProcessorService
                processor = DocumentProcessorService()
                
                # Run the processing asynchronously
                import asyncio
                
                # Check if we're already in an event loop
                try:
                    loop = asyncio.get_running_loop()
                    # If we're in a loop, we need to run in a new thread
                    import concurrent.futures
                    import threading
                    
                    def run_processing():
                        new_loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(new_loop)
                        try:
                            return new_loop.run_until_complete(
                                processor.process_document(document_id, filename, text_content, uploaded_images)
                            )
                        finally:
                            new_loop.close()
                    
                    with concurrent.futures.ThreadPoolExecutor() as executor:
                        future = executor.submit(run_processing)
                        processing_success = future.result(timeout=60)  # 60 second timeout
                        
                except RuntimeError:
                    # No event loop running, we can use asyncio directly
                    processing_success = asyncio.run(
                        processor.process_document(document_id, filename, text_content, uploaded_images)
                    )
                
                if processing_success:
                    logger.info(f"[UPLOAD {document_id}] ✅ RAG processing succeeded - document is searchable")
                    # Update the is_taught status to true and set status to completed
                    document_service.update_taught_status(document_id, True)
                    try:
                        db = firestore.client()
                        doc_ref = db.collection('documents').document(document_id)
                        doc_ref.update({
                            'status': 'completed',
                            'updated_at': datetime.now(timezone.utc)
                        })
                        logger.info(f"[UPLOAD {document_id}] Document status updated to 'completed'")
                    except Exception as status_error:
                        logger.warning(f"[UPLOAD {document_id}] Failed to update status to completed: {str(status_error)}")
                else:
                    logger.error(f"[UPLOAD {document_id}] ❌ RAG processing FAILED - document will NOT be searchable")
                    
            except Exception as e:
                logger.error(f"[UPLOAD {document_id}] ❌ CRITICAL ERROR in RAG processing: {str(e)}", exc_info=True)
        else:
            logger.warning(f"[UPLOAD {document_id}] ⚠️  Skipping RAG processing - no text content (text_content={'None' if text_content is None else f'{len(text_content)} chars, empty after strip'})")
        
        # Determine overall status and message
        has_warnings = image_analysis_failed or not processing_success
        warnings = []
        
        if image_analysis_failed:
            warnings.append({
                'type': 'image_analysis',
                'message': 'Some images could not be analyzed. They were uploaded but may have generic descriptions.',
                'details': image_analysis_errors[:3]  # Limit to first 3 unique errors
            })
        
        if not processing_success and text_content and text_content.strip():
            warnings.append({
                'type': 'rag_processing',
                'message': 'Document text processing failed. The document was uploaded but may not be searchable.',
                'details': []
            })
        
        # Build response
        response_data = {
            'document_id': document_id,
            'filename': filename,
            'file_size': len(file_bytes),
            'word_count': metadata['word_count'],
            'character_count': metadata['character_count'],
            'upload_date': metadata['upload_date'].isoformat(),
            'download_url': download_url,
            'status': 'partial' if has_warnings else 'success',
            'message': 'Document uploaded with warnings' if has_warnings else 'Document uploaded successfully',
            'warnings': warnings if has_warnings else [],
            # Detailed status fields
            'rag_processing': 'success' if processing_success else 'failed',
            'image_analysis': 'success' if not image_analysis_failed else 'partial',
            'has_text_content': bool(text_content.strip()) if text_content else False,
            'has_images': len(uploaded_images) > 0,
            'image_count': len(uploaded_images),
            'images_analyzed': len([img for img in uploaded_images if not img['description'].startswith('Image from page')]),
            'images_total': len(images)
        }
        
        # Use 207 Multi-Status for partial success, 201 for complete success
        status_code = 207 if has_warnings else 201
        
        if has_warnings:
            logger.warning(f"[UPLOAD {document_id}] ⚠️  UPLOAD COMPLETED WITH WARNINGS")
            logger.warning(f"[UPLOAD {document_id}] Status: {response_data['status']}")
            logger.warning(f"[UPLOAD {document_id}] RAG Processing: {response_data['rag_processing']}")
            logger.warning(f"[UPLOAD {document_id}] Image Analysis: {response_data['image_analysis']}")
            for warning in warnings:
                logger.warning(f"[UPLOAD {document_id}] - {warning['type']}: {warning['message']}")
                if warning['details']:
                    logger.warning(f"[UPLOAD {document_id}]   Details: {warning['details']}")
        else:
            logger.info(f"[UPLOAD {document_id}] ✅ UPLOAD FULLY SUCCESSFUL - document is searchable with analyzed images")
        
        return _cors_response(response_data, status_code)
        
    except Exception as e:
        logger.error(f"Error in upload_document: {str(e)}")
        return _cors_response({'error': 'Internal server error'}, 500)

@https_fn.on_request(timeout_sec=900)
def process_document_images(req: https_fn.Request) -> https_fn.Response:
    """Background function to analyze images and update chunks with descriptions"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response
    
    if req.method != 'POST':
        return _cors_response({'error': 'Method not allowed'}, 405)
    
    try:
        data = req.get_json() or {}
        document_id = data.get('document_id')
        
        if not document_id:
            return _cors_response({'error': 'document_id is required'}, 400)
        
        logger.info(f"Starting background image analysis for document {document_id}")
        
        # Get document and chunks from Firestore
        db = firestore.client()
        doc_ref = db.collection('documents').document(document_id)
        doc = doc_ref.get()
        
        if not doc.exists:
            return _cors_response({'error': 'Document not found'}, 404)
        
        # Update status to 'analyzing'
        doc_ref.update({
            'image_analysis_status': 'analyzing',
            'updated_at': datetime.now(timezone.utc)
        })
        
        # Get all chunks for this document
        chunks_ref = db.collection('chunks').where('document_id', '==', document_id)
        chunks = list(chunks_ref.stream())
        
        logger.info(f"Found {len(chunks)} chunks to update")
        
        # Get images from Firebase Storage and analyze them
        from app.services.storage_service import StorageService
        from app.services.gemini_service import GeminiService
        
        storage_service = StorageService()
        gemini_service = GeminiService()
        
        # Get list of images from storage using StorageService's bucket
        blobs = list(storage_service.bucket.list_blobs(prefix=f'document_images/{document_id}/'))
        
        images_processed = 0
        images_total = 0
        image_descriptions = {}  # Map image_id to description
        
        # Count total images
        image_blobs = [blob for blob in blobs if not blob.name.endswith('/')]
        images_total = len(image_blobs)
        
        logger.info(f"Found {images_total} images to analyze")
        
        # Update total count
        doc_ref.update({
            'image_analysis_total': images_total,
            'updated_at': datetime.now(timezone.utc)
        })
        
        import time
        for blob in image_blobs:
            try:
                # Extract image_id from blob name (e.g., document_images/{doc_id}/page_1_img_0.jpg)
                image_id = blob.name.split('/')[-1].rsplit('.', 1)[0]  # Remove extension
                
                # Download image
                image_bytes = blob.download_as_bytes()
                image_format = blob.name.split('.')[-1]
                
                # Generate description
                description = gemini_service.generate_image_description(image_bytes, image_format)
                image_descriptions[image_id] = description
                
                images_processed += 1
                
                # Update progress
                doc_ref.update({
                    'image_analysis_current': images_processed,
                    'updated_at': datetime.now(timezone.utc)
                })
                
                logger.info(f"[{images_processed}/{images_total}] Analyzed {image_id}: {description[:80]}...")
                
                # Rate limiting: 7 second delay to stay under gemini-2.0-flash-exp's 10 req/min limit
                if images_processed < images_total:
                    time.sleep(7)
                    
            except Exception as img_error:
                logger.error(f"Failed to analyze image {blob.name}: {str(img_error)}")
                continue
        
        # Update chunks with new descriptions
        chunks_updated = 0
        for chunk_doc in chunks:
            chunk_data = chunk_doc.to_dict()
            if 'image_refs' in chunk_data and chunk_data['image_refs']:
                # Update chunk text with new descriptions
                updated = False
                new_text = chunk_data['text']
                
                for img_ref in chunk_data['image_refs']:
                    image_id = img_ref.get('image_id', '')
                    if image_id in image_descriptions:
                        old_desc = img_ref.get('description', '')
                        new_desc = image_descriptions[image_id]
                        
                        # Replace old placeholder description with new one in chunk text
                        if old_desc in new_text:
                            new_text = new_text.replace(old_desc, new_desc)
                            updated = True
                        
                        # Update image_ref description
                        img_ref['description'] = new_desc
                
                if updated:
                    chunk_doc.reference.update({
                        'text': new_text,
                        'image_refs': chunk_data['image_refs'],
                        'updated_at': datetime.now(timezone.utc)
                    })
                    chunks_updated += 1
        
        # Mark analysis as complete
        doc_ref.update({
            'image_analysis_status': 'completed',
            'image_analysis_current': firestore.DELETE_FIELD,
            'image_analysis_total': firestore.DELETE_FIELD,
            'updated_at': datetime.now(timezone.utc)
        })
        
        logger.info(f"Completed image analysis for document {document_id}: {images_processed}/{images_total} images, {chunks_updated} chunks updated")
        
        return _cors_response({
            'message': 'Image analysis completed',
            'images_processed': images_processed,
            'images_total': images_total,
            'chunks_updated': chunks_updated
        }, 200)
        
    except Exception as e:
        logger.error(f"Error in process_document_images: {str(e)}", exc_info=True)
        # Update status to failed
        try:
            db = firestore.client()
            db.collection('documents').document(document_id).update({
                'image_analysis_status': 'failed',
                'updated_at': datetime.now(timezone.utc)
            })
        except:
            pass
        return _cors_response({'error': 'Internal server error'}, 500)

@https_fn.on_request()
def reprocess_documents(req: https_fn.Request) -> https_fn.Response:
    """Reprocess all documents in the database for RAG"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response
    
    if req.method != 'POST':
        return _cors_response({'error': 'Method not allowed'}, 405)
    
    try:
        data = req.get_json() or {}
        user_id = data.get('userId')
        
        logger.info(f"Starting document reprocessing for user: {user_id}")
        
        # Initialize services
        from app.services.document_service import DocumentService
        from app.services.document_processor_service import DocumentProcessorService
        from app.services.storage_service import StorageService
        
        document_service = DocumentService()
        processor = DocumentProcessorService()
        storage_service = StorageService()
        
        # Get all documents from Firestore instead of Firebase Storage
        try:
            documents = document_service.get_user_documents(user_id, limit=1000)  # Get all documents
            logger.info(f"Found {len(documents)} documents in Firestore")
        except Exception as e:
            logger.error(f"Error fetching documents from Firestore: {str(e)}")
            return _cors_response({'error': 'Failed to fetch documents from Firestore'}, 500)
        
        if not documents:
            return _cors_response({
                'message': 'No documents found to reprocess',
                'processed_count': 0,
                'failed_count': 0,
                'details': []
            })
        
        processed_count = 0
        failed_count = 0
        details = []
        
        import asyncio
        import concurrent.futures
        
        def process_single_document(doc):
            """Process a single document in a new event loop"""
            document_id = doc.get('id')  # Firestore documents use 'id' field
            filename = doc.get('filename', 'unknown')
            text_content = doc.get('text_content', '')
            
            if not text_content or not text_content.strip():
                return {
                    'document_id': document_id,
                    'filename': filename,
                    'status': 'skipped',
                    'reason': 'No text content'
                }
            
            # Delete existing chunks first
            try:
                processor.delete_document_chunks(document_id)
            except Exception as e:
                logger.warning(f"Error deleting existing chunks for {document_id}: {e}")
            
            # Create new event loop for this document
            new_loop = asyncio.new_event_loop()
            asyncio.set_event_loop(new_loop)
            
            try:
                success = new_loop.run_until_complete(
                    processor.process_document(document_id, filename, text_content)
                )
                
                if success:
                    # Update the is_taught status to true after successful reprocessing
                    try:
                        document_service.update_taught_status(document_id, True)
                    except Exception as update_error:
                        logger.warning(f"Failed to update is_taught status for {document_id}: {update_error}")
                    
                    return {
                        'document_id': document_id,
                        'filename': filename,
                        'status': 'success'
                    }
                else:
                    return {
                        'document_id': document_id,
                        'filename': filename,
                        'status': 'failed',
                        'reason': 'Processing returned false'
                    }
                    
            except Exception as e:
                return {
                    'document_id': document_id,
                    'filename': filename,
                    'status': 'failed',
                    'reason': str(e)
                }
            finally:
                new_loop.close()
        
        # Process documents with ThreadPoolExecutor to avoid event loop issues
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            futures = [executor.submit(process_single_document, doc) for doc in documents]
            
            for future in concurrent.futures.as_completed(futures, timeout=300):  # 5 minute timeout
                try:
                    result = future.result()
                    details.append(result)
                    
                    if result['status'] == 'success':
                        processed_count += 1
                    elif result['status'] == 'failed':
                        failed_count += 1
                    # 'skipped' doesn't count as either
                        
                except Exception as e:
                    failed_count += 1
                    details.append({
                        'document_id': 'unknown',
                        'filename': 'unknown',
                        'status': 'failed',
                        'reason': f'Future execution error: {str(e)}'
                    })
        
        logger.info(f"Reprocessing complete. Processed: {processed_count}, Failed: {failed_count}")
        
        return _cors_response({
            'message': f'Reprocessing complete. Processed: {processed_count}, Failed: {failed_count}',
            'processed_count': processed_count,
            'failed_count': failed_count,
            'total_documents': len(documents),
            'details': details
        })
        
    except Exception as e:
        logger.error(f"Error in reprocess_documents: {str(e)}")
        return _cors_response({'error': 'Internal server error'}, 500)

@https_fn.on_request()
def get_documents(req: https_fn.Request) -> https_fn.Response:
    """Get list of uploaded documents"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response
    
    if req.method != 'GET':
        return _cors_response({'error': 'Method not allowed'}, 405)
    
    try:
        # Get query parameters
        user_id = req.args.get('userId')
        try:
            limit = int(req.args.get('limit', 50))
        except (ValueError, TypeError):
            limit = 50
        
        logger.info(f"Getting documents for user_id: {user_id}, limit: {limit}")
        
        # Initialize document service
        try:
            document_service = DocumentService()
        except Exception as e:
            logger.error(f"Failed to initialize DocumentService: {str(e)}")
            return _cors_response({'error': 'Service initialization failed'}, 500)
        
        # Get documents
        try:
            documents = document_service.get_user_documents(user_id, limit)
            logger.info(f"Successfully retrieved {len(documents)} documents")
        except Exception as e:
            logger.error(f"Failed to get documents: {str(e)}")
            # Return empty list instead of error to prevent frontend issues
            documents = []
        
        # Calculate stats
        stats = {
            'total_documents': len(documents),
            'total_size': sum(doc.get('file_size', 0) for doc in documents),
            'file_types': {},
            'status_counts': {'processing': 0, 'completed': 0, 'failed': 0}
        }
        
        for doc in documents:
            # Count file types
            content_type = doc.get('content_type', 'unknown')
            if content_type in stats['file_types']:
                stats['file_types'][content_type] += 1
            else:
                stats['file_types'][content_type] = 1
            
            # Count statuses
            status = doc.get('status', 'completed')
            if status in stats['status_counts']:
                stats['status_counts'][status] += 1
        
        return _cors_response({
            'documents': documents,
            'stats': stats
        })
        
    except Exception as e:
        logger.error(f"Error in get_documents: {str(e)}")
        # Return empty result instead of 500 error to prevent frontend crashes
        return _cors_response({
            'documents': [],
            'stats': {
                'total_documents': 0,
                'total_size': 0,
                'file_types': {},
                'status_counts': {'processing': 0, 'completed': 0, 'failed': 0}
            }
        })

@https_fn.on_request()
def delete_document_endpoint(req: https_fn.Request) -> https_fn.Response:
    """Delete a document"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response
    
    if req.method != 'DELETE':
        return _cors_response({'error': 'Method not allowed'}, 405)
    
    try:
        data = req.get_json()
        if not data or 'document_id' not in data:
            return _cors_response({'error': 'document_id is required'}, 400)
        
        document_id = data['document_id']
        user_id = data.get('userId')
        user_role = data.get('userRole', 'employee')  # Get user role, default to employee
        
        # Initialize services
        storage_service = StorageService()
        document_service = DocumentService()
        
        # Get document metadata to find storage path
        db = firestore.client()
        doc_ref = db.collection('documents').document(document_id)
        doc = doc_ref.get()
        
        if not doc.exists:
            return _cors_response({'error': 'Document not found'}, 404)
        
        doc_data = doc.to_dict()
        
        # No permission check needed - only admins can access the delete page
        # So anyone who can see the page can delete documents
        
        # Delete associated chunks first
        from app.services.document_processor_service import DocumentProcessorService
        processor = DocumentProcessorService()
        
        # Try deleting chunks using the Firestore document ID
        chunks_deleted = processor.delete_document_chunks(document_id)
        logger.info(f"Chunks deletion using document_id {document_id}: {'successful' if chunks_deleted else 'failed'}")
        
        # Also try deleting chunks using storage path as document_id (for compatibility)
        storage_path = doc_data.get('storage_path')
        if storage_path:
            # Convert storage path to the format used in chunks
            # e.g., "documents/anonymous/filename.pdf" -> "documents_anonymous_filename_pdf"
            storage_based_doc_id = storage_path.replace('/', '_').replace('.', '_')
            chunks_deleted_alt = processor.delete_document_chunks(storage_based_doc_id)
            logger.info(f"Chunks deletion using storage-based ID {storage_based_doc_id}: {'successful' if chunks_deleted_alt else 'failed'}")
            
            # Delete from storage
            storage_service.delete_document(storage_path)
        
        # Delete associated images
        try:
            images_deleted = storage_service.delete_document_images(document_id)
            logger.info(f"Images deletion for {document_id}: {'successful' if images_deleted else 'failed'}")
        except Exception as img_error:
            logger.warning(f"Error deleting images for {document_id}: {str(img_error)}")
        
        # Delete from Firestore (no user_id check - admins only access this endpoint)
        success = document_service.delete_document(document_id, user_id=None)
        
        if success:
            return _cors_response({
                'message': 'Document deleted successfully',
                'document_id': document_id,
                'chunks_deleted': chunks_deleted
            })
        else:
            error_msg = f'Failed to delete document {document_id} from Firestore'
            logger.error(error_msg)
            return _cors_response({
                'error': error_msg,
                'document_id': document_id
            }, 500)
        
    except Exception as e:
        error_msg = f"Error in delete_document: {str(e)}"
        logger.error(error_msg)
        import traceback
        logger.error(traceback.format_exc())
        return _cors_response({
            'error': f'Internal server error: {str(e)}',
            'details': str(e)
        }, 500)

@https_fn.on_request()
def health_check(req: https_fn.Request) -> https_fn.Response:
    """Health check endpoint"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response
    
    if req.method != 'GET':
        return _cors_response({'error': 'Method not allowed'}, 405)
    
    # TODO: Implement health check logic here (e.g., check database connectivity)
    return _cors_response({
        'status': 'healthy',
        'message': 'API is running',
        'version': '1.0.0'
    })

@https_fn.on_request()
def chat_message(req: https_fn.Request) -> https_fn.Response:
    """Handle asking a question to the chatbot and conversation management"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response

    if req.method == 'GET':
        # Handle conversation retrieval
        try:
            action = req.args.get('action')
            user_id = req.args.get('userId', 'admin')

            if action == 'delete_conversation':
                conversation_id = req.args.get('conversationId')
                if not conversation_id:
                    return _cors_response({'error': 'conversationId is required'}, 400)

                db = firestore.client()

                # Delete all messages in the conversation
                messages_ref = db.collection('users').document(user_id).collection('conversations').document(conversation_id).collection('messages')
                messages = messages_ref.stream()
                for msg in messages:
                    msg.reference.delete()

                # Delete the conversation document
                conversation_ref = db.collection('users').document(user_id).collection('conversations').document(conversation_id)
                conversation_ref.delete()

                return _cors_response({'message': 'Conversation deleted successfully'})

            elif action == 'get_conversations':
                limit = int(req.args.get('limit', 50))
                message_limit = int(req.args.get('messageLimit', 5))  # Add parameter for message limit

                db = firestore.client()
                conversations = []
                conversations_ref = db.collection('users').document(user_id).collection('conversations')
                conversations_query = conversations_ref.order_by('lastActivity', direction=firestore.Query.DESCENDING).limit(limit)

                for conv_doc in conversations_query.stream():
                    conv_data = conv_doc.to_dict()

                    # Get messages based on messageLimit parameter
                    messages_ref = conversations_ref.document(conv_doc.id).collection('messages')
                    if message_limit > 0:
                        messages_query = messages_ref.order_by('timestamp').limit(message_limit)
                    else:
                        # If messageLimit is 0 or negative, get all messages
                        messages_query = messages_ref.order_by('timestamp')

                    messages = []
                    total_response_time = 0
                    response_count = 0

                    for msg_doc in messages_query.stream():
                        msg_data = msg_doc.to_dict()
                        messages.append({
                            'id': msg_doc.id,
                            'text': msg_data.get('text', ''),
                            'isUser': msg_data.get('isUser', True),
                            'timestamp': msg_data.get('timestamp').isoformat() if msg_data.get('timestamp') else '',
                            'responseTime': msg_data.get('responseTime')
                        })

                        # Calculate average response time
                        if not msg_data.get('isUser') and msg_data.get('responseTime'):
                            total_response_time += msg_data.get('responseTime', 0)
                            response_count += 1

                    avg_response_time = total_response_time / response_count if response_count > 0 else 0

                    conversation = {
                        'id': conv_doc.id,
                        'userId': conv_data.get('userId', user_id),
                        'startTime': conv_data.get('startTime').isoformat() if conv_data.get('startTime') else '',
                        'lastActivity': conv_data.get('lastActivity').isoformat() if conv_data.get('lastActivity') else '',
                        'messageCount': conv_data.get('messageCount', 0),
                        'status': conv_data.get('status', 'active'),
                        'summary': conv_data.get('summary', 'No summary available'),
                        'avgResponseTime': avg_response_time,
                        'messages': messages
                    }
                    conversations.append(conversation)

                return _cors_response({
                    'conversations': conversations,
                    'total': len(conversations)
                })

            elif action == 'get_conversation_full':
                conversation_id = req.args.get('conversationId')
                if not conversation_id:
                    return _cors_response({'error': 'conversationId is required'}, 400)

                db = firestore.client()
                # Get conversation metadata
                conv_ref = db.collection('users').document(user_id).collection('conversations').document(conversation_id)
                conv_doc = conv_ref.get()

                if not conv_doc.exists:
                    return _cors_response({'error': 'Conversation not found'}, 404)

                conv_data = conv_doc.to_dict()

                # Get all messages without limit
                messages_ref = conv_ref.collection('messages')
                messages_query = messages_ref.order_by('timestamp')

                messages = []
                total_response_time = 0
                response_count = 0

                for msg_doc in messages_query.stream():
                    msg_data = msg_doc.to_dict()
                    messages.append({
                        'id': msg_doc.id,
                        'text': msg_data.get('text', ''),
                        'isUser': msg_data.get('isUser', True),
                        'timestamp': msg_data.get('timestamp').isoformat() if msg_data.get('timestamp') else '',
                        'responseTime': msg_data.get('responseTime')
                    })

                    # Calculate average response time
                    if not msg_data.get('isUser') and msg_data.get('responseTime'):
                        total_response_time += msg_data.get('responseTime', 0)
                        response_count += 1

                avg_response_time = total_response_time / response_count if response_count > 0 else 0

                conversation = {
                    'id': conversation_id,
                    'userId': conv_data.get('userId', user_id),
                    'startTime': conv_data.get('startTime').isoformat() if conv_data.get('startTime') else '',
                    'lastActivity': conv_data.get('lastActivity').isoformat() if conv_data.get('lastActivity') else '',
                    'messageCount': conv_data.get('messageCount', 0),
                    'status': conv_data.get('status', 'active'),
                    'summary': conv_data.get('summary', 'No summary available'),
                    'avgResponseTime': avg_response_time,
                    'messages': messages
                }

                return _cors_response(conversation)

            else:
                return _cors_response({'error': 'Invalid action parameter'}, 400)

        except Exception as e:
            logger.error(f"Error in conversation retrieval: {str(e)}")
            return _cors_response({'error': 'Internal server error'}, 500)

    if req.method != 'POST':
        return _cors_response({'error': 'Method not allowed'}, 405)

    start_time = datetime.now()

    try:
        data = req.get_json()
        if 'message' not in data:
            return _cors_response({'error': 'Message is required'}, 400)

        # Extract user_id from request data, default to 'admin' if not provided
        user_id = data.get('userId', 'admin')
        user_message = data['message']
        conversation_id = data.get('conversation_id')

        # Get response from Gemini service
        response = gemini_service.get_response(user_message, conversation_id)
        
        # Calculate response time
        end_time = datetime.now()
        response_time_ms = int((end_time - start_time).total_seconds() * 1000)

        # Save user message to Firebase
        save_success_user = _save_message_to_firebase(
            user_id=user_id,
            conversation_id=response['conversation_id'],
            message_text=user_message,
            is_user=True
        )

        # Save bot response to Firebase
        save_success_bot = _save_message_to_firebase(
            user_id=user_id,
            conversation_id=response['conversation_id'],
            message_text=response['text'],
            is_user=False,
            response_time=response_time_ms
        )

        if not (save_success_user and save_success_bot):
            logger.warning(f"Failed to save messages to Firebase for user {user_id}")

        return _cors_response({
            'response': response['text'],
            'conversation_id': response['conversation_id'],
            'conversation': response['conversation'],
            'timestamp': response['timestamp'],
            'image_references': response.get('image_references', [])  # NEW: Include image references
        })

    except Exception as e:
        logger.error(f"Error in chat_message: {str(e)}")
        return _cors_response({'error': 'Internal server error'}, 500)

@https_fn.on_request()
def get_conversations(req: https_fn.Request) -> https_fn.Response:
    """Get user conversations"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response

    if req.method != 'GET':
        return _cors_response({'error': 'Method not allowed'}, 405)

    try:
        user_id = req.args.get('userId', 'admin')
        limit = int(req.args.get('limit', 50))

        db = firestore.client()
        conversations = []
        conversations_ref = db.collection('users').document(user_id).collection('conversations')
        conversations_query = conversations_ref.order_by('lastActivity', direction=firestore.Query.DESCENDING).limit(limit)

        for conv_doc in conversations_query.stream():
            conv_data = conv_doc.to_dict()

            # Get the first few messages for preview
            messages_ref = conversations_ref.document(conv_doc.id).collection('messages')
            messages_query = messages_ref.order_by('timestamp').limit(5)

            messages = []
            total_response_time = 0
            response_count = 0

            for msg_doc in messages_query.stream():
                msg_data = msg_doc.to_dict()
                messages.append({
                    'id': msg_doc.id,
                    'text': msg_data.get('text', ''),
                    'isUser': msg_data.get('isUser', True),
                    'timestamp': msg_data.get('timestamp').isoformat() if msg_data.get('timestamp') else '',
                    'responseTime': msg_data.get('responseTime')
                })

                # Calculate average response time
                if not msg_data.get('isUser') and msg_data.get('responseTime'):
                    total_response_time += msg_data.get('responseTime', 0)
                    response_count += 1

            avg_response_time = total_response_time / response_count if response_count > 0 else 0

            conversation = {
                'id': conv_doc.id,
                'userId': conv_data.get('userId', user_id),
                'startTime': conv_data.get('startTime').isoformat() if conv_data.get('startTime') else '',
                'lastActivity': conv_data.get('lastActivity').isoformat() if conv_data.get('lastActivity') else '',
                'messageCount': conv_data.get('messageCount', 0),
                'status': conv_data.get('status', 'active'),
                'summary': conv_data.get('summary', 'No summary available'),
                'avgResponseTime': avg_response_time,
                'messages': messages
            }
            conversations.append(conversation)

        return _cors_response({
            'conversations': conversations,
            'total': len(conversations)
        })

    except Exception as e:
        logger.error(f"Error in get_conversations: {str(e)}")
        return _cors_response({'error': 'Internal server error'}, 500)

@https_fn.on_request()
def get_conversation_details(req: https_fn.Request) -> https_fn.Response:
    """Get detailed conversation with all messages"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response

    if req.method != 'GET':
        return _cors_response({'error': 'Method not allowed'}, 405)

    try:
        conversation_id = req.args.get('conversationId')
        user_id = req.args.get('userId', 'admin')

        if not conversation_id:
            return _cors_response({'error': 'conversationId is required'}, 400)

        db = firestore.client()
        # Get conversation metadata
        conv_ref = db.collection('users').document(user_id).collection('conversations').document(conversation_id)
        conv_doc = conv_ref.get()

        if not conv_doc.exists:
            return _cors_response({'error': 'Conversation not found'}, 404)

        conv_data = conv_doc.to_dict()

        # Get all messages
        messages_ref = conv_ref.collection('messages')
        messages_query = messages_ref.order_by('timestamp')

        messages = []
        total_response_time = 0
        response_count = 0

        for msg_doc in messages_query.stream():
            msg_data = msg_doc.to_dict()
            messages.append({
                'id': msg_doc.id,
                'text': msg_data.get('text', ''),
                'isUser': msg_data.get('isUser', True),
                'timestamp': msg_data.get('timestamp').isoformat() if msg_data.get('timestamp') else '',
                'responseTime': msg_data.get('responseTime')
            })

            # Calculate average response time
            if not msg_data.get('isUser') and msg_data.get('responseTime'):
                total_response_time += msg_data.get('responseTime', 0)
                response_count += 1

        avg_response_time = total_response_time / response_count if response_count > 0 else 0

        conversation = {
            'id': conversation_id,
            'userId': conv_data.get('userId', user_id),
            'startTime': conv_data.get('startTime').isoformat() if conv_data.get('startTime') else '',
            'lastActivity': conv_data.get('lastActivity').isoformat() if conv_data.get('lastActivity') else '',
            'messageCount': conv_data.get('messageCount', 0),
            'status': conv_data.get('status', 'active'),
            'summary': conv_data.get('summary', 'No summary available'),
            'avgResponseTime': avg_response_time,
            'messages': messages
        }

        return _cors_response(conversation)

    except Exception as e:
        logger.error(f"Error in get_conversation_details: {str(e)}")
        return _cors_response({'error': 'Internal server error'}, 500)


@https_fn.on_request()
def get_all_user_conversations(req: https_fn.Request) -> https_fn.Response:
    """Get conversations from all users (admin only)"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response

    if req.method != 'GET':
        return _cors_response({'error': 'Method not allowed'}, 405)

    try:
        limit = int(req.args.get('limit', 50))
        debug = req.args.get('debug', 'false').lower() == 'true'

        # Connect to the 'nam5' database (not default)
        db = firestore.client()
        all_conversations = []
        debug_info = {}
        
        # Get all users
        users_ref = db.collection('users')
        
        # Use list_documents() because user documents may be empty (no fields)
        # .get() and .stream() filter out empty documents, but list_documents() returns all document IDs
        try:
            user_refs = list(users_ref.list_documents())
            logger.info(f"📊 Found {len(user_refs)} user document references")
            logger.info(f"📊 User IDs: {[ref.id for ref in user_refs]}")
            
            debug_info['query_succeeded'] = True
            debug_info['query_error'] = None
            debug_info['total_users'] = len(user_refs)
            debug_info['user_ids'] = [ref.id for ref in user_refs]
        except Exception as query_error:
            user_refs = []
            debug_info['query_succeeded'] = False
            debug_info['query_error'] = str(query_error)
            logger.error(f"❌ Error listing user documents: {str(query_error)}")
        
        # Also try to list all collections at the root level
        if debug:
            try:
                collections = list(db.collections())
                debug_info['root_collections'] = [col.id for col in collections]
            except Exception as col_error:
                debug_info['root_collections'] = f"Error: {str(col_error)}"

        # Iterate through user document references
        for user_ref in user_refs:
            user_id = user_ref.id
            logger.info(f"👤 Processing user: {user_id}")
            
            # Get conversations subcollection for this user
            conversations_ref = user_ref.collection('conversations')
            
            try:
                conversations_query = conversations_ref.order_by('lastActivity', direction=firestore.Query.DESCENDING)
                conversations_list = list(conversations_query.stream())
                logger.info(f"💬 Found {len(conversations_list)} conversations for user {user_id}")
                
                for conv_doc in conversations_list:
                    conv_data = conv_doc.to_dict()
                    logger.info(f"  📝 Conversation {conv_doc.id}: {conv_data.get('summary', 'No summary')[:50]}")

                    # Get ALL messages (not just first 5)
                    messages_ref = conversations_ref.document(conv_doc.id).collection('messages')
                    messages_query = messages_ref.order_by('timestamp')

                    messages = []
                    total_response_time = 0
                    response_count = 0

                    for msg_doc in messages_query.stream():
                        msg_data = msg_doc.to_dict()
                        messages.append({
                            'id': msg_doc.id,
                            'text': msg_data.get('text', ''),
                            'isUser': msg_data.get('isUser', True),
                            'timestamp': msg_data.get('timestamp').isoformat() if msg_data.get('timestamp') else '',
                            'responseTime': msg_data.get('responseTime')
                        })

                        # Calculate average response time
                        if not msg_data.get('isUser') and msg_data.get('responseTime'):
                            total_response_time += msg_data.get('responseTime', 0)
                            response_count += 1

                    logger.info(f"    ✉️  Loaded {len(messages)} messages for conversation {conv_doc.id}")
                    avg_response_time = total_response_time / response_count if response_count > 0 else 0

                    conversation = {
                        'id': conv_doc.id,
                        'userId': conv_data.get('userId', user_id),
                        'startTime': conv_data.get('startTime').isoformat() if conv_data.get('startTime') else '',
                        'lastActivity': conv_data.get('lastActivity').isoformat() if conv_data.get('lastActivity') else '',
                        'messageCount': conv_data.get('messageCount', 0),
                        'status': conv_data.get('status', 'active'),
                        'summary': conv_data.get('summary', 'No summary available'),
                        'avgResponseTime': avg_response_time,
                        'messages': messages
                    }
                    all_conversations.append(conversation)
            except Exception as user_error:
                # If ordering by lastActivity fails (field doesn't exist or not indexed), 
                # just get all conversations without ordering
                logger.warning(f"⚠️  Could not order conversations for user {user_id}: {str(user_error)}")
                logger.info(f"🔄 Fetching conversations without ordering for user {user_id}")
                
                conversations_list = list(conversations_ref.stream())
                logger.info(f"💬 Found {len(conversations_list)} conversations for user {user_id} (unordered)")
                
                for conv_doc in conversations_list:
                    conv_data = conv_doc.to_dict()
                    logger.info(f"  📝 Conversation {conv_doc.id}: {conv_data.get('summary', 'No summary')[:50]}")

                    # Get ALL messages (not just first 5)
                    messages_ref = conversations_ref.document(conv_doc.id).collection('messages')
                    
                    try:
                        messages_query = messages_ref.order_by('timestamp')
                        messages_docs = messages_query.stream()
                    except:
                        # If timestamp ordering fails, just get all messages unordered
                        logger.warning(f"⚠️  Could not order messages by timestamp for conversation {conv_doc.id}")
                        messages_docs = messages_ref.stream()

                    messages = []
                    total_response_time = 0
                    response_count = 0

                    for msg_doc in messages_docs:
                        msg_data = msg_doc.to_dict()
                        messages.append({
                            'id': msg_doc.id,
                            'text': msg_data.get('text', ''),
                            'isUser': msg_data.get('isUser', True),
                            'timestamp': msg_data.get('timestamp').isoformat() if msg_data.get('timestamp') else '',
                            'responseTime': msg_data.get('responseTime')
                        })

                        # Calculate average response time
                        if not msg_data.get('isUser') and msg_data.get('responseTime'):
                            total_response_time += msg_data.get('responseTime', 0)
                            response_count += 1

                    logger.info(f"    ✉️  Loaded {len(messages)} messages for conversation {conv_doc.id}")
                    avg_response_time = total_response_time / response_count if response_count > 0 else 0

                    conversation = {
                        'id': conv_doc.id,
                        'userId': conv_data.get('userId', user_id),
                        'startTime': conv_data.get('startTime').isoformat() if conv_data.get('startTime') else '',
                        'lastActivity': conv_data.get('lastActivity').isoformat() if conv_data.get('lastActivity') else '',
                        'messageCount': conv_data.get('messageCount', 0),
                        'status': conv_data.get('status', 'active'),
                        'summary': conv_data.get('summary', 'No summary available'),
                        'avgResponseTime': avg_response_time,
                        'messages': messages
                    }
                    all_conversations.append(conversation)

        logger.info(f"✅ Total conversations found across all users: {len(all_conversations)}")

        # Sort all conversations by lastActivity (most recent first)
        all_conversations.sort(key=lambda x: x.get('lastActivity', ''), reverse=True)
        
        # Apply limit after sorting
        limited_conversations = all_conversations[:limit]

        logger.info(f"📦 Returning {len(limited_conversations)} conversations (limit: {limit})")

        response_data = {
            'conversations': limited_conversations,
            'total': len(limited_conversations)
        }
        
        if debug:
            response_data['debug'] = debug_info

        return _cors_response(response_data)

    except Exception as e:
        logger.error(f"❌ Error in get_all_user_conversations: {str(e)}")
        import traceback
        logger.error(f"❌ Traceback: {traceback.format_exc()}")
        return _cors_response({'error': 'Internal server error'}, 500)


@https_fn.on_request()
def debug_conversation_timestamps(req: https_fn.Request) -> https_fn.Response:
    """Debug endpoint to check conversation timestamps"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response

    if req.method != 'GET':
        return _cors_response({'error': 'Method not allowed'}, 405)

    try:
        db = firestore.client()
        users_ref = db.collection('users')
        
        all_conversations = []
        now = datetime.now(timezone.utc)
        
        for user_doc in users_ref.stream():
            user_id = user_doc.id
            conversations_ref = users_ref.document(user_id).collection('conversations')
            
            for conv_doc in conversations_ref.stream():
                conv_data = conv_doc.to_dict()
                last_activity = conv_data.get('lastActivity')
                
                if last_activity:
                    # Calculate age in days
                    age_delta = now - last_activity
                    age_days = age_delta.total_seconds() / 86400
                    
                    all_conversations.append({
                        'id': conv_doc.id,
                        'userId': user_id,
                        'lastActivity': last_activity.isoformat() if last_activity else None,
                        'ageDays': round(age_days, 2),
                        'summary': conv_data.get('summary', '')[:50]
                    })
        
        # Sort by age
        all_conversations.sort(key=lambda x: x['ageDays'], reverse=True)
        
        return _cors_response({
            'currentTime': now.isoformat(),
            'totalConversations': len(all_conversations),
            'conversations': all_conversations[:50]  # Return first 50
        })

    except Exception as e:
        logger.error(f"Error in debug_conversation_timestamps: {str(e)}")
        return _cors_response({'error': 'Internal server error'}, 500)


@https_fn.on_request()
def delete_conversations_by_time(req: https_fn.Request) -> https_fn.Response:
    """Delete conversations older than specified time period"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response

    if req.method != 'DELETE':
        return _cors_response({'error': 'Method not allowed'}, 405)

    try:
        # Get parameters from query string or request body
        if req.method == 'DELETE' and req.content_type and 'application/json' in req.content_type:
            data = req.get_json()
            time_value = data.get('timeValue')
            time_period = data.get('timePeriod')
        else:
            time_value = req.args.get('timeValue')
            time_period = req.args.get('timePeriod')

        if not time_value or not time_period:
            return _cors_response({'error': 'timeValue and timePeriod are required'}, 400)

        try:
            time_value = int(time_value)
        except ValueError:
            return _cors_response({'error': 'timeValue must be a number'}, 400)

        if time_value < 1 or time_value > 100:
            return _cors_response({'error': 'timeValue must be between 1 and 100'}, 400)

        if time_period not in ['day', 'week', 'month', 'year']:
            return _cors_response({'error': 'timePeriod must be one of: day, week, month, year'}, 400)

        # Calculate the cutoff timestamp
        from datetime import timedelta
        now = datetime.now(timezone.utc)
        
        time_deltas = {
            'day': timedelta(days=time_value),
            'week': timedelta(weeks=time_value),
            'month': timedelta(days=time_value * 30),  # Approximate
            'year': timedelta(days=time_value * 365)   # Approximate
        }
        
        cutoff_time = now - time_deltas[time_period]
        
        logger.info(f"Delete conversations request: {time_value} {time_period}(s)")
        logger.info(f"Current time (UTC): {now}")
        logger.info(f"Cutoff time (UTC): {cutoff_time}")

        db = firestore.client()
        deleted_count = 0
        checked_count = 0
        debug_info = []
        
        # Get all users - use list_documents() because user documents may be empty
        users_ref = db.collection('users')
        user_refs = list(users_ref.list_documents())
        
        logger.info(f"Found {len(user_refs)} users in database")
        
        for user_ref in user_refs:
            user_id = user_ref.id
            logger.info(f"Processing user: {user_id}")
            conversations_ref = user_ref.collection('conversations')
            
            # Get ALL conversations to check timestamps
            all_conversations = list(conversations_ref.stream())
            logger.info(f"User {user_id} has {len(all_conversations)} conversations")
            
            for conv_doc in all_conversations:
                checked_count += 1
                conv_data = conv_doc.to_dict()
                last_activity = conv_data.get('lastActivity')
                conversation_id = conv_doc.id
                
                # Log info about this conversation
                if last_activity:
                    age_delta = now - last_activity
                    age_days = age_delta.total_seconds() / 86400
                    
                    # Add to debug info (first 20 conversations)
                    if len(debug_info) < 20:
                        debug_info.append({
                            'id': conversation_id,
                            'userId': user_id,
                            'lastActivity': last_activity.isoformat(),
                            'ageDays': round(age_days, 2),
                            'willDelete': last_activity < cutoff_time
                        })
                    
                    # Check if this conversation should be deleted
                    if last_activity < cutoff_time:
                        logger.info(f"Deleting conversation {conversation_id} with lastActivity: {last_activity} (age: {age_days:.2f} days)")
                    # Check if this conversation should be deleted
                    if last_activity < cutoff_time:
                        logger.info(f"Deleting conversation {conversation_id} with lastActivity: {last_activity} (age: {age_days:.2f} days)")
                        
                        # Delete all messages in the conversation
                        messages_ref = conversations_ref.document(conversation_id).collection('messages')
                        messages = messages_ref.stream()
                        
                        batch = db.batch()
                        message_count = 0
                        
                        for msg in messages:
                            batch.delete(msg.reference)
                            message_count += 1
                            
                            # Commit batch every 500 operations (Firestore limit)
                            if message_count % 500 == 0:
                                batch.commit()
                                batch = db.batch()
                        
                        # Commit remaining messages
                        if message_count % 500 != 0:
                            batch.commit()
                        
                        # Delete the conversation document
                        conversations_ref.document(conversation_id).delete()
                        deleted_count += 1

        logger.info(f"Checked {checked_count} conversations, deleted {deleted_count} conversations older than {time_value} {time_period}(s)")
        
        # Sort debug info by age
        debug_info.sort(key=lambda x: x['ageDays'], reverse=True)
        
        return _cors_response({
            'message': f'Successfully deleted {deleted_count} conversations',
            'deletedCount': deleted_count,
            'checkedCount': checked_count,
            'cutoffTime': cutoff_time.isoformat(),
            'currentTime': now.isoformat(),
            'debugInfo': debug_info
        })

    except Exception as e:
        logger.error(f"Error in delete_conversations_by_time: {str(e)}")
        return _cors_response({'error': 'Internal server error'}, 500)


@https_fn.on_request()
def delete_all_conversations(req: https_fn.Request) -> https_fn.Response:
    """Delete all conversations from all users"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response

    if req.method != 'DELETE':
        return _cors_response({'error': 'Method not allowed'}, 405)

    try:
        db = firestore.client()
        deleted_count = 0
        
        # Get all users - use list_documents() because user documents may be empty
        users_ref = db.collection('users')
        user_refs = list(users_ref.list_documents())
        
        for user_ref in user_refs:
            user_id = user_ref.id
            conversations_ref = user_ref.collection('conversations')
            
            # Get all conversations for this user
            conversations = conversations_ref.stream()
            
            for conv_doc in conversations:
                conversation_id = conv_doc.id
                
                # Delete all messages in the conversation
                messages_ref = conversations_ref.document(conversation_id).collection('messages')
                messages = messages_ref.stream()
                
                batch = db.batch()
                message_count = 0
                
                for msg in messages:
                    batch.delete(msg.reference)
                    message_count += 1
                    
                    # Commit batch every 500 operations (Firestore limit)
                    if message_count % 500 == 0:
                        batch.commit()
                        batch = db.batch()
                
                # Commit remaining messages
                if message_count % 500 != 0:
                    batch.commit()
                
                # Delete the conversation document
                conversations_ref.document(conversation_id).delete()
                deleted_count += 1

        logger.info(f"Deleted all {deleted_count} conversations")
        return _cors_response({
            'message': f'Successfully deleted all {deleted_count} conversations',
            'deletedCount': deleted_count
        })

    except Exception as e:
        logger.error(f"Error in delete_all_conversations: {str(e)}")
        return _cors_response({'error': 'Internal server error'}, 500)


@https_fn.on_request()
def get_passwords(req: https_fn.Request) -> https_fn.Response:
    """Get current passwords from Firestore (admin only endpoint)"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response

    if req.method != 'GET':
        return _cors_response({'error': 'Method not allowed'}, 405)

    try:
        db = firestore.client()
        passwords_ref = db.collection('config').document('passwords')
        passwords_doc = passwords_ref.get()

        if not passwords_doc.exists:
            # Initialize with default passwords if not exists
            default_passwords = {
                'employeePassword': 'emp',
                'adminPassword': 'adm',
                'lastModified': firestore.SERVER_TIMESTAMP,
                'modifiedBy': 'system-init'
            }
            passwords_ref.set(default_passwords)
            return _cors_response({
                'employeePassword': default_passwords['employeePassword'],
                'adminPassword': default_passwords['adminPassword']
            })

        passwords_data = passwords_doc.to_dict()
        return _cors_response({
            'employeePassword': passwords_data.get('employeePassword', 'emp'),
            'adminPassword': passwords_data.get('adminPassword', 'adm'),
            'lastModified': passwords_data.get('lastModified').isoformat() if passwords_data.get('lastModified') else None,
            'modifiedBy': passwords_data.get('modifiedBy', 'unknown')
        })

    except Exception as e:
        logger.error(f"Error in get_passwords: {str(e)}")
        return _cors_response({'error': 'Internal server error'}, 500)


@https_fn.on_request()
def update_passwords(req: https_fn.Request) -> https_fn.Response:
    """Update passwords in Firestore (admin only endpoint)"""
    # Handle preflight requests
    preflight_response = _handle_preflight(req)
    if preflight_response:
        return preflight_response

    if req.method != 'POST':
        return _cors_response({'error': 'Method not allowed'}, 405)

    try:
        data = req.get_json()
        
        if not data:
            return _cors_response({'error': 'Request body is required'}, 400)

        employee_password = data.get('employeePassword')
        admin_password = data.get('adminPassword')
        modified_by = data.get('modifiedBy', 'unknown-admin')

        # Validate inputs
        if not employee_password or not admin_password:
            return _cors_response({'error': 'Both employeePassword and adminPassword are required'}, 400)

        if len(employee_password) < 3 or len(admin_password) < 3:
            return _cors_response({'error': 'Passwords must be at least 3 characters long'}, 400)

        if employee_password == admin_password:
            return _cors_response({'error': 'Employee and admin passwords must be different'}, 400)

        # Update passwords in Firestore
        db = firestore.client()
        passwords_ref = db.collection('config').document('passwords')
        
        passwords_data = {
            'employeePassword': employee_password,
            'adminPassword': admin_password,
            'lastModified': firestore.SERVER_TIMESTAMP,
            'modifiedBy': modified_by
        }
        
        passwords_ref.set(passwords_data)

        logger.info(f"Passwords updated by {modified_by}")
        return _cors_response({
            'message': 'Passwords updated successfully',
            'modifiedBy': modified_by
        })

    except Exception as e:
        logger.error(f"Error in update_passwords: {str(e)}")
        return _cors_response({'error': 'Internal server error'}, 500)




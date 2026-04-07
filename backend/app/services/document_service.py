"""
Document Service for handling document parsing and processing

ARCHITECTURE NOTE:
This service handles Firestore Database operations for document metadata.
Files are stored in TWO places:

1. FIRESTORE DATABASE (this service):
   - Stores file metadata: filename, size, upload date, user_id, status
   - Stores extracted text content from documents (for chatbot queries)
   - Enables fast queries: list user files, search text, filter by type
   - Real-time updates for UI components
   - Collection: 'documents' with auto-generated document IDs

2. FIREBASE STORAGE (storage_service.py):
   - Stores the actual file content (PDF, DOCX, TXT binary data)
   - Provides download URLs for file access
   - Organized by user: documents/{user_id}/{unique_filename}

WHY BOTH?
- Database: Fast metadata queries, text search, UI updates
- Storage: Efficient binary file storage, CDN delivery, download links
- Integration: Chatbot can read document text without downloading files
- Management: File lists, stats, and search without loading actual files

FIRESTORE DOCUMENT STRUCTURE:
{
  filename: string,
  content_type: string,
  file_size: number,
  text_content: string,        // Extracted text for chatbot
  upload_date: timestamp,
  user_id: string,
  status: 'processed' | 'failed',
  word_count: number,
  character_count: number,
  storage_path: string,        // Reference to Firebase Storage location
  download_url: string,        // Direct download link
  created_at: timestamp,
  updated_at: timestamp
}
"""

import logging
from typing import Dict, Any, Optional, List, Tuple
import base64
from datetime import datetime, timezone
import io
import PyPDF2
from docx import Document
from firebase_admin import firestore
import firebase_admin


logger = logging.getLogger(__name__)


class DocumentService:
    """Service for handling document parsing and processing"""
    
    def __init__(self):
        try:
            # Get the default app and firestore client
            app = firebase_admin.get_app()
            self.db = firestore.client(app)
        except ValueError:
            # If no app exists, use default client
            self.db = firestore.client()
    
    @staticmethod
    def extract_text_from_pdf(file_bytes: bytes) -> str:
        """Extract text from PDF file"""
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            raise ValueError(f"Unable to extract text from PDF: {str(e)}")
    
    @staticmethod
    def extract_images_and_text_from_pdf(file_bytes: bytes) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Extract both text and images from PDF with position tracking
        
        Returns:
            Tuple of (full_text, images_list)
            where images_list contains dicts with image data and metadata
        """
        try:
            import fitz  # PyMuPDF
            
            pdf_doc = fitz.open(stream=file_bytes, filetype="pdf")
            full_text = ""
            images = []
            
            for page_num in range(len(pdf_doc)):
                page = pdf_doc[page_num]
                
                # Extract text with position tracking
                page_text = page.get_text()
                text_position = len(full_text)  # Track where this page starts in full text
                full_text += page_text + "\n\n"
                
                # Extract images from this page
                image_list = page.get_images()
                
                for img_index, img in enumerate(image_list):
                    try:
                        xref = img[0]
                        
                        # Try to render the image from the page instead of extracting raw bytes
                        # This preserves correct colors
                        image_bytes = None
                        image_ext = 'jpg'
                        
                        try:
                            # Get image bbox for rendering
                            image_info_list = page.get_image_info(xrefs=True)
                            for img_info in image_info_list:
                                if img_info['xref'] == xref:
                                    bbox = img_info['bbox']
                                    rect = fitz.Rect(bbox)
                                    # Render at 2x resolution for quality
                                    mat = fitz.Matrix(2.0, 2.0)
                                    pix = page.get_pixmap(matrix=mat, clip=rect)
                                    
                                    # Convert to JPG (handles transparency by making it white)
                                    image_bytes = pix.pil_tobytes(format="JPEG", optimize=True)
                                    print(f"[IMAGE DEBUG] Page {page_num + 1}, Img {img_index}: Rendered from page, size={pix.width}x{pix.height}")
                                    break
                        except Exception as render_err:
                            print(f"[IMAGE DEBUG] Render failed: {str(render_err)}, falling back to extract")
                        
                        # Fallback: extract raw image if rendering failed
                        if image_bytes is None:
                            base_image = pdf_doc.extract_image(xref)
                            image_bytes = base_image["image"]
                            image_ext = base_image["ext"]
                            print(f"[IMAGE DEBUG] Page {page_num + 1}, Img {img_index}: Extracted raw, format={image_ext}")
                        
                        # Store image metadata with position info
                        images.append({
                            'data': image_bytes,
                            'format': image_ext,
                            'page_number': page_num + 1,  # 1-indexed for user display
                            'image_index': img_index,
                            'text_position': text_position,  # Character position in full text
                            'page_text_preview': page_text[:200].strip()  # Context snippet
                        })
                        logger.info(f"Extracted image {img_index} from page {page_num + 1} (format: {image_ext})")
                    except Exception as img_error:
                        logger.warning(f"Failed to extract image {img_index} from page {page_num + 1}: {str(img_error)}")
                        continue
            
            logger.info(f"Successfully extracted {len(images)} images from PDF")
            return full_text.strip(), images
            
        except ImportError:
            logger.warning("PyMuPDF not available, falling back to text-only extraction")
            return DocumentService.extract_text_from_pdf(file_bytes), []
        except Exception as e:
            logger.error(f"Error extracting images from PDF: {str(e)}")
            # Fall back to text-only extraction
            try:
                return DocumentService.extract_text_from_pdf(file_bytes), []
            except:
                raise ValueError(f"Unable to extract content from PDF: {str(e)}")
    
    @staticmethod
    def extract_text_from_docx(file_bytes: bytes) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(io.BytesIO(file_bytes))
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {str(e)}")
            raise ValueError(f"Unable to extract text from DOCX: {str(e)}")
    
    @staticmethod
    def extract_images_and_text_from_docx(file_bytes: bytes) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Extract both text and images from DOCX
        
        Returns:
            Tuple of (full_text, images_list)
        """
        try:
            doc = Document(io.BytesIO(file_bytes))
            full_text = ""
            images = []
            
            # First pass: extract all text with position tracking
            for paragraph in doc.paragraphs:
                full_text += paragraph.text + "\n"
            
            # Second pass: extract images from document relationships
            image_idx = 0
            try:
                for rel in doc.part.rels.values():
                    if "image" in rel.target_ref:
                        try:
                            image_bytes = rel.target_part.blob
                            image_format = rel.target_ref.split('.')[-1].lower()
                            
                            # Store image metadata
                            images.append({
                                'data': image_bytes,
                                'format': image_format,
                                'page_number': 1,  # DOCX doesn't have pages, use 1
                                'image_index': image_idx,
                                'text_position': 0,  # Hard to determine in DOCX
                            })
                            logger.info(f"Extracted image {image_idx} from DOCX (format: {image_format})")
                            image_idx += 1
                        except Exception as img_error:
                            logger.warning(f"Failed to extract image {image_idx}: {str(img_error)}")
                            continue
            except Exception as rel_error:
                logger.warning(f"Error accessing document relationships: {str(rel_error)}")
            
            logger.info(f"Successfully extracted {len(images)} images from DOCX")
            return full_text.strip(), images
            
        except Exception as e:
            logger.error(f"Error extracting images from DOCX: {str(e)}")
            # Fall back to text-only extraction
            try:
                return DocumentService.extract_text_from_docx(file_bytes), []
            except:
                raise ValueError(f"Unable to extract content from DOCX: {str(e)}")
    
    @staticmethod
    def extract_text_from_txt(file_bytes: bytes) -> str:
        """Extract text from TXT file"""
        try:
            text = file_bytes.decode('utf-8')
            return text.strip()
        except UnicodeDecodeError:
            # Try with different encodings
            try:
                text = file_bytes.decode('latin-1')
                return text.strip()
            except Exception as e:
                logger.error(f"Error decoding text file: {str(e)}")
                raise ValueError(f"Unable to decode text file: {str(e)}")
        except Exception as e:
            logger.error(f"Error extracting text from TXT: {str(e)}")
            raise ValueError(f"Unable to extract text from TXT: {str(e)}")
    
    def parse_document(self, file_bytes: bytes, content_type: str) -> str:
        """Parse document based on content type"""
        if content_type == 'application/pdf':
            return self.extract_text_from_pdf(file_bytes)
        elif content_type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
            return self.extract_text_from_docx(file_bytes)
        elif content_type == 'application/msword':
            # For legacy .doc files, we'll treat as DOCX for simplicity
            # In production, you might want to use python-docx2txt or similar
            try:
                return self.extract_text_from_docx(file_bytes)
            except:
                logger.warning("Failed to parse as DOCX, treating as plain text")
                return self.extract_text_from_txt(file_bytes)
        elif content_type == 'text/plain':
            return self.extract_text_from_txt(file_bytes)
        else:
            raise ValueError(f"Unsupported content type: {content_type}")
    
    @staticmethod
    def create_document_metadata(filename: str, content_type: str, file_size: int, 
                               text_content: str, user_id: Optional[str] = None) -> Dict[str, Any]:
        """Create document metadata for Firestore storage"""
        return {
            'filename': filename,
            'content_type': content_type,
            'file_size': file_size,
            'text_content': text_content,
            'upload_date': datetime.now(timezone.utc),
            'user_id': user_id,
            'status': 'processed',
            'word_count': len(text_content.split()) if text_content else 0,
            'character_count': len(text_content) if text_content else 0,
            'is_taught': False  # Initially false, set to true after chunks are created
        }
    
    def save_document_metadata(self, document_metadata: Dict[str, Any], storage_path: str, download_url: str) -> str:
        """Save document metadata to Firestore"""
        try:
            logger.info("Starting to save document metadata to Firestore")
            
            # Add storage information
            document_metadata.update({
                'storage_path': storage_path,
                'download_url': download_url,
                'created_at': datetime.now(timezone.utc),
                'updated_at': datetime.now(timezone.utc)
            })
            
            logger.info(f"Document metadata prepared: {document_metadata.keys()}")
            
            # Save to Firestore
            try:
                logger.info("Getting Firestore collection reference")
                collection_ref = self.db.collection('documents')
                
                logger.info("Creating new document reference")
                doc_ref = collection_ref.document()
                
                logger.info(f"Setting document with ID: {doc_ref.id}")
                doc_ref.set(document_metadata)
                
                logger.info(f"Document metadata saved successfully with ID: {doc_ref.id}")
                return doc_ref.id
                
            except Exception as firestore_error:
                logger.error(f"Firestore operation failed: {str(firestore_error)}")
                logger.error(f"Firestore error type: {type(firestore_error).__name__}")
                raise Exception(f"Firestore operation failed: {str(firestore_error)}")
            
        except Exception as e:
            logger.error(f"Error saving document metadata: {str(e)}")
            logger.error(f"Error type: {type(e).__name__}")
            raise Exception(f"Failed to save document metadata: {str(e)}")
    
    def get_user_documents(self, user_id: Optional[str] = None, limit: int = 50) -> list:
        """Get documents for a user"""
        try:
            query = self.db.collection('documents')
            
            if user_id:
                query = query.where('user_id', '==', user_id)
            
            # Try to order by upload_date, but handle the case where there are no documents
            try:
                query = query.order_by('upload_date', direction=firestore.Query.DESCENDING).limit(limit)
            except Exception as order_error:
                logger.warning(f"Could not order by upload_date, using default order: {str(order_error)}")
                # Just limit without ordering if ordering fails
                query = query.limit(limit)
            
            docs = []
            try:
                for doc in query.stream():
                    doc_data = doc.to_dict()
                    doc_data['id'] = doc.id
                    # Convert datetime to string for JSON serialization
                    if 'upload_date' in doc_data and doc_data['upload_date']:
                        doc_data['upload_date'] = doc_data['upload_date'].isoformat()
                    if 'created_at' in doc_data and doc_data['created_at']:
                        doc_data['created_at'] = doc_data['created_at'].isoformat()
                    if 'updated_at' in doc_data and doc_data['updated_at']:
                        doc_data['updated_at'] = doc_data['updated_at'].isoformat()
                    docs.append(doc_data)
            except Exception as stream_error:
                logger.warning(f"Error streaming documents, returning empty list: {str(stream_error)}")
                # Return empty list if streaming fails
                docs = []
            
            logger.info(f"Retrieved {len(docs)} documents for user_id: {user_id}")
            return docs
            
        except Exception as e:
            logger.error(f"Error retrieving documents: {str(e)}")
            # Return empty list instead of raising exception to prevent 500 errors
            logger.info("Returning empty document list due to error")
            return []
    
    def delete_document(self, document_id: str, user_id: Optional[str] = None) -> bool:
        """Delete document metadata from Firestore"""
        try:
            logger.info(f"delete_document called with document_id={document_id}, user_id={user_id}")
            doc_ref = self.db.collection('documents').document(document_id)
            
            # Check if document exists and belongs to user
            doc = doc_ref.get()
            if not doc.exists:
                logger.warning(f"Document {document_id} not found in Firestore")
                return False
            
            doc_data = doc.to_dict()
            logger.info(f"Document {document_id} found. user_id in doc: {doc_data.get('user_id')}, checking against: {user_id}")
            
            if user_id and doc_data.get('user_id') != user_id:
                logger.warning(f"Document {document_id} does not belong to user {user_id}")
                return False
            
            # Delete the document
            logger.info(f"About to delete document {document_id} from Firestore")
            doc_ref.delete()
            logger.info(f"Document {document_id} deleted successfully from Firestore")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting document {document_id}: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            return False

    def update_taught_status(self, document_id: str, is_taught: bool) -> bool:
        """Update the is_taught status of a document"""
        try:
            doc_ref = self.db.collection('documents').document(document_id)
            doc_ref.update({
                'is_taught': is_taught,
                'updated_at': datetime.now(timezone.utc)
            })
            logger.info(f"Updated is_taught status for document {document_id} to {is_taught}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating taught status for document {document_id}: {str(e)}")
            return False

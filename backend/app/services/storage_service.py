"""
Firebase Storage Service for handling file uploads and downloads

ARCHITECTURE NOTE:
This service handles Firebase Storage operations for the actual file content.
Files are stored in TWO places:

1. FIREBASE STORAGE (this service):
   - Stores the actual file content (PDF, DOCX, TXT files)
   - Optimized for large binary data
   - Provides direct download URLs via CDN
   - Cost-effective for storing large files

2. FIRESTORE DATABASE (document_service.py):
   - Stores file metadata: filename, size, upload date, user_id
   - Stores extracted text content for chatbot queries
   - Enables fast queries: list files, search content, filter by user
   - Real-time updates for UI

WHY BOTH?
- Separation of concerns: Large files vs structured metadata
- Performance: Database queries >> file system scans
- Features: Text search, file management, chatbot integration
- Security: Different access controls for files vs metadata
"""

import os
from firebase_admin import storage
import firebase_admin
from typing import Optional, Tuple
import base64
import tempfile
from pathlib import Path


class StorageService:
    """Service for handling Firebase Storage operations"""
    
    def __init__(self):
        try:
            # Get the default app and storage bucket
            app = firebase_admin.get_app()
            self.bucket = storage.bucket(app=app)
        except ValueError:
            # If no app exists, use default bucket
            self.bucket = storage.bucket()
    
    @staticmethod
    def validate_file_type(content_type: str) -> bool:
        """Validate if the file type is supported"""
        allowed_types = [
            'application/pdf',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',  # .docx
            'application/msword',  # .doc
            'text/plain'  # .txt
        ]
        return content_type in allowed_types
    
    @staticmethod
    def validate_file_size(file_size: int) -> bool:
        """Validate file size (max 100MB)"""
        max_size = 100 * 1024 * 1024  # 100MB
        return file_size <= max_size
    
    def upload_document(self, 
                       file_data: str, 
                       filename: str, 
                       content_type: str, 
                       user_id: Optional[str] = None) -> Tuple[str, str]:
        """
        Upload a document to Firebase Storage
        
        Args:
            file_data: Base64 encoded file data
            filename: Name of the file
            content_type: MIME type of the file
            user_id: ID of the user uploading the file
            
        Returns:
            Tuple of (storage_path, download_url)
        """
        
        # Validate file type
        if not self.validate_file_type(content_type):
            raise ValueError(f"Unsupported file type: {content_type}")
        
        # Decode base64 data
        try:
            file_bytes = base64.b64decode(file_data)
        except Exception as e:
            raise ValueError(f"Invalid base64 data: {str(e)}")
        
        # Validate file size
        if not self.validate_file_size(len(file_bytes)):
            raise ValueError("File size exceeds 100MB limit")
        
        # Create storage path
        user_folder = user_id if user_id else "anonymous"
        # Generate unique filename to avoid conflicts
        import time
        file_extension = Path(filename).suffix
        unique_filename = f"{Path(filename).stem}_{int(1000000 * time.time())}{file_extension}"
        storage_path = f"documents/{user_folder}/{unique_filename}"
        
        # Upload to Firebase Storage
        try:
            blob = self.bucket.blob(storage_path)
            blob.upload_from_string(file_bytes, content_type=content_type)
            
            # Make the file publicly readable (adjust based on your security needs)
            # For development, we'll make files publicly readable
            blob.make_public()
            
            # Get the download URL
            download_url = blob.public_url
            
            return storage_path, download_url
            
        except Exception as e:
            raise Exception(f"Failed to upload file: {str(e)}")
    
    def delete_document(self, storage_path: str) -> bool:
        """
        Delete a document from Firebase Storage
        
        Args:
            storage_path: Path to the file in storage
            
        Returns:
            True if successful, False otherwise
        """
        try:
            blob = self.bucket.blob(storage_path)
            blob.delete()
            return True
        except Exception as e:
            print(f"Error deleting file {storage_path}: {str(e)}")
            return False
    
    def upload_document_image(self, 
                             image_bytes: bytes, 
                             document_id: str, 
                             image_id: str, 
                             image_format: str) -> str:
        """
        Upload an extracted image to Firebase Storage
        Automatically converts images with transparency to PNG to preserve alpha channel
        
        Args:
            image_bytes: Raw image data
            document_id: Parent document ID
            image_id: Unique identifier (e.g., 'page_3_img_0')
            image_format: File extension (jpg, png, etc.)
        
        Returns:
            Download URL for the image
        """
        try:
            from PIL import Image as PILImage
            import io
            
            # Open the image to check for transparency
            img = PILImage.open(io.BytesIO(image_bytes))
            
            # Check if image has transparency
            has_transparency = False
            if img.mode in ('RGBA', 'LA', 'P'):
                has_transparency = True
                # For palette images, check if there's a transparency value
                if img.mode == 'P' and 'transparency' not in img.info:
                    has_transparency = False
            
            # If image has transparency and format is not PNG, convert to PNG
            if has_transparency and image_format.lower() not in ['png', 'webp']:
                output = io.BytesIO()
                # Convert to RGBA if needed
                if img.mode != 'RGBA':
                    img = img.convert('RGBA')
                img.save(output, format='PNG', optimize=True)
                image_bytes = output.getvalue()
                image_format = 'png'
                print(f"Converted image {image_id} to PNG to preserve transparency")
            
            # Create storage path for image
            storage_path = f"document_images/{document_id}/{image_id}.{image_format}"
            blob = self.bucket.blob(storage_path)
            
            # Map format to content type
            content_type_map = {
                'jpg': 'image/jpeg',
                'jpeg': 'image/jpeg',
                'png': 'image/png',
                'gif': 'image/gif',
                'bmp': 'image/bmp',
                'webp': 'image/webp'
            }
            content_type = content_type_map.get(image_format.lower(), 'image/jpeg')
            
            # Upload image
            blob.upload_from_string(image_bytes, content_type=content_type)
            
            # Make publicly accessible
            blob.make_public()
            
            return blob.public_url
            
        except Exception as e:
            print(f"Error uploading image {image_id}: {str(e)}")
            raise Exception(f"Failed to upload image: {str(e)}")
    
    def delete_document_images(self, document_id: str) -> bool:
        """
        Delete all images associated with a document
        
        Args:
            document_id: Parent document ID
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # List all images for this document
            prefix = f"document_images/{document_id}/"
            blobs = self.bucket.list_blobs(prefix=prefix)
            
            # Delete each image
            for blob in blobs:
                blob.delete()
            
            return True
        except Exception as e:
            print(f"Error deleting images for document {document_id}: {str(e)}")
            return False
    
    def get_download_url(self, storage_path: str) -> Optional[str]:
        """
        Get the download URL for a file
        
        Args:
            storage_path: Path to the file in storage
            
        Returns:
            Download URL or None if file doesn't exist
        """
        try:
            blob = self.bucket.blob(storage_path)
            if blob.exists():
                blob.make_public()  # Ensure it's publicly accessible
                return blob.public_url
            return None
        except Exception as e:
            print(f"Error getting download URL for {storage_path}: {str(e)}")
            return None
    
    def file_exists(self, storage_path: str) -> bool:
        """
        Check if a file exists in storage
        
        Args:
            storage_path: Path to the file in storage
            
        Returns:
            True if file exists, False otherwise
        """
        try:
            blob = self.bucket.blob(storage_path)
            return blob.exists()
        except Exception as e:
            print(f"Error checking if file exists {storage_path}: {str(e)}")
            return False

    def list_all_documents_in_storage(self) -> list:
        """
        List all documents in Firebase Storage under the 'documents/' folder
        
        Returns:
            List of document dictionaries with filename, storage_path, and other metadata
        """
        try:
            from app.services.document_service import DocumentService
            document_service = DocumentService()
            
            documents = []
            
            # List all blobs in the 'documents/' prefix
            blobs = self.bucket.list_blobs(prefix='documents/')
            
            for blob in blobs:
                # Skip directories (blobs that end with /)
                if blob.name.endswith('/'):
                    continue
                
                # Extract filename from path (e.g., documents/anonymous/file.pdf -> file.pdf)
                filename = blob.name.split('/')[-1]
                
                # Skip if not a supported document type
                content_type = blob.content_type or self._guess_content_type(filename)
                if not self.validate_file_type(content_type):
                    continue
                
                # Extract user_id from path (e.g., documents/anonymous/file.pdf -> anonymous)
                path_parts = blob.name.split('/')
                user_id = path_parts[1] if len(path_parts) > 2 else 'unknown'
                
                # Generate a document_id from the storage path
                document_id = blob.name.replace('/', '_').replace('.', '_')
                
                # Download and parse the document content
                try:
                    # Download the file content
                    file_bytes = blob.download_as_bytes()
                    
                    # Parse the document to extract text
                    text_content = document_service.parse_document(file_bytes, content_type)
                    
                    document_info = {
                        'document_id': document_id,
                        'filename': filename,
                        'storage_path': blob.name,
                        'content_type': content_type,
                        'file_size': blob.size,
                        'user_id': user_id,
                        'text_content': text_content,
                        'upload_date': blob.time_created.isoformat() if blob.time_created else None,
                        'download_url': self.get_download_url(blob.name)
                    }
                    
                    documents.append(document_info)
                    print(f"Found document: {filename} ({len(text_content)} chars)")
                    
                except Exception as e:
                    print(f"Error processing document {blob.name}: {str(e)}")
                    # Still add the document info but without text content
                    document_info = {
                        'document_id': document_id,
                        'filename': filename,
                        'storage_path': blob.name,
                        'content_type': content_type,
                        'file_size': blob.size,
                        'user_id': user_id,
                        'text_content': '',
                        'upload_date': blob.time_created.isoformat() if blob.time_created else None,
                        'download_url': self.get_download_url(blob.name)
                    }
                    documents.append(document_info)
            
            print(f"Found {len(documents)} total documents in Firebase Storage")
            return documents
            
        except Exception as e:
            print(f"Error listing documents from storage: {str(e)}")
            return []
    
    def _guess_content_type(self, filename: str) -> str:
        """Guess content type from filename extension"""
        extension = filename.lower().split('.')[-1]
        content_types = {
            'pdf': 'application/pdf',
            'txt': 'text/plain',
            'doc': 'application/msword',
            'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        }
        return content_types.get(extension, 'application/octet-stream')

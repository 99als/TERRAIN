"""
Integration tests for complete document workflow

These tests verify the entire document upload → processing → storage → retrieval workflow
"""

import pytest
import unittest.mock as mock
from unittest.mock import MagicMock, patch
import os
import sys
import base64
from datetime import datetime, timezone

# Add the backend directory to the Python path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from app.services.document_service import DocumentService
from app.services.storage_service import StorageService


class TestDocumentUploadWorkflow:
    """Integration tests for document upload workflow"""
    
    @pytest.fixture(autouse=True)
    def setup_method(self):
        """Setup test data"""
        self.test_content = "Integration test document content with multiple sentences for testing."
        self.test_filename = "integration_test.txt"
        self.test_user_id = "test_user_integration"
    
    @patch('app.services.storage_service.storage.bucket')
    @patch('app.services.document_service.firestore.client')
    def test_complete_upload_workflow(self, mock_firestore, mock_storage):
        """Test complete document upload workflow"""
        # Setup mocks
        mock_blob = MagicMock()
        mock_blob.public_url = "https://storage.example.com/test.txt"
        mock_bucket = MagicMock()
        mock_bucket.blob.return_value = mock_blob
        mock_storage.return_value = mock_bucket
        
        mock_doc_ref = MagicMock()
        mock_doc_ref.id = "doc_integration_123"
        mock_collection = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        mock_db = MagicMock()
        mock_db.collection.return_value = mock_collection
        mock_firestore.return_value = mock_db
        
        # Step 1: Validate file
        storage_service = StorageService()
        is_valid_type = StorageService.validate_file_type("text/plain")
        is_valid_size = StorageService.validate_file_size(len(self.test_content))
        
        assert is_valid_type is True
        assert is_valid_size is True
        
        # Step 2: Upload file
        encoded_content = base64.b64encode(self.test_content.encode()).decode()
        with patch('time.time', return_value=1234567890.0):
            storage_path, download_url = storage_service.upload_document(
                file_data=encoded_content,
                filename=self.test_filename,
                content_type="text/plain",
                user_id=self.test_user_id
            )
        
        assert storage_path is not None
        assert download_url == "https://storage.example.com/test.txt"
        
        # Step 3: Extract text
        doc_service = DocumentService()
        extracted_text = DocumentService.extract_text_from_txt(self.test_content.encode())
        
        assert extracted_text == self.test_content
        
        # Step 4: Create metadata
        metadata = DocumentService.create_document_metadata(
            filename=self.test_filename,
            content_type="text/plain",
            file_size=len(self.test_content),
            text_content=extracted_text,
            user_id=self.test_user_id
        )
        
        assert metadata['filename'] == self.test_filename
        assert metadata['word_count'] > 0
        
        # Step 5: Save metadata
        doc_service.db = mock_db
        doc_id = doc_service.save_document_metadata(metadata, storage_path, download_url)
        
        assert doc_id == "doc_integration_123"
    
    @patch('app.services.document_service.firestore.client')
    def test_document_retrieval_workflow(self, mock_firestore):
        """Test document retrieval workflow"""
        # Setup mock documents
        mock_doc1 = MagicMock()
        mock_doc1.id = "doc_1"
        mock_doc1.to_dict.return_value = {
            'filename': 'test1.txt',
            'upload_date': datetime.now(timezone.utc),
            'user_id': self.test_user_id,
        }
        
        mock_query = MagicMock()
        mock_query.stream.return_value = [mock_doc1]
        mock_collection = MagicMock()
        mock_collection.where.return_value.order_by.return_value.limit.return_value = mock_query
        mock_db = MagicMock()
        mock_db.collection.return_value = mock_collection
        mock_firestore.return_value = mock_db
        
        # Retrieve documents
        doc_service = DocumentService()
        doc_service.db = mock_db
        documents = doc_service.get_user_documents(self.test_user_id, limit=10)
        
        assert len(documents) == 1
        assert documents[0]['id'] == 'doc_1'
        assert documents[0]['filename'] == 'test1.txt'


class TestDocumentProcessingWorkflow:
    """Integration tests for document processing workflow"""
    
    def test_text_extraction_and_chunking_workflow(self):
        """Test text extraction followed by chunking"""
        # Step 1: Extract text
        text = "Sentence one. Sentence two. Sentence three. Sentence four."
        extracted = DocumentService.extract_text_from_txt(text.encode())
        
        assert extracted == text
        
        # Step 2: Chunk text
        chunk_size = 25
        chunks = []
        for i in range(0, len(extracted), chunk_size):
            chunks.append(extracted[i:i+chunk_size])
        
        assert len(chunks) > 1
        
        # Step 3: Verify chunks preserve content
        reconstructed = ''.join(chunks)
        assert reconstructed == text
    
    def test_metadata_creation_and_validation_workflow(self):
        """Test metadata creation and validation workflow"""
        # Step 1: Create metadata
        metadata = DocumentService.create_document_metadata(
            filename="workflow_test.txt",
            content_type="text/plain",
            file_size=1024,
            text_content="Test content for workflow",
            user_id="test_user"
        )
        
        # Step 2: Validate metadata structure
        required_fields = ['filename', 'content_type', 'file_size', 'text_content', 
                          'user_id', 'word_count', 'character_count', 'status', 'upload_date']
        
        for field in required_fields:
            assert field in metadata
        
        # Step 3: Validate metadata values
        assert metadata['filename'] == "workflow_test.txt"
        assert metadata['word_count'] == 4
        assert metadata['status'] == 'processed'
        assert isinstance(metadata['upload_date'], datetime)


class TestStorageWorkflow:
    """Integration tests for storage workflow"""
    
    @patch('app.services.storage_service.storage.bucket')
    def test_upload_and_url_generation_workflow(self, mock_storage):
        """Test file upload and URL generation workflow"""
        # Setup
        mock_blob = MagicMock()
        mock_blob.public_url = "https://storage.example.com/file.txt"
        mock_bucket = MagicMock()
        mock_bucket.blob.return_value = mock_blob
        mock_storage.return_value = mock_bucket
        
        # Step 1: Validate file
        storage_service = StorageService()
        is_valid = StorageService.validate_file_type("text/plain")
        assert is_valid is True
        
        # Step 2: Upload
        content = "Test content"
        encoded = base64.b64encode(content.encode()).decode()
        
        with patch('time.time', return_value=1234567890.0):
            storage_path, download_url = storage_service.upload_document(
                file_data=encoded,
                filename="test.txt",
                content_type="text/plain",
                user_id="user_123"
            )
        
        # Step 3: Verify results
        assert storage_path is not None
        assert download_url is not None
        assert "user_123" in storage_path
    
    @patch('app.services.storage_service.storage.bucket')
    def test_file_existence_check_workflow(self, mock_storage):
        """Test file existence check workflow"""
        # Setup
        mock_blob = MagicMock()
        mock_blob.exists.return_value = True
        mock_bucket = MagicMock()
        mock_bucket.blob.return_value = mock_blob
        mock_storage.return_value = mock_bucket
        
        # Check existence
        storage_service = StorageService()
        exists = storage_service.file_exists("documents/user_123/test.txt")
        
        assert exists is True


if __name__ == '__main__':
    pytest.main([__file__])

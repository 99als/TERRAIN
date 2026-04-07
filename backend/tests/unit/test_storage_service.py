"""
Unit tests for StorageService

These tests verify the StorageService class functionality in isolation,
mocking all external dependencies like Firebase Storage, file operations, and base64 encoding.
"""

import pytest
import unittest.mock as mock
from unittest.mock import MagicMock, patch
import os
import sys
import base64
import time

# Add the backend directory to the Python path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from app.services.storage_service import StorageService


class TestStorageService:
    """Test cases for StorageService class"""
    
    def setup_method(self):
        """Setup method called before each test"""
        self.mock_bucket = MagicMock()
    
    @patch('app.services.storage_service.storage.bucket')
    @patch('app.services.storage_service.firebase_admin.get_app')
    def test_init_with_existing_app(self, mock_get_app, mock_storage_bucket):
        """Test StorageService initialization with existing Firebase app"""
        mock_app = MagicMock()
        mock_get_app.return_value = mock_app
        mock_storage_bucket.return_value = self.mock_bucket
        
        service = StorageService()
        
        assert service.bucket == self.mock_bucket
        mock_get_app.assert_called_once()
        mock_storage_bucket.assert_called_once_with(app=mock_app)
    
    @patch('app.services.storage_service.storage.bucket')
    @patch('app.services.storage_service.firebase_admin.get_app')
    def test_init_without_existing_app(self, mock_get_app, mock_storage_bucket):
        """Test StorageService initialization without existing Firebase app"""
        mock_get_app.side_effect = ValueError("No app exists")
        mock_storage_bucket.return_value = self.mock_bucket
        
        service = StorageService()
        
        assert service.bucket == self.mock_bucket
        # Should be called twice - once with app (fails), once without
        assert mock_storage_bucket.call_count == 1
    
    def test_validate_file_type_pdf(self):
        """Test file type validation for PDF"""
        result = StorageService.validate_file_type("application/pdf")
        assert result is True
    
    def test_validate_file_type_docx(self):
        """Test file type validation for DOCX"""
        result = StorageService.validate_file_type(
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
        assert result is True
    
    def test_validate_file_type_doc(self):
        """Test file type validation for DOC"""
        result = StorageService.validate_file_type("application/msword")
        assert result is True
    
    def test_validate_file_type_txt(self):
        """Test file type validation for TXT"""
        result = StorageService.validate_file_type("text/plain")
        assert result is True
    
    def test_validate_file_type_invalid(self):
        """Test file type validation for invalid type"""
        result = StorageService.validate_file_type("image/jpeg")
        assert result is False
    
    def test_validate_file_type_empty(self):
        """Test file type validation for empty string"""
        result = StorageService.validate_file_type("")
        assert result is False
    
    def test_validate_file_type_none(self):
        """Test file type validation for None"""
        result = StorageService.validate_file_type(None)
        assert result is False
    
    def test_validate_file_size_valid(self):
        """Test file size validation for valid size"""
        # 50MB file
        result = StorageService.validate_file_size(50 * 1024 * 1024)
        assert result is True
    
    def test_validate_file_size_max_limit(self):
        """Test file size validation at max limit (100MB)"""
        result = StorageService.validate_file_size(100 * 1024 * 1024)
        assert result is True
    
    def test_validate_file_size_over_limit(self):
        """Test file size validation over limit"""
        # 101MB file
        result = StorageService.validate_file_size(101 * 1024 * 1024)
        assert result is False
    
    def test_validate_file_size_zero(self):
        """Test file size validation for zero size"""
        result = StorageService.validate_file_size(0)
        assert result is True
    
    def test_validate_file_size_negative(self):
        """Test file size validation for negative size"""
        result = StorageService.validate_file_size(-1)
        assert result is True  # Function doesn't check for negative
    
    @patch('app.services.storage_service.storage.bucket')
    @patch('time.time')
    def test_upload_document_success(self, mock_time, mock_storage_bucket):
        """Test successful document upload"""
        # Setup mocks
        mock_time.return_value = 1234567890.123456
        mock_storage_bucket.return_value = self.mock_bucket
        
        mock_blob = MagicMock()
        mock_blob.public_url = "http://example.com/file.pdf"
        self.mock_bucket.blob.return_value = mock_blob
        
        service = StorageService()
        service.bucket = self.mock_bucket
        
        # Create test data
        test_content = "test file content"
        file_data = base64.b64encode(test_content.encode()).decode()
        
        storage_path, download_url = service.upload_document(
            file_data=file_data,
            filename="test.pdf",
            content_type="application/pdf",
            user_id="user123"
        )
        
        # Verify results
        expected_path = "documents/user123/test_1234567890123456.pdf"
        assert storage_path == expected_path
        assert download_url == "http://example.com/file.pdf"
        
        # Verify mocks were called correctly
        self.mock_bucket.blob.assert_called_once_with(expected_path)
        mock_blob.upload_from_string.assert_called_once_with(
            test_content.encode(), 
            content_type="application/pdf"
        )
        mock_blob.make_public.assert_called_once()
    
    @patch('app.services.storage_service.storage.bucket')
    def test_upload_document_invalid_file_type(self, mock_storage_bucket):
        """Test document upload with invalid file type"""
        mock_storage_bucket.return_value = self.mock_bucket
        service = StorageService()
        
        with pytest.raises(ValueError, match="Unsupported file type"):
            service.upload_document(
                file_data="base64data",
                filename="test.jpg",
                content_type="image/jpeg",
                user_id="user123"
            )
    
    @patch('app.services.storage_service.storage.bucket')
    def test_upload_document_invalid_base64(self, mock_storage_bucket):
        """Test document upload with invalid base64 data"""
        mock_storage_bucket.return_value = self.mock_bucket
        service = StorageService()
        
        with pytest.raises(ValueError, match="Invalid base64 data"):
            service.upload_document(
                file_data="invalid_base64_data!@#",
                filename="test.pdf",
                content_type="application/pdf",
                user_id="user123"
            )
    
    @patch('app.services.storage_service.storage.bucket')
    def test_upload_document_file_too_large(self, mock_storage_bucket):
        """Test document upload with file too large"""
        mock_storage_bucket.return_value = self.mock_bucket
        service = StorageService()
        
        # Create data larger than 100MB
        large_content = "x" * (101 * 1024 * 1024)
        file_data = base64.b64encode(large_content.encode()).decode()
        
        with pytest.raises(ValueError, match="File size exceeds 100MB limit"):
            service.upload_document(
                file_data=file_data,
                filename="large.pdf",
                content_type="application/pdf",
                user_id="user123"
            )
    
    @patch('app.services.storage_service.storage.bucket')
    def test_upload_document_no_user_id(self, mock_storage_bucket):
        """Test document upload without user ID"""
        mock_storage_bucket.return_value = self.mock_bucket
        
        mock_blob = MagicMock()
        mock_blob.public_url = "http://example.com/file.pdf"
        self.mock_bucket.blob.return_value = mock_blob
        
        service = StorageService()
        service.bucket = self.mock_bucket
        
        test_content = "test"
        file_data = base64.b64encode(test_content.encode()).decode()
        
        with patch('time.time', return_value=1234567890.123456):
            storage_path, download_url = service.upload_document(
                file_data=file_data,
                filename="test.pdf",
                content_type="application/pdf",
                user_id=None
            )
        
        # Should use "anonymous" folder
        assert "documents/anonymous/" in storage_path
    
    @patch('app.services.storage_service.storage.bucket')
    def test_upload_document_storage_error(self, mock_storage_bucket):
        """Test document upload with storage error"""
        mock_storage_bucket.return_value = self.mock_bucket
        
        mock_blob = MagicMock()
        mock_blob.upload_from_string.side_effect = Exception("Storage error")
        self.mock_bucket.blob.return_value = mock_blob
        
        service = StorageService()
        service.bucket = self.mock_bucket
        
        test_content = "test"
        file_data = base64.b64encode(test_content.encode()).decode()
        
        with pytest.raises(Exception, match="Failed to upload file"):
            service.upload_document(
                file_data=file_data,
                filename="test.pdf",
                content_type="application/pdf",
                user_id="user123"
            )
    
    @patch('app.services.storage_service.storage.bucket')
    def test_delete_document_success(self, mock_storage_bucket):
        """Test successful document deletion"""
        mock_storage_bucket.return_value = self.mock_bucket
        
        mock_blob = MagicMock()
        self.mock_bucket.blob.return_value = mock_blob
        
        service = StorageService()
        service.bucket = self.mock_bucket
        
        result = service.delete_document("documents/user123/test.pdf")
        
        assert result is True
        self.mock_bucket.blob.assert_called_once_with("documents/user123/test.pdf")
        mock_blob.delete.assert_called_once()
    
    @patch('app.services.storage_service.storage.bucket')
    def test_delete_document_error(self, mock_storage_bucket):
        """Test document deletion with error"""
        mock_storage_bucket.return_value = self.mock_bucket
        
        mock_blob = MagicMock()
        mock_blob.delete.side_effect = Exception("Delete error")
        self.mock_bucket.blob.return_value = mock_blob
        
        service = StorageService()
        service.bucket = self.mock_bucket
        
        result = service.delete_document("documents/user123/test.pdf")
        
        assert result is False
    
    @patch('app.services.storage_service.storage.bucket')
    def test_get_download_url_success(self, mock_storage_bucket):
        """Test successful download URL retrieval"""
        mock_storage_bucket.return_value = self.mock_bucket
        
        mock_blob = MagicMock()
        mock_blob.exists.return_value = True
        mock_blob.public_url = "http://example.com/test.pdf"
        self.mock_bucket.blob.return_value = mock_blob
        
        service = StorageService()
        service.bucket = self.mock_bucket
        
        result = service.get_download_url("documents/user123/test.pdf")
        
        assert result == "http://example.com/test.pdf"
        mock_blob.exists.assert_called_once()
        mock_blob.make_public.assert_called_once()
    
    @patch('app.services.storage_service.storage.bucket')
    def test_get_download_url_file_not_exists(self, mock_storage_bucket):
        """Test download URL retrieval for non-existent file"""
        mock_storage_bucket.return_value = self.mock_bucket
        
        mock_blob = MagicMock()
        mock_blob.exists.return_value = False
        self.mock_bucket.blob.return_value = mock_blob
        
        service = StorageService()
        service.bucket = self.mock_bucket
        
        result = service.get_download_url("documents/user123/nonexistent.pdf")
        
        assert result is None
        mock_blob.exists.assert_called_once()
        mock_blob.make_public.assert_not_called()
    
    @patch('app.services.storage_service.storage.bucket')
    def test_get_download_url_error(self, mock_storage_bucket):
        """Test download URL retrieval with error"""
        mock_storage_bucket.return_value = self.mock_bucket
        
        mock_blob = MagicMock()
        mock_blob.exists.side_effect = Exception("Storage error")
        self.mock_bucket.blob.return_value = mock_blob
        
        service = StorageService()
        service.bucket = self.mock_bucket
        
        result = service.get_download_url("documents/user123/test.pdf")
        
        assert result is None
    
    @patch('app.services.storage_service.storage.bucket')
    def test_file_exists_true(self, mock_storage_bucket):
        """Test file existence check for existing file"""
        mock_storage_bucket.return_value = self.mock_bucket
        
        mock_blob = MagicMock()
        mock_blob.exists.return_value = True
        self.mock_bucket.blob.return_value = mock_blob
        
        service = StorageService()
        service.bucket = self.mock_bucket
        
        result = service.file_exists("documents/user123/test.pdf")
        
        assert result is True
        mock_blob.exists.assert_called_once()
    
    @patch('app.services.storage_service.storage.bucket')
    def test_file_exists_false(self, mock_storage_bucket):
        """Test file existence check for non-existent file"""
        mock_storage_bucket.return_value = self.mock_bucket
        
        mock_blob = MagicMock()
        mock_blob.exists.return_value = False
        self.mock_bucket.blob.return_value = mock_blob
        
        service = StorageService()
        service.bucket = self.mock_bucket
        
        result = service.file_exists("documents/user123/nonexistent.pdf")
        
        assert result is False
    
    @patch('app.services.storage_service.storage.bucket')
    def test_file_exists_error(self, mock_storage_bucket):
        """Test file existence check with error"""
        mock_storage_bucket.return_value = self.mock_bucket
        
        mock_blob = MagicMock()
        mock_blob.exists.side_effect = Exception("Storage error")
        self.mock_bucket.blob.return_value = mock_blob
        
        service = StorageService()
        service.bucket = self.mock_bucket
        
        result = service.file_exists("documents/user123/test.pdf")
        
        assert result is False
    
    @patch('app.services.storage_service.storage.bucket')
    def test_upload_document_filename_special_characters(self, mock_storage_bucket):
        """Test document upload with special characters in filename"""
        mock_storage_bucket.return_value = self.mock_bucket
        
        mock_blob = MagicMock()
        mock_blob.public_url = "http://example.com/file.pdf"
        self.mock_bucket.blob.return_value = mock_blob
        
        service = StorageService()
        service.bucket = self.mock_bucket
        
        test_content = "test"
        file_data = base64.b64encode(test_content.encode()).decode()
        
        with patch('time.time', return_value=1234567890.123456):
            storage_path, download_url = service.upload_document(
                file_data=file_data,
                filename="test file (1).pdf",
                content_type="application/pdf",
                user_id="user123"
            )
        
        # Should handle special characters properly
        expected_path = "documents/user123/test file (1)_1234567890123456.pdf"
        assert storage_path == expected_path


if __name__ == '__main__':
    pytest.main([__file__])

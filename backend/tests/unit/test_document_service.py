"""
Unit tests for DocumentService

These tests verify the DocumentService class functionality in isolation,
mocking all external dependencies like Firebase Firestore, file operations, and document parsing.
"""

import pytest
import unittest.mock as mock
from unittest.mock import MagicMock, patch, mock_open
import os
import sys
import io
from datetime import datetime, timezone

# Add the backend directory to the Python path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from app.services.document_service import DocumentService


class TestDocumentService:
    """Test cases for DocumentService class"""
    
    def setup_method(self):
        """Setup method called before each test"""
        self.mock_db = MagicMock()
        
    @patch('app.services.document_service.firestore.client')
    @patch('app.services.document_service.firebase_admin.get_app')
    def test_init_with_existing_app(self, mock_get_app, mock_firestore_client):
        """Test DocumentService initialization with existing Firebase app"""
        mock_app = MagicMock()
        mock_get_app.return_value = mock_app
        mock_firestore_client.return_value = self.mock_db
        
        service = DocumentService()
        
        assert service.db == self.mock_db
        mock_get_app.assert_called_once()
        mock_firestore_client.assert_called_once_with(mock_app)
    
    @patch('app.services.document_service.firestore.client')
    @patch('app.services.document_service.firebase_admin.get_app')
    def test_init_without_existing_app(self, mock_get_app, mock_firestore_client):
        """Test DocumentService initialization without existing Firebase app"""
        mock_get_app.side_effect = ValueError("No app exists")
        mock_firestore_client.return_value = self.mock_db
        
        service = DocumentService()
        
        assert service.db == self.mock_db
        # Should be called twice - once with app (fails), once without
        assert mock_firestore_client.call_count == 1
    
    def test_extract_text_from_pdf_success(self):
        """Test successful PDF text extraction"""
        # Mock PDF content
        mock_pdf_bytes = b"fake_pdf_content"
        
        with patch('app.services.document_service.PyPDF2.PdfReader') as mock_pdf_reader:
            mock_reader_instance = MagicMock()
            mock_page = MagicMock()
            mock_page.extract_text.return_value = "Test PDF content"
            mock_reader_instance.pages = [mock_page]
            mock_pdf_reader.return_value = mock_reader_instance
            
            result = DocumentService.extract_text_from_pdf(mock_pdf_bytes)
            
            assert result == "Test PDF content"
            mock_pdf_reader.assert_called_once()
    
    def test_extract_text_from_pdf_error(self):
        """Test PDF text extraction with error"""
        mock_pdf_bytes = b"invalid_pdf_content"
        
        with patch('app.services.document_service.PyPDF2.PdfReader') as mock_pdf_reader:
            mock_pdf_reader.side_effect = Exception("Invalid PDF")
            
            with pytest.raises(ValueError, match="Unable to extract text from PDF"):
                DocumentService.extract_text_from_pdf(mock_pdf_bytes)
    
    def test_extract_text_from_docx_success(self):
        """Test successful DOCX text extraction"""
        mock_docx_bytes = b"fake_docx_content"
        
        with patch('app.services.document_service.Document') as mock_document:
            mock_doc_instance = MagicMock()
            mock_paragraph = MagicMock()
            mock_paragraph.text = "Test paragraph"
            mock_doc_instance.paragraphs = [mock_paragraph]
            mock_document.return_value = mock_doc_instance
            
            result = DocumentService.extract_text_from_docx(mock_docx_bytes)
            
            assert result == "Test paragraph"
            mock_document.assert_called_once()
    
    def test_extract_text_from_docx_error(self):
        """Test DOCX text extraction with error"""
        mock_docx_bytes = b"invalid_docx_content"
        
        with patch('app.services.document_service.Document') as mock_document:
            mock_document.side_effect = Exception("Invalid DOCX")
            
            with pytest.raises(ValueError, match="Unable to extract text from DOCX"):
                DocumentService.extract_text_from_docx(mock_docx_bytes)
    
    def test_extract_text_from_txt_utf8_success(self):
        """Test successful TXT text extraction with UTF-8 encoding"""
        text_content = "Hello, this is a test file!"
        mock_txt_bytes = text_content.encode('utf-8')
        
        result = DocumentService.extract_text_from_txt(mock_txt_bytes)
        
        assert result == text_content
    
    def test_extract_text_from_txt_latin1_fallback(self):
        """Test TXT text extraction with Latin-1 fallback"""
        text_content = "Café résumé"
        mock_txt_bytes = text_content.encode('latin-1')
        
        result = DocumentService.extract_text_from_txt(mock_txt_bytes)
        
        assert result == text_content
    
    @patch('app.services.document_service.firestore.client')
    def test_parse_document_pdf(self, mock_firestore_client):
        """Test document parsing for PDF files"""
        service = DocumentService()
        
        with patch.object(service, 'extract_text_from_pdf') as mock_extract:
            mock_extract.return_value = "Parsed PDF text"
            
            result = service.parse_document(b"pdf_bytes", "application/pdf")
            
            assert result == "Parsed PDF text"
            mock_extract.assert_called_once_with(b"pdf_bytes")
    
    @patch('app.services.document_service.firestore.client')
    def test_parse_document_docx(self, mock_firestore_client):
        """Test document parsing for DOCX files"""
        service = DocumentService()
        
        with patch.object(service, 'extract_text_from_docx') as mock_extract:
            mock_extract.return_value = "Parsed DOCX text"
            
            result = service.parse_document(
                b"docx_bytes", 
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
            
            assert result == "Parsed DOCX text"
            mock_extract.assert_called_once_with(b"docx_bytes")
    
    @patch('app.services.document_service.firestore.client')
    def test_parse_document_txt(self, mock_firestore_client):
        """Test document parsing for TXT files"""
        service = DocumentService()
        
        with patch.object(service, 'extract_text_from_txt') as mock_extract:
            mock_extract.return_value = "Parsed TXT text"
            
            result = service.parse_document(b"txt_bytes", "text/plain")
            
            assert result == "Parsed TXT text"
            mock_extract.assert_called_once_with(b"txt_bytes")
    
    @patch('app.services.document_service.firestore.client')
    def test_parse_document_unsupported_type(self, mock_firestore_client):
        """Test document parsing for unsupported file type"""
        service = DocumentService()
        
        with pytest.raises(ValueError, match="Unsupported content type"):
            service.parse_document(b"unknown_bytes", "application/unknown")
    
    def test_create_document_metadata(self):
        """Test document metadata creation"""
        text_content = "This is a test document with multiple words"
        
        metadata = DocumentService.create_document_metadata(
            filename="test.pdf",
            content_type="application/pdf",
            file_size=1024,
            text_content=text_content,
            user_id="user123"
        )
        
        # Check all required fields
        assert metadata['filename'] == "test.pdf"
        assert metadata['content_type'] == "application/pdf"
        assert metadata['file_size'] == 1024
        assert metadata['text_content'] == text_content
        assert metadata['user_id'] == "user123"
        assert metadata['status'] == "processed"
        assert metadata['word_count'] == 8  # Count words in text_content
        assert metadata['character_count'] == len(text_content)
        
        # Check upload_date is recent
        assert isinstance(metadata['upload_date'], datetime)
        assert metadata['upload_date'].tzinfo == timezone.utc
    
    def test_create_document_metadata_empty_text(self):
        """Test document metadata creation with empty text content"""
        metadata = DocumentService.create_document_metadata(
            filename="empty.pdf",
            content_type="application/pdf",
            file_size=512,
            text_content="",
            user_id="user123"
        )
        
        assert metadata['word_count'] == 0
        assert metadata['character_count'] == 0
    
    def test_create_document_metadata_no_user_id(self):
        """Test document metadata creation without user ID"""
        metadata = DocumentService.create_document_metadata(
            filename="test.pdf",
            content_type="application/pdf",
            file_size=1024,
            text_content="test",
            user_id=None
        )
        
        assert metadata['user_id'] is None
    
    @patch('app.services.document_service.firestore.client')
    def test_save_document_metadata_success(self, mock_firestore_client):
        """Test successful document metadata saving"""
        mock_collection = MagicMock()
        mock_doc_ref = MagicMock()
        mock_doc_ref.id = "generated_doc_id"
        mock_collection.document.return_value = mock_doc_ref
        
        mock_db = MagicMock()
        mock_db.collection.return_value = mock_collection
        mock_firestore_client.return_value = mock_db
        
        service = DocumentService()
        service.db = mock_db
        
        metadata = {
            'filename': 'test.pdf',
            'content_type': 'application/pdf',
            'file_size': 1024
        }
        
        result = service.save_document_metadata(
            metadata, 
            "storage/path/test.pdf", 
            "http://download.url"
        )
        
        assert result == "generated_doc_id"
        mock_db.collection.assert_called_with('documents')
        mock_doc_ref.set.assert_called_once()
        
        # Verify the metadata was enriched with storage info
        call_args = mock_doc_ref.set.call_args[0][0]
        assert call_args['storage_path'] == "storage/path/test.pdf"
        assert call_args['download_url'] == "http://download.url"
        assert 'created_at' in call_args
        assert 'updated_at' in call_args
    
    @patch('app.services.document_service.firestore.client')
    def test_save_document_metadata_firestore_error(self, mock_firestore_client):
        """Test document metadata saving with Firestore error"""
        mock_db = MagicMock()
        mock_db.collection.side_effect = Exception("Firestore error")
        mock_firestore_client.return_value = mock_db
        
        service = DocumentService()
        service.db = mock_db
        
        metadata = {'filename': 'test.pdf'}
        
        with pytest.raises(Exception, match="Failed to save document metadata"):
            service.save_document_metadata(metadata, "storage/path", "download/url")
    
    @patch('app.services.document_service.firestore.client')
    def test_get_user_documents_success(self, mock_firestore_client):
        """Test successful user documents retrieval"""
        # Mock Firestore documents
        mock_doc1 = MagicMock()
        mock_doc1.id = "doc1"
        mock_doc1.to_dict.return_value = {
            'filename': 'test1.pdf',
            'upload_date': datetime.now(timezone.utc),
            'created_at': datetime.now(timezone.utc),
            'updated_at': datetime.now(timezone.utc)
        }
        
        mock_doc2 = MagicMock()
        mock_doc2.id = "doc2"
        mock_doc2.to_dict.return_value = {
            'filename': 'test2.pdf',
            'upload_date': datetime.now(timezone.utc)
        }
        
        mock_query = MagicMock()
        mock_query.stream.return_value = [mock_doc1, mock_doc2]
        
        mock_collection = MagicMock()
        mock_collection.where.return_value.order_by.return_value.limit.return_value = mock_query
        
        mock_db = MagicMock()
        mock_db.collection.return_value = mock_collection
        mock_firestore_client.return_value = mock_db
        
        service = DocumentService()
        service.db = mock_db
        
        result = service.get_user_documents("user123", 10)
        
        assert len(result) == 2
        assert result[0]['id'] == "doc1"
        assert result[0]['filename'] == 'test1.pdf'
        assert result[1]['id'] == "doc2"
        assert result[1]['filename'] == 'test2.pdf'
        
        # Check that datetime objects were converted to ISO strings
        assert isinstance(result[0]['upload_date'], str)
    
    @patch('app.services.document_service.firestore.client')
    def test_get_user_documents_no_user_id(self, mock_firestore_client):
        """Test documents retrieval without user ID"""
        mock_query = MagicMock()
        mock_query.stream.return_value = []
        
        mock_collection = MagicMock()
        mock_collection.order_by.return_value.limit.return_value = mock_query
        
        mock_db = MagicMock()
        mock_db.collection.return_value = mock_collection
        mock_firestore_client.return_value = mock_db
        
        service = DocumentService()
        service.db = mock_db
        
        result = service.get_user_documents(user_id=None, limit=10)
        
        # Should not call where() when user_id is None
        mock_collection.where.assert_not_called()
        mock_collection.order_by.assert_called()
    
    @patch('app.services.document_service.firestore.client')
    def test_get_user_documents_error_handling(self, mock_firestore_client):
        """Test documents retrieval with error handling"""
        mock_db = MagicMock()
        mock_db.collection.side_effect = Exception("Database error")
        mock_firestore_client.return_value = mock_db
        
        service = DocumentService()
        service.db = mock_db
        
        result = service.get_user_documents("user123")
        
        # Should return empty list on error instead of raising exception
        assert result == []
    
    @patch('app.services.document_service.firestore.client')
    def test_delete_document_success(self, mock_firestore_client):
        """Test successful document deletion"""
        mock_doc = MagicMock()
        mock_doc.exists = True
        mock_doc.to_dict.return_value = {'user_id': 'user123'}
        
        mock_doc_ref = MagicMock()
        mock_doc_ref.get.return_value = mock_doc
        
        mock_collection = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        
        mock_db = MagicMock()
        mock_db.collection.return_value = mock_collection
        mock_firestore_client.return_value = mock_db
        
        service = DocumentService()
        service.db = mock_db
        
        result = service.delete_document("doc123", "user123")
        
        assert result is True
        mock_doc_ref.delete.assert_called_once()
    
    @patch('app.services.document_service.firestore.client')
    def test_delete_document_not_found(self, mock_firestore_client):
        """Test document deletion when document doesn't exist"""
        mock_doc = MagicMock()
        mock_doc.exists = False
        
        mock_doc_ref = MagicMock()
        mock_doc_ref.get.return_value = mock_doc
        
        mock_collection = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        
        mock_db = MagicMock()
        mock_db.collection.return_value = mock_collection
        mock_firestore_client.return_value = mock_db
        
        service = DocumentService()
        service.db = mock_db
        
        result = service.delete_document("doc123", "user123")
        
        assert result is False
        mock_doc_ref.delete.assert_not_called()
    
    @patch('app.services.document_service.firestore.client')
    def test_delete_document_wrong_user(self, mock_firestore_client):
        """Test document deletion with wrong user ID"""
        mock_doc = MagicMock()
        mock_doc.exists = True
        mock_doc.to_dict.return_value = {'user_id': 'other_user'}
        
        mock_doc_ref = MagicMock()
        mock_doc_ref.get.return_value = mock_doc
        
        mock_collection = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        
        mock_db = MagicMock()
        mock_db.collection.return_value = mock_collection
        mock_firestore_client.return_value = mock_db
        
        service = DocumentService()
        service.db = mock_db
        
        result = service.delete_document("doc123", "user123")
        
        assert result is False
        mock_doc_ref.delete.assert_not_called()


if __name__ == '__main__':
    pytest.main([__file__])

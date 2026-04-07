"""
Unit tests for Document management functionality from main.py

These tests verify document upload, retrieval, deletion, and viewing functionality
from main.py endpoints, mocking all external dependencies.
"""

import pytest
import unittest.mock as mock
from unittest.mock import MagicMock, patch
import os
import sys
import json
import base64
from datetime import datetime, timezone

# Add the backend directory to the Python path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

# Import the functions we want to test from main.py
import main


class TestDocumentManagement:
    """Test cases for document management functions in main.py"""
    
    def setup_method(self):
        """Setup method called before each test"""
        self.mock_firestore_client = MagicMock()
        self.mock_db = MagicMock()
        self.mock_firestore_client.return_value = self.mock_db
    
    @patch('main._handle_preflight')
    def test_upload_document_missing_data(self, mock_handle_preflight):
        """Test document upload with missing data"""
        mock_handle_preflight.return_value = None
        
        mock_request = MagicMock()
        mock_request.method = 'POST'
        mock_request.get_json.return_value = None
        
        with patch('main._cors_response') as mock_cors_response:
            main.upload_document(mock_request)
            
            mock_cors_response.assert_called_once_with(
                {'error': 'No data provided'}, 400
            )
    
    @patch('main._handle_preflight')
    def test_upload_document_missing_required_fields(self, mock_handle_preflight):
        """Test document upload with missing required fields"""
        mock_handle_preflight.return_value = None
        
        mock_request = MagicMock()
        mock_request.method = 'POST'
        mock_request.get_json.return_value = {
            'filename': 'test.pdf'
            # Missing contentType and content
        }
        
        with patch('main._cors_response') as mock_cors_response:
            main.upload_document(mock_request)
            
            mock_cors_response.assert_called_once_with(
                {'error': 'contentType is required'}, 400
            )
    
    @patch('main._handle_preflight')
    @patch('main.DocumentService')
    def test_get_documents_success(self, mock_doc_service_class, mock_handle_preflight):
        """Test successful document retrieval"""
        mock_handle_preflight.return_value = None
        
        mock_doc_service = MagicMock()
        mock_doc_service.get_user_documents.return_value = [
            {
                'id': 'doc1',
                'filename': 'test1.pdf',
                'content_type': 'application/pdf',
                'file_size': 1024,
                'status': 'completed'
            },
            {
                'id': 'doc2',
                'filename': 'test2.txt',
                'content_type': 'text/plain',
                'file_size': 512,
                'status': 'completed'
            }
        ]
        mock_doc_service_class.return_value = mock_doc_service
        
        mock_request = MagicMock()
        mock_request.method = 'GET'
        mock_request.args.get.side_effect = lambda key, default=None: {
            'userId': 'user123',
            'limit': '10'
        }.get(key, default)
        
        with patch('main._cors_response') as mock_cors_response:
            main.get_documents(mock_request)
            
            mock_cors_response.assert_called_once()
            call_args = mock_cors_response.call_args[0][0]
            
            assert 'documents' in call_args
            assert 'stats' in call_args
            assert len(call_args['documents']) == 2
            assert call_args['stats']['total_documents'] == 2
            assert call_args['stats']['total_size'] == 1536  # 1024 + 512
    
    @patch('main._handle_preflight')
    def test_get_documents_wrong_method(self, mock_handle_preflight):
        """Test get documents with wrong HTTP method"""
        mock_handle_preflight.return_value = None
        
        mock_request = MagicMock()
        mock_request.method = 'POST'
        
        with patch('main._cors_response') as mock_cors_response:
            main.get_documents(mock_request)
            
            mock_cors_response.assert_called_once_with(
                {'error': 'Method not allowed'}, 405
            )
    
    @patch('main._handle_preflight')
    def test_delete_document_missing_id(self, mock_handle_preflight):
        """Test document deletion with missing document ID"""
        mock_handle_preflight.return_value = None
        
        mock_request = MagicMock()
        mock_request.method = 'DELETE'
        mock_request.get_json.return_value = {}
        
        with patch('main._cors_response') as mock_cors_response:
            main.delete_document_endpoint(mock_request)
            
            mock_cors_response.assert_called_once_with(
                {'error': 'document_id is required'}, 400
            )
    
    @patch('main._handle_preflight')
    def test_health_check_success(self, mock_handle_preflight):
        """Test health check endpoint"""
        mock_handle_preflight.return_value = None
        
        mock_request = MagicMock()
        mock_request.method = 'GET'
        
        with patch('main._cors_response') as mock_cors_response:
            main.health_check(mock_request)
            
            mock_cors_response.assert_called_once_with({
                'status': 'healthy',
                'message': 'API is running',
                'version': '1.0.0'
            })
    
    @patch('main._handle_preflight')
    def test_health_check_wrong_method(self, mock_handle_preflight):
        """Test health check with wrong method"""
        mock_handle_preflight.return_value = None
        
        mock_request = MagicMock()
        mock_request.method = 'POST'
        
        with patch('main._cors_response') as mock_cors_response:
            main.health_check(mock_request)
            
            mock_cors_response.assert_called_once_with(
                {'error': 'Method not allowed'}, 405
            )
    
    def test_preflight_returns_early(self):
        """Test that preflight response is returned early when present"""
        mock_preflight_response = MagicMock()
        
        with patch('main._handle_preflight', return_value=mock_preflight_response):
            mock_request = MagicMock()
            
            result = main.upload_document(mock_request)
            
            assert result == mock_preflight_response
    
    @patch('main._handle_preflight')
    @patch('main.DocumentService')
    def test_get_documents_statistics_calculation(self, mock_doc_service_class, mock_handle_preflight):
        """Test statistics calculation in get_documents"""
        mock_handle_preflight.return_value = None
        
        mock_doc_service = MagicMock()
        mock_doc_service.get_user_documents.return_value = [
            {
                'content_type': 'application/pdf',
                'file_size': 1000,
                'status': 'completed'
            },
            {
                'content_type': 'application/pdf',
                'file_size': 2000,
                'status': 'processing'
            },
            {
                'content_type': 'text/plain',
                'file_size': 500,
                'status': 'completed'
            }
        ]
        mock_doc_service_class.return_value = mock_doc_service
        
        mock_request = MagicMock()
        mock_request.method = 'GET'
        mock_request.args.get.return_value = None
        
        with patch('main._cors_response') as mock_cors_response:
            main.get_documents(mock_request)
            
            call_args = mock_cors_response.call_args[0][0]
            stats = call_args['stats']
            
            assert stats['total_documents'] == 3
            assert stats['total_size'] == 3500
            assert stats['file_types']['application/pdf'] == 2
            assert stats['file_types']['text/plain'] == 1
            assert stats['status_counts']['completed'] == 2
            assert stats['status_counts']['processing'] == 1


if __name__ == '__main__':
    pytest.main([__file__])

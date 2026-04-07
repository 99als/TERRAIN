"""
Unit tests for Chat functionality from main.py

These tests verify chat message handling, conversation management, and related 
functions from main.py, mocking all external dependencies like Firestore, Gemini API, etc.
"""

import pytest
import unittest.mock as mock
from unittest.mock import MagicMock, patch
import os
import sys
import json
from datetime import datetime, timezone

# Add the backend directory to the Python path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

# Import the functions we want to test from main.py
import main


class TestChatFunctionality:
    """Test cases for chat-related functions in main.py"""
    
    def setup_method(self):
        """Setup method called before each test"""
        self.mock_firestore_client = MagicMock()
        self.mock_db = MagicMock()
        self.mock_firestore_client.return_value = self.mock_db
    
    def test_generate_conversation_id(self):
        """Test conversation ID generation"""
        with patch('uuid.uuid4') as mock_uuid:
            mock_uuid.return_value.hex = 'abcdef123456789'
            
            conv_id = main._generate_conversation_id()
            
            assert conv_id == "conv_abcdef123456"
            assert conv_id.startswith("conv_")
            assert len(conv_id) == 17  # "conv_" + 12 characters
    
    @patch('main.firestore.client')
    def test_get_conversation_history_success(self, mock_firestore):
        """Test successful conversation history retrieval"""
        mock_firestore.return_value = self.mock_db
        
        # Mock messages
        mock_msg1 = MagicMock()
        mock_msg1.to_dict.return_value = {
            'text': 'Hello',
            'isUser': True
        }
        mock_msg2 = MagicMock()
        mock_msg2.to_dict.return_value = {
            'text': 'Hi there!',
            'isUser': False
        }
        
        mock_messages_query = MagicMock()
        mock_messages_query.stream.return_value = [mock_msg1, mock_msg2]
        
        self.mock_db.collection.return_value.document.return_value.collection.return_value.document.return_value.collection.return_value.order_by.return_value = mock_messages_query
        
        history = main._get_conversation_history("user123", "conv_123")
        
        assert len(history) == 2
        assert history[0] == {"role": "user", "content": "Hello"}
        assert history[1] == {"role": "assistant", "content": "Hi there!"}
    
    @patch('main.firestore.client')
    def test_get_conversation_history_error(self, mock_firestore):
        """Test conversation history retrieval with error"""
        mock_firestore.side_effect = Exception("Firebase error")
        
        history = main._get_conversation_history("user123", "conv_123")
        
        assert history == []
    
    def test_cors_response_default_status(self):
        """Test CORS response with default status"""
        response_data = {"message": "success"}
        
        with patch('main.https_fn.Response') as mock_response_class:
            main._cors_response(response_data)
            
            # Should use default status 200
            call_args = mock_response_class.call_args
            assert call_args[1]['status'] == 200
    
    def test_handle_preflight_options_request(self):
        """Test preflight OPTIONS request handling"""
        mock_request = MagicMock()
        mock_request.method = 'OPTIONS'
        
        with patch('main.https_fn.Response') as mock_response_class:
            result = main._handle_preflight(mock_request)
            
            # Should return a Response object
            mock_response_class.assert_called_once()
            call_args = mock_response_class.call_args
            assert call_args[1]['status'] == 200
            assert 'Access-Control-Allow-Origin' in call_args[1]['headers']
    
    def test_handle_preflight_non_options_request(self):
        """Test preflight handling for non-OPTIONS request"""
        mock_request = MagicMock()
        mock_request.method = 'POST'
        
        result = main._handle_preflight(mock_request)
        
        assert result is None


if __name__ == '__main__':
    pytest.main([__file__])

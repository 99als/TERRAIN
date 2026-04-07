"""Comprehensive unit tests for main endpoints.

These tests mock external services (Firestore, StorageService, DocumentService, GeminiService)
and the CORS/preflight helpers so they run quickly and deterministically.
"""

import os
import sys
import pytest
from unittest.mock import MagicMock, patch

# Ensure backend package is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import main


@patch('main._handle_preflight')
def test_upload_document_no_data(mock_handle_preflight):
    mock_handle_preflight.return_value = None

    req = MagicMock()
    req.method = 'POST'
    req.get_json.return_value = None

    with patch('main._cors_response') as mock_cors:
        main.upload_document(req)
        mock_cors.assert_called_once_with({'error': 'No data provided'}, 400)


@patch('main._handle_preflight')
def test_upload_document_missing_field(mock_handle_preflight):
    mock_handle_preflight.return_value = None

    req = MagicMock()
    req.method = 'POST'
    req.get_json.return_value = {'filename': 'file.pdf'}  # missing contentType and content

    with patch('main._cors_response') as mock_cors:
        main.upload_document(req)
        mock_cors.assert_called_once_with({'error': 'contentType is required'}, 400)


@patch('main._handle_preflight')
@patch('main.DocumentService')
def test_get_documents_success(mock_doc_service_class, mock_handle_preflight):
    mock_handle_preflight.return_value = None

    mock_doc_service = MagicMock()
    mock_doc_service.get_user_documents.return_value = [
        {'id': 'd1', 'filename': 'a.pdf', 'content_type': 'application/pdf', 'file_size': 100, 'status': 'completed'},
        {'id': 'd2', 'filename': 'b.txt', 'content_type': 'text/plain', 'file_size': 50, 'status': 'completed'}
    ]
    mock_doc_service_class.return_value = mock_doc_service

    req = MagicMock()
    req.method = 'GET'
    req.args.get.side_effect = lambda k, d=None: {'userId': 'u1', 'limit': '10'}.get(k, d)

    with patch('main._cors_response') as mock_cors:
        main.get_documents(req)
        mock_cors.assert_called_once()
        payload = mock_cors.call_args[0][0]
        assert 'documents' in payload and 'stats' in payload
        assert payload['stats']['total_documents'] == 2
        assert payload['stats']['total_size'] == 150


@patch('main._handle_preflight')
def test_get_documents_wrong_method(mock_handle_preflight):
    mock_handle_preflight.return_value = None

    req = MagicMock()
    req.method = 'POST'

    with patch('main._cors_response') as mock_cors:
        main.get_documents(req)
        mock_cors.assert_called_once_with({'error': 'Method not allowed'}, 405)


@patch('main._handle_preflight')
def test_delete_document_missing_id(mock_handle_preflight):
    mock_handle_preflight.return_value = None

    req = MagicMock()
    req.method = 'DELETE'
    req.get_json.return_value = {}

    with patch('main._cors_response') as mock_cors:
        main.delete_document_endpoint(req)
        mock_cors.assert_called_once_with({'error': 'document_id is required'}, 400)


@patch('main._handle_preflight')
def test_health_check_get(mock_handle_preflight):
    mock_handle_preflight.return_value = None

    req = MagicMock()
    req.method = 'GET'

    with patch('main._cors_response') as mock_cors:
        main.health_check(req)
        mock_cors.assert_called_once_with({
            'status': 'healthy',
            'message': 'API is running',
            'version': '1.0.0'
        })


def test_preflight_short_circuits():
    preflight_resp = MagicMock()

    with patch('main._handle_preflight', return_value=preflight_resp):
        req = MagicMock()
        result = main.upload_document(req)
        assert result == preflight_resp

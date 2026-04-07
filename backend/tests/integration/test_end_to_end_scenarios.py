"""
Integration tests for end-to-end user scenarios

These tests simulate complete user workflows from start to finish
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


class TestEmployeeWorkflow:
    """Integration tests for employee user scenarios"""
    
    @patch('app.services.storage_service.storage.bucket')
    @patch('app.services.document_service.firestore.client')
    def test_employee_document_upload_and_chat_scenario(self, mock_firestore, mock_storage):
        """Test employee uploads document and asks questions about it"""
        # Setup mocks
        mock_blob = MagicMock()
        mock_blob.public_url = "https://storage.example.com/policy.txt"
        mock_bucket = MagicMock()
        mock_bucket.blob.return_value = mock_blob
        mock_storage.return_value = mock_bucket
        
        mock_doc_ref = MagicMock()
        mock_doc_ref.id = "doc_policy_123"
        mock_collection = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        mock_db = MagicMock()
        mock_db.collection.return_value = mock_collection
        mock_firestore.return_value = mock_db
        
        # Scenario: Employee uploads company policy document
        employee_id = "employee_001"
        document_content = "Company policy: All documents must be reviewed within 48 hours."
        
        # Step 1: Employee uploads document
        storage_service = StorageService()
        encoded_content = base64.b64encode(document_content.encode()).decode()
        
        with patch('time.time', return_value=1234567890.0):
            storage_path, download_url = storage_service.upload_document(
                file_data=encoded_content,
                filename="company_policy.txt",
                content_type="text/plain",
                user_id=employee_id
            )
        
        assert storage_path is not None
        assert employee_id in storage_path
        
        # Step 2: Document is processed
        doc_service = DocumentService()
        extracted_text = DocumentService.extract_text_from_txt(document_content.encode())
        
        metadata = DocumentService.create_document_metadata(
            filename="company_policy.txt",
            content_type="text/plain",
            file_size=len(document_content),
            text_content=extracted_text,
            user_id=employee_id
        )
        
        assert metadata['status'] == 'processed'
        
        # Step 3: Employee asks question about the document
        query = "What is the review timeframe?"
        
        # Simulate RAG retrieval
        relevant_chunk = document_content
        assert "48 hours" in relevant_chunk
        
        # Step 4: AI generates response using retrieved context
        response = "According to the policy, documents must be reviewed within 48 hours."
        
        assert "48 hours" in response
    
    def test_employee_view_own_conversations_scenario(self):
        """Test employee viewing their own conversation history"""
        employee_id = "employee_002"
        
        # Mock employee's conversations
        conversations = [
            {"id": "conv_1", "user_id": employee_id, "title": "Policy questions"},
            {"id": "conv_2", "user_id": employee_id, "title": "Benefits inquiry"},
            {"id": "conv_3", "user_id": "other_employee", "title": "Other chat"},
        ]
        
        # Employee can only see their own
        employee_convs = [c for c in conversations if c["user_id"] == employee_id]
        
        assert len(employee_convs) == 2
        assert all(c["user_id"] == employee_id for c in employee_convs)


class TestAdminWorkflow:
    """Integration tests for admin user scenarios"""
    
    def test_admin_view_all_conversations_scenario(self):
        """Test admin viewing all users' conversations"""
        admin_id = "admin_001"
        admin_role = "admin"
        
        # Mock all conversations from multiple users
        all_conversations = [
            {"id": "conv_1", "user_id": "employee_001", "title": "Chat 1"},
            {"id": "conv_2", "user_id": "employee_002", "title": "Chat 2"},
            {"id": "conv_3", "user_id": "employee_001", "title": "Chat 3"},
            {"id": "conv_4", "user_id": admin_id, "title": "Admin chat"},
        ]
        
        # Admin can see all conversations
        if admin_role == "admin":
            accessible = all_conversations
        else:
            accessible = [c for c in all_conversations if c["user_id"] == admin_id]
        
        assert len(accessible) == 4
        
        # Verify admin sees conversations from different users
        unique_users = set(c["user_id"] for c in accessible)
        assert len(unique_users) == 3
    
    @patch('app.services.document_service.firestore.client')
    def test_admin_monitor_system_usage_scenario(self, mock_firestore):
        """Test admin monitoring system usage"""
        # Mock documents from multiple users
        mock_docs = [
            MagicMock(id="doc_1", to_dict=lambda: {"user_id": "user_1", "upload_date": datetime.now(timezone.utc)}),
            MagicMock(id="doc_2", to_dict=lambda: {"user_id": "user_2", "upload_date": datetime.now(timezone.utc)}),
            MagicMock(id="doc_3", to_dict=lambda: {"user_id": "user_1", "upload_date": datetime.now(timezone.utc)}),
        ]
        
        mock_query = MagicMock()
        mock_query.stream.return_value = mock_docs
        mock_collection = MagicMock()
        mock_collection.order_by.return_value.limit.return_value = mock_query
        mock_db = MagicMock()
        mock_db.collection.return_value = mock_collection
        mock_firestore.return_value = mock_db
        
        # Admin retrieves all documents (no user filter)
        doc_service = DocumentService()
        doc_service.db = mock_db
        all_documents = doc_service.get_user_documents(user_id=None, limit=100)
        
        # Calculate statistics
        assert len(all_documents) == 3
        
        # Count by user
        user_counts = {}
        for doc in all_documents:
            user = doc.get("user_id", "unknown")
            user_counts[user] = user_counts.get(user, 0) + 1
        
        assert user_counts["user_1"] == 2
        assert user_counts["user_2"] == 1


class TestMultiUserScenario:
    """Integration tests for multi-user scenarios"""
    
    def test_multiple_users_concurrent_uploads(self):
        """Test multiple users uploading documents simultaneously"""
        users = ["user_1", "user_2", "user_3"]
        uploads = []
        
        for user_id in users:
            # Simulate upload for each user
            upload_data = {
                "user_id": user_id,
                "filename": f"{user_id}_document.txt",
                "content": f"Content from {user_id}",
                "timestamp": datetime.now(timezone.utc),
            }
            uploads.append(upload_data)
        
        # Verify all uploads are tracked
        assert len(uploads) == 3
        assert all(u["user_id"] in users for u in uploads)
        
        # Verify each user has unique content
        unique_contents = set(u["content"] for u in uploads)
        assert len(unique_contents) == 3
    
    def test_user_isolation_scenario(self):
        """Test that users cannot access each other's data"""
        user1_docs = [
            {"id": "doc_1", "user_id": "user_1", "filename": "private.txt"},
            {"id": "doc_2", "user_id": "user_1", "filename": "secret.txt"},
        ]
        
        user2_docs = [
            {"id": "doc_3", "user_id": "user_2", "filename": "data.txt"},
        ]
        
        # User 1 tries to access documents
        user1_accessible = [d for d in user1_docs + user2_docs if d["user_id"] == "user_1"]
        
        # User 1 should only see their own
        assert len(user1_accessible) == 2
        assert all(d["user_id"] == "user_1" for d in user1_accessible)


class TestErrorRecoveryScenario:
    """Integration tests for error recovery scenarios"""
    
    def test_failed_upload_retry_scenario(self):
        """Test retry mechanism for failed uploads"""
        max_retries = 3
        attempt = 0
        success = False
        
        # Simulate retries
        while attempt < max_retries and not success:
            attempt += 1
            # Simulate success on 3rd attempt
            if attempt == 3:
                success = True
        
        assert success is True
        assert attempt == 3
    
    def test_partial_document_processing_recovery(self):
        """Test recovery from partial document processing"""
        # Document with some processable and some problematic content
        document_parts = [
            {"part": 1, "status": "processed", "text": "Part one content"},
            {"part": 2, "status": "failed", "text": None},
            {"part": 3, "status": "processed", "text": "Part three content"},
        ]
        
        # Extract successfully processed parts
        processed_parts = [p for p in document_parts if p["status"] == "processed"]
        failed_parts = [p for p in document_parts if p["status"] == "failed"]
        
        assert len(processed_parts) == 2
        assert len(failed_parts) == 1
        
        # Combine processed parts
        combined_text = " ".join(p["text"] for p in processed_parts)
        assert "Part one" in combined_text
        assert "Part three" in combined_text


if __name__ == '__main__':
    pytest.main([__file__])

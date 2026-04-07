#!/usr/bin/env python3
"""
Quick script to check the most recent document upload and its status
"""
import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime, timezone
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Firebase Admin (if not already initialized)
try:
    firebase_admin.get_app()
except ValueError:
    # Use default credentials from environment
    firebase_admin.initialize_app()

# Get Firestore client
db = firestore.client()

# Get most recent documents (last 5)
docs_ref = db.collection('documents').order_by('upload_date', direction=firestore.Query.DESCENDING).limit(5)
docs = list(docs_ref.stream())

print("=" * 80)
print("MOST RECENT DOCUMENTS")
print("=" * 80)

for i, doc in enumerate(docs, 1):
    data = doc.to_dict()
    print(f"\n{i}. Document ID: {doc.id}")
    print(f"   Filename: {data.get('filename', 'N/A')}")
    print(f"   Upload Date: {data.get('upload_date', 'N/A')}")
    print(f"   Status: {data.get('status', 'N/A')}")
    print(f"   Is Taught (searchable): {data.get('is_taught', False)}")
    print(f"   Has Images: {data.get('image_count', 0) > 0}")
    print(f"   Image Count: {data.get('image_count', 0)}")
    print(f"   Word Count: {data.get('word_count', 0)}")
    print(f"   Character Count: {data.get('character_count', 0)}")
    
    # Check for any error fields
    if 'error' in data:
        print(f"   ⚠️  ERROR: {data['error']}")
    
    # Check chunks
    chunks_ref = db.collection('chunks').where('document_id', '==', doc.id).limit(1)
    chunks = list(chunks_ref.stream())
    print(f"   Has Chunks: {len(chunks) > 0}")
    
    if i == 1:
        print("\n   --- FULL DETAILS FOR MOST RECENT ---")
        for key, value in sorted(data.items()):
            if key not in ['text_content']:  # Skip large text content
                print(f"   {key}: {value}")

print("\n" + "=" * 80)
print("\nTo check Firebase logs online, visit:")
print("https://console.cloud.google.com/logs/query?project=team89-chatbot-dev")
print("\nOr check the Firebase Console:")
print("https://console.firebase.google.com/project/team89-chatbot-dev/functions/logs")
print("=" * 80)

#!/usr/bin/env python3
"""
Initialize the passwords collection in Firestore.
This script should be run once to set up the initial passwords.
"""

import firebase_admin
from firebase_admin import credentials, firestore
import os
import json

def initialize_passwords():
    """Initialize the passwords collection with default values."""
    
    # Initialize Firebase Admin
    # In production, this uses application default credentials
    # In local development, it uses the service account key
    try:
        firebase_admin.get_app()
    except ValueError:
        # Check if we're running locally with a service account key
        service_account_path = os.path.join(os.path.dirname(__file__), '..', '.runtimeconfig.json')
        if os.path.exists(service_account_path):
            with open(service_account_path) as f:
                config = json.load(f)
                if 'firebase' in config and 'serviceAccountKey' in config['firebase']:
                    # Initialize with service account
                    cred = credentials.Certificate(config['firebase']['serviceAccountKey'])
                    firebase_admin.initialize_app(cred)
                else:
                    # Initialize with default credentials
                    firebase_admin.initialize_app()
        else:
            # Initialize with default credentials (for Cloud Functions)
            firebase_admin.initialize_app()
    
    # Get Firestore client
    db = firestore.client()
    
    # Create or update the passwords document
    passwords_ref = db.collection('config').document('passwords')
    
    passwords_data = {
        'employeePassword': 'emp',
        'adminPassword': 'adm',
        'lastModified': firestore.SERVER_TIMESTAMP,
        'modifiedBy': 'system-init'
    }
    
    # Set the document (will create if doesn't exist, or update if it does)
    passwords_ref.set(passwords_data, merge=True)
    
    print('✅ Password configuration initialized successfully!')
    print(f'   Employee password: {passwords_data["employeePassword"]}')
    print(f'   Admin password: {passwords_data["adminPassword"]}')
    print()
    print('⚠️  Remember to change these default passwords in production!')
    print('   Use the "Modify Passwords" feature in the admin menu.')

if __name__ == '__main__':
    initialize_passwords()

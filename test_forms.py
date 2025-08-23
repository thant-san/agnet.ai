#!/usr/bin/env python3
"""
Simple Google Forms Test
"""

import os
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

def test_forms_access():
    """Test basic Google Forms access"""
    print("🔍 Testing Google Forms Access...")
    
    # Use the same token from Gmail authentication
    SCOPES = [
        'https://www.googleapis.com/auth/forms',
        'https://www.googleapis.com/auth/drive',
        'https://www.googleapis.com/auth/forms.responses.readonly'
    ]
    
    try:
        # Check if token exists
        if not os.path.exists("token.json"):
            print("❌ No token.json found. Please run auth_google.py first.")
            return
        
        # Load credentials
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
        
        if not creds.valid:
            if creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                print("❌ Invalid credentials. Please re-authenticate.")
                return
        
        print("✅ Credentials loaded successfully!")
        
        # Try to build Forms service
        try:
            forms_service = build('forms', 'v1', credentials=creds)
            print("✅ Forms service built successfully!")
            
            # Try to list forms (this might fail due to scope issues)
            print("📋 Attempting to list forms...")
            
        except Exception as e:
            print(f"❌ Forms service error: {e}")
            print("💡 This might be due to missing Forms API scope in your OAuth setup")
            
        # Try Drive service as alternative
        try:
            drive_service = build('drive', 'v3', credentials=creds)
            print("✅ Drive service built successfully!")
            
            # Search for forms in Drive
            print("🔍 Searching for forms in Google Drive...")
            query = "mimeType='application/vnd.google-apps.form'"
            results = drive_service.files().list(
                q=query,
                pageSize=5,
                fields="files(id,name,createdTime)"
            ).execute()
            
            forms = results.get('files', [])
            if forms:
                print(f"📋 Found {len(forms)} forms:")
                for form in forms:
                    print(f"   - {form['name']} (ID: {form['id']})")
            else:
                print("📝 No forms found in Drive")
                
        except Exception as e:
            print(f"❌ Drive service error: {e}")
            
    except Exception as e:
        print(f"❌ General error: {e}")

if __name__ == "__main__":
    test_forms_access()

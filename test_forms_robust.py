#!/usr/bin/env python3
"""
Robust Google Forms Test with timeout handling
"""

import os
import time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.errors import HttpError

def test_forms_with_timeout():
    """Test Google Forms with better timeout handling"""
    print("🔍 Testing Google Forms Access (Robust Version)...")
    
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
        
        # Test 1: Try to build Forms service
        print("\n📋 Test 1: Building Forms Service...")
        try:
            forms_service = build('forms', 'v1', credentials=creds)
            print("✅ Forms service built successfully!")
            
            # Try to get a specific form if you have a form ID
            print("💡 To test with a specific form, you can provide a form ID")
            
        except Exception as e:
            print(f"❌ Forms service error: {e}")
        
        # Test 2: Try Drive service with timeout
        print("\n📋 Test 2: Testing Drive Service...")
        try:
            drive_service = build('drive', 'v3', credentials=creds)
            print("✅ Drive service built successfully!")
            
            # Search for forms in Drive with timeout handling
            print("🔍 Searching for forms in Google Drive...")
            
            # Try a simple search first
            try:
                results = drive_service.files().list(
                    q="mimeType='application/vnd.google-apps.form'",
                    pageSize=3,
                    fields="files(id,name,createdTime)"
                ).execute()
                
                forms = results.get('files', [])
                if forms:
                    print(f"📋 Found {len(forms)} forms:")
                    for form in forms:
                        print(f"   - {form['name']} (ID: {form['id']})")
                        print(f"     Created: {form.get('createdTime', 'Unknown')}")
                else:
                    print("📝 No forms found in Drive")
                    
            except Exception as e:
                print(f"❌ Drive search error: {e}")
                print("💡 This might be a network timeout issue")
                
        except Exception as e:
            print(f"❌ Drive service error: {e}")
        
        # Test 3: Try to access a specific form if you have one
        print("\n📋 Test 3: Testing Specific Form Access...")
        print("💡 If you have a Google Form URL, you can extract the ID and test it")
        print("   Example: https://docs.google.com/forms/d/FORM_ID_HERE/edit")
        
        # Test 4: Check if we can at least ping Google
        print("\n📋 Test 4: Network Connectivity Test...")
        try:
            import urllib.request
            import urllib.error
            
            # Try to connect to Google's main page
            print("🌐 Testing connection to Google...")
            try:
                response = urllib.request.urlopen('https://www.google.com', timeout=10)
                print(f"✅ Google.com accessible (Status: {response.getcode()})")
            except Exception as e:
                print(f"❌ Cannot access Google.com: {e}")
                print("💡 This suggests a network connectivity issue")
                
        except ImportError:
            print("💡 urllib not available for network test")
            
    except Exception as e:
        print(f"❌ General error: {e}")

def test_with_form_id(form_id):
    """Test accessing a specific form by ID"""
    print(f"\n🔍 Testing access to specific form: {form_id}")
    
    try:
        creds = Credentials.from_authorized_user_file("token.json", [
            'https://www.googleapis.com/auth/forms',
            'https://www.googleapis.com/auth/forms.responses.readonly'
        ])
        
        forms_service = build('forms', 'v1', credentials=creds)
        
        # Get form details
        print("📋 Fetching form details...")
        form = forms_service.forms().get(formId=form_id).execute()
        
        print(f"✅ Form found: {form.get('info', {}).get('title', 'Untitled')}")
        print(f"   Description: {form.get('info', {}).get('description', 'No description')}")
        
        # Try to get responses
        print("📊 Fetching form responses...")
        responses = forms_service.forms().responses().list(formId=form_id).execute()
        
        response_count = len(responses.get('responses', []))
        print(f"✅ Found {response_count} responses")
        
        return True
        
    except Exception as e:
        print(f"❌ Error accessing form {form_id}: {e}")
        return False

if __name__ == "__main__":
    test_forms_with_timeout()
    
    # If you have a specific form ID, uncomment and modify this line:
    # test_with_form_id("YOUR_FORM_ID_HERE")

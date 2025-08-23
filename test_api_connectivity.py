#!/usr/bin/env python3
"""
Test Google API Connectivity
"""

import os
import urllib.request
import urllib.error
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

def test_basic_connectivity():
    """Test basic network connectivity"""
    print("🌐 Testing Basic Network Connectivity...")
    
    # Test 1: Basic HTTP connectivity
    test_urls = [
        "https://www.google.com",
        "https://www.googleapis.com",
        "https://forms.googleapis.com"
    ]
    
    for url in test_urls:
        try:
            print(f"🔍 Testing {url}...")
            response = urllib.request.urlopen(url, timeout=10)
            print(f"✅ {url} - Status: {response.getcode()}")
        except Exception as e:
            print(f"❌ {url} - Error: {e}")
    
    print()

def test_oauth_connectivity():
    """Test OAuth token connectivity"""
    print("🔐 Testing OAuth Token Connectivity...")
    
    if not os.path.exists("token.json"):
        print("❌ No token.json found")
        return
    
    try:
        # Load credentials
        creds = Credentials.from_authorized_user_file("token.json", [
            'https://www.googleapis.com/auth/forms',
            'https://www.googleapis.com/auth/drive'
        ])
        
        if not creds.valid:
            if creds.expired and creds.refresh_token:
                print("🔄 Refreshing expired token...")
                creds.refresh(Request())
            else:
                print("❌ Invalid credentials")
                return
        
        print("✅ OAuth token is valid")
        
        # Test if we can make a simple request
        print("🔍 Testing token with Google API...")
        
        # Try to access user info (this is a simple API call)
        import requests
        
        headers = {
            'Authorization': f'Bearer {creds.token}',
            'Content-Type': 'application/json'
        }
        
        # Test with a simple API call
        try:
            response = requests.get(
                'https://www.googleapis.com/oauth2/v2/userinfo',
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                user_info = response.json()
                print(f"✅ API call successful! User: {user_info.get('email', 'Unknown')}")
            else:
                print(f"❌ API call failed with status: {response.status_code}")
                
        except Exception as e:
            print(f"❌ API call error: {e}")
            
    except Exception as e:
        print(f"❌ OAuth error: {e}")

def test_specific_form_access():
    """Test if we can access a specific form"""
    print("\n📋 Testing Specific Form Access...")
    
    # If you have a form ID, put it here
    form_id = input("Enter a Google Form ID (or press Enter to skip): ").strip()
    
    if not form_id:
        print("💡 Skipping form test")
        return
    
    try:
        from googleapiclient.discovery import build
        
        creds = Credentials.from_authorized_user_file("token.json", [
            'https://www.googleapis.com/auth/forms',
            'https://www.googleapis.com/auth/forms.responses.readonly'
        ])
        
        forms_service = build('forms', 'v1', credentials=creds)
        
        print(f"🔍 Trying to access form: {form_id}")
        form = forms_service.forms().get(formId=form_id).execute()
        
        print(f"✅ Form accessed successfully!")
        print(f"   Title: {form.get('info', {}).get('title', 'Untitled')}")
        
    except Exception as e:
        print(f"❌ Form access error: {e}")

if __name__ == "__main__":
    test_basic_connectivity()
    test_oauth_connectivity()
    test_specific_form_access()

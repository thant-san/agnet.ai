#!/usr/bin/env python3
"""
Alternative approach to fetch form data using Drive API
"""

import os
import json
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

def fetch_form_alternative():
    """Try alternative methods to access the form"""
    
    FORM_ID = "10LPvykuD6mH2S2FfGQigXDqo6z9oAdYjYcFRldotz3o"
    
    print("🔍 Trying Alternative Methods to Access Form...")
    print(f"📋 Form ID: {FORM_ID}")
    print("=" * 60)
    
    try:
        # Check if token exists
        if not os.path.exists("token.json"):
            print("❌ No token.json found. Please run auth_google.py first.")
            return
        
        # Load credentials with Drive API scope
        SCOPES = [
            'https://www.googleapis.com/auth/drive',
            'https://www.googleapis.com/auth/drive.readonly'
        ]
        
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
        
        if not creds.valid:
            if creds.expired and creds.refresh_token:
                print("🔄 Refreshing expired token...")
                creds.refresh(Request())
            else:
                print("❌ Invalid credentials. Please re-authenticate.")
                return
        
        print("✅ Credentials loaded successfully!")
        
        # Try Drive API
        print("\n📋 Method 1: Using Drive API...")
        try:
            drive_service = build('drive', 'v3', credentials=creds)
            print("✅ Drive service built successfully!")
            
            # Try to get file metadata
            print("🔍 Fetching form metadata from Drive...")
            file_metadata = drive_service.files().get(
                fileId=FORM_ID,
                fields="id,name,mimeType,createdTime,modifiedTime,owners,webViewLink"
            ).execute()
            
            print(f"✅ Form found in Drive!")
            print(f"   Name: {file_metadata.get('name', 'Unknown')}")
            print(f"   Type: {file_metadata.get('mimeType', 'Unknown')}")
            print(f"   Created: {file_metadata.get('createdTime', 'Unknown')}")
            print(f"   Modified: {file_metadata.get('modifiedTime', 'Unknown')}")
            print(f"   Web Link: {file_metadata.get('webViewLink', 'No link')}")
            
            # Save metadata
            with open("form_metadata.json", "w", encoding="utf-8") as f:
                json.dump(file_metadata, f, indent=2, ensure_ascii=False)
            print(f"\n💾 Form metadata saved to: form_metadata.json")
            
        except Exception as e:
            print(f"❌ Drive API error: {e}")
        
        # Try to access form responses through Drive
        print("\n📊 Method 2: Trying to access form responses...")
        try:
            # Check if there's a linked Google Sheet
            print("🔍 Checking for linked Google Sheet...")
            
            # Try to list files in the same folder
            query = f"'{FORM_ID}' in parents"
            results = drive_service.files().list(
                q=query,
                fields="files(id,name,mimeType,webViewLink)"
            ).execute()
            
            linked_files = results.get('files', [])
            if linked_files:
                print(f"✅ Found {len(linked_files)} linked files:")
                for file in linked_files:
                    print(f"   - {file['name']} ({file['mimeType']})")
                    if file['mimeType'] == 'application/vnd.google-apps.spreadsheet':
                        print(f"     📊 This might be the responses spreadsheet!")
                        print(f"     🔗 Link: {file.get('webViewLink', 'No link')}")
            else:
                print("📝 No linked files found")
                
        except Exception as e:
            print(f"❌ Error checking linked files: {e}")
        
        # Try direct URL access
        print("\n🌐 Method 3: Direct URL Access...")
        try:
            import urllib.request
            
            # Try to access the form's public URL
            form_url = f"https://docs.google.com/forms/d/{FORM_ID}/viewform"
            print(f"🔍 Trying to access: {form_url}")
            
            response = urllib.request.urlopen(form_url, timeout=10)
            print(f"✅ Form URL accessible (Status: {response.getcode()})")
            
            # Try to get the form data
            form_data_url = f"https://docs.google.com/forms/d/{FORM_ID}/formResponse"
            print(f"🔍 Trying form data URL: {form_data_url}")
            
            response = urllib.request.urlopen(form_data_url, timeout=10)
            print(f"✅ Form data URL accessible (Status: {response.getcode()})")
            
        except Exception as e:
            print(f"❌ URL access error: {e}")
        
    except Exception as e:
        print(f"❌ General error: {e}")

if __name__ == "__main__":
    fetch_form_alternative()

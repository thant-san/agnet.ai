# auth_google.py
import base64
import os
import time
import mimetypes
import pandas as pd
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request


# %%
# @title Upload your OAuth client JSON (named client_secret.json)

SCOPES = ["https://www.googleapis.com/auth/gmail.send",  # send emails
          "https://www.googleapis.com/auth/gmail.modify"]  # drafts (optional)

def get_gmail_service():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # Look for credentials file in current directory or use environment variable
            credentials_file = os.getenv('GOOGLE_CREDENTIALS_FILE', r'C:\Users\HP\ai_teacher_assistant\google_credential.json')
            if not os.path.exists(credentials_file):
                raise FileNotFoundError(f"Credentials file not found: {credentials_file}. Please ensure you have a valid OAuth client JSON file.")
            
            # Desktop OAuth flow uses a loopback redirect and avoids redirect_uri_mismatch
            flow = InstalledAppFlow.from_client_secrets_file(credentials_file, SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    
    return build("gmail", "v1", credentials=creds)


# %%
try:
    service = get_gmail_service()
    print("✅ Gmail service is ready.")
except FileNotFoundError as e:
    print(f"❌ Error: {e}")
    print("Please ensure you have a valid OAuth client JSON file named 'google_credential.json' in the parent directory")
    print("or set the GOOGLE_CREDENTIALS_FILE environment variable to point to your credentials file.")
except Exception as e:
    print(f"❌ Authentication failed: {e}")
    print("Please check your credentials and try again.")


# %%

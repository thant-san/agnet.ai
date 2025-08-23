#!/usr/bin/env python3
"""
Google Forms Integration Tool
Provides functionality to read, create, and manage Google Forms
"""

import os
import json
from typing import Dict, List, Optional, Any
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from config import get_google_credentials_path, get_token_path


class GoogleFormsTool:
    """
    Tool for interacting with Google Forms API
    """
    
    def __init__(self, credentials_path: Optional[str] = None, token_path: Optional[str] = None):
        """
        Initialize Google Forms tool
        
        Args:
            credentials_path: Path to Google OAuth credentials
            token_path: Path to store OAuth token
        """
        self.credentials_path = credentials_path or get_google_credentials_path()
        self.token_path = token_path or get_token_path()
        self.forms_service = None
        self.drive_service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google APIs"""
        SCOPES = [
            'https://www.googleapis.com/auth/forms',
            'https://www.googleapis.com/auth/drive',
            'https://www.googleapis.com/auth/forms.responses.readonly'
        ]
        
        creds = None
        if os.path.exists(self.token_path):
            creds = Credentials.from_authorized_user_file(self.token_path, SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, SCOPES)
                creds = flow.run_local_server(port=0)
            
            with open(self.token_path, 'w') as token:
                token.write(creds.to_json())
        
        self.forms_service = build('forms', 'v1', credentials=creds)
        self.drive_service = build('drive', 'v3', credentials=creds)
    
    def list_forms(self, max_results: int = 10) -> List[Dict[str, Any]]:
        """
        List all Google Forms accessible to the user
        
        Args:
            max_results: Maximum number of forms to return
            
        Returns:
            List of form information
        """
        try:
            # Search for Google Forms in Drive
            query = "mimeType='application/vnd.google-apps.form'"
            results = self.drive_service.files().list(
                q=query,
                pageSize=max_results,
                fields="files(id,name,createdTime,modifiedTime,owners)"
            ).execute()
            
            forms = results.get('files', [])
            return forms
            
        except Exception as e:
            print(f"Error listing forms: {e}")
            return []
    
    def get_form(self, form_id: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific form
        
        Args:
            form_id: The ID of the form
            
        Returns:
            Form details or None if error
        """
        try:
            form = self.forms_service.forms().get(formId=form_id).execute()
            return form
        except Exception as e:
            print(f"Error getting form {form_id}: {e}")
            return None
    
    def get_form_responses(self, form_id: str, max_results: int = 100) -> List[Dict[str, Any]]:
        """
        Get responses from a Google Form
        
        Args:
            form_id: The ID of the form
            max_results: Maximum number of responses to return
            
        Returns:
            List of form responses
        """
        try:
            responses = self.forms_service.forms().responses().list(
                formId=form_id,
                pageSize=max_results
            ).execute()
            
            return responses.get('responses', [])
            
        except Exception as e:
            print(f"Error getting responses for form {form_id}: {e}")
            return []
    
    def create_form(self, title: str, description: str = "") -> Optional[str]:
        """
        Create a new Google Form
        
        Args:
            title: Title of the form
            description: Description of the form
            
        Returns:
            Form ID if successful, None otherwise
        """
        try:
            # Create form document
            form_body = {
                'info': {
                    'title': title,
                    'documentTitle': title,
                    'description': description
                }
            }
            
            form = self.forms_service.forms().create(body=form_body).execute()
            return form.get('formId')
            
        except Exception as e:
            print(f"Error creating form: {e}")
            return None
    
    def add_text_question(self, form_id: str, question_text: str, required: bool = False) -> bool:
        """
        Add a text question to a form
        
        Args:
            form_id: The ID of the form
            question_text: The question text
            required: Whether the question is required
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create a new question
            question_body = {
                'requests': [{
                    'createItem': {
                        'item': {
                            'title': question_text,
                            'questionItem': {
                                'question': {
                                    'textQuestion': {
                                        'type': 'SHORT_ANSWER'
                                    }
                                }
                            }
                        },
                        'location': {
                            'index': 0
                        }
                    }
                }]
            }
            
            self.forms_service.forms().batchUpdate(
                formId=form_id,
                body=question_body
            ).execute()
            
            return True
            
        except Exception as e:
            print(f"Error adding text question: {e}")
            return False
    
    def add_multiple_choice_question(self, form_id: str, question_text: str, 
                                   choices: List[str], required: bool = False) -> bool:
        """
        Add a multiple choice question to a form
        
        Args:
            form_id: The ID of the form
            question_text: The question text
            choices: List of choice options
            required: Whether the question is required
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create choice options
            choice_objects = [{'value': choice} for choice in choices]
            
            question_body = {
                'requests': [{
                    'createItem': {
                        'item': {
                            'title': question_text,
                            'questionItem': {
                                'question': {
                                    'choiceQuestion': {
                                        'type': 'RADIO',
                                        'options': choice_objects,
                                        'shuffle': False
                                    }
                                }
                            }
                        },
                        'location': {
                            'index': 0
                        }
                    }
                }]
            }
            
            self.forms_service.forms().batchUpdate(
                formId=form_id,
                body=question_body
            ).execute()
            
            return True
            
        except Exception as e:
            print(f"Error adding multiple choice question: {e}")
            return False
    
    def delete_form(self, form_id: str) -> bool:
        """
        Delete a Google Form
        
        Args:
            form_id: The ID of the form to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.drive_service.files().delete(fileId=form_id).execute()
            return True
        except Exception as e:
            print(f"Error deleting form {form_id}: {e}")
            return False
    
    def export_responses_to_csv(self, form_id: str, output_file: str = None) -> Optional[str]:
        """
        Export form responses to CSV format
        
        Args:
            form_id: The ID of the form
            output_file: Output file path (optional)
            
        Returns:
            Path to the exported CSV file or None if error
        """
        try:
            # Get form structure
            form = self.get_form(form_id)
            if not form:
                return None
            
            # Get responses
            responses = self.get_form_responses(form_id)
            if not responses:
                print("No responses found for this form")
                return None
            
            # Create CSV content
            import csv
            from io import StringIO
            
            # Get question titles
            questions = []
            for item in form.get('items', []):
                if 'questionItem' in item:
                    questions.append(item.get('title', 'Unknown'))
            
            # Prepare CSV data
            csv_data = StringIO()
            writer = csv.writer(csv_data)
            
            # Write header
            writer.writerow(['Timestamp'] + questions)
            
            # Write responses
            for response in responses:
                row = [response.get('lastSubmittedTime', '')]
                for answer in response.get('answers', {}).values():
                    if 'textAnswers' in answer:
                        row.append(answer['textAnswers']['answers'][0]['value'])
                    elif 'choiceAnswers' in answer:
                        row.append(answer['choiceAnswers']['answers'][0]['value'])
                    else:
                        row.append('')
                writer.writerow(row)
            
            # Save to file
            if not output_file:
                output_file = f"form_responses_{form_id}.csv"
            
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                f.write(csv_data.getvalue())
            
            return output_file
            
        except Exception as e:
            print(f"Error exporting responses: {e}")
            return None


def main():
    """Demo of Google Forms functionality"""
    print("🤖 Google Forms Tool Demo")
    print("=" * 50)
    
    try:
        # Initialize the tool
        forms_tool = GoogleFormsTool()
        print("✅ Google Forms tool initialized successfully!")
        
        # List existing forms
        print("\n📋 Listing your Google Forms:")
        forms = forms_tool.list_forms(max_results=5)
        
        if forms:
            for i, form in enumerate(forms, 1):
                print(f"{i}. {form['name']} (ID: {form['id']})")
                print(f"   Created: {form.get('createdTime', 'Unknown')}")
                print(f"   Modified: {form.get('modifiedTime', 'Unknown')}")
                print()
        else:
            print("No forms found. Let's create one!")
        
        # Create a sample form
        print("🆕 Creating a sample form...")
        form_id = forms_tool.create_form(
            title="Sample Survey Form",
            description="This is a sample form created by the Google Forms Tool"
        )
        
        if form_id:
            print(f"✅ Form created successfully! ID: {form_id}")
            
            # Add questions
            print("📝 Adding questions to the form...")
            
            forms_tool.add_text_question(
                form_id, 
                "What is your name?",
                required=True
            )
            
            forms_tool.add_multiple_choice_question(
                form_id,
                "How did you hear about us?",
                ["Social Media", "Friend", "Advertisement", "Other"]
            )
            
            forms_tool.add_text_question(
                form_id,
                "Any additional comments?"
            )
            
            print("✅ Questions added successfully!")
            print(f"🌐 View your form: https://docs.google.com/forms/d/{form_id}/edit")
            
        else:
            print("❌ Failed to create form")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        print("💡 Make sure you have the required Google APIs enabled:")
        print("   - Google Forms API")
        print("   - Google Drive API")


if __name__ == "__main__":
    main()

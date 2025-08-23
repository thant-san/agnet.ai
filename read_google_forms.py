#!/usr/bin/env python3
"""
Simple Google Forms Reader
Reads and extracts data from Google Forms
"""

import os
import csv
from typing import Dict, List, Optional
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from config import get_google_credentials_path, get_token_path


class GoogleFormsReader:
    """
    Simple tool for reading Google Forms and extracting responses
    """
    
    def __init__(self):
        """Initialize the Google Forms reader"""
        self.credentials_path = get_google_credentials_path()
        self.token_path = get_token_path()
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
    
    def find_forms(self) -> List[Dict]:
        """
        Find all Google Forms accessible to the user
        
        Returns:
            List of form information
        """
        try:
            query = "mimeType='application/vnd.google-apps.form'"
            results = self.drive_service.files().list(
                q=query,
                pageSize=50,
                fields="files(id,name,createdTime,modifiedTime)"
            ).execute()
            
            return results.get('files', [])
            
        except Exception as e:
            print(f"Error finding forms: {e}")
            return []
    
    def get_form_details(self, form_id: str) -> Optional[Dict]:
        """
        Get detailed information about a form
        
        Args:
            form_id: The ID of the form
            
        Returns:
            Form details or None if error
        """
        try:
            return self.forms_service.forms().get(formId=form_id).execute()
        except Exception as e:
            print(f"Error getting form details: {e}")
            return None
    
    def get_form_responses(self, form_id: str) -> List[Dict]:
        """
        Get all responses from a form
        
        Args:
            form_id: The ID of the form
            
        Returns:
            List of form responses
        """
        try:
            responses = self.forms_service.forms().responses().list(
                formId=form_id,
                pageSize=1000  # Get maximum responses
            ).execute()
            
            return responses.get('responses', [])
            
        except Exception as e:
            print(f"Error getting responses: {e}")
            return []
    
    def extract_form_data(self, form_id: str) -> Dict:
        """
        Extract complete form data including structure and responses
        
        Args:
            form_id: The ID of the form
            
        Returns:
            Dictionary containing form structure and responses
        """
        # Get form structure
        form = self.get_form_details(form_id)
        if not form:
            return {}
        
        # Get responses
        responses = self.get_form_responses(form_id)
        
        # Extract questions
        questions = []
        for item in form.get('items', []):
            if 'questionItem' in item:
                question_info = {
                    'id': item.get('itemId', ''),
                    'title': item.get('title', ''),
                    'type': 'unknown'
                }
                
                # Determine question type
                if 'textQuestion' in item['questionItem']['question']:
                    question_info['type'] = 'text'
                elif 'choiceQuestion' in item['questionItem']['question']:
                    question_info['type'] = 'choice'
                    choices = item['questionItem']['question']['choiceQuestion'].get('options', [])
                    question_info['choices'] = [choice['value'] for choice in choices]
                
                questions.append(question_info)
        
        return {
            'form_info': {
                'id': form_id,
                'title': form.get('info', {}).get('title', ''),
                'description': form.get('info', {}).get('description', ''),
                'created_time': form.get('info', {}).get('createdTime', ''),
                'modified_time': form.get('info', {}).get('modifiedTime', '')
            },
            'questions': questions,
            'responses': responses,
            'total_responses': len(responses)
        }
    
    def save_to_csv(self, form_data: Dict, filename: str = None) -> str:
        """
        Save form data to CSV file
        
        Args:
            form_data: Form data from extract_form_data()
            filename: Output filename (optional)
            
        Returns:
            Path to the saved CSV file
        """
        if not filename:
            form_title = form_data['form_info']['title'].replace(' ', '_')
            filename = f"{form_title}_responses.csv"
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                # Write header
                fieldnames = ['Timestamp']
                for question in form_data['questions']:
                    fieldnames.append(question['title'])
                
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                # Write responses
                for response in form_data['responses']:
                    row = {'Timestamp': response.get('lastSubmittedTime', '')}
                    
                    # Map responses to questions
                    for question in form_data['questions']:
                        question_id = question['id']
                        answer = response.get('answers', {}).get(question_id, {})
                        
                        if 'textAnswers' in answer:
                            row[question['title']] = answer['textAnswers']['answers'][0]['value']
                        elif 'choiceAnswers' in answer:
                            row[question['title']] = answer['choiceAnswers']['answers'][0]['value']
                        else:
                            row[question['title']] = ''
                    
                    writer.writerow(row)
            
            return filename
            
        except Exception as e:
            print(f"Error saving to CSV: {e}")
            return ""
    
    def print_form_summary(self, form_data: Dict):
        """
        Print a summary of the form data
        
        Args:
            form_data: Form data from extract_form_data()
        """
        print(f"\n📋 Form: {form_data['form_info']['title']}")
        print(f"📝 Description: {form_data['form_info']['description']}")
        print(f"📊 Total Responses: {form_data['total_responses']}")
        print(f"❓ Questions: {len(form_data['questions'])}")
        
        print("\n📝 Questions:")
        for i, question in enumerate(form_data['questions'], 1):
            print(f"  {i}. {question['title']} ({question['type']})")
            if question['type'] == 'choice' and 'choices' in question:
                for choice in question['choices']:
                    print(f"     • {choice}")
        
        if form_data['responses']:
            print(f"\n📊 Recent Responses:")
            for i, response in enumerate(form_data['responses'][:3], 1):  # Show first 3
                print(f"  Response {i}: {response.get('lastSubmittedTime', 'Unknown time')}")


def main():
    """Main function to demonstrate Google Forms reading"""
    print("📋 Google Forms Reader")
    print("=" * 50)
    
    try:
        # Initialize reader
        reader = GoogleFormsReader()
        print("✅ Google Forms reader initialized successfully!")
        
        # Find forms
        print("\n🔍 Finding your Google Forms...")
        forms = reader.find_forms()
        
        if not forms:
            print("❌ No Google Forms found!")
            print("💡 Make sure you have Google Forms and the required APIs are enabled")
            return
        
        print(f"✅ Found {len(forms)} Google Forms:")
        for i, form in enumerate(forms, 1):
            print(f"  {i}. {form['name']} (ID: {form['id']})")
        
        # Let user select a form
        if len(forms) == 1:
            selected_form = forms[0]
            print(f"\n📋 Using the only form found: {selected_form['name']}")
        else:
            try:
                choice = int(input(f"\nSelect a form (1-{len(forms)}): ")) - 1
                if 0 <= choice < len(forms):
                    selected_form = forms[choice]
                else:
                    print("Invalid choice, using first form")
                    selected_form = forms[0]
            except ValueError:
                print("Invalid input, using first form")
                selected_form = forms[0]
        
        # Extract form data
        print(f"\n📊 Extracting data from: {selected_form['name']}")
        form_data = reader.extract_form_data(selected_form['id'])
        
        if not form_data:
            print("❌ Failed to extract form data")
            return
        
        # Print summary
        reader.print_form_summary(form_data)
        
        # Save to CSV
        if form_data['responses']:
            print(f"\n💾 Saving responses to CSV...")
            csv_file = reader.save_to_csv(form_data)
            if csv_file:
                print(f"✅ Responses saved to: {csv_file}")
            else:
                print("❌ Failed to save CSV")
        else:
            print("\n📝 No responses found for this form yet")
        
        # Show form URL
        form_id = selected_form['id']
        print(f"\n🌐 View your form: https://docs.google.com/forms/d/{form_id}/edit")
        print(f"📊 View responses: https://docs.google.com/forms/d/{form_id}/viewanalytics")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Troubleshooting:")
        print("1. Make sure Google Forms API is enabled")
        print("2. Check your OAuth credentials")
        print("3. Ensure you have access to the forms")


if __name__ == "__main__":
    main()

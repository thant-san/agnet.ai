# agent/form_agent.py
from __future__ import annotations
from typing import Dict, Any, Optional, List
import json
import os
from datetime import datetime

from tools.form import FormGenerator, Form, FormField
from tools.gmail_tool import (
    get_gmail_service,
    get_sender_address,
    create_message,
    send_message,
    create_draft,
)
from tools.email_writer import parse_prompt_to_fields, draft_email


class FormAgent:
    """
    AI-powered form generation and email integration agent.
    Can generate forms from descriptions and send form data via email.
    """

    def __init__(
        self,
        client_secret_path: str = "C:\\Users\\HP\\ai_teacher_assistant\\email_agent_test\\google_crediential.json",
        token_path: str = "token.json",
    ):
        self.form_generator = FormGenerator()
        self.service = get_gmail_service(
            client_secret_path=client_secret_path, token_path=token_path
        )
        self.sender = get_sender_address(self.service)

    def generate_form(self, description: str) -> Dict[str, Any]:
        """
        Generate a form from natural language description
        
        Args:
            description: Natural language description of the form needed
            
        Returns:
            Dictionary with form data and status
        """
        try:
            form = self.form_generator.generate_form_from_description(description)
            
            return {
                "ok": True,
                "form": form,
                "title": form.title,
                "description": form.description,
                "fields": [asdict(field) for field in form.fields],
                "html": self.form_generator.generate_html_form(form),
                "created_at": form.created_at
            }
        except Exception as e:
            return {
                "ok": False,
                "error": f"Failed to generate form: {str(e)}"
            }

    def save_form(self, form: Form, filename: str) -> Dict[str, Any]:
        """
        Save a form to JSON file
        
        Args:
            form: Form object to save
            filename: Name of the file to save to
            
        Returns:
            Dictionary with save status and file path
        """
        try:
            filepath = self.form_generator.save_form_to_file(form, filename)
            return {
                "ok": True,
                "filepath": filepath,
                "message": f"Form saved successfully to {filepath}"
            }
        except Exception as e:
            return {
                "ok": False,
                "error": f"Failed to save form: {str(e)}"
            }

    def load_form(self, filename: str) -> Dict[str, Any]:
        """
        Load a form from JSON file
        
        Args:
            filename: Name of the file to load from
            
        Returns:
            Dictionary with form data and status
        """
        try:
            form = self.form_generator.load_form_from_file(filename)
            return {
                "ok": True,
                "form": form,
                "title": form.title,
                "description": form.description,
                "fields": [asdict(field) for field in form.fields],
                "html": self.form_generator.generate_html_form(form)
            }
        except Exception as e:
            return {
                "ok": False,
                "error": f"Failed to load form: {str(e)}"
            }

    def validate_form_submission(self, form: Form, submission_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate form submission data
        
        Args:
            form: Form object with field definitions
            submission_data: Dictionary of submitted form data
            
        Returns:
            Dictionary with validation results
        """
        validation_result = self.form_generator.validate_form_data(form, submission_data)
        
        return {
            "ok": validation_result["valid"],
            "valid": validation_result["valid"],
            "errors": validation_result["errors"],
            "data": validation_result["data"]
        }

    def send_form_data_via_email(
        self, 
        form: Form, 
        submission_data: Dict[str, Any], 
        recipient_email: str,
        recipient_name: str = "",
        action: str = "send"
    ) -> Dict[str, Any]:
        """
        Send form submission data via email
        
        Args:
            form: Form object
            submission_data: Validated form submission data
            recipient_email: Email address to send to
            recipient_name: Name of recipient
            action: 'send' or 'draft'
            
        Returns:
            Dictionary with email sending status
        """
        try:
            # Create email content from form data
            email_content = self._create_form_submission_email(form, submission_data)
            
            # Parse recipient info
            to_email = recipient_email.strip()
            if not to_email:
                return {"ok": False, "error": "No recipient email provided"}

            # Create email message
            subject = f"Form Submission: {form.title}"
            body_text = email_content["plain"]
            body_html = email_content["html"]

            msg = create_message(
                to=to_email,
                subject=subject,
                body_html=body_html,
                body_text=body_text,
                sender=self.sender,
            )

            # Send or create draft
            if action == "draft":
                res = create_draft(self.service, message=msg)
                return {
                    "ok": True,
                    "mode": "draft",
                    "draft_id": res.get("id"),
                    "to": to_email,
                    "subject": subject,
                    "preview": {"plain": body_text},
                }
            else:
                res = send_message(self.service, message=msg)
                return {
                    "ok": True,
                    "mode": "send",
                    "message_id": res.get("id"),
                    "to": to_email,
                    "subject": subject,
                    "preview": {"plain": body_text},
                }

        except Exception as e:
            return {
                "ok": False,
                "error": f"Failed to send form data via email: {str(e)}"
            }

    def _create_form_submission_email(self, form: Form, submission_data: Dict[str, Any]) -> Dict[str, str]:
        """
        Create email content from form submission data
        
        Args:
            form: Form object
            submission_data: Validated form submission data
            
        Returns:
            Dictionary with plain text and HTML email content
        """
        # Create plain text version
        plain_text = f"Form Submission: {form.title}\n"
        plain_text += f"Submitted: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        plain_text += f"Description: {form.description}\n\n"
        plain_text += "Form Data:\n"
        plain_text += "-" * 40 + "\n"
        
        for field in form.fields:
            value = submission_data.get(field.name, "Not provided")
            plain_text += f"{field.label}: {value}\n"
        
        # Create HTML version
        html_content = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f5f5f5; padding: 15px; border-radius: 5px; }}
                .form-data {{ margin-top: 20px; }}
                .field {{ margin-bottom: 10px; }}
                .label {{ font-weight: bold; color: #333; }}
                .value {{ margin-left: 10px; color: #666; }}
                .divider {{ border-top: 1px solid #ddd; margin: 20px 0; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h2>Form Submission: {form.title}</h2>
                <p><strong>Submitted:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p><strong>Description:</strong> {form.description}</p>
            </div>
            
            <div class="form-data">
                <h3>Form Data:</h3>
                <div class="divider"></div>
        """
        
        for field in form.fields:
            value = submission_data.get(field.name, "Not provided")
            html_content += f"""
                <div class="field">
                    <span class="label">{field.label}:</span>
                    <span class="value">{value}</span>
                </div>
            """
        
        html_content += """
            </div>
        </body>
        </html>
        """
        
        return {
            "plain": plain_text,
            "html": html_content
        }

    def process_form_request(self, prompt: str) -> Dict[str, Any]:
        """
        Process a form-related request from natural language prompt
        
        Args:
            prompt: Natural language prompt describing the form request
            
        Returns:
            Dictionary with processing results
        """
        try:
            # Check if this is a form generation request
            if any(keyword in prompt.lower() for keyword in ["form", "create form", "generate form", "build form"]):
                return self.generate_form(prompt)
            
            # Check if this is a form submission request
            elif any(keyword in prompt.lower() for keyword in ["submit form", "send form", "form data", "form submission"]):
                # This would need more complex parsing to extract form data
                return {
                    "ok": False,
                    "error": "Form submission requests need more specific format. Please provide form data separately."
                }
            
            else:
                return {
                    "ok": False,
                    "error": "Unrecognized form request. Please specify if you want to generate a form or submit form data."
                }
                
        except Exception as e:
            return {
                "ok": False,
                "error": f"Failed to process form request: {str(e)}"
            }

    def run(self, prompt: str) -> Dict[str, Any]:
        """
        Main entry point for form agent operations
        
        Args:
            prompt: Natural language prompt describing the operation
            
        Returns:
            Dictionary with operation results
        """
        return self.process_form_request(prompt)


# Example usage and testing
def example_usage():
    """Example of how to use the FormAgent"""
    from config import setup_environment, validate_config
    
    # Set up environment
    setup_environment()
    validate_config()
    
    agent = FormAgent()
    
    print("🤖 Form Agent initialized successfully!")
    print(f"📧 Sender: {agent.sender}")
    
    # Example 1: Generate a form
    print("\n📝 Example 1: Generating a contact form")
    result = agent.generate_form("Create a contact form with name, email, phone, and message fields")
    
    if result["ok"]:
        print(f"✅ Form generated: {result['title']}")
        print(f"📋 Fields: {len(result['fields'])}")
        
        # Save the form
        form = result["form"]
        save_result = agent.save_form(form, "contact_form.json")
        if save_result["ok"]:
            print(f"💾 Form saved: {save_result['filepath']}")
        
        # Example 2: Load and validate form submission
        print("\n📝 Example 2: Loading and validating form submission")
        load_result = agent.load_form("contact_form.json")
        
        if load_result["ok"]:
            form = load_result["form"]
            
            # Simulate form submission
            submission_data = {
                "name": "John Doe",
                "email": "john@example.com",
                "phone": "123-456-7890",
                "message": "This is a test message"
            }
            
            validation_result = agent.validate_form_submission(form, submission_data)
            
            if validation_result["ok"]:
                print("✅ Form submission is valid")
                
                # Send form data via email
                print("\n📧 Sending form data via email...")
                email_result = agent.send_form_data_via_email(
                    form=form,
                    submission_data=validation_result["data"],
                    recipient_email="admin@example.com",
                    recipient_name="Admin",
                    action="send"
                )
                
                if email_result["ok"]:
                    print(f"✅ Form data sent successfully via {email_result['mode']}")
                    print(f"📧 To: {email_result['to']}")
                    print(f"📋 Subject: {email_result['subject']}")
                else:
                    print(f"❌ Email error: {email_result['error']}")
            else:
                print(f"❌ Validation errors: {validation_result['errors']}")
        else:
            print(f"❌ Load error: {load_result['error']}")
    else:
        print(f"❌ Generation error: {result['error']}")


if __name__ == "__main__":
    example_usage()

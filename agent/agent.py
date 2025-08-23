# agent/agent.py
from __future__ import annotations
from typing import Dict, Any, Optional, List
import json
import os
from datetime import datetime

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.form import FormGenerator, Form, FormField
from dataclasses import asdict


class Agent:
    """
    AI-powered form generation agent.
    Focuses solely on form creation, management, and validation.
    """

    def __init__(self):
        self.form_generator = FormGenerator()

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

    def list_forms(self, directory: str = ".") -> Dict[str, Any]:
        """
        List all form files in a directory
        
        Args:
            directory: Directory to search for form files
            
        Returns:
            Dictionary with list of form files
        """
        try:
            form_files = []
            for file in os.listdir(directory):
                if file.endswith('.json'):
                    filepath = os.path.join(directory, file)
                    try:
                        # Try to load the file to verify it's a valid form
                        with open(filepath, 'r') as f:
                            data = json.load(f)
                            if 'title' in data and 'fields' in data:
                                form_files.append({
                                    "filename": file,
                                    "title": data.get("title", "Unknown"),
                                    "description": data.get("description", ""),
                                    "fields_count": len(data.get("fields", [])),
                                    "created_at": data.get("created_at", ""),
                                    "filepath": filepath
                                })
                    except:
                        # Skip files that aren't valid JSON forms
                        continue
            
            return {
                "ok": True,
                "forms": form_files,
                "count": len(form_files)
            }
        except Exception as e:
            return {
                "ok": False,
                "error": f"Failed to list forms: {str(e)}"
            }

    def delete_form(self, filename: str) -> Dict[str, Any]:
        """
        Delete a form file
        
        Args:
            filename: Name of the file to delete
            
        Returns:
            Dictionary with delete status
        """
        try:
            filepath = os.path.join(os.getcwd(), filename)
            if os.path.exists(filepath):
                os.remove(filepath)
                return {
                    "ok": True,
                    "message": f"Form {filename} deleted successfully"
                }
            else:
                return {
                    "ok": False,
                    "error": f"Form file {filename} not found"
                }
        except Exception as e:
            return {
                "ok": False,
                "error": f"Failed to delete form: {str(e)}"
            }

    def get_form_preview(self, form: Form) -> Dict[str, Any]:
        """
        Get a preview of form structure and HTML
        
        Args:
            form: Form object
            
        Returns:
            Dictionary with form preview information
        """
        try:
            return {
                "ok": True,
                "title": form.title,
                "description": form.description,
                "fields_count": len(form.fields),
                "field_types": [field.type for field in form.fields],
                "required_fields": [field.name for field in form.fields if field.required],
                "html_preview": self.form_generator.generate_html_form(form),
                "created_at": form.created_at
            }
        except Exception as e:
            return {
                "ok": False,
                "error": f"Failed to get form preview: {str(e)}"
            }

    def process_request(self, prompt: str) -> Dict[str, Any]:
        """
        Process a form-related request from natural language prompt
        
        Args:
            prompt: Natural language prompt describing the form request
            
        Returns:
            Dictionary with processing results
        """
        try:
            prompt_lower = prompt.lower()
            
            # Check if this is a form generation request
            if any(keyword in prompt_lower for keyword in ["form", "create form", "generate form", "build form"]):
                return self.generate_form(prompt)
            
            # Check if this is a form listing request
            elif any(keyword in prompt_lower for keyword in ["list forms", "show forms", "forms list"]):
                return self.list_forms()
            
            # Check if this is a form loading request
            elif "load form" in prompt_lower or "open form" in prompt_lower:
                # Extract filename from prompt (simple extraction)
                words = prompt.split()
                for i, word in enumerate(words):
                    if word.lower() in ["form", "file"] and i + 1 < len(words):
                        filename = words[i + 1]
                        if not filename.endswith('.json'):
                            filename += '.json'
                        return self.load_form(filename)
                
                return {
                    "ok": False,
                    "error": "Please specify the form filename to load"
                }
            
            # Check if this is a form deletion request
            elif "delete form" in prompt_lower or "remove form" in prompt_lower:
                words = prompt.split()
                for i, word in enumerate(words):
                    if word.lower() in ["form", "file"] and i + 1 < len(words):
                        filename = words[i + 1]
                        if not filename.endswith('.json'):
                            filename += '.json'
                        return self.delete_form(filename)
                
                return {
                    "ok": False,
                    "error": "Please specify the form filename to delete"
                }
            
            else:
                return {
                    "ok": False,
                    "error": "Unrecognized form request. Please specify if you want to generate, list, load, or delete a form."
                }
                
        except Exception as e:
            return {
                "ok": False,
                "error": f"Failed to process form request: {str(e)}"
            }

    def run(self, prompt: str) -> Dict[str, Any]:
        """
        Main entry point for agent operations
        
        Args:
            prompt: Natural language prompt describing the operation
            
        Returns:
            Dictionary with operation results
        """
        return self.process_request(prompt)


# Example usage and testing
def example_usage():
    """Example of how to use the Agent"""
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from config import setup_environment, validate_config
    
    # Set up environment
    setup_environment()
    validate_config()
    
    agent = Agent()
    
    print("🤖 Form Agent initialized successfully!")
    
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
        
        # Get form preview
        preview_result = agent.get_form_preview(form)
        if preview_result["ok"]:
            print(f"👀 Form preview: {preview_result['fields_count']} fields, {len(preview_result['required_fields'])} required")
        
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
                print(f"📊 Validated data: {validation_result['data']}")
            else:
                print(f"❌ Validation errors: {validation_result['errors']}")
        else:
            print(f"❌ Load error: {load_result['error']}")
        
        # Example 3: List forms
        print("\n📝 Example 3: Listing forms")
        list_result = agent.list_forms()
        if list_result["ok"]:
            print(f"📁 Found {list_result['count']} forms:")
            for form_info in list_result["forms"]:
                print(f"  - {form_info['filename']}: {form_info['title']} ({form_info['fields_count']} fields)")
        else:
            print(f"❌ List error: {list_result['error']}")
    else:
        print(f"❌ Generation error: {result['error']}")


if __name__ == "__main__":
    example_usage()

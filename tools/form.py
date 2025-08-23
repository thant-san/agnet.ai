# tools/form.py
from __future__ import annotations
import json
import os
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime

from openai import OpenAI


@dataclass
class FormField:
    """Represents a form field with its properties"""
    name: str
    type: str  # text, email, number, select, textarea, checkbox, radio
    label: str
    required: bool = False
    placeholder: str = ""
    options: List[str] = None  # For select/radio fields
    validation: str = ""  # Validation rules
    default_value: str = ""


@dataclass
class Form:
    """Represents a complete form structure"""
    title: str
    description: str
    fields: List[FormField]
    created_at: str = ""
    updated_at: str = ""


class FormGenerator:
    """AI-powered form generator using OpenAI"""
    
    def __init__(self):
        self.client = self._make_client()
    
    def _make_client(self) -> OpenAI:
        """Initialize OpenAI client with environment variables"""
        api_key = os.getenv("OPENAI_API_KEY")
        assert api_key, "Set OPENAI_API_KEY in your environment."
        base = os.getenv("OPENAI_API_BASE")
        if base:
            return OpenAI(api_key=api_key, base_url=base)
        return OpenAI(api_key=api_key)
    
    def generate_form_from_description(self, description: str) -> Form:
        """
        Generate a form structure from a natural language description
        
        Args:
            description: Natural language description of the form needed
            
        Returns:
            Form object with fields and structure
        """
        system_prompt = """
        You are a form generation expert. Create a form structure based on the user's description.
        Return a JSON object with the following structure:
        {
            "title": "Form Title",
            "description": "Form description",
            "fields": [
                {
                    "name": "field_name",
                    "type": "text|email|number|select|textarea|checkbox|radio",
                    "label": "Field Label",
                    "required": true/false,
                    "placeholder": "Placeholder text",
                    "options": ["option1", "option2"] // for select/radio fields
                }
            ]
        }
        
        Field types:
        - text: Single line text input
        - email: Email input with validation
        - number: Numeric input
        - select: Dropdown selection
        - textarea: Multi-line text input
        - checkbox: Boolean checkbox
        - radio: Radio button group
        
        Make field names lowercase with underscores, no spaces.
        """
        
        response = self.client.chat.completions.create(
            model=os.getenv("WRITER_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": description}
            ],
            response_format={"type": "json_object"},
            temperature=0.3
        )
        
        data = json.loads(response.choices[0].message.content)
        
        # Convert to Form object
        fields = []
        for field_data in data.get("fields", []):
            field = FormField(
                name=field_data.get("name", ""),
                type=field_data.get("type", "text"),
                label=field_data.get("label", ""),
                required=field_data.get("required", False),
                placeholder=field_data.get("placeholder", ""),
                options=field_data.get("options", []),
                validation=field_data.get("validation", ""),
                default_value=field_data.get("default_value", "")
            )
            fields.append(field)
        
        return Form(
            title=data.get("title", "Generated Form"),
            description=data.get("description", ""),
            fields=fields,
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat()
        )
    
    def validate_form_data(self, form: Form, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate form data against form structure
        
        Args:
            form: Form object with field definitions
            data: Dictionary of form data to validate
            
        Returns:
            Dictionary with validation results
        """
        errors = {}
        validated_data = {}
        
        for field in form.fields:
            value = data.get(field.name, "")
            
            # Check required fields
            if field.required and not value:
                errors[field.name] = f"{field.label} is required"
                continue
            
            # Type-specific validation
            if value:
                if field.type == "email":
                    if "@" not in value or "." not in value:
                        errors[field.name] = "Invalid email format"
                elif field.type == "number":
                    try:
                        validated_data[field.name] = float(value)
                    except ValueError:
                        errors[field.name] = "Must be a valid number"
                elif field.type == "select" and field.options:
                    if value not in field.options:
                        errors[field.name] = f"Must be one of: {', '.join(field.options)}"
                else:
                    validated_data[field.name] = value
            else:
                validated_data[field.name] = field.default_value
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "data": validated_data
        }
    
    def generate_html_form(self, form: Form, action: str = "", method: str = "POST") -> str:
        """
        Generate HTML form from Form object
        
        Args:
            form: Form object
            action: Form action URL
            method: HTTP method (GET/POST)
            
        Returns:
            HTML string of the form
        """
        html = f"""
        <form action="{action}" method="{method}" class="generated-form">
            <h2>{form.title}</h2>
            <p>{form.description}</p>
        """
        
        for field in form.fields:
            html += self._generate_field_html(field)
        
        html += """
            <button type="submit" class="submit-btn">Submit</button>
        </form>
        """
        
        return html
    
    def _generate_field_html(self, field: FormField) -> str:
        """Generate HTML for a single form field"""
        required_attr = "required" if field.required else ""
        placeholder_attr = f'placeholder="{field.placeholder}"' if field.placeholder else ""
        
        if field.type == "textarea":
            return f"""
            <div class="form-group">
                <label for="{field.name}">{field.label}</label>
                <textarea name="{field.name}" id="{field.name}" {required_attr} {placeholder_attr}></textarea>
            </div>
            """
        
        elif field.type == "select":
            options_html = ""
            for option in field.options or []:
                options_html += f'<option value="{option}">{option}</option>'
            
            return f"""
            <div class="form-group">
                <label for="{field.name}">{field.label}</label>
                <select name="{field.name}" id="{field.name}" {required_attr}>
                    <option value="">Select an option</option>
                    {options_html}
                </select>
            </div>
            """
        
        elif field.type == "checkbox":
            return f"""
            <div class="form-group">
                <label>
                    <input type="checkbox" name="{field.name}" id="{field.name}" {required_attr}>
                    {field.label}
                </label>
            </div>
            """
        
        elif field.type == "radio" and field.options:
            radio_html = ""
            for option in field.options:
                radio_html += f"""
                <label>
                    <input type="radio" name="{field.name}" value="{option}" {required_attr}>
                    {option}
                </label>
                """
            
            return f"""
            <div class="form-group">
                <label>{field.label}</label>
                <div class="radio-group">
                    {radio_html}
                </div>
            </div>
            """
        
        else:  # text, email, number
            input_type = field.type if field.type in ["email", "number"] else "text"
            return f"""
            <div class="form-group">
                <label for="{field.name}">{field.label}</label>
                <input type="{input_type}" name="{field.name}" id="{field.name}" {required_attr} {placeholder_attr}>
            </div>
            """
    
    def save_form_to_file(self, form: Form, filename: str) -> str:
        """
        Save form structure to JSON file
        
        Args:
            form: Form object to save
            filename: Name of the file to save to
            
        Returns:
            Path to saved file
        """
        form_dict = asdict(form)
        filepath = os.path.join(os.getcwd(), filename)
        
        with open(filepath, 'w') as f:
            json.dump(form_dict, f, indent=2)
        
        return filepath
    
    def load_form_from_file(self, filename: str) -> Form:
        """
        Load form structure from JSON file
        
        Args:
            filename: Name of the file to load from
            
        Returns:
            Form object
        """
        filepath = os.path.join(os.getcwd(), filename)
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        # Convert fields back to FormField objects
        fields = []
        for field_data in data.get("fields", []):
            field = FormField(**field_data)
            fields.append(field)
        
        return Form(
            title=data.get("title", ""),
            description=data.get("description", ""),
            fields=fields,
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", "")
        )


# Example usage and testing
def example_usage():
    """Example of how to use the FormGenerator"""
    generator = FormGenerator()
    
    # Generate a form from description
    description = "Create a contact form with name, email, phone, and message fields"
    form = generator.generate_form_from_description(description)
    
    print(f"Generated Form: {form.title}")
    print(f"Description: {form.description}")
    print(f"Fields: {len(form.fields)}")
    
    for field in form.fields:
        print(f"  - {field.name}: {field.type} ({'required' if field.required else 'optional'})")
    
    # Generate HTML
    html = generator.generate_html_form(form)
    print("\nGenerated HTML:")
    print(html)
    
    # Save form
    filepath = generator.save_form_to_file(form, "contact_form.json")
    print(f"\nForm saved to: {filepath}")


if __name__ == "__main__":
    example_usage()

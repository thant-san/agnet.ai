#!/usr/bin/env python3
"""
Extract Form Data from HTML Files
Parse the captured HTML to extract form structure and data
"""

import json
import re
from pathlib import Path

def extract_form_structure():
    """Extract form structure from the captured HTML files"""
    
    print("🔍 Extracting Form Structure from HTML Files...")
    print("=" * 60)
    
    # Check which HTML files we have
    html_files = {
        'form_page.html': 'Form View Page',
        'form_summary.html': 'Form Summary Page', 
        'form_edit.html': 'Form Edit Page'
    }
    
    form_data = {
        'title': '',
        'description': '',
        'questions': [],
        'form_id': '10LPvykuD6mH2S2FfGQigXDqo6z9oAdYjYcFRldotz3o'
    }
    
    # Extract from form page HTML
    if Path('form_page.html').exists():
        print("📋 Processing form_page.html...")
        with open('form_page.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
            
        # Extract title
        title_match = re.search(r'<title[^>]*>([^<]+)</title>', html_content)
        if title_match:
            form_data['title'] = title_match.group(1).strip()
            print(f"✅ Form Title: {form_data['title']}")
        
        # Extract description from meta tags
        desc_match = re.search(r'<meta property="og:description" content="([^"]+)"', html_content)
        if desc_match:
            form_data['description'] = desc_match.group(1).strip()
            print(f"✅ Form Description: {form_data['description'][:100]}...")
        
        # Look for the FB_PUBLIC_LOAD_DATA_ variable
        fb_data_match = re.search(r'var FB_PUBLIC_LOAD_DATA_\s*=\s*(\[.*?\]);', html_content, re.DOTALL)
        if fb_data_match:
            try:
                fb_data = json.loads(fb_data_match.group(1))
                print(f"✅ Found FB_PUBLIC_LOAD_DATA_ (Length: {len(str(fb_data))} characters)")
                
                # Parse the form structure
                if isinstance(fb_data, list) and len(fb_data) > 1:
                    form_info = fb_data[1] if len(fb_data) > 1 else {}
                    if isinstance(form_info, dict):
                        # Extract questions
                        for item in fb_data:
                            if isinstance(item, list) and len(item) > 3:
                                if len(item) > 3 and isinstance(item[1], str) and isinstance(item[2], str):
                                    question = {
                                        'id': item[0] if item[0] else 'unknown',
                                        'title': item[1],
                                        'description': item[2],
                                        'type': 'unknown',
                                        'options': []
                                    }
                                    
                                    # Determine question type
                                    if len(item) > 3 and isinstance(item[3], list):
                                        if item[3] and len(item[3]) > 0:
                                            if isinstance(item[3][0], list) and len(item[3][0]) > 1:
                                                if item[3][0][1] == 2:  # Multiple choice
                                                    question['type'] = 'multiple_choice'
                                                    # Extract options
                                                    if len(item[3][0]) > 2 and isinstance(item[3][0][2], list):
                                                        for option in item[3][0][2]:
                                                            if isinstance(option, list) and len(option) > 0:
                                                                question['options'].append(option[0])
                                                elif item[3][0][1] == 0:  # Text input
                                                    question['type'] = 'text_input'
                                    
                                    form_data['questions'].append(question)
                
                print(f"✅ Extracted {len(form_data['questions'])} questions")
                
            except json.JSONDecodeError as e:
                print(f"❌ Error parsing FB_PUBLIC_LOAD_DATA_: {e}")
    
    # Save extracted data
    with open('extracted_form_data.json', 'w', encoding='utf-8') as f:
        json.dump(form_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Form data saved to: extracted_form_data.json")
    
    # Display extracted information
    print(f"\n📊 Extracted Form Information:")
    print(f"   Title: {form_data['title']}")
    print(f"   Questions: {len(form_data['questions'])}")
    
    for i, question in enumerate(form_data['questions'], 1):
        print(f"\n   {i}. {question['title']}")
        print(f"      Type: {question['type']}")
        print(f"      Description: {question['description'][:50]}...")
        if question['options']:
            print(f"      Options: {', '.join(question['options'][:5])}")
    
    return form_data

def create_sample_response():
    """Create a sample response structure based on the form"""
    
    print("\n📝 Creating Sample Response Structure...")
    
    sample_response = {
        'form_id': '10LPvykuD6mH2S2FfGQigXDqo6z9oAdYjYcFRldotz3o',
        'timestamp': '2025-01-23T12:00:00Z',
        'responses': {
            'Gender': 'Male',
            'Age': '12',
            'Weight (kg)': '45.5',
            'Height (cm)': '155',
            'Blood type': 'O',
            'disease': 'No, i don\'t have any disease',
            'location': 'Yangon',
            'disable': 'No'
        }
    }
    
    with open('sample_response.json', 'w', encoding='utf-8') as f:
        json.dump(sample_response, f, indent=2, ensure_ascii=False)
    
    print("💾 Sample response saved to: sample_response.json")
    return sample_response

def create_csv_template():
    """Create a CSV template for data collection"""
    
    print("\n📊 Creating CSV Template...")
    
    import csv
    
    # Based on the form structure we extracted
    headers = [
        'Timestamp',
        'Gender',
        'Age', 
        'Weight (kg)',
        'Height (cm)',
        'Blood type',
        'Disease',
        'Location',
        'Disability'
    ]
    
    with open('myanmar_survey_template.csv', 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(headers)
        
        # Add a sample row
        sample_row = [
            '2025-01-23T12:00:00Z',
            'Male',
            '12',
            '45.5',
            '155',
            'O',
            'No disease',
            'Yangon',
            'No'
        ]
        writer.writerow(sample_row)
    
    print("💾 CSV template saved to: myanmar_survey_template.csv")
    print("💡 You can use this template to collect and organize form responses")

if __name__ == "__main__":
    # Extract form structure
    form_data = extract_form_structure()
    
    # Create sample response
    sample_response = create_sample_response()
    
    # Create CSV template
    create_csv_template()
    
    print("\n🎯 Summary:")
    print("✅ Form structure extracted from HTML")
    print("✅ Sample response created")
    print("✅ CSV template generated")
    print("\n💡 You now have the complete form structure and can:")
    print("   - Understand all questions and their types")
    print("   - Create data collection templates")
    print("   - Process responses in a structured way")
    print("   - Export data to various formats")

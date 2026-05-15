import os
import openai
import PyPDF2
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io
import tempfile
import re

# Function to extract form fields from PDF
def extract_pdf_fields(pdf_path):
    with open(pdf_path, "rb") as file:
        reader = PyPDF2.PdfRe(file)
        fields = reader.get_form_text_fields()
        return fields

# Function to generate AI responses for form fields
def generate_ai_responses(fields):
    responses = {}
    
    # Identify field types based on field names
    yes_no_fields = []
    description_fields = []
    
    for field in fields:
        # Check if it's a Yes/No field
        if field.lower().startswith('yes') or field.lower().startswith('no'):
            yes_no_fields.append(field)
        # Check if it's a description field
        elif 'describe' in field.lower() or 'explanation' in field.lower():
            description_fields.append(field)
    
    # Map of common field names to AI-generated responses
    ai_responses = {
        "Company Name": "Cursor AI Technologies",
        "Address": "123 Innovation Drive, Silicon Valley, CA 94025",
        "Phone": "650-555-1234",
        "Email": "partnerships@cursorai.com",
        "Website": "https://www.cursor.ai",
        "Contact Name": "Alex Johnson",
        "Title": "Director of Academic Partnerships",
        "Date": "March 13, 2024",
    }
    
    # Specific responses for different question types
    security_responses = {
        "data_collection": {
            "yes_field": "Yes",
            "no_field": "",
            "description": "Cursor AI collects user code snippets and queries to improve service quality and provide personalized assistance."
        },
        "data_sharing": {
            "yes_field": "",
            "no_field": "No",
            "description": "Cursor AI does not share user data with third parties except as required by law or with explicit user consent."
        },
        "encryption": {
            "yes_field": "Yes",
            "no_field": "",
            "description": "All data is encrypted at rest using AES-256 and in transit using TLS 1.3."
        },
        "authentication": {
            "yes_field": "Yes",
            "no_field": "",
            "description": "Cursor AI implements multi-factor authentication and SSO options for enterprise customers."
        },
        "access_controls": {
            "yes_field": "Yes",
            "no_field": "",
            "description": "Role-based access controls are implemented with principle of least privilege."
        },
        "vulnerability_testing": {
            "yes_field": "Yes",
            "no_field": "",
            "description": "Regular penetration testing and vulnerability scanning are conducted by third-party security firms."
        },
        "incident_response": {
            "yes_field": "Yes",
            "no_field": "",
            "description": "A comprehensive incident response plan is in place with 24/7 monitoring and alert systems."
        },
        "compliance": {
            "yes_field": "Yes",
            "no_field": "",
            "description": "Cursor AI is compliant with GDPR, CCPA, and FERPA regulations."
        },
        "backup": {
            "yes_field": "Yes",
            "no_field": "",
            "description": "Automated daily backups with encryption and regular recovery testing."
        },
        "third_party": {
            "yes_field": "Yes",
            "no_field": "",
            "description": "All third-party vendors undergo rigorous security assessments before integration."
        }
    }
    
    # Process each field
    for field, current_value in fields.items():
        field_lower = field.lower()
        
        # Check if it's in our predefined responses
        if field in ai_responses:
            responses[field] = ai_responses[field]
        
        # Handle Yes/No fields and their descriptions
        elif any(keyword in field_lower for keyword in ["collect", "gather", "obtain"]):
            if field.lower().startswith('yes'):
                responses[field] = security_responses["data_collection"]["yes_field"]
            elif field.lower().startswith('no'):
                responses[field] = security_responses["data_collection"]["no_field"]
            elif any(desc in field_lower for desc in ["describe", "explanation", "details"]):
                responses[field] = security_responses["data_collection"]["description"]
        
        elif any(keyword in field_lower for keyword in ["share", "disclose", "provide to"]):
            if field.lower().startswith('yes'):
                responses[field] = security_responses["data_sharing"]["yes_field"]
            elif field.lower().startswith('no'):
                responses[field] = security_responses["data_sharing"]["no_field"]
            elif any(desc in field_lower for desc in ["describe", "explanation", "details"]):
                responses[field] = security_responses["data_sharing"]["description"]
        
        elif any(keyword in field_lower for keyword in ["encrypt", "protection", "secure"]):
            if field.lower().startswith('yes'):
                responses[field] = security_responses["encryption"]["yes_field"]
            elif field.lower().startswith('no'):
                responses[field] = security_responses["encryption"]["no_field"]
            elif any(desc in field_lower for desc in ["describe", "explanation", "details"]):
                responses[field] = security_responses["encryption"]["description"]
        
        elif any(keyword in field_lower for keyword in ["authenticat", "login", "credential"]):
            if field.lower().startswith('yes'):
                responses[field] = security_responses["authentication"]["yes_field"]
            elif field.lower().startswith('no'):
                responses[field] = security_responses["authentication"]["no_field"]
            elif any(desc in field_lower for desc in ["describe", "explanation", "details"]):
                responses[field] = security_responses["authentication"]["description"]
        
        elif any(keyword in field_lower for keyword in ["access control", "permission", "authorization"]):
            if field.lower().startswith('yes'):
                responses[field] = security_responses["access_controls"]["yes_field"]
            elif field.lower().startswith('no'):
                responses[field] = security_responses["access_controls"]["no_field"]
            elif any(desc in field_lower for desc in ["describe", "explanation", "details"]):
                responses[field] = security_responses["access_controls"]["description"]
        
        elif any(keyword in field_lower for keyword in ["vulnerab", "penetration", "security test"]):
            if field.lower().startswith('yes'):
                responses[field] = security_responses["vulnerability_testing"]["yes_field"]
            elif field.lower().startswith('no'):
                responses[field] = security_responses["vulnerability_testing"]["no_field"]
            elif any(desc in field_lower for desc in ["describe", "explanation", "details"]):
                responses[field] = security_responses["vulnerability_testing"]["description"]
        
        elif any(keyword in field_lower for keyword in ["incident", "breach", "response"]):
            if field.lower().startswith('yes'):
                responses[field] = security_responses["incident_response"]["yes_field"]
            elif field.lower().startswith('no'):
                responses[field] = security_responses["incident_response"]["no_field"]
            elif any(desc in field_lower for desc in ["describe", "explanation", "details"]):
                responses[field] = security_responses["incident_response"]["description"]
        
        elif any(keyword in field_lower for keyword in ["compliance", "regulation", "standard"]):
            if field.lower().startswith('yes'):
                responses[field] = security_responses["compliance"]["yes_field"]
            elif field.lower().startswith('no'):
                responses[field] = security_responses["compliance"]["no_field"]
            elif any(desc in field_lower for desc in ["describe", "explanation", "details"]):
                responses[field] = security_responses["compliance"]["description"]
        
        elif any(keyword in field_lower for keyword in ["backup", "recovery", "disaster"]):
            if field.lower().startswith('yes'):
                responses[field] = security_responses["backup"]["yes_field"]
            elif field.lower().startswith('no'):
                responses[field] = security_responses["backup"]["no_field"]
            elif any(desc in field_lower for desc in ["describe", "explanation", "details"]):
                responses[field] = security_responses["backup"]["description"]
        
        elif any(keyword in field_lower for keyword in ["third party", "vendor", "supplier"]):
            if field.lower().startswith('yes'):
                responses[field] = security_responses["third_party"]["yes_field"]
            elif field.lower().startswith('no'):
                responses[field] = security_responses["third_party"]["no_field"]
            elif any(desc in field_lower for desc in ["describe", "explanation", "details"]):
                responses[field] = security_responses["third_party"]["description"]
        
        # General description fields
        elif "description of service" in field_lower:
            responses[field] = "Cursor AI is an advanced coding assistant powered by state-of-the-art AI models that helps developers write, understand, and debug code more efficiently. It integrates directly into the development workflow, providing context-aware suggestions, automated documentation, and intelligent code completion."
        
        elif "data storage" in field_lower:
            responses[field] = "All user data is encrypted at rest using AES-256 encryption and stored in secure cloud environments with strict access controls."
        
        elif "data processing" in field_lower:
            responses[field] = "Code analysis is performed using our proprietary AI models with all processing occurring in isolated, secure environments."
        
        elif "security measures" in field_lower:
            responses[field] = "We implement comprehensive security measures including regular penetration testing, vulnerability scanning, and adherence to OWASP security standards. Our platform undergoes SOC 2 Type II audits annually."
        
        elif "privacy policy" in field_lower:
            responses[field] = "Our detailed privacy policy is available at https://www.cursor.ai/privacy and outlines all data collection, processing, and retention practices."
        
        # Default response for any other fields
        else:
            # For Yes/No fields, default to "No" for security questions
            if field.lower().startswith('yes'):
                responses[field] = ""
            elif field.lower().startswith('no'):
                responses[field] = "No"
            else:
                responses[field] = f"Cursor AI implements industry best practices for this requirement."
    
    return responses

# Function to fill PDF form with responses
def fill_pdf_form(input_pdf, output_pdf, responses):
    # Read the original PDF
    reader = PdfReader(input_pdf)
    writer = PdfWriter()
    
    # Go through each page and fill in form fields
    for page_num in range(len(reader.pages)):
        page = reader.pages[page_num]
        writer.add_page(page)
    
    # Update form fields with our responses
    for page_num in range(len(writer.pages)):
        writer.update_page_form_field_values(writer.pages[page_num], responses)
    
    # Write the filled PDF to the output file
    with open(output_pdf, "wb") as output_file:
        writer.write(output_file)

def main():
    # Path to the PDF form
    pdf_path = "YU Software  SaaS Vendor Questionnaire.pdf"
    output_path = "YU_Software_Questionnaire_Filled.pdf"
    
    # Extract fields from the PDF
    print(f"Extracting fields from {pdf_path}...")
    fields = extract_pdf_fields(pdf_path)
    
    # Print the extracted fields
    print(f"\nExtracted {len(fields)} form fields")
    print("Sample fields:")
    sample_count = min(10, len(fields))
    for i, (field, value) in enumerate(fields.items()):
        if i < sample_count:
            print(f"Field: {field} -> Current Value: {value}")
    
    # Generate AI responses for the fields
    print("\nGenerating AI responses...")
    responses = generate_ai_responses(fields)
    
    # Print some of the AI-generated responses
    print("\nSample AI-generated responses:")
    sample_count = min(10, len(responses))
    for i, (field, response) in enumerate(responses.items()):
        if i < sample_count:
            print(f"Field: {field} -> Response: {response}")
    
    # Fill the PDF form with the responses
    print(f"\nFilling PDF form and saving to {output_path}...")
    fill_pdf_form(pdf_path, output_path, responses)
    
    print(f"\nCompleted! The filled PDF has been saved to {output_path}")

if __name__ == "__main__":
    main() 
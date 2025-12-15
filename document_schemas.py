"""
Document Schemas for Structured Extraction
Each document type has a defined schema with field names, types, and validation rules.
"""

# ---------------------------------------------
#  DOCUMENT SCHEMAS
# ---------------------------------------------

DOCUMENT_SCHEMAS = {
    "aadhaar_front": {
        "fields": {
            "name": {"type": "string", "required": True},
            "aadhaar_number": {"type": "string", "required": True, "pattern": r"^\d{4}\s?\d{4}\s?\d{4}$"},
            "dob": {"type": "date", "required": True, "format": "DD/MM/YYYY"},
            "gender": {"type": "enum", "required": True, "values": ["Male", "Female", "Transgender"]},
            "address": {"type": "string", "required": True},
            "father_name": {"type": "string", "required": False},
            "mobile": {"type": "string", "required": False, "pattern": r"^\d{10}$"},
        },
        "description": "Aadhaar Card - Government ID"
    },
    "aadhar_back":{
        "fields":{
            "address":{"type":"string","required":True}
        },
        "description": "Aadhaar Card - Government ID"
    },
    "pan": {
        "fields": {
            "name": {"type": "string", "required": True},
            "pan_number": {"type": "string", "required": True, "pattern": r"^[A-Z]{5}\d{4}[A-Z]$"},
            "father_name": {"type": "string", "required": True},
            "dob": {"type": "date", "required": True, "format": "DD/MM/YYYY"},
        },
        "description": "PAN Card - Permanent Account Number"
    },
    
    "passport_front": {
        "fields": {
            "name": {"type": "string", "required": True},
            "passport_number": {"type": "string", "required": True, "pattern": r"^[A-Z]\d{7}$"},
            "dob": {"type": "date", "required": True, "format": "DD/MM/YYYY"},
            "gender": {"type": "enum", "required": True, "values": ["M", "F"]},
            "nationality": {"type": "string", "required": True},
            "place_of_birth": {"type": "string", "required": True},
            "date_of_issue": {"type": "date", "required": True, "format": "DD/MM/YYYY"},
            "date_of_expiry": {"type": "date", "required": True, "format": "DD/MM/YYYY"},
            "place_of_issue": {"type": "string", "required": False},
        },
        "description": "Passport"
    },
     "passport_back":{
        "fields":{
            "address":{"type":"string","required":True}
        },
        "description": "Passport Back"
    }
   
}


def get_schema(doc_type):
    """Get schema for a document type"""
    if doc_type in DOCUMENT_SCHEMAS:
        return DOCUMENT_SCHEMAS[doc_type]
    
    # Return a default schema for unknown types
    return {
        "fields": {},
        "description": "Unknown Document Type"
    }


def get_all_document_types():
    """Get list of all supported document types"""
    return list(DOCUMENT_SCHEMAS.keys())


def get_schema_prompt(doc_type):
    """Generate extraction prompt based on schema"""
    schema = get_schema(doc_type)
    
    # Check if schema has no fields (unknown type)
    if not schema.get("fields"):
        return """
Extract all visible text and key information from this document.
Return JSON with any fields you can identify.
"""
    
    # Build JSON structure from schema
    json_structure = {}
    for field_name, field_info in schema["fields"].items():
        if field_info["type"] == "array":
            json_structure[field_name] = [_build_item_structure(field_info.get("item_schema", {}))]
        elif field_info["type"] == "object":
            json_structure[field_name] = _build_item_structure(field_info.get("fields", {}))
        else:
            json_structure[field_name] = ""
    
    import json as json_lib
    json_example = json_lib.dumps(json_structure, indent=2)
    
    prompt = f"""
Extract information from this {schema['description']} document.

Return ONLY valid JSON in this exact structure:

{json_example}

Rules:
- Extract all visible fields accurately
- Use empty string "" for missing text fields
- Use null for missing numeric fields
- Maintain exact field names
- Ensure valid JSON format
"""
    return prompt


def _build_item_structure(fields_dict):
    """Helper to build nested structure"""
    result = {}
    for field_name, field_info in fields_dict.items():
        if field_info["type"] == "object":
            result[field_name] = _build_item_structure(field_info.get("fields", {}))
        elif field_info["type"] == "array":
            result[field_name] = []
        else:
            result[field_name] = ""
    return result

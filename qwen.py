"""
Schema-Based Document Extraction System
Uses predefined schemas for each document type to ensure structured extraction
"""

import os
import json
import base64
import requests
from pdf2image import convert_from_path
from document_schemas import get_schema, get_schema_prompt, get_all_document_types

# ---------------------------------------------
#  CONFIG
# ---------------------------------------------

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY") or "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"
QWEN_VL_MODEL = "openai/gpt-4.1"

TEMP_DIR = "temp_pages"
os.makedirs(TEMP_DIR, exist_ok=True)

# ---------------------------------------------
#  HELPER — Call OpenRouter Vision Model
# ---------------------------------------------

def call_openrouter_vision(prompt, image_path, max_tokens=1500):
    """Call OpenRouter API with vision model"""
    try:
        with open(image_path, "rb") as f:
            b64_img = base64.b64encode(f.read()).decode()

        payload = {
            "model": QWEN_VL_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_img}"}}
                    ]
                }
            ],
            "max_tokens": max_tokens,
            "temperature": 0.0
        }

        resp = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            json=payload,
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json"
            },
            timeout=60
        )
        
        result = resp.json()

        if "error" in result:
            return {"error": result["error"].get("message", "Unknown error")}

        content = result["choices"][0]["message"]["content"]
        return content

    except Exception as e:
        return {"error": str(e)}

# ---------------------------------------------
#  STEP 0 — Load File (PDF → Image)
# ---------------------------------------------

def load_document(path):
    """Convert PDF to images or return image path"""
    ext = path.lower().split(".")[-1]

    if ext == "pdf":
        pages = convert_from_path(path, dpi=200)
        imgs = []
        for i, page in enumerate(pages):
            out = f"{TEMP_DIR}/page_{i+1}.png"
            page.save(out, "PNG")
            imgs.append(out)
        return imgs

    return [path]

# ---------------------------------------------
#  STEP 1 — Classification
# ---------------------------------------------

def classify_document(image_path):
    """Classify document into predefined categories"""
    doc_types = get_all_document_types()
    
    prompt = f"""
Classify this document into EXACTLY ONE category from this list:

{json.dumps(doc_types, indent=2)}

Analyze the document carefully and return ONLY the category name (lowercase, no extra text).

Examples:
- If it's an Aadhaar card, return: aadhaar
- If it's a PAN card, return: pan
- If it's a bank statement, return: bank_statement
- If unsure, return: others
"""
    
    result = call_openrouter_vision(prompt, image_path, max_tokens=50)
    
    if isinstance(result, dict) and "error" in result:
        return classify_fallback(image_path)
    
    # Clean up response
    doc_type = result.strip().lower()
    
    # Validate against known types
    if doc_type in doc_types:
        return doc_type
    
    # Fallback
    return classify_fallback(image_path)

def classify_fallback(image_path):
    """Fallback classification based on filename"""
    filename = os.path.basename(image_path).lower()
    
    mappings = {
        "aadhaar": ["aadhaar", "aadhar"],
        "pan": ["pan"],
        "passport": ["passport"],
        "voter_id": ["voter"],
        "bank_statement": ["bank", "statement"],
        "salary_slip": ["salary", "payslip"],
        "form_16": ["form16", "form_16"],
        "balance_sheet": ["balance"],
        "profit_and_loss": ["profit", "p&l", "pnl"],
        "property_document": ["property", "deed"],
        "rent_agreement": ["rent", "lease"],
        "electricity_bill": ["electricity", "electric"],
        "gst_return": ["gst"]
    }
    
    for doc_type, keywords in mappings.items():
        if any(kw in filename for kw in keywords):
            return doc_type
    
    return "others"

# ---------------------------------------------
#  STEP 2 — Schema-Based Extraction
# ---------------------------------------------

def extract_with_schema(image_path, doc_type):
    """Extract data using document-specific schema from a single page"""
    
    # Get schema-based prompt
    prompt = get_schema_prompt(doc_type)
    
    # Call vision model
    result = call_openrouter_vision(prompt, image_path, max_tokens=2000)
    
    if isinstance(result, dict) and "error" in result:
        return {
            "success": False,
            "error": result["error"],
            "extracted_data": None
        }
    
    # Try to parse JSON from response
    try:
        # Clean response - remove markdown code blocks if present
        cleaned = result.strip()
        if cleaned.startswith("```"):
            # Remove ```json or ``` markers
            lines = cleaned.split("\n")
            cleaned = "\n".join(lines[1:-1]) if len(lines) > 2 else cleaned
        
        extracted_data = json.loads(cleaned)
        
        return {
            "success": True,
            "extracted_data": extracted_data,
            "raw_response": result
        }
        
    except json.JSONDecodeError as e:
        # If JSON parsing fails, return raw text
        return {
            "success": False,
            "error": f"JSON parsing failed: {str(e)}",
            "extracted_data": None,
            "raw_response": result
        }

def extract_multipage(image_paths, doc_type):
    """Extract data from all pages and merge results"""
    
    print(f"  Processing {len(image_paths)} page(s)...")
    
    all_page_results = []
    
    for i, image_path in enumerate(image_paths, 1):
        print(f"    - Page {i}/{len(image_paths)}...", end=" ")
        result = extract_with_schema(image_path, doc_type)
        
        if result["success"]:
            print("✓")
            all_page_results.append({
                "page_number": i,
                "data": result["extracted_data"],
                "raw_response": result.get("raw_response", "")
            })
        else:
            print(f"✗ ({result.get('error', 'Unknown error')})")
            all_page_results.append({
                "page_number": i,
                "error": result.get("error", "Unknown error"),
                "raw_response": result.get("raw_response", "")
            })
    
    # Merge results intelligently based on document type
    merged_data = merge_page_data(all_page_results, doc_type)
    
    return {
        "success": len([r for r in all_page_results if "data" in r]) > 0,
        "extracted_data": merged_data,
        "page_results": all_page_results,
        "total_pages": len(image_paths)
    }

def merge_page_data(page_results, doc_type):
    """Merge data from multiple pages intelligently"""
    
    # Filter successful extractions
    successful_pages = [r for r in page_results if "data" in r]
    
    if not successful_pages:
        return None
    
    # For documents with transactions/arrays (bank statements), combine arrays
    if doc_type == "bank_statement":
        return merge_bank_statement(successful_pages)
    
    # For single-page documents (IDs, certificates), use first page or most complete
    if doc_type in ["aadhaar", "pan", "passport", "voter_id", "electricity_bill"]:
        return get_most_complete_data(successful_pages)
    
    # For multi-section documents (property, rent agreement), merge all fields
    if doc_type in ["property_document", "rent_agreement", "salary_slip", "form_16"]:
        return merge_all_fields(successful_pages)
    
    # Default: use most complete page
    return get_most_complete_data(successful_pages)

def merge_bank_statement(page_results):
    """Merge bank statement pages - combine transactions"""
    merged = page_results[0]["data"].copy()
    
    # Combine transactions from all pages
    all_transactions = []
    for page in page_results:
        if "transactions" in page["data"] and page["data"]["transactions"]:
            all_transactions.extend(page["data"]["transactions"])
    
    merged["transactions"] = all_transactions
    
    # Use closing balance from last page
    if len(page_results) > 1 and "closing_balance" in page_results[-1]["data"]:
        merged["closing_balance"] = page_results[-1]["data"]["closing_balance"]
    
    return merged

def merge_all_fields(page_results):
    """Merge all fields from all pages, preferring non-empty values"""
    merged = {}
    
    for page in page_results:
        data = page["data"]
        for key, value in data.items():
            # If field is empty in merged, use this value
            if key not in merged or not merged[key]:
                merged[key] = value
            # If both have values and it's a dict/object, merge recursively
            elif isinstance(value, dict) and isinstance(merged[key], dict):
                for sub_key, sub_value in value.items():
                    if sub_key not in merged[key] or not merged[key][sub_key]:
                        merged[key][sub_key] = sub_value
    
    return merged

def get_most_complete_data(page_results):
    """Get the page with most non-empty fields"""
    
    def count_filled_fields(data):
        """Count non-empty fields recursively"""
        count = 0
        if isinstance(data, dict):
            for value in data.values():
                if isinstance(value, dict):
                    count += count_filled_fields(value)
                elif isinstance(value, list):
                    count += len(value) if value else 0
                elif value:
                    count += 1
        return count
    
    # Find page with most filled fields
    best_page = max(page_results, key=lambda p: count_filled_fields(p["data"]))
    return best_page["data"]

# ---------------------------------------------
#  STEP 3 — Validation
# ---------------------------------------------

def validate_extraction(extracted_data, doc_type):
    """Validate extracted data against schema"""
    schema = get_schema(doc_type)
    validation_results = {
        "is_valid": True,
        "missing_required_fields": [],
        "invalid_fields": [],
        "warnings": []
    }
    
    if not extracted_data:
        validation_results["is_valid"] = False
        validation_results["warnings"].append("No data extracted")
        return validation_results
    
    # Check required fields
    for field_name, field_info in schema["fields"].items():
        if field_info.get("required", False):
            if field_name not in extracted_data or not extracted_data[field_name]:
                validation_results["missing_required_fields"].append(field_name)
                validation_results["is_valid"] = False
    
    return validation_results

# ---------------------------------------------
#  MAIN PIPELINE
# ---------------------------------------------

def process_document(path, output_path=None):
    """
    Main pipeline: Load → Classify → Extract → Validate
    """
    print(f"\n{'='*60}")
    print(f"Processing: {os.path.basename(path)}")
    print(f"{'='*60}\n")
    
    # Step 1: Load document
    print("Step 1: Loading document...")
    images = load_document(path)
    print(f"✓ Loaded {len(images)} page(s)")
    
    # Step 2: Classify
    print("\nStep 2: Classifying document...")
    doc_type = classify_document(images[0])
    print(f"✓ Detected type: {doc_type}")
    
    # Step 3: Extract with schema from all pages
    print(f"\nStep 3: Extracting data using {doc_type} schema...")
    extraction_result = extract_multipage(images, doc_type)
    
    if extraction_result["success"]:
        print("✓ Extraction successful")
    else:
        print(f"✗ Extraction failed")
    
    # Step 4: Validate
    print("\nStep 4: Validating extracted data...")
    validation = validate_extraction(extraction_result.get("extracted_data"), doc_type)
    
    if validation["is_valid"]:
        print("✓ Validation passed")
    else:
        print("✗ Validation failed:")
        if validation["missing_required_fields"]:
            print(f"  Missing required fields: {', '.join(validation['missing_required_fields'])}")
    
    # Compile final result
    final_result = {
        "document_path": path,
        "document_type": doc_type,
        "total_pages": extraction_result.get("total_pages", 1),
        "schema": get_schema(doc_type),
        "extraction": {
            "success": extraction_result["success"],
            "extracted_data": extraction_result.get("extracted_data"),
            "page_results": extraction_result.get("page_results", [])
        },
        "validation": validation,
        "timestamp": __import__("datetime").datetime.now().isoformat()
    }
    
    # Save output
    if output_path:
        with open(output_path, "w") as f:
            json.dump(final_result, f, indent=2)
        print(f"\n✓ Results saved to: {output_path}")
    
    return final_result

# ---------------------------------------------
#  CLI Interface
# ---------------------------------------------

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python schema_based_extractor.py <document_path> [output_path]")
        print("\nExample:")
        print("  python schema_based_extractor.py ../aadharco.pdf output.json")
        sys.exit(1)
    
    doc_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else "extraction_output.json"
    
    if not os.path.exists(doc_path):
        print(f"Error: File not found: {doc_path}")
        sys.exit(1)
    
    result = process_document(doc_path, output_path)
    
    # Print summary
    print(f"\n{'='*60}")
    print("EXTRACTION SUMMARY")
    print(f"{'='*60}")
    print(f"Document Type: {result['document_type']}")
    print(f"Total Pages: {result.get('total_pages', 1)}")
    print(f"Extraction Status: {'✓ Success' if result['extraction']['success'] else '✗ Failed'}")
    print(f"Validation Status: {'✓ Valid' if result['validation']['is_valid'] else '✗ Invalid'}")
    
    # Show per-page status
    if result.get('total_pages', 1) > 1:
        page_results = result['extraction'].get('page_results', [])
        successful_pages = len([p for p in page_results if "data" in p])
        print(f"Pages Processed: {successful_pages}/{result.get('total_pages', 1)}")
    
    if result['extraction']['success'] and result['extraction']['extracted_data']:
        print(f"\nExtracted Fields:")
        for key, value in result['extraction']['extracted_data'].items():
            if isinstance(value, (dict, list)):
                if isinstance(value, list):
                    print(f"  {key}: [{len(value)} items]")
                else:
                    print(f"  {key}: [object]")
            else:
                print(f"  {key}: {value}")

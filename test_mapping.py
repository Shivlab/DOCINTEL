"""
Test the folder to schema mapping
"""

from dataset_generator.scanner import FolderScanner
from document_schemas import get_schema, get_schema_prompt, DOCUMENT_SCHEMAS

print("Testing Folder → Schema Mapping\n")
print("="*60)

# Test the scanner mapping
scanner = FolderScanner([])
print("\n1. Scanner Folder Mappings:")
for folder, doc_type in scanner.FOLDER_TO_DOCTYPE.items():
    print(f"   {folder:25} → {doc_type}")

print("\n2. Available Schemas:")
for schema_key in DOCUMENT_SCHEMAS.keys():
    print(f"   {schema_key}")

print("\n3. Testing Each Mapping:")
for folder, doc_type in scanner.FOLDER_TO_DOCTYPE.items():
    print(f"\n   Folder: {folder}")
    print(f"   Maps to: {doc_type}")
    
    # Check if schema exists
    if doc_type in DOCUMENT_SCHEMAS:
        schema = get_schema(doc_type)
        print(f"   ✓ Schema found: {schema['description']}")
        print(f"   ✓ Fields: {list(schema['fields'].keys())}")
        
        # Test prompt generation
        try:
            prompt = get_schema_prompt(doc_type)
            print(f"   ✓ Prompt generated successfully")
        except Exception as e:
            print(f"   ✗ Prompt generation failed: {e}")
    else:
        print(f"   ✗ Schema NOT FOUND for '{doc_type}'")

print("\n" + "="*60)
print("\nConclusion:")
print("If all mappings show '✓ Schema found', the mapping is correct.")
print("If any show '✗ Schema NOT FOUND', there's a mismatch.\n")

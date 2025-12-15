"""
Test script to verify document schemas are working correctly
"""

from document_schemas import get_schema, get_schema_prompt, get_all_document_types

print("Testing Document Schemas\n")
print("="*60)

# Test 1: Get all document types
print("\n1. Available document types:")
doc_types = get_all_document_types()
for dt in doc_types:
    print(f"   - {dt}")

# Test 2: Test each schema
print("\n2. Testing schema retrieval:")
test_types = ["aadhaar_front", "aadhar_back", "pan", "passport_front", "passport_back"]

for doc_type in test_types:
    print(f"\n   Testing: {doc_type}")
    try:
        schema = get_schema(doc_type)
        print(f"   ✓ Schema found: {schema['description']}")
        print(f"   ✓ Fields: {', '.join(schema['fields'].keys())}")
        
        # Test prompt generation
        prompt = get_schema_prompt(doc_type)
        print(f"   ✓ Prompt generated ({len(prompt)} chars)")
    except Exception as e:
        print(f"   ✗ Error: {e}")

# Test 3: Test unknown type
print("\n3. Testing unknown document type:")
try:
    schema = get_schema("unknown_type")
    print(f"   ✓ Fallback schema: {schema['description']}")
    prompt = get_schema_prompt("unknown_type")
    print(f"   ✓ Fallback prompt generated ({len(prompt)} chars)")
except Exception as e:
    print(f"   ✗ Error: {e}")

print("\n" + "="*60)
print("Schema tests complete!\n")

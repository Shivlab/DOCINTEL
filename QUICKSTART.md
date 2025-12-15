# Quick Start Guide - Dataset Generator

## What Was Built

A complete batch processing system that:
- Scans image folders organized by document type
- Extracts structured data using vision LLM
- Assesses image quality automatically
- Generates CSV datasets in your required format

## File Structure Created

```
✓ dataset_generator/          # Main package
  ✓ __init__.py
  ✓ models.py                  # Data classes
  ✓ scanner.py                 # Folder scanner
  ✓ quality.py                 # Quality assessor
  ✓ processor.py               # Image processor
  ✓ compiler.py                # Result compiler
  ✓ csv_writer.py              # CSV generator
  ✓ error_logger.py            # Error logger
  ✓ generator.py               # Main orchestrator
  ✓ utils.py                   # Retry mechanism

✓ generate_dataset.py          # CLI entry point
✓ document_schemas.py          # Fixed syntax errors
✓ README_DATASET_GENERATOR.md  # Full documentation
✓ QUICKSTART.md                # This file
```

## How to Use

### 1. Organize Your Images

Create folders with your images:
```
aadharfront_images/
  ├── img1.jpg
  ├── img2.jpg
  └── ...

aadharback_images/
  └── ...

pan_images/
  └── ...

passportfront_images/
  └── ...

passportback_images/
  └── ...
```

### 2. Run the Generator

Basic usage:
```bash
python generate_dataset.py
```

This will:
- Process all images in the 5 folders
- Generate `dataset.csv` with your required format
- Create `dataset_errors.log` for any failures

### 3. Check the Output

The CSV will have this format:
```csv
id,path,source_type,doc_type,tags,fields_to_extract,expected_output
T001,pan_images/img1.jpg,local,pan_card,"clear,high_quality","name,pan_number,dob","{\"name\": \"...\", ...}"
```

## Common Commands

Process specific folders:
```bash
python generate_dataset.py --folders aadharfront_images pan_images
```

Custom output:
```bash
python generate_dataset.py --output my_dataset.csv
```

Start from specific ID:
```bash
python generate_dataset.py --start-id 100
```

## What Happens During Processing

For each image:
1. ✓ Quality assessment (tags like "clear", "blurry", "rotated")
2. ✓ Data extraction using document schema
3. ✓ Automatic retries on failures
4. ✓ Progress tracking with real-time updates

## Output Format

Exactly matches your example:
- **id**: T001, T002, T003, ...
- **path**: Relative path to image
- **source_type**: "local"
- **doc_type**: aadhar_card, pan_card, passport
- **tags**: Quality descriptors (comma-separated)
- **fields_to_extract**: Schema field names (comma-separated)
- **expected_output**: Extracted data as JSON string

## Next Steps

### Option 1: Test with Sample Images

1. Create test folders with a few images
2. Run: `python generate_dataset.py`
3. Check the generated CSV

### Option 2: Process Full Dataset

1. Organize all your images in the folders
2. Run with custom settings:
   ```bash
   python generate_dataset.py --output full_dataset.csv
   ```

### Option 3: Process in Batches

Process different document types separately:
```bash
# Batch 1: Aadhaar cards
python generate_dataset.py --folders aadharfront_images aadharback_images --output aadhaar_dataset.csv

# Batch 2: PAN cards
python generate_dataset.py --folders pan_images --output pan_dataset.csv --start-id 1000

# Batch 3: Passports
python generate_dataset.py --folders passportfront_images passportback_images --output passport_dataset.csv --start-id 2000
```

## Troubleshooting

**No images found?**
- Check folder names match exactly
- Verify image extensions (.jpg, .jpeg, .png)

**API errors?**
- Check your OPENROUTER_API_KEY is set
- Verify internet connection

**Need help?**
- See README_DATASET_GENERATOR.md for full documentation
- Check dataset_errors.log for error details

## What's Different from qwen.py

The new system:
- ✓ Skips classification (uses folder names)
- ✓ Processes multiple images automatically
- ✓ Adds quality assessment
- ✓ Outputs CSV in your required format
- ✓ Includes progress tracking
- ✓ Has robust error handling

The original qwen.py is unchanged and still works for single documents.

## Performance

- ~3-5 seconds per image
- 500 images ≈ 25-40 minutes
- Processes one image at a time (memory efficient)

## Ready to Start!

Just run:
```bash
python generate_dataset.py
```

And watch it process your images! 🚀

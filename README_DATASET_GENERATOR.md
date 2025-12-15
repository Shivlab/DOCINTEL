# Dataset Generator

A batch processing system for generating structured CSV datasets from document images with automatic quality assessment and schema-based extraction.

## Features

- **Batch Processing**: Process multiple images from organized folders automatically
- **Quality Assessment**: Automatic image quality tagging (clear, blurry, rotated, etc.)
- **Schema-Based Extraction**: Extract structured data using predefined document schemas
- **CSV Output**: Generate standardized CSV datasets for ML training/evaluation
- **Error Handling**: Robust retry mechanism with detailed error logging
- **Progress Tracking**: Real-time progress updates during processing

## Installation

### Prerequisites

- Python 3.7+
- Required packages:
  ```bash
  pip install pandas requests pdf2image pillow
  ```

### Environment Setup

Set your OpenRouter API key:
```bash
export OPENROUTER_API_KEY="your-api-key-here"
```

Or the key will be read from `qwen.py` if already configured.

## Project Structure

```
project/
├── generate_dataset.py          # CLI entry point
├── qwen.py                       # Existing extraction system
├── document_schemas.py           # Document schemas
├── dataset_generator/            # Dataset generator package
│   ├── __init__.py
│   ├── models.py                 # Data models
│   ├── scanner.py                # Folder scanner
│   ├── quality.py                # Quality assessor
│   ├── processor.py              # Image processor
│   ├── compiler.py               # Result compiler
│   ├── csv_writer.py             # CSV generator
│   ├── error_logger.py           # Error logger
│   ├── generator.py              # Main orchestrator
│   └── utils.py                  # Utilities
└── [folder]_images/              # Image folders
    ├── aadharfront_images/
    ├── aadharback_images/
    ├── pan_images/
    ├── passportfront_images/
    └── passportback_images/
```

## Usage

### Basic Usage

Generate dataset with default settings:
```bash
python generate_dataset.py
```

This will:
- Process all images in the 5 default folders
- Generate `dataset.csv` with extracted data
- Create `dataset_errors.log` for any failures

### Custom Output Path

```bash
python generate_dataset.py --output my_dataset.csv
```

### Process Specific Folders

```bash
python generate_dataset.py --folders aadharfront_images pan_images
```

### Custom Starting ID

```bash
python generate_dataset.py --start-id 1000
```

This will generate IDs starting from T1000, T1001, etc.

### Full Customization

```bash
python generate_dataset.py \
    --output custom_dataset.csv \
    --folders pan_images \
    --start-id 500 \
    --error-log custom_errors.log \
    --max-retries 3 \
    --retry-delay 3.0
```

### Command-Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--output` | Output CSV file path | `dataset.csv` |
| `--folders` | Folders to process (space-separated) | All 5 folders |
| `--start-id` | Starting ID number | `1` |
| `--error-log` | Error log file path | `dataset_errors.log` |
| `--max-retries` | Maximum API retries | `2` |
| `--retry-delay` | Base retry delay in seconds | `2.0` |

## Folder Organization

Organize your images in folders by document type:

```
aadharfront_images/
├── image001.jpg
├── image002.png
└── ...

aadharback_images/
├── image001.jpg
└── ...

pan_images/
├── image001.jpg
└── ...

passportfront_images/
├── image001.jpg
└── ...

passportback_images/
├── image001.jpg
└── ...
```

**Supported formats**: `.jpg`, `.jpeg`, `.png`

## Output Format

### CSV Structure

The generated CSV contains the following columns:

| Column | Description | Example |
|--------|-------------|---------|
| `id` | Unique identifier | `T001` |
| `path` | Relative path to image | `pan_images/image001.jpg` |
| `source_type` | Source type (always "local") | `local` |
| `doc_type` | Document type | `pan_card` |
| `tags` | Quality tags (comma-separated) | `clear,high_quality` |
| `fields_to_extract` | Extracted field names | `name,pan_number,dob` |
| `expected_output` | Extracted data as JSON | `{"name": "...", ...}` |

### Example CSV Output

```csv
id,path,source_type,doc_type,tags,fields_to_extract,expected_output
T001,pan_images/img1.jpg,local,pan_card,"clear,high_quality","name,pan_number,father_name,dob","{""name"": ""John Doe"", ""pan_number"": ""ABCDE1234F"", ""father_name"": ""Richard Doe"", ""dob"": ""01/01/1990""}"
T002,aadharfront_images/img2.jpg,local,aadhar_card,"blurry,low_quality","name,aadhaar_number,dob,gender,address","{""name"": ""Jane Smith"", ""aadhaar_number"": ""1234 5678 9012"", ...}"
```

## Document Types and Schemas

### Supported Document Types

1. **Aadhaar Front** (`aadhaar_front`)
   - Fields: name, aadhaar_number, dob, gender, address, father_name, mobile

2. **Aadhaar Back** (`aadhar_back`)
   - Fields: address

3. **PAN Card** (`pan`)
   - Fields: name, pan_number, father_name, dob

4. **Passport Front** (`passport_front`)
   - Fields: name, passport_number, dob, gender, nationality, place_of_birth, date_of_issue, date_of_expiry, place_of_issue

5. **Passport Back** (`passport_back`)
   - Fields: address

### Folder to Document Type Mapping

| Folder Name | Document Type | CSV Display |
|-------------|---------------|-------------|
| `aadharfront_images` | `aadhaar_front` | `aadhar_card` |
| `aadharback_images` | `aadhar_back` | `aadhar_card` |
| `pan_images` | `pan` | `pan_card` |
| `passportfront_images` | `passport_front` | `passport` |
| `passportback_images` | `passport_back` | `passport` |

## Quality Tags

The system automatically assesses image quality and assigns tags:

### Positive Tags
- `clear` - Image is clear and readable
- `high_quality` - High resolution and quality
- `well_lit` - Good lighting conditions
- `straight` - Document is properly aligned

### Negative Tags
- `blurry` - Image is out of focus
- `rotated` - Document is rotated
- `low_quality` - Low resolution or quality
- `bad_lighting` - Poor lighting (too dark/bright)
- `dark` - Image is too dark
- `overexposed` - Image is too bright

### Challenge Tags
- `challenging` - Difficult to process
- `partially_visible` - Parts of document are cut off
- `occluded` - Parts of document are blocked
- `damaged` - Document appears damaged

## Error Handling

### Retry Mechanism

The system automatically retries failed API calls with exponential backoff:
- First retry: 2 seconds delay
- Second retry: 4 seconds delay
- After max retries: Log error and continue

### Error Log

Failed images are logged to `dataset_errors.log` (or custom path) in JSON format:

```json
[
  {
    "timestamp": "2025-12-15T10:30:45",
    "image_path": "pan_images/image001.jpg",
    "doc_type": "pan",
    "error_type": "APIError",
    "error_message": "Request timeout after 60s",
    "retry_count": 2
  }
]
```

### Error Types

- `APIError` - API call failed
- `ParsingError` - JSON parsing failed
- `ExtractionError` - Data extraction failed
- `ProcessingError` - Unexpected processing error

## Performance

### Expected Performance

- **Processing time per image**: ~3-5 seconds (API call + processing)
- **Total time for 500 images**: ~25-40 minutes
- **Memory usage**: < 500MB (processes one image at a time)

### Optimization Tips

1. **Reduce API calls**: Process only necessary folders
2. **Batch processing**: Process during off-peak hours
3. **Network**: Ensure stable internet connection
4. **Rate limiting**: Adjust retry delays if hitting rate limits

## Security Considerations

### Data Privacy

⚠️ **Important**: Extracted data may contain Personally Identifiable Information (PII):
- Names
- ID numbers (Aadhaar, PAN, Passport)
- Addresses
- Dates of birth

**Recommendations**:
- Store generated datasets securely
- Limit access to authorized personnel only
- Consider anonymizing/redacting sensitive fields
- Comply with data protection regulations (GDPR, etc.)

### API Key Protection

- Never commit API keys to version control
- Use environment variables for API keys
- Rotate API keys regularly
- Monitor API usage for anomalies

## Troubleshooting

### No images found

**Problem**: "No images found in specified folders"

**Solutions**:
- Check folder names match exactly (case-sensitive)
- Verify folders contain image files (.jpg, .jpeg, .png)
- Check file permissions

### API errors

**Problem**: Frequent API errors or timeouts

**Solutions**:
- Check API key is valid
- Verify internet connection
- Increase retry delay: `--retry-delay 5.0`
- Check OpenRouter service status

### Low extraction quality

**Problem**: Many fields are empty or incorrect

**Solutions**:
- Check image quality (resolution, clarity)
- Verify document type matches folder
- Review error log for patterns
- Consider preprocessing images (rotation, enhancement)

### Permission errors

**Problem**: Cannot write output files

**Solutions**:
- Check write permissions for output directory
- Verify disk space is available
- Use absolute paths for output files

## Examples

### Example 1: Process only PAN cards

```bash
python generate_dataset.py \
    --folders pan_images \
    --output pan_dataset.csv \
    --error-log pan_errors.log
```

### Example 2: Continue from previous dataset

If you already have T001-T500, start from T501:

```bash
python generate_dataset.py \
    --start-id 501 \
    --output dataset_continued.csv
```

### Example 3: High-reliability processing

Use more retries for critical datasets:

```bash
python generate_dataset.py \
    --max-retries 5 \
    --retry-delay 3.0 \
    --output critical_dataset.csv
```

## Integration with Existing Code

The dataset generator integrates seamlessly with the existing `qwen.py` extraction system:

- Reuses `call_openrouter_vision()` for API calls
- Reuses `extract_with_schema()` for data extraction
- Reuses document schemas from `document_schemas.py`

No modifications to existing code are required.

## Future Enhancements

Potential improvements for future versions:

1. **Parallel Processing**: Process multiple images concurrently
2. **Resume Capability**: Resume from last processed image
3. **Quality Filtering**: Exclude low-quality images automatically
4. **Data Augmentation**: Track images needing preprocessing
5. **Validation Reports**: Generate extraction accuracy statistics
6. **Web Interface**: Browser-based dataset generation UI

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review error logs for details
3. Verify configuration and folder structure
4. Check API key and service status

## License

This tool is part of the document extraction system and follows the same license terms.

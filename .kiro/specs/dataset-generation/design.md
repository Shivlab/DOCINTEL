# Design Document

## Overview

The dataset generation system will extend the existing `qwen.py` document extraction pipeline to support batch processing of pre-organized image folders. The system will create a new module that orchestrates the extraction process across multiple images, adds quality assessment capabilities, and outputs results in a CSV format suitable for machine learning datasets.

The design leverages the existing schema-based extraction infrastructure while adding new components for batch processing, quality tagging, and CSV generation.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Dataset Generator                         │
│                                                              │
│  ┌────────────────┐      ┌──────────────────┐              │
│  │ Folder Scanner │─────▶│ Image Processor  │              │
│  └────────────────┘      └──────────────────┘              │
│                                   │                          │
│                                   ▼                          │
│                          ┌──────────────────┐               │
│                          │ Quality Assessor │               │
│                          └──────────────────┘               │
│                                   │                          │
│                                   ▼                          │
│                          ┌──────────────────┐               │
│                          │ Schema Extractor │◀──────────┐   │
│                          │  (from qwen.py)  │           │   │
│                          └──────────────────┘           │   │
│                                   │                     │   │
│                                   ▼                     │   │
│                          ┌──────────────────┐          │   │
│                          │  Result Compiler │          │   │
│                          └──────────────────┘          │   │
│                                   │                     │   │
│                                   ▼                     │   │
│                          ┌──────────────────┐          │   │
│                          │   CSV Generator  │          │   │
│                          └──────────────────┘          │   │
└─────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
                          ┌──────────────────┐
                          │   dataset.csv    │
                          │   errors.log     │
                          └──────────────────┘
```

### Component Interaction Flow

1. **Folder Scanner** discovers all images in target folders
2. **Image Processor** iterates through images and coordinates extraction
3. **Quality Assessor** analyzes each image for quality characteristics
4. **Schema Extractor** (existing) extracts structured data using vision LLM
5. **Result Compiler** aggregates results from all components
6. **CSV Generator** formats and writes the final dataset file

## Components and Interfaces

### 1. Folder Scanner

**Purpose:** Discover and organize images from target folders

**Interface:**
```python
class FolderScanner:
    def __init__(self, base_folders: List[str]):
        """Initialize with list of folder names to scan"""
        
    def scan_folders(self) -> List[ImageInfo]:
        """
        Scan all folders and return list of images with metadata
        
        Returns:
            List of ImageInfo objects containing:
            - path: str (relative path to image)
            - folder: str (source folder name)
            - doc_type: str (mapped document type)
            - filename: str
        """
```

**Folder to Document Type Mapping:**
- `aadharfront_images` → `aadhaar_front`
- `aadharback_images` → `aadhar_back`
- `pan_images` → `pan`
- `passportfront_images` → `passport_front`
- `passportback_images` → `passport_back`

### 2. Quality Assessor

**Purpose:** Analyze image quality and generate descriptive tags

**Interface:**
```python
class QualityAssessor:
    def assess_quality(self, image_path: str) -> List[str]:
        """
        Analyze image and return quality tags
        
        Args:
            image_path: Path to image file
            
        Returns:
            List of quality tags (e.g., ["clear", "high_quality"] or 
            ["blurry", "rotated", "low_quality"])
        """
```

**Implementation Strategy:**
- Use the vision LLM with a specialized prompt for quality assessment
- Prompt will ask the model to evaluate: clarity, rotation, lighting, resolution, occlusion
- Parse response to extract relevant quality descriptors
- Cache results to avoid redundant API calls

**Quality Tag Categories:**
- **Positive:** clear, high_quality, well_lit, straight
- **Negative:** blurry, rotated, low_quality, bad_lighting, dark, overexposed
- **Challenges:** challenging, partially_visible, occluded, damaged

### 3. Image Processor

**Purpose:** Orchestrate the processing of individual images

**Interface:**
```python
class ImageProcessor:
    def __init__(self, quality_assessor: QualityAssessor):
        """Initialize with quality assessor"""
        
    def process_image(self, image_info: ImageInfo) -> ProcessingResult:
        """
        Process a single image through the pipeline
        
        Args:
            image_info: ImageInfo object with path and doc_type
            
        Returns:
            ProcessingResult containing:
            - success: bool
            - image_path: str
            - doc_type: str
            - quality_tags: List[str]
            - extracted_data: dict
            - fields_extracted: List[str]
            - error: Optional[str]
        """
```

**Processing Steps:**
1. Assess image quality (call QualityAssessor)
2. Extract data using existing `extract_with_schema()` from qwen.py
3. Compile results into ProcessingResult object
4. Handle errors and retries

### 4. Result Compiler

**Purpose:** Aggregate results and prepare for CSV output

**Interface:**
```python
class ResultCompiler:
    def __init__(self, starting_id: int = 1):
        """Initialize with starting ID number"""
        
    def compile_results(self, results: List[ProcessingResult]) -> pd.DataFrame:
        """
        Compile processing results into DataFrame
        
        Args:
            results: List of ProcessingResult objects
            
        Returns:
            pandas DataFrame with columns:
            - id: str (T001, T002, ...)
            - path: str
            - source_type: str (always "local")
            - doc_type: str
            - tags: str (comma-separated)
            - fields_to_extract: str (comma-separated)
            - expected_output: str (JSON string)
        """
```

### 5. CSV Generator

**Purpose:** Write compiled results to CSV file

**Interface:**
```python
class CSVGenerator:
    def generate_csv(self, df: pd.DataFrame, output_path: str) -> None:
        """
        Write DataFrame to CSV file
        
        Args:
            df: Compiled results DataFrame
            output_path: Path to output CSV file
        """
```

### 6. Dataset Generator (Main Orchestrator)

**Purpose:** Coordinate all components and manage the overall process

**Interface:**
```python
class DatasetGenerator:
    def __init__(self, config: DatasetConfig):
        """Initialize with configuration"""
        
    def generate_dataset(self) -> DatasetGenerationResult:
        """
        Execute the full dataset generation pipeline
        
        Returns:
            DatasetGenerationResult containing:
            - total_images: int
            - successful: int
            - failed: int
            - output_path: str
            - error_log_path: str
            - processing_time: float
        """
```

## Data Models

### ImageInfo
```python
@dataclass
class ImageInfo:
    path: str
    folder: str
    doc_type: str
    filename: str
```

### ProcessingResult
```python
@dataclass
class ProcessingResult:
    success: bool
    image_path: str
    doc_type: str
    quality_tags: List[str]
    extracted_data: Optional[dict]
    fields_extracted: List[str]
    error: Optional[str] = None
    raw_response: Optional[str] = None
```

### DatasetConfig
```python
@dataclass
class DatasetConfig:
    folders: List[str]  # Folders to process
    output_csv_path: str  # Output CSV path
    starting_id: int  # Starting ID number (default: 1)
    error_log_path: str  # Error log path
    max_retries: int  # Max API retries (default: 2)
    retry_delay: float  # Retry delay in seconds (default: 2.0)
```

### DatasetGenerationResult
```python
@dataclass
class DatasetGenerationResult:
    total_images: int
    successful: int
    failed: int
    output_path: str
    error_log_path: str
    processing_time: float
```

## Error Handling

### Error Categories

1. **File System Errors**
   - Image file not found or unreadable
   - Permission errors
   - Action: Log error, skip image, continue processing

2. **API Errors**
   - Network timeout
   - Rate limiting
   - Invalid response
   - Action: Retry with exponential backoff (max 2 retries), then log and continue

3. **Parsing Errors**
   - JSON parsing failure
   - Invalid data format
   - Action: Store raw response, flag as error, include in dataset with error indicator

4. **Configuration Errors**
   - Invalid folder paths
   - Invalid output path
   - Action: Fail fast with clear error message before processing

### Retry Strategy

```python
def retry_with_backoff(func, max_retries=2, base_delay=2.0):
    """
    Retry function with exponential backoff
    
    Delays: 2s, 4s
    """
    for attempt in range(max_retries + 1):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries:
                raise
            delay = base_delay * (2 ** attempt)
            time.sleep(delay)
```

### Error Logging

Errors will be logged to a separate file with the following format:
```json
{
  "timestamp": "2025-12-15T10:30:45",
  "image_path": "pan_images/image001.jpg",
  "doc_type": "pan",
  "error_type": "APIError",
  "error_message": "Request timeout after 60s",
  "retry_count": 2
}
```

## Testing Strategy

### Unit Tests

1. **FolderScanner Tests**
   - Test folder discovery with mock file system
   - Test document type mapping
   - Test handling of empty folders
   - Test handling of non-image files

2. **QualityAssessor Tests**
   - Test quality tag generation with mock API responses
   - Test handling of various quality scenarios
   - Test error handling

3. **ImageProcessor Tests**
   - Test successful processing flow
   - Test error handling and retries
   - Test result compilation

4. **ResultCompiler Tests**
   - Test ID generation (T001, T002, ...)
   - Test DataFrame structure
   - Test JSON serialization of extracted data
   - Test handling of missing fields

5. **CSVGenerator Tests**
   - Test CSV file creation
   - Test proper escaping of special characters
   - Test handling of large datasets

### Integration Tests

1. **End-to-End Test**
   - Create test folder structure with sample images
   - Run full pipeline
   - Verify CSV output format and content
   - Verify error log generation

2. **API Integration Test**
   - Test with real API calls (limited sample)
   - Verify response parsing
   - Test retry mechanism

### Test Data

Create a `test_images` folder with:
- 2-3 sample images per document type
- Images with various quality issues (blurry, rotated, etc.)
- Images with clear, high-quality content

## Performance Considerations

### Optimization Strategies

1. **API Call Efficiency**
   - Combine quality assessment and extraction in a single API call where possible
   - Use lower temperature (0.0) for consistent results
   - Optimize prompt length

2. **Batch Processing**
   - Process images sequentially to avoid rate limiting
   - Add configurable delay between API calls if needed
   - Consider parallel processing for non-API operations (file I/O)

3. **Memory Management**
   - Process images one at a time
   - Write results to CSV incrementally or in batches
   - Clear image data from memory after processing

4. **Progress Tracking**
   - Use tqdm or similar for progress bars
   - Update every N images to reduce I/O overhead
   - Provide ETA based on average processing time

### Expected Performance

- Processing time per image: ~3-5 seconds (API call + processing)
- Total time for 500 images: ~25-40 minutes
- Memory usage: < 500MB (processing one image at a time)

## Configuration

### Default Configuration

```python
DEFAULT_CONFIG = DatasetConfig(
    folders=[
        "aadharfront_images",
        "aadharback_images", 
        "pan_images",
        "passportfront_images",
        "passportback_images"
    ],
    output_csv_path="dataset.csv",
    starting_id=1,
    error_log_path="dataset_errors.log",
    max_retries=2,
    retry_delay=2.0
)
```

### CLI Interface

```bash
# Generate dataset with defaults
python generate_dataset.py

# Custom output path
python generate_dataset.py --output my_dataset.csv

# Process specific folders only
python generate_dataset.py --folders aadharfront_images pan_images

# Custom starting ID
python generate_dataset.py --start-id 1000

# Full customization
python generate_dataset.py \
    --output custom_dataset.csv \
    --folders pan_images \
    --start-id 500 \
    --error-log custom_errors.log
```

## Integration with Existing Code

### Reuse from qwen.py

The following functions will be reused without modification:
- `call_openrouter_vision()` - API communication
- `extract_with_schema()` - Core extraction logic
- `get_schema()` - Schema retrieval
- `get_schema_prompt()` - Prompt generation

### New Module Structure

```
project/
├── qwen.py (existing)
├── document_schemas.py (existing)
├── generate_dataset.py (new - main entry point)
├── dataset_generator/ (new package)
│   ├── __init__.py
│   ├── scanner.py (FolderScanner)
│   ├── quality.py (QualityAssessor)
│   ├── processor.py (ImageProcessor)
│   ├── compiler.py (ResultCompiler)
│   ├── csv_writer.py (CSVGenerator)
│   └── models.py (data classes)
└── tests/
    └── test_dataset_generator/
        ├── test_scanner.py
        ├── test_quality.py
        ├── test_processor.py
        ├── test_compiler.py
        └── test_integration.py
```

## Security Considerations

1. **API Key Protection**
   - Continue using environment variable for API key
   - Never log API key in error messages
   - Validate API key presence before processing

2. **File System Access**
   - Validate all file paths to prevent directory traversal
   - Check file permissions before reading
   - Sanitize filenames in output

3. **Data Privacy**
   - Extracted data may contain PII (names, IDs, addresses)
   - Add option to anonymize/redact sensitive fields
   - Warn users about data sensitivity in documentation

## Future Enhancements

1. **Parallel Processing**
   - Add option for concurrent API calls with rate limiting
   - Use asyncio for improved throughput

2. **Resume Capability**
   - Save progress periodically
   - Allow resuming from last processed image

3. **Quality Filtering**
   - Add option to exclude low-quality images from dataset
   - Generate separate CSV for filtered images

4. **Data Augmentation**
   - Track which images could benefit from preprocessing
   - Suggest image enhancement operations

5. **Validation Reports**
   - Generate summary statistics per document type
   - Identify common extraction failures
   - Suggest schema improvements

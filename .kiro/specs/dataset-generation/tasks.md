# Implementation Plan

- [x] 1. Create project structure and data models

  - Create `dataset_generator` package directory with `__init__.py`
  - Create `dataset_generator/models.py` with all data classes (ImageInfo, ProcessingResult, DatasetConfig, DatasetGenerationResult)
  - Add type hints and docstrings to all data classes
  - _Requirements: 1.1, 1.2, 7.1, 7.2, 7.3, 7.4, 7.5_

- [x] 2. Implement FolderScanner component

  - Create `dataset_generator/scanner.py` with FolderScanner class
  - Implement `__init__()` method to accept list of folder names
  - Implement `scan_folders()` method to discover all images in target folders
  - Add folder-to-document-type mapping logic (aadharfront_images → aadhaar_front, etc.)
  - Filter for valid image extensions (.jpg, .jpeg, .png)
  - Return list of ImageInfo objects with path, folder, doc_type, and filename
  - Write unit tests for FolderScanner in `tests/test_dataset_generator/test_scanner.py`
  - _Requirements: 1.1, 1.2, 1.3_

- [x] 3. Implement QualityAssessor component

  - Create `dataset_generator/quality.py` with QualityAssessor class
  - Implement `assess_quality()` method that calls vision LLM with quality assessment prompt
  - Create specialized prompt for quality evaluation (clarity, rotation, lighting, resolution)
  - Parse LLM response to extract quality tags
  - Return list of quality descriptors (e.g., ["clear", "high_quality"] or ["blurry", "rotated"])
  - Add error handling for API failures
  - Write unit tests for QualityAssessor in `tests/test_dataset_generator/test_quality.py`
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_

- [x] 4. Implement retry mechanism with exponential backoff

  - Create `dataset_generator/utils.py` with `retry_with_backoff()` function
  - Implement exponential backoff logic (delays: 2s, 4s)
  - Add configurable max_retries parameter
  - Handle exceptions and re-raise after max retries
  - Write unit tests for retry mechanism
  - _Requirements: 6.1_

- [x] 5. Implement ImageProcessor component

  - Create `dataset_generator/processor.py` with ImageProcessor class
  - Implement `__init__()` method accepting QualityAssessor instance
  - Implement `process_image()` method that orchestrates quality assessment and extraction
  - Integrate with existing `extract_with_schema()` from qwen.py
  - Wrap API calls with retry mechanism
  - Compile results into ProcessingResult object
  - Handle errors gracefully and populate error field in result
  - Write unit tests for ImageProcessor in `tests/test_dataset_generator/test_processor.py`
  - _Requirements: 1.4, 1.5, 3.1, 3.2, 3.3, 3.4, 3.5, 6.1, 6.2, 6.3, 6.4_

- [x] 6. Implement ResultCompiler component

  - Create `dataset_generator/compiler.py` with ResultCompiler class
  - Implement `__init__()` method with starting_id parameter
  - Implement `compile_results()` method that converts ProcessingResult list to pandas DataFrame
  - Generate unique IDs in format T001, T002, T003, etc.
  - Set source_type to "local" for all rows
  - Format quality tags as comma-separated string
  - Extract field names from schema and format as comma-separated string
  - Serialize extracted_data dict to JSON string for expected_output column
  - Handle missing or null extracted_data gracefully
  - Write unit tests for ResultCompiler in `tests/test_dataset_generator/test_compiler.py`
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8_

- [x] 7. Implement CSVGenerator component

  - Create `dataset_generator/csv_writer.py` with CSVGenerator class
  - Implement `generate_csv()` method that writes DataFrame to CSV file
  - Ensure proper escaping of special characters in CSV
  - Add error handling for file write operations
  - Write unit tests for CSVGenerator
  - _Requirements: 4.9_

- [x] 8. Implement error logging functionality

  - Create `dataset_generator/error_logger.py` with ErrorLogger class
  - Implement `log_error()` method that writes error details to JSON log file
  - Include timestamp, image_path, doc_type, error_type, error_message, retry_count
  - Implement `generate_error_summary()` method for final error report
  - Write unit tests for ErrorLogger
  - _Requirements: 6.5_

- [x] 9. Implement DatasetGenerator orchestrator

  - Create `dataset_generator/generator.py` with DatasetGenerator class
  - Implement `__init__()` method accepting DatasetConfig
  - Implement `generate_dataset()` method that coordinates all components
  - Initialize FolderScanner and scan for images
  - Initialize QualityAssessor, ImageProcessor, ResultCompiler, CSVGenerator, ErrorLogger
  - Iterate through images and process each one
  - Track processing time and statistics
  - Compile results and generate CSV
  - Generate error log
  - Return DatasetGenerationResult with summary statistics
  - Write integration tests in `tests/test_dataset_generator/test_integration.py`
  - _Requirements: 1.4, 1.5, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 6.5_

- [x] 10. Add progress tracking and reporting

  - Install tqdm library for progress bars
  - Add progress bar to image processing loop in DatasetGenerator
  - Display current folder being processed
  - Display success/failure indicators for each image
  - Display final summary with total, successful, and failed counts
  - Add processing time estimation
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6_

- [x] 11. Create CLI entry point

  - Create `generate_dataset.py` in project root
  - Implement argument parser with options: --output, --folders, --start-id, --error-log
  - Create default DatasetConfig
  - Override config with CLI arguments
  - Validate configuration before processing
  - Instantiate DatasetGenerator and call generate_dataset()
  - Display final summary and output paths
  - Add error handling for configuration errors
  - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

- [x] 12. Fix document_schemas.py syntax errors

  - Fix missing comma in aadhar_back schema definition
  - Fix missing comma in passport_back schema definition
  - Verify all schema definitions are valid Python dictionaries
  - Test schema retrieval functions
  - _Requirements: 3.1_

- [ ] 13. Create test data and run integration tests

  - Create `test_images` folder with sample images for each document type
  - Include images with various quality characteristics
  - Run full integration test with test images
  - Verify CSV output format and content
  - Verify error log generation
  - Validate extracted data against expected values
  - _Requirements: All_

- [x] 14. Add documentation and usage examples
  - Create README.md for dataset_generator package
  - Document CLI usage with examples
  - Document configuration options
  - Add code comments and docstrings
  - Create example output CSV showing expected format
  - Document error handling behavior
  - Add security notes about handling sensitive data
  - _Requirements: All_

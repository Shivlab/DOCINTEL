# Requirements Document

## Introduction

This feature will create a dataset generation system that processes document images from organized folders (aadharfront_images, aadharback_images, pan_images, passportfront_images, passportback_images) and generates a structured CSV dataset. The system will extract information from each image using a vision LLM, analyze image quality characteristics, and compile results into a standardized format suitable for training or evaluation purposes.

The system will skip the classification step since document types are already known from folder structure, and will focus on efficient batch processing with quality assessment and structured data extraction.

## Requirements

### Requirement 1: Batch Image Processing

**User Story:** As a data scientist, I want to process all images in specific folders automatically, so that I can generate a complete dataset without manual intervention.

#### Acceptance Criteria

1. WHEN the system is invoked THEN it SHALL identify all image files in the five target folders (aadharfront_images, aadharback_images, pan_images, passportfront_images, passportback_images)
2. WHEN processing images THEN the system SHALL map folder names to document types (aadharfront → aadhaar_front, aadharback → aadhar_back, pan → pan, passportfront → passport_front, passportback → passport_back)
3. WHEN an image is processed THEN the system SHALL skip the classification step and use the folder-based document type
4. WHEN processing multiple images THEN the system SHALL process them sequentially with progress tracking
5. WHEN an error occurs for a single image THEN the system SHALL log the error and continue processing remaining images

### Requirement 2: Image Quality Assessment

**User Story:** As a data scientist, I want the system to automatically assess and tag image quality characteristics, so that I can understand dataset quality distribution and filter images based on quality criteria.

#### Acceptance Criteria

1. WHEN an image is processed THEN the system SHALL analyze and generate quality tags (e.g., "blurry", "rotated", "low_quality", "clear", "high_quality", "bad_lighting", "challenging")
2. WHEN analyzing image quality THEN the system SHALL use the vision LLM to assess visual characteristics
3. WHEN generating tags THEN the system SHALL return a comma-separated list of applicable quality descriptors
4. WHEN an image has good quality THEN the system SHALL include positive tags like "clear" or "high_quality"
5. WHEN an image has issues THEN the system SHALL include descriptive tags like "blurry", "rotated", "bad_lighting", or "low_quality"

### Requirement 3: Schema-Based Field Extraction

**User Story:** As a data scientist, I want the system to extract all fields defined in the document schema, so that I have complete structured data for each document type.

#### Acceptance Criteria

1. WHEN extracting data THEN the system SHALL use the document-specific schema from document_schemas.py
2. WHEN processing an image THEN the system SHALL extract all fields defined in the schema for that document type
3. WHEN extraction is complete THEN the system SHALL return extracted data as a JSON object with field names matching the schema
4. WHEN a field cannot be extracted THEN the system SHALL include the field with an empty or null value
5. WHEN the schema defines required fields THEN the system SHALL attempt to extract those fields with priority

### Requirement 4: CSV Dataset Generation

**User Story:** As a data scientist, I want the system to generate a CSV file with all extracted data, so that I can easily import it into analysis tools or training pipelines.

#### Acceptance Criteria

1. WHEN all images are processed THEN the system SHALL generate a CSV file with columns: id, path, source_type, doc_type, tags, fields_to_extract, expected_output
2. WHEN generating the CSV THEN the system SHALL create unique IDs in format T001, T002, T003, etc.
3. WHEN writing the path column THEN the system SHALL use the relative path from the workspace root
4. WHEN writing source_type THEN the system SHALL always use "local"
5. WHEN writing doc_type THEN the system SHALL use the mapped document type (aadhar_card, pan_card, passport_front, passport_back)
6. WHEN writing tags THEN the system SHALL include the comma-separated quality tags
7. WHEN writing fields_to_extract THEN the system SHALL list the schema field names as a comma-separated string
8. WHEN writing expected_output THEN the system SHALL include the extracted data as a JSON string
9. WHEN the CSV is complete THEN the system SHALL save it to a configurable output path

### Requirement 5: Progress Tracking and Reporting

**User Story:** As a user, I want to see progress updates while the system processes images, so that I know the system is working and can estimate completion time.

#### Acceptance Criteria

1. WHEN processing starts THEN the system SHALL display the total number of images to process
2. WHEN processing each folder THEN the system SHALL display which folder is being processed
3. WHEN processing each image THEN the system SHALL display progress (e.g., "Processing 15/100...")
4. WHEN an image is successfully processed THEN the system SHALL display a success indicator
5. WHEN an image fails THEN the system SHALL display an error message with the image path
6. WHEN processing completes THEN the system SHALL display a summary with total processed, successful, and failed counts

### Requirement 6: Error Handling and Resilience

**User Story:** As a user, I want the system to handle errors gracefully, so that a single failed image doesn't stop the entire dataset generation process.

#### Acceptance Criteria

1. WHEN an API call fails THEN the system SHALL retry up to 2 times with exponential backoff
2. WHEN an image cannot be read THEN the system SHALL log the error and skip to the next image
3. WHEN JSON parsing fails THEN the system SHALL include the raw response in the dataset with an error flag
4. WHEN the vision model returns an error THEN the system SHALL record the error in the CSV with empty extracted_data
5. WHEN processing completes THEN the system SHALL generate a separate error log file with details of all failures

### Requirement 7: Configuration and Flexibility

**User Story:** As a user, I want to configure the dataset generation process, so that I can customize output paths, select specific folders, or adjust processing parameters.

#### Acceptance Criteria

1. WHEN invoking the system THEN the user SHALL be able to specify the output CSV path
2. WHEN invoking the system THEN the user SHALL be able to optionally specify which folders to process
3. WHEN invoking the system THEN the user SHALL be able to configure the starting ID number
4. WHEN configuration is provided THEN the system SHALL validate the configuration before processing
5. WHEN no configuration is provided THEN the system SHALL use sensible defaults (output: dataset.csv, all folders, starting ID: T001)

"""
Data Models for Dataset Generator

Contains all data classes used throughout the dataset generation pipeline.
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class ImageInfo:
    """
    Information about an image file to be processed.
    
    Attributes:
        path: Relative path to the image file
        folder: Source folder name
        doc_type: Mapped document type (e.g., 'aadhaar_front', 'pan')
        filename: Image filename
    """
    path: str
    folder: str
    doc_type: str
    filename: str


@dataclass
class ProcessingResult:
    """
    Result of processing a single image.
    
    Attributes:
        success: Whether processing was successful
        image_path: Path to the processed image
        doc_type: Document type
        quality_tags: List of quality descriptors
        extracted_data: Extracted field data as dictionary
        fields_extracted: List of field names that were extracted
        error: Error message if processing failed
        raw_response: Raw LLM response for debugging
    """
    success: bool
    image_path: str
    doc_type: str
    quality_tags: List[str]
    extracted_data: Optional[dict]
    fields_extracted: List[str]
    error: Optional[str] = None
    raw_response: Optional[str] = None


@dataclass
class DatasetConfig:
    """
    Configuration for dataset generation.
    
    Attributes:
        folders: List of folder names to process
        output_csv_path: Path for output CSV file
        starting_id: Starting ID number for dataset entries
        error_log_path: Path for error log file
        max_retries: Maximum number of API call retries
        retry_delay: Base delay in seconds for retry backoff
    """
    folders: List[str] = field(default_factory=lambda: [
        "aadharfront_images",
        "aadharback_images",
        "pan_images",
        "passportfront_images",
        "passportback_images"
    ])
    output_csv_path: str = "dataset.csv"
    starting_id: int = 1
    error_log_path: str = "dataset_errors.log"
    max_retries: int = 2
    retry_delay: float = 2.0


@dataclass
class DatasetGenerationResult:
    """
    Result of the complete dataset generation process.
    
    Attributes:
        total_images: Total number of images processed
        successful: Number of successfully processed images
        failed: Number of failed images
        output_path: Path to generated CSV file
        error_log_path: Path to error log file
        processing_time: Total processing time in seconds
    """
    total_images: int
    successful: int
    failed: int
    output_path: str
    error_log_path: str
    processing_time: float

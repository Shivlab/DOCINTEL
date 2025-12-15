"""
Image Processor Component

Orchestrates the processing of individual images.
"""

from typing import Callable
from .models import ImageInfo, ProcessingResult
from .quality import QualityAssessor
from .utils import retry_with_backoff


class ImageProcessor:
    """
    Processes individual images through quality assessment and extraction pipeline.
    """
    
    def __init__(
        self,
        quality_assessor: QualityAssessor,
        extract_func: Callable,
        max_retries: int = 2,
        retry_delay: float = 2.0
    ):
        """
        Initialize processor with dependencies.
        
        Args:
            quality_assessor: QualityAssessor instance
            extract_func: Function to extract data (e.g., extract_with_schema from qwen.py)
            max_retries: Maximum number of API retries
            retry_delay: Base delay for retry backoff
        """
        self.quality_assessor = quality_assessor
        self.extract_func = extract_func
        self.max_retries = max_retries
        self.retry_delay = retry_delay
    
    def process_image(self, image_info: ImageInfo) -> ProcessingResult:
        """
        Process a single image through the pipeline.
        
        Args:
            image_info: ImageInfo object with path and doc_type
            
        Returns:
            ProcessingResult containing extraction results and quality tags
        """
        image_path = image_info.path
        doc_type = image_info.doc_type
        
        # Debug: Print document type
        print(f"  Doc type for extraction: {doc_type}")
        
        # Step 1: Assess quality
        try:
            quality_tags = retry_with_backoff(
                lambda: self.quality_assessor.assess_quality(image_path),
                max_retries=self.max_retries,
                base_delay=self.retry_delay
            )
        except Exception as e:
            quality_tags = ["quality_assessment_failed"]
            print(f"  Quality assessment failed after retries: {str(e)}")
        
        # Step 2: Extract data
        try:
            extraction_result = retry_with_backoff(
                lambda: self.extract_func(image_path, doc_type),
                max_retries=self.max_retries,
                base_delay=self.retry_delay
            )
            
            # Check if extraction was successful
            if extraction_result.get("success", False):
                extracted_data = extraction_result.get("extracted_data")
                fields_extracted = list(extracted_data.keys()) if extracted_data else []
                
                return ProcessingResult(
                    success=True,
                    image_path=image_path,
                    doc_type=doc_type,
                    quality_tags=quality_tags,
                    extracted_data=extracted_data,
                    fields_extracted=fields_extracted,
                    raw_response=extraction_result.get("raw_response")
                )
            else:
                # Extraction failed
                error_msg = extraction_result.get("error", "Unknown extraction error")
                return ProcessingResult(
                    success=False,
                    image_path=image_path,
                    doc_type=doc_type,
                    quality_tags=quality_tags,
                    extracted_data=None,
                    fields_extracted=[],
                    error=error_msg,
                    raw_response=extraction_result.get("raw_response")
                )
        
        except Exception as e:
            # Extraction failed after retries
            return ProcessingResult(
                success=False,
                image_path=image_path,
                doc_type=doc_type,
                quality_tags=quality_tags,
                extracted_data=None,
                fields_extracted=[],
                error=f"Extraction failed after retries: {str(e)}"
            )

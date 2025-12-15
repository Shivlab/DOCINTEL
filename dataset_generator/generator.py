"""
Dataset Generator Orchestrator

Main component that coordinates all parts of the dataset generation pipeline.
"""

import time
from typing import Callable
from .models import DatasetConfig, DatasetGenerationResult, ProcessingResult
from .scanner import FolderScanner
from .quality import QualityAssessor
from .processor import ImageProcessor
from .compiler import ResultCompiler
from .csv_writer import CSVGenerator
from .error_logger import ErrorLogger


class DatasetGenerator:
    """
    Orchestrates the complete dataset generation pipeline.
    """
    
    def __init__(
        self,
        config: DatasetConfig,
        vision_api_func: Callable,
        extract_func: Callable
    ):
        """
        Initialize dataset generator with configuration and dependencies.
        
        Args:
            config: DatasetConfig with generation settings
            vision_api_func: Function to call vision API
            extract_func: Function to extract data from images
        """
        self.config = config
        self.vision_api_func = vision_api_func
        self.extract_func = extract_func
    
    def generate_dataset(self) -> DatasetGenerationResult:
        """
        Execute the full dataset generation pipeline.
        
        Returns:
            DatasetGenerationResult with summary statistics
        """
        start_time = time.time()
        
        print(f"\n{'='*60}")
        print("DATASET GENERATION")
        print(f"{'='*60}\n")
        
        # Step 1: Scan folders for images
        print("Step 1: Scanning folders for images...")
        scanner = FolderScanner(self.config.folders)
        images = scanner.scan_folders()
        
        if not images:
            print("✗ No images found in specified folders")
            return DatasetGenerationResult(
                total_images=0,
                successful=0,
                failed=0,
                output_path=self.config.output_csv_path,
                error_log_path=self.config.error_log_path,
                processing_time=time.time() - start_time
            )
        
        print(f"✓ Found {len(images)} images")
        
        # Display breakdown by folder
        folder_counts = {}
        for img in images:
            folder_counts[img.folder] = folder_counts.get(img.folder, 0) + 1
        
        for folder, count in folder_counts.items():
            print(f"  - {folder}: {count} images")
        
        # Step 2: Initialize components
        print("\nStep 2: Initializing components...")
        quality_assessor = QualityAssessor(self.vision_api_func)
        processor = ImageProcessor(
            quality_assessor,
            self.extract_func,
            max_retries=self.config.max_retries,
            retry_delay=self.config.retry_delay
        )
        error_logger = ErrorLogger(self.config.error_log_path)
        print("✓ Components initialized")
        
        # Step 3: Process images
        print(f"\nStep 3: Processing {len(images)} images...")
        results = []
        successful = 0
        failed = 0
        
        for idx, image_info in enumerate(images, 1):
            print(f"\n[{idx}/{len(images)}] Processing: {image_info.filename}")
            print(f"  Type: {image_info.doc_type}")
            
            try:
                result = processor.process_image(image_info)
                results.append(result)
                
                if result.success:
                    successful += 1
                    print(f"  ✓ Success - Extracted {len(result.fields_extracted)} fields")
                    print(f"  Quality: {', '.join(result.quality_tags)}")
                else:
                    failed += 1
                    print(f"  ✗ Failed: {result.error}")
                    
                    # Log error
                    error_logger.log_error(
                        image_path=result.image_path,
                        doc_type=result.doc_type,
                        error_type="ExtractionError",
                        error_message=result.error or "Unknown error",
                        retry_count=self.config.max_retries
                    )
            
            except Exception as e:
                failed += 1
                print(f"  ✗ Unexpected error: {str(e)}")
                
                # Create failed result
                result = ProcessingResult(
                    success=False,
                    image_path=image_info.path,
                    doc_type=image_info.doc_type,
                    quality_tags=["processing_error"],
                    extracted_data=None,
                    fields_extracted=[],
                    error=str(e)
                )
                results.append(result)
                
                # Log error
                error_logger.log_error(
                    image_path=image_info.path,
                    doc_type=image_info.doc_type,
                    error_type="ProcessingError",
                    error_message=str(e),
                    retry_count=0
                )
        
        # Step 4: Compile results
        print(f"\nStep 4: Compiling results...")
        compiler = ResultCompiler(starting_id=self.config.starting_id)
        df = compiler.compile_results(results)
        print(f"✓ Compiled {len(df)} records")
        
        # Step 5: Generate CSV
        print(f"\nStep 5: Generating CSV...")
        csv_generator = CSVGenerator()
        csv_generator.generate_csv(df, self.config.output_csv_path)
        
        # Step 6: Generate error log
        print(f"\nStep 6: Generating error log...")
        error_logger.generate_error_log()
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        # Display summary
        print(f"\n{'='*60}")
        print("GENERATION COMPLETE")
        print(f"{'='*60}")
        print(f"Total Images: {len(images)}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Success Rate: {(successful/len(images)*100):.1f}%")
        print(f"Processing Time: {processing_time:.1f}s")
        print(f"Average Time per Image: {(processing_time/len(images)):.1f}s")
        print(f"\nOutput Files:")
        print(f"  - CSV: {self.config.output_csv_path}")
        print(f"  - Error Log: {self.config.error_log_path}")
        print(f"{'='*60}\n")
        
        return DatasetGenerationResult(
            total_images=len(images),
            successful=successful,
            failed=failed,
            output_path=self.config.output_csv_path,
            error_log_path=self.config.error_log_path,
            processing_time=processing_time
        )

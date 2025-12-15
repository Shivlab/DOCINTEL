"""
Error Logger Component

Logs errors during dataset generation.
"""

import json
from datetime import datetime
from typing import List, Dict, Any
import os


class ErrorLogger:
    """
    Logs errors to a JSON file with detailed information.
    """
    
    def __init__(self, log_path: str):
        """
        Initialize error logger.
        
        Args:
            log_path: Path to error log file
        """
        self.log_path = log_path
        self.errors: List[Dict[str, Any]] = []
    
    def log_error(
        self,
        image_path: str,
        doc_type: str,
        error_type: str,
        error_message: str,
        retry_count: int = 0
    ) -> None:
        """
        Log an error with details.
        
        Args:
            image_path: Path to the image that failed
            doc_type: Document type
            error_type: Type of error (e.g., 'APIError', 'ParsingError')
            error_message: Detailed error message
            retry_count: Number of retries attempted
        """
        error_entry = {
            "timestamp": datetime.now().isoformat(),
            "image_path": image_path,
            "doc_type": doc_type,
            "error_type": error_type,
            "error_message": error_message,
            "retry_count": retry_count
        }
        
        self.errors.append(error_entry)
    
    def generate_error_log(self) -> None:
        """
        Write all logged errors to the log file.
        """
        if not self.errors:
            print("\n✓ No errors to log")
            return
        
        try:
            # Ensure output directory exists
            log_dir = os.path.dirname(self.log_path)
            if log_dir and not os.path.exists(log_dir):
                os.makedirs(log_dir, exist_ok=True)
            
            # Write errors to JSON file
            with open(self.log_path, 'w', encoding='utf-8') as f:
                json.dump(self.errors, f, indent=2, ensure_ascii=False)
            
            print(f"\n✓ Error log generated: {self.log_path}")
            print(f"  Total errors: {len(self.errors)}")
        
        except Exception as e:
            print(f"\n✗ Failed to write error log: {str(e)}")
    
    def generate_error_summary(self) -> Dict[str, Any]:
        """
        Generate summary statistics of errors.
        
        Returns:
            Dictionary with error statistics
        """
        if not self.errors:
            return {
                "total_errors": 0,
                "error_types": {},
                "failed_doc_types": {}
            }
        
        # Count errors by type
        error_types = {}
        for error in self.errors:
            error_type = error.get("error_type", "Unknown")
            error_types[error_type] = error_types.get(error_type, 0) + 1
        
        # Count errors by doc type
        failed_doc_types = {}
        for error in self.errors:
            doc_type = error.get("doc_type", "Unknown")
            failed_doc_types[doc_type] = failed_doc_types.get(doc_type, 0) + 1
        
        return {
            "total_errors": len(self.errors),
            "error_types": error_types,
            "failed_doc_types": failed_doc_types
        }

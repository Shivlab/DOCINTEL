"""
Result Compiler Component

Aggregates results and prepares data for CSV output.
"""

import json
import pandas as pd
from typing import List
from .models import ProcessingResult


class ResultCompiler:
    """
    Compiles processing results into a structured DataFrame for CSV export.
    """
    
    def __init__(self, starting_id: int = 1):
        """
        Initialize compiler with starting ID number.
        
        Args:
            starting_id: Starting ID number for dataset entries (default: 1)
        """
        self.starting_id = starting_id
    
    def compile_results(self, results: List[ProcessingResult]) -> pd.DataFrame:
        """
        Compile processing results into DataFrame.
        
        Args:
            results: List of ProcessingResult objects
            
        Returns:
            pandas DataFrame with columns: id, path, source_type, doc_type, 
            tags, fields_to_extract, expected_output
        """
        rows = []
        
        for idx, result in enumerate(results):
            # Generate ID in format T001, T002, etc.
            id_num = self.starting_id + idx
            record_id = f"T{id_num:03d}"
            
            # Format tags as comma-separated string
            tags = ",".join(result.quality_tags) if result.quality_tags else ""
            
            # Format fields_to_extract as comma-separated string
            fields_to_extract = ",".join(result.fields_extracted) if result.fields_extracted else ""
            
            # Format expected_output as JSON string
            if result.extracted_data:
                expected_output = json.dumps(result.extracted_data)
            else:
                expected_output = "{}"
            
            # Map doc_type to display format
            doc_type_display = self._format_doc_type(result.doc_type)
            
            row = {
                "id": record_id,
                "path": result.image_path,
                "source_type": "local",
                "doc_type": doc_type_display,
                "tags": tags,
                "fields_to_extract": fields_to_extract,
                "expected_output": expected_output
            }
            
            rows.append(row)
        
        # Create DataFrame
        df = pd.DataFrame(rows)
        
        return df
    
    def _format_doc_type(self, doc_type: str) -> str:
        """
        Format document type for display in CSV.
        
        Args:
            doc_type: Internal document type (e.g., 'aadhaar_front')
            
        Returns:
            Formatted document type (e.g., 'aadhar_card')
        """
        # Map internal types to display types
        type_mapping = {
            "aadhaar_front": "aadhar_card",
            "aadhar_back": "aadhar_card",
            "pan": "pan_card",
            "passport_front": "passport",
            "passport_back": "passport"
        }
        
        return type_mapping.get(doc_type, doc_type)

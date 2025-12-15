"""
Dataset Generator Package

A system for batch processing document images and generating structured CSV datasets
with quality assessment and schema-based extraction.
"""

from .models import ImageInfo, ProcessingResult, DatasetConfig, DatasetGenerationResult

__all__ = [
    "ImageInfo",
    "ProcessingResult", 
    "DatasetConfig",
    "DatasetGenerationResult"
]

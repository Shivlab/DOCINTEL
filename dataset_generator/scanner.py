"""
Folder Scanner Component

Discovers and organizes images from target folders.
"""

import os
from typing import List
from .models import ImageInfo


class FolderScanner:
    """
    Scans folders for images and maps them to document types.
    """
    
    # Mapping from folder names to document types
    FOLDER_TO_DOCTYPE = {
        "aadharfront_images": "aadhaar_front",
        "aadharback_images": "aadhar_back",
        "pan_images": "pan",
        "passportfront_images": "passport_front",
        "passportback_images": "passport_back"
    }
    
    # Valid image extensions
    VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"}
    
    def __init__(self, base_folders: List[str]):
        """
        Initialize scanner with list of folder names to scan.
        
        Args:
            base_folders: List of folder names (e.g., ['aadharfront_images', 'pan_images'])
        """
        self.base_folders = base_folders
    
    def scan_folders(self) -> List[ImageInfo]:
        """
        Scan all folders and return list of images with metadata.
        
        Returns:
            List of ImageInfo objects containing path, folder, doc_type, and filename
        """
        all_images = []
        
        for folder in self.base_folders:
            # Check if folder exists
            if not os.path.exists(folder):
                print(f"Warning: Folder not found: {folder}")
                continue
            
            if not os.path.isdir(folder):
                print(f"Warning: Not a directory: {folder}")
                continue
            
            # Get document type from folder name
            doc_type = self._get_doc_type(folder)
            
            # Scan folder for images
            try:
                files = os.listdir(folder)
                for filename in files:
                    file_path = os.path.join(folder, filename)
                    
                    # Check if it's a file and has valid extension
                    if os.path.isfile(file_path) and self._is_valid_image(filename):
                        image_info = ImageInfo(
                            path=file_path,
                            folder=folder,
                            doc_type=doc_type,
                            filename=filename
                        )
                        all_images.append(image_info)
            
            except PermissionError:
                print(f"Warning: Permission denied for folder: {folder}")
                continue
            except Exception as e:
                print(f"Warning: Error scanning folder {folder}: {str(e)}")
                continue
        
        return all_images
    
    def _get_doc_type(self, folder: str) -> str:
        """
        Map folder name to document type.
        
        Args:
            folder: Folder name
            
        Returns:
            Document type string
        """
        # Extract folder name without path
        folder_name = os.path.basename(folder.rstrip(os.sep))
        
        # Look up in mapping
        return self.FOLDER_TO_DOCTYPE.get(folder_name, "unknown")
    
    def _is_valid_image(self, filename: str) -> bool:
        """
        Check if filename has a valid image extension.
        
        Args:
            filename: Name of the file
            
        Returns:
            True if file has valid image extension
        """
        _, ext = os.path.splitext(filename)
        return ext in self.VALID_EXTENSIONS

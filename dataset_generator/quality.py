"""
Quality Assessor Component

Analyzes image quality and generates descriptive tags.
"""

from typing import List
import re


class QualityAssessor:
    """
    Assesses image quality using vision LLM and generates quality tags.
    """
    
    def __init__(self, vision_api_func):
        """
        Initialize with vision API function.
        
        Args:
            vision_api_func: Function to call vision API (e.g., call_openrouter_vision)
        """
        self.vision_api_func = vision_api_func
    
    def assess_quality(self, image_path: str) -> List[str]:
        """
        Analyze image and return quality tags.
        
        Args:
            image_path: Path to image file
            
        Returns:
            List of quality tags (e.g., ["clear", "high_quality"] or ["blurry", "rotated"])
        """
        prompt = self._create_quality_prompt()
        
        try:
            # Call vision API
            response = self.vision_api_func(prompt, image_path, max_tokens=200)
            
            # Handle error response
            if isinstance(response, dict) and "error" in response:
                print(f"  Quality assessment failed: {response['error']}")
                return ["assessment_failed"]
            
            # Parse tags from response
            tags = self._parse_quality_tags(response)
            
            return tags if tags else ["unknown_quality"]
        
        except Exception as e:
            print(f"  Quality assessment error: {str(e)}")
            return ["assessment_error"]
    
    def _create_quality_prompt(self) -> str:
        """
        Create prompt for quality assessment.
        
        Returns:
            Quality assessment prompt string
        """
        return """Analyze this document image and assess its quality characteristics.

Evaluate the following aspects:
1. Clarity: Is the image clear or blurry?
2. Rotation: Is the document straight or rotated?
3. Lighting: Is the lighting good or poor (too dark/bright)?
4. Resolution: Is the resolution high or low quality?
5. Visibility: Is the text fully visible or partially occluded?

Based on your assessment, provide quality tags as a comma-separated list.

Use these tags:
- Positive: clear, high_quality, well_lit, straight
- Negative: blurry, rotated, low_quality, bad_lighting, dark, overexposed
- Challenges: challenging, partially_visible, occluded, damaged

Return ONLY the comma-separated tags, nothing else.

Example responses:
- "clear, high_quality, well_lit"
- "blurry, rotated, low_quality"
- "clear, rotated, challenging"
"""
    
    def _parse_quality_tags(self, response: str) -> List[str]:
        """
        Parse quality tags from LLM response.
        
        Args:
            response: Raw response from vision API
            
        Returns:
            List of quality tag strings
        """
        # Clean response
        response = response.strip()
        
        # Remove any markdown or extra formatting
        response = re.sub(r'```.*?```', '', response, flags=re.DOTALL)
        response = re.sub(r'\*\*.*?\*\*', '', response)
        
        # Split by comma and clean each tag
        tags = [tag.strip().lower() for tag in response.split(',')]
        
        # Filter valid tags
        valid_tags = {
            # Positive
            "clear", "high_quality", "well_lit", "straight",
            # Negative
            "blurry", "rotated", "low_quality", "bad_lighting", "dark", "overexposed",
            # Challenges
            "challenging", "partially_visible", "occluded", "damaged",
            # Additional common tags
            "good_quality", "poor_quality", "tilted", "skewed"
        }
        
        filtered_tags = [tag for tag in tags if tag in valid_tags]
        
        return filtered_tags if filtered_tags else ["untagged"]

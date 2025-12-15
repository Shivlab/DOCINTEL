"""
CSV Generator Component

Writes compiled results to CSV file.
"""

import pandas as pd
import os


class CSVGenerator:
    """
    Generates CSV files from compiled results.
    """
    
    def generate_csv(self, df: pd.DataFrame, output_path: str) -> None:
        """
        Write DataFrame to CSV file.
        
        Args:
            output_path: Path to output CSV file
            df: Compiled results DataFrame
            
        Raises:
            IOError: If file cannot be written
        """
        try:
            # Ensure output directory exists
            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
            
            # Write to CSV with proper escaping
            df.to_csv(
                output_path,
                index=False,
                encoding='utf-8',
                escapechar='\\',
                doublequote=True
            )
            
            print(f"\n✓ CSV generated: {output_path}")
            print(f"  Total records: {len(df)}")
        
        except PermissionError:
            raise IOError(f"Permission denied: Cannot write to {output_path}")
        except Exception as e:
            raise IOError(f"Failed to write CSV: {str(e)}")

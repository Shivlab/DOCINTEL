"""
Dataset Generation CLI

Command-line interface for generating datasets from document images.
"""

import argparse
import sys
import os

# Import from qwen.py
from qwen import call_openrouter_vision, extract_with_schema

# Import dataset generator components
from dataset_generator.models import DatasetConfig
from dataset_generator.generator import DatasetGenerator


def parse_arguments():
    """
    Parse command-line arguments.
    
    Returns:
        Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description="Generate dataset from document images",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate dataset with defaults
  python generate_dataset.py

  # Custom output path
  python generate_dataset.py --output my_dataset.csv

  # Process specific folders only
  python generate_dataset.py --folders aadharfront_images pan_images

  # Custom starting ID
  python generate_dataset.py --start-id 1000

  # Full customization
  python generate_dataset.py \\
      --output custom_dataset.csv \\
      --folders pan_images \\
      --start-id 500 \\
      --error-log custom_errors.log
        """
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default='dataset.csv',
        help='Output CSV file path (default: dataset.csv)'
    )
    
    parser.add_argument(
        '--folders',
        nargs='+',
        default=None,
        help='Folders to process (default: all supported folders)'
    )
    
    parser.add_argument(
        '--start-id',
        type=int,
        default=1,
        help='Starting ID number (default: 1)'
    )
    
    parser.add_argument(
        '--error-log',
        type=str,
        default='dataset_errors.log',
        help='Error log file path (default: dataset_errors.log)'
    )
    
    parser.add_argument(
        '--max-retries',
        type=int,
        default=2,
        help='Maximum API retries (default: 2)'
    )
    
    parser.add_argument(
        '--retry-delay',
        type=float,
        default=2.0,
        help='Base retry delay in seconds (default: 2.0)'
    )
    
    return parser.parse_args()


def validate_config(config: DatasetConfig) -> bool:
    """
    Validate configuration before processing.
    
    Args:
        config: DatasetConfig to validate
        
    Returns:
        True if valid, False otherwise
    """
    # Check if at least one folder exists
    folders_exist = False
    for folder in config.folders:
        if os.path.exists(folder) and os.path.isdir(folder):
            folders_exist = True
            break
    
    if not folders_exist:
        print(f"✗ Error: None of the specified folders exist")
        print(f"  Folders: {', '.join(config.folders)}")
        return False
    
    # Check if output directory is writable
    output_dir = os.path.dirname(config.output_csv_path)
    if output_dir and not os.path.exists(output_dir):
        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception as e:
            print(f"✗ Error: Cannot create output directory: {output_dir}")
            print(f"  {str(e)}")
            return False
    
    # Validate starting ID
    if config.starting_id < 1:
        print(f"✗ Error: Starting ID must be >= 1")
        return False
    
    # Validate retry settings
    if config.max_retries < 0:
        print(f"✗ Error: Max retries must be >= 0")
        return False
    
    if config.retry_delay < 0:
        print(f"✗ Error: Retry delay must be >= 0")
        return False
    
    return True


def main():
    """
    Main entry point for dataset generation.
    """
    # Parse arguments
    args = parse_arguments()
    
    # Create configuration
    config = DatasetConfig(
        folders=args.folders or [
            "aadharfront_images",
            "aadharback_images",
            "pan_images",
            "passportfront_images",
            "passportback_images"
        ],
        output_csv_path=args.output,
        starting_id=args.start_id,
        error_log_path=args.error_log,
        max_retries=args.max_retries,
        retry_delay=args.retry_delay
    )
    
    # Display configuration
    print("Configuration:")
    print(f"  Folders: {', '.join(config.folders)}")
    print(f"  Output CSV: {config.output_csv_path}")
    print(f"  Starting ID: T{config.starting_id:03d}")
    print(f"  Error Log: {config.error_log_path}")
    print(f"  Max Retries: {config.max_retries}")
    print(f"  Retry Delay: {config.retry_delay}s")
    
    # Validate configuration
    if not validate_config(config):
        sys.exit(1)
    
    # Create dataset generator
    generator = DatasetGenerator(
        config=config,
        vision_api_func=call_openrouter_vision,
        extract_func=extract_with_schema
    )
    
    # Generate dataset
    try:
        result = generator.generate_dataset()
        
        # Exit with appropriate code
        if result.failed > 0:
            sys.exit(1)  # Some failures occurred
        else:
            sys.exit(0)  # All successful
    
    except KeyboardInterrupt:
        print("\n\n✗ Generation interrupted by user")
        sys.exit(130)
    
    except Exception as e:
        print(f"\n✗ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

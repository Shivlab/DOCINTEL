"""
Utility Functions

Common utilities for dataset generation.
"""

import time
from typing import Callable, TypeVar, Any

T = TypeVar('T')


def retry_with_backoff(
    func: Callable[[], T],
    max_retries: int = 2,
    base_delay: float = 2.0
) -> T:
    """
    Retry function with exponential backoff.
    
    Args:
        func: Function to retry
        max_retries: Maximum number of retries (default: 2)
        base_delay: Base delay in seconds (default: 2.0)
        
    Returns:
        Result from successful function call
        
    Raises:
        Exception: Re-raises the last exception if all retries fail
        
    Example:
        result = retry_with_backoff(lambda: api_call(), max_retries=2, base_delay=2.0)
        # Will retry with delays: 2s, 4s
    """
    last_exception = None
    
    for attempt in range(max_retries + 1):
        try:
            return func()
        except Exception as e:
            last_exception = e
            
            # If this was the last attempt, re-raise
            if attempt == max_retries:
                raise
            
            # Calculate delay with exponential backoff
            delay = base_delay * (2 ** attempt)
            print(f"  Retry {attempt + 1}/{max_retries} after {delay}s...")
            time.sleep(delay)
    
    # This should never be reached, but just in case
    if last_exception:
        raise last_exception
    raise RuntimeError("Retry logic failed unexpectedly")

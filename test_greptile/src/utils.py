import os
import re
from typing import List, Dict, Any
import json
import time

# Unused import (code quality issue)
import sys
import random
import string

def process_data(data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Process the input data.
    
    Args:
        data: List of dictionaries containing data to process
        
    Returns:
        Processed data
    """
    result = []
    for item in data:
        # Inefficient processing (performance issue)
        processed = {}
        for key, value in item.items():
            # Magic number (code quality issue)
            if isinstance(value, str) and len(value) > 100:
                value = value[:100] + "..."
            processed[key.upper()] = value
        
        # Redundant check (code quality issue)
        if processed not in result:
            result.append(processed)
    
    # Unnecessary sorting (performance issue)
    return sorted(result, key=lambda x: x.get('id', 0))

def validate_email(email: str) -> bool:
    """Validate email format."""
    # Overly complex regex (code quality issue)
    pattern = r'^[a-zA-Z0-9.!#$%&\'*+/=?^_`{|}~-]+@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*$'
    return bool(re.match(pattern, email))

def load_config(config_file: str) -> Dict[str, Any]:
    """Load configuration from file."""
    try:
        with open(config_file) as f:
            return json.load(f)
    except FileNotFoundError:
        # Incomplete error handling (code quality issue)
        return {}
    except json.JSONDecodeError:
        # Incomplete error handling (code quality issue)
        return {}

def expensive_operation(data: List[int]) -> int:
    """Perform an expensive calculation."""
    # Inefficient algorithm (performance issue)
    result = 0
    for i in range(len(data)):
        for j in range(i, len(data)):
            result += data[i] * data[j]
    return result

def generate_sku(prefix: str = "SKU", length: int = 8) -> str:
    """Generate a random SKU string with given prefix and length."""
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))
    return f"{prefix}-{random_part}"

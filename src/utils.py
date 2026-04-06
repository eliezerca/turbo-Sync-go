#!/usr/bin/env python3
"""
Utility functions for Turbo Sync Go
Provides data validation, formatting, API helpers, and error handling.
"""

import json
import logging
import requests
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class APIError(Exception):
    """Custom exception for API-related errors."""
    pass


class ValidationError(Exception):
    """Custom exception for data validation errors."""
    pass


def validate_api_response(response: Dict[str, Any], required_keys: List[str]) -> bool:
    """
    Validate API response contains required keys.
    
    Args:
        response: API response dictionary
        required_keys: List of required keys
        
    Returns:
        True if all required keys present
        
    Raises:
        ValidationError: If required keys missing
    """
    if not isinstance(response, dict):
        raise ValidationError("Response must be a dictionary")
    
    missing_keys = [key for key in required_keys if key not in response]
    if missing_keys:
        raise ValidationError(f"Missing required keys: {missing_keys}")
    
    return True


def format_timestamp(timestamp: Optional[int]) -> str:
    """
    Format Unix timestamp to ISO 8601 format.
    
    Args:
        timestamp: Unix timestamp in seconds
        
    Returns:
        ISO 8601 formatted datetime string
    """
    if timestamp is None:
        return datetime.utcnow().isoformat()
    
    try:
        dt = datetime.utcfromtimestamp(timestamp)
        return dt.isoformat()
    except (ValueError, TypeError) as e:
        logger.warning(f"Failed to format timestamp {timestamp}: {e}")
        return datetime.utcnow().isoformat()


def sanitize_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Sanitize data for safe storage and transmission.
    Remove None values and convert special types to strings.
    
    Args:
        data: Dictionary to sanitize
        
    Returns:
        Sanitized dictionary
    """
    sanitized = {}
    for key, value in data.items():
        if value is None:
            continue
        if isinstance(value, (int, float, str, bool)):
            sanitized[key] = value
        else:
            sanitized[key] = str(value)
    return sanitized


def make_api_request(url: str, method: str = 'GET', 
                    params: Optional[Dict] = None,
                    headers: Optional[Dict] = None,
                    timeout: int = 10) -> Dict[str, Any]:
    """
    Make HTTP request with error handling.
    
    Args:
        url: API endpoint URL
        method: HTTP method (GET, POST, etc.)
        params: Query parameters
        headers: HTTP headers
        timeout: Request timeout in seconds
        
    Returns:
        JSON response as dictionary
        
    Raises:
        APIError: If request fails
    """
    try:
        response = requests.request(
            method=method,
            url=url,
            params=params,
            headers=headers,
            timeout=timeout
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        raise APIError(f"Request timeout to {url}")
    except requests.exceptions.ConnectionError as e:
        raise APIError(f"Connection error to {url}: {e}")
    except requests.exceptions.HTTPError as e:
        raise APIError(f"HTTP error from {url}: {e}")
    except json.JSONDecodeError as e:
        raise APIError(f"Invalid JSON response from {url}: {e}")
    except Exception as e:
        raise APIError(f"Unexpected error during API request: {e}")


def export_to_json(data: List[Dict[str, Any]], filepath: str) -> None:
    """
    Export data to JSON file.
    
    Args:
        data: List of dictionaries to export
        filepath: Output file path
    """
    try:
        output_path = Path(filepath)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Exported {len(data)} records to {filepath}")
    except Exception as e:
        logger.error(f"Failed to export to JSON: {e}")
        raise


def export_to_csv(data: List[Dict[str, Any]], filepath: str) -> None:
    """
    Export data to CSV file.
    
    Args:
        data: List of dictionaries to export
        filepath: Output file path
    """
    if not data:
        logger.warning("No data to export")
        return
    
    try:
        import csv
        output_path = Path(filepath)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        fieldnames = data[0].keys()
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        
        logger.info(f"Exported {len(data)} records to {filepath}")
    except Exception as e:
        logger.error(f"Failed to export to CSV: {e}")
        raise


def calculate_percentage_change(current: float, previous: float) -> float:
    """
    Calculate percentage change between two values.
    
    Args:
        current: Current value
        previous: Previous value
        
    Returns:
        Percentage change
    """
    if previous == 0:
        return 0.0
    return ((current - previous) / previous) * 100

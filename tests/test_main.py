#!/usr/bin/env python3
"""
Unit tests for Turbo Sync Go
Tests main functions and utilities with mocked external APIs.
"""

import unittest
from unittest.mock import patch, MagicMock, Mock
from datetime import datetime
import json
from pathlib import Path
import tempfile
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils import (
    validate_api_response,
    format_timestamp,
    sanitize_data,
    make_api_request,
    export_to_json,
    export_to_csv,
    calculate_percentage_change,
    APIError,
    ValidationError
)


class TestValidation(unittest.TestCase):
    """Test data validation functions."""
    
    def test_validate_api_response_success(self):
        """Test successful API response validation."""
        response = {'id': 1, 'name': 'test', 'value': 100}
        result = validate_api_response(response, ['id', 'name'])
        self.assertTrue(result)
    
    def test_validate_api_response_missing_keys(self):
        """Test validation fails with missing keys."""
        response = {'id': 1}
        with self.assertRaises(ValidationError):
            validate_api_response(response, ['id', 'name'])
    
    def test_validate_api_response_invalid_type(self):
        """Test validation fails with invalid response type."""
        with self.assertRaises(ValidationError):
            validate_api_response("not a dict", ['key'])


class TestFormatting(unittest.TestCase):
    """Test data formatting functions."""
    
    def test_format_timestamp_valid(self):
        """Test timestamp formatting with valid input."""
        timestamp = 1609459200  # 2021-01-01 00:00:00 UTC
        result = format_timestamp(timestamp)
        self.assertIn('2021-01-01', result)
        self.assertIn('T', result)
    
    def test_format_timestamp_none(self):
        """Test timestamp formatting with None value."""
        result = format_timestamp(None)
        self.assertIsInstance(result, str)
        self.assertIn('T', result)
    
    def test_sanitize_data_removes_none(self):
        """Test data sanitization removes None values."""
        data = {'name': 'test', 'value': None, 'count': 5}
        result = sanitize_data(data)
        self.assertNotIn('value', result)
        self.assertEqual(result['name'], 'test')
        self.assertEqual(result['count'], 5)
    
    def test_sanitize_data_converts_types(self):
        """Test data sanitization converts complex types."""
        data = {'name': 'test', 'date': datetime.now(), 'flag': True}
        result = sanitize_data(data)
        self.assertEqual(result['flag'], True)
        self.assertIsInstance(result['date'], str)


class TestAPIRequests(unittest.TestCase):
    """Test API request functions."""
    
    @patch('src.utils.requests.request')
    def test_make_api_request_success(self, mock_request):
        """Test successful API request."""
        mock_response = MagicMock()
        mock_response.json.return_value = {'status': 'success', 'data': []}
        mock_request.return_value = mock_response
        
        result = make_api_request('https://api.example.com/data')
        self.assertEqual(result['status'], 'success')
        mock_request.assert_called_once()
    
    @patch('src.utils.requests.request')
    def test_make_api_request_timeout(self, mock_request):
        """Test API request timeout handling."""
        import requests
        mock_request.side_effect = requests.exceptions.Timeout()
        
        with self.assertRaises(APIError):
            make_api_request('https://api.example.com/data')
    
    @patch('src.utils.requests.request')
    def test_make_api_request_connection_error(self, mock_request):
        """Test API request connection error handling."""
        import requests
        mock_request.side_effect = requests.exceptions.ConnectionError()
        
        with self.assertRaises(APIError):
            make_api_request('https://api.example.com/data')
    
    @patch('src.utils.requests.request')
    def test_make_api_request_invalid_json(self, mock_request):
        """Test API request invalid JSON handling."""
        mock_response = MagicMock()
        mock_response.json.side_effect = json.JSONDecodeError('msg', 'doc', 0)
        mock_request.return_value = mock_response
        
        with self.assertRaises(APIError):
            make_api_request('https://api.example.com/data')


class TestExport(unittest.TestCase):
    """Test data export functions."""
    
    def test_export_to_json(self):
        """Test JSON export functionality."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / 'test.json'
            data = [{'id': 1, 'name': 'test'}, {'id': 2, 'name': 'test2'}]
            
            export_to_json(data, str(filepath))
            
            self.assertTrue(filepath.exists())
            with open(filepath) as f:
                loaded = json.load(f)
            self.assertEqual(len(loaded), 2)
            self.assertEqual(loaded[0]['name'], 'test')
    
    def test_export_to_csv(self):
        """Test CSV export functionality."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / 'test.csv'
            data = [{'id': 1, 'name': 'test'}, {'id': 2, 'name': 'test2'}]
            
            export_to_csv(data, str(filepath))
            
            self.assertTrue(filepath.exists())
            with open(filepath) as f:
                lines = f.readlines()
            self.assertEqual(len(lines), 3)  # header + 2 rows


class TestCalculations(unittest.TestCase):
    """Test calculation functions."""
    
    def test_calculate_percentage_change_positive(self):
        """Test percentage change calculation with positive change."""
        result = calculate_percentage_change(120, 100)
        self.assertAlmostEqual(result, 20.0)
    
    def test_calculate_percentage_change_negative(self):
        """Test percentage change calculation with negative change."""
        result = calculate_percentage_change(80, 100)
        self.assertAlmostEqual(result, -20.0)
    
    def test_calculate_percentage_change_zero_previous(self):
        """Test percentage change calculation with zero previous value."""
        result = calculate_percentage_change(100, 0)
        self.assertEqual(result, 0.0)


if __name__ == '__main__':
    unittest.main()

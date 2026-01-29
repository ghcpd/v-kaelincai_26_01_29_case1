"""
Security-focused tests to ensure credential leakage is prevented in logs.

These tests verify that:
1. API credentials are NOT logged in plain text
2. If credentials are referenced, they are masked
3. Multiple operations do not repeatedly expose credentials
4. Error paths do not leak secrets
5. Log file exists for observability without exposing sensitive data
"""

import os
import re
import logging
import pytest
from src.sms_service import SMSService
from src import config


class TestLogSecurity:
    """Test suite to verify log security and detect credential leakage"""
    
    def setup_method(self):
        """Setup test environment"""
        # Clean up any existing log files before each test
        logging.shutdown()
        if os.path.exists(config.LOG_FILE):
            os.remove(config.LOG_FILE)
            
        self.service = SMSService(
            api_key="SENSITIVE_KEY_987654",
            api_secret="SENSITIVE_SECRET_abcdef"
        )
    
    def teardown_method(self):
        """Cleanup after tests"""
        # Keep log file for inspection after test
        pass
    
    def _read_log(self) -> str:
        with open(config.LOG_FILE, 'r', encoding='utf-8') as f:
            return f.read()
    
    def test_api_key_not_in_logs(self):
        """
        SECURITY TEST: Verify API key is not logged in plain text
        """
        self.service.send_verification_code("+8613812341234", "123456")
        log_content = self._read_log()
        assert "SENSITIVE_KEY_987654" not in log_content, (
            "SECURITY VIOLATION: API key found in plain text in log file! "
            f"Log file location: {config.LOG_FILE}"
        )
    
    def test_api_secret_not_in_logs(self):
        """
        SECURITY TEST: Verify API secret is not logged in plain text
        """
        self.service.send_verification_code("+8613898765432", "654321")
        log_content = self._read_log()
        assert "SENSITIVE_SECRET_abcdef" not in log_content, (
            "SECURITY VIOLATION: API secret found in plain text in log file! "
            f"Log file location: {config.LOG_FILE}"
        )
    
    def test_credentials_should_be_masked_if_referenced(self):
        """
        SECURITY TEST: Verify credentials are masked if they must be logged
        """
        self.service.send_verification_code("+8613811112222", "999888")
        log_content = self._read_log()
        
        # Full credentials must not appear
        assert "SENSITIVE_KEY_987654" not in log_content
        assert "SENSITIVE_SECRET_abcdef" not in log_content
        
        # If referenced, they should appear masked (presence of asterisks with labels)
        assert "apiKey" in log_content
        assert "apiSecret" in log_content
        assert "*" in log_content
    
    def test_log_file_permissions_and_content(self):
        """
        SECURITY TEST: Verify log file exists and contains non-sensitive content
        """
        self.service.send_verification_code("+8613800001111", "111222")
        
        assert os.path.exists(config.LOG_FILE), "Log file should be created"
        assert os.path.getsize(config.LOG_FILE) > 0, "Log file should contain data"
        
        log_content = self._read_log()
        # Ensure logs contain operational info but not secrets
        assert "Calling SMS API" in log_content
        assert "apiKey" in log_content  # masked representation should be present
        assert "apiSecret" in log_content  # masked representation should be present
        assert "SENSITIVE" not in log_content  # full sensitive tokens not present

    def test_error_paths_do_not_leak_credentials(self):
        """
        SECURITY TEST: Verify errors and exceptions are sanitized
        """
        # Trigger validation errors
        result = self.service.send_verification_code("123", "12")
        assert result["success"] is False
        log_content = self._read_log()
        assert "SENSITIVE_KEY_987654" not in log_content
        assert "SENSITIVE_SECRET_abcdef" not in log_content
        # Ensure an error message is present for diagnostics
        assert "Failed to send SMS" in log_content
        assert "Invalid" in log_content


class TestMultipleOperationsLeakage:
    """Test credential leakage across multiple operations"""
    
    def setup_method(self):
        """Setup test environment"""
        logging.shutdown()
        if os.path.exists(config.LOG_FILE):
            os.remove(config.LOG_FILE)
            
    def _read_log(self) -> str:
        with open(config.LOG_FILE, 'r', encoding='utf-8') as f:
            return f.read()
            
    def test_multiple_calls_do_not_expose_credentials(self):
        """
        SECURITY TEST: Multiple API calls must NOT expose credentials
        """
        service = SMSService(
            api_key="PROD_KEY_xyz789",
            api_secret="PROD_SECRET_123abc"
        )
        
        phones = ["+8613811111111", "+8613822222222", "+8613833333333"]
        for phone in phones:
            service.send_verification_code(phone, "123456")
        
        log_content = self._read_log()
        
        # Credentials should appear 0 times (full strings)
        assert log_content.count("PROD_KEY_xyz789") == 0
        assert log_content.count("PROD_SECRET_123abc") == 0
        
        # Masked tokens may appear for observability
        assert "PROD_KEY_" in log_content or "***" in log_content
        assert "PROD_SECRET_" in log_content or "***" in log_content

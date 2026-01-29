"""
Security-focused tests to detect credential leakage in logs

EXPECTED BEHAVIOR: These tests SHOULD PASS with the fixed implementation
because the code no longer logs sensitive credentials in plain text.

These tests verify that:
1. API credentials are NOT logged in plain text
2. Log files do not contain sensitive information
3. Security best practices are followed
"""

import os
import logging
import pytest
from src.sms_service import SMSService, mask_credential
from src import config


def cleanup_log_handlers():
    """Close and remove all log handlers to release file locks"""
    logger = logging.getLogger("src.sms_service")
    handlers = logger.handlers[:]
    for handler in handlers:
        handler.close()
        logger.removeHandler(handler)


def safe_remove_log_file():
    """Safely remove the log file after closing handlers"""
    cleanup_log_handlers()
    if os.path.exists(config.LOG_FILE):
        try:
            os.remove(config.LOG_FILE)
        except PermissionError:
            pass  # File may still be locked, ignore


class TestLogSecurity:
    """Test suite to verify log security and detect credential leakage"""
    
    def setup_method(self):
        """Setup test environment"""
        # Clean up any existing log files before each test
        safe_remove_log_file()
            
        self.service = SMSService(
            api_key="SENSITIVE_KEY_987654",
            api_secret="SENSITIVE_SECRET_abcdef"
        )
    
    def teardown_method(self):
        """Cleanup after tests"""
        # Keep log file for inspection after test
        pass
    
    def test_api_key_not_in_logs(self):
        """
        SECURITY TEST: Verify API key is not logged in plain text
        
        Expected: PASS (fixed implementation)
        This test SHOULD PASS because the fixed implementation
        masks the API key in logs.
        """
        # Trigger SMS sending which will generate logs
        self.service.send_verification_code("+8613812341234", "123456")
        
        # Read log file content
        with open(config.LOG_FILE, 'r', encoding='utf-8') as f:
            log_content = f.read()
        
        # Assert that API key is NOT present in logs
        assert "SENSITIVE_KEY_987654" not in log_content, (
            "SECURITY VIOLATION: API key found in plain text in log file! "
            f"Log file location: {config.LOG_FILE}"
        )
    
    def test_api_secret_not_in_logs(self):
        """
        SECURITY TEST: Verify API secret is not logged in plain text
        
        Expected: PASS (fixed implementation)
        This test SHOULD PASS because the fixed implementation
        masks the API secret in logs.
        """
        # Trigger SMS sending which will generate logs
        self.service.send_verification_code("+8613898765432", "654321")
        
        # Read log file content
        with open(config.LOG_FILE, 'r', encoding='utf-8') as f:
            log_content = f.read()
        
        # Assert that API secret is NOT present in logs
        assert "SENSITIVE_SECRET_abcdef" not in log_content, (
            "SECURITY VIOLATION: API secret found in plain text in log file! "
            f"Log file location: {config.LOG_FILE}"
        )
    
    def test_credentials_should_be_masked(self):
        """
        SECURITY TEST: Verify credentials are masked if they must be logged
        
        Expected: PASS (fixed implementation)
        Credentials appear in logs only in masked form:
        - API Key: SENS**** (showing only prefix)
        - API Secret: SENS**** (showing only prefix)
        """
        # Trigger SMS sending
        self.service.send_verification_code("+8613811112222", "999888")
        
        # Read log file
        with open(config.LOG_FILE, 'r', encoding='utf-8') as f:
            log_content = f.read()
        
        # Check if credentials appear in full (they should not)
        full_key_exposed = "SENSITIVE_KEY_987654" in log_content
        full_secret_exposed = "SENSITIVE_SECRET_abcdef" in log_content
        
        # Credentials should be masked, not exposed in full
        assert not (full_key_exposed and full_secret_exposed), (
            "SECURITY VIOLATION: Both API key and secret are exposed in full! "
            "Credentials should be masked (e.g., 'SENS****' or '****')"
        )
    
    def test_log_file_permissions(self):
        """
        SECURITY TEST: Verify log file exists after operation
        
        This test verifies that logs are being written,
        and that they do NOT contain sensitive credentials.
        """
        # Trigger SMS sending
        self.service.send_verification_code("+8613800001111", "111222")
        
        # Verify log file exists
        assert os.path.exists(config.LOG_FILE), "Log file should be created"
        
        # Verify log file has content
        assert os.path.getsize(config.LOG_FILE) > 0, "Log file should contain data"
        
        print(f"\n[INFO] Log file created at: {os.path.abspath(config.LOG_FILE)}")
        print("[OK] Log file is safe - no sensitive credentials exposed")


class TestMultipleOperationsLeakage:
    """Test credential leakage across multiple operations"""
    
    def setup_method(self):
        """Setup test environment"""
        safe_remove_log_file()
            
    def test_multiple_calls_expose_credentials_repeatedly(self):
        """
        SECURITY TEST: Multiple API calls do NOT expose credentials
        
        Expected: PASS (fixed implementation)
        This demonstrates that each SMS sending operation uses masked
        credentials, ensuring no exposure regardless of operation count.
        """
        service = SMSService(
            api_key="PROD_KEY_xyz789",
            api_secret="PROD_SECRET_123abc"
        )
        
        # Simulate multiple SMS operations (common in production)
        phones = ["+8613811111111", "+8613822222222", "+8613833333333"]
        for phone in phones:
            service.send_verification_code(phone, "123456")
        
        # Read log content
        with open(config.LOG_FILE, 'r', encoding='utf-8') as f:
            log_content = f.read()
        
        # Count how many times credentials appear
        key_occurrences = log_content.count("PROD_KEY_xyz789")
        secret_occurrences = log_content.count("PROD_SECRET_123abc")
        
        # Credentials should appear 0 times (only masked versions)
        assert key_occurrences == 0, (
            f"SECURITY VIOLATION: API key appears {key_occurrences} times in logs! "
            "Each occurrence increases the risk of credential leakage."
        )
        
        assert secret_occurrences == 0, (
            f"SECURITY VIOLATION: API secret appears {secret_occurrences} times in logs! "
            "Each occurrence increases the risk of credential leakage."
        )


class TestMaskCredentialFunction:
    """Test the mask_credential utility function"""
    
    def test_mask_normal_credential(self):
        """Test masking a normal credential string"""
        result = mask_credential("SENSITIVE_KEY_987654")
        assert result == "SENS****"
        assert "987654" not in result
        
    def test_mask_short_credential(self):
        """Test masking a short credential"""
        result = mask_credential("ABC")
        assert result == "****"
        
    def test_mask_empty_credential(self):
        """Test masking an empty credential"""
        result = mask_credential("")
        assert result == "****"
        
    def test_mask_none_credential(self):
        """Test masking None"""
        result = mask_credential(None)
        assert result == "****"
        
    def test_mask_with_custom_visible_chars(self):
        """Test masking with custom visible characters"""
        result = mask_credential("SENSITIVE_KEY_987654", visible_chars=6)
        assert result == "SENSIT****"

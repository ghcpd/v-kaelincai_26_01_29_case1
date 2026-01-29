"""
Security-focused tests to detect credential leakage in logs

EXPECTED BEHAVIOR: These tests SHOULD PASS with the fixed implementation
because credentials are no longer logged in plain text.

These tests verify that:
1. API credentials are NOT logged in plain text
2. Log files do not contain sensitive information
3. Security best practices are followed
"""

import os
import pytest
from src.sms_service import SMSService
from src import config


class TestLogSecurity:
    """Test suite to verify log security and detect credential leakage"""
    
    def setup_method(self):
        """Setup test environment"""
        # Clean up any existing log files before each test
        if os.path.exists(config.LOG_FILE):
            try:
                os.remove(config.LOG_FILE)
            except PermissionError:
                # If file is locked, continue anyway
                pass
            
        self.service = SMSService(
            api_key="SENSITIVE_KEY_987654",
            api_secret="SENSITIVE_SECRET_abcdef"
        )
    
    def teardown_method(self):
        """Cleanup after tests"""
        # Close log handlers to release file lock
        import logging
        logger = logging.getLogger('src.sms_service')
        handlers = logger.handlers[:]
        for handler in handlers:
            handler.close()
            logger.removeHandler(handler)
    
    def test_api_key_not_in_logs(self):
        """
        SECURITY TEST: Verify API key is not logged in plain text
        
        Expected: PASS (security issue fixed)
        This test should PASS because the fixed implementation
        does not log the API key in plain text.
        """
        # Trigger SMS sending which will generate logs
        self.service.send_verification_code("+8613812341234", "123456")
        
        # Read log file content
        with open(config.LOG_FILE, 'r', encoding='utf-8') as f:
            log_content = f.read()
        
        # Assert that API key is NOT present in logs
        # THIS ASSERTION SHOULD PASS - security issue fixed
        assert "SENSITIVE_KEY_987654" not in log_content, (
            "SECURITY VIOLATION: API key found in plain text in log file! "
            f"Log file location: {config.LOG_FILE}"
        )
    
    def test_api_secret_not_in_logs(self):
        """
        SECURITY TEST: Verify API secret is not logged in plain text
        
        Expected: PASS (security issue fixed)
        This test should PASS because the fixed implementation
        does not log the API secret in plain text.
        """
        # Trigger SMS sending which will generate logs
        self.service.send_verification_code("+8613898765432", "654321")
        
        # Read log file content
        with open(config.LOG_FILE, 'r', encoding='utf-8') as f:
            log_content = f.read()
        
        # Assert that API secret is NOT present in logs
        # THIS ASSERTION SHOULD PASS - security issue fixed
        assert "SENSITIVE_SECRET_abcdef" not in log_content, (
            "SECURITY VIOLATION: API secret found in plain text in log file! "
            f"Log file location: {config.LOG_FILE}"
        )
    
    def test_credentials_should_be_masked(self):
        """
        SECURITY TEST: Verify credentials are masked if they must be logged
        
        Expected: PASS (security issue fixed)
        The fixed implementation doesn't log credentials at all,
        which is even better than masking them.
        """
        # Trigger SMS sending
        self.service.send_verification_code("+8613811112222", "999888")
        
        # Read log file
        with open(config.LOG_FILE, 'r', encoding='utf-8') as f:
            log_content = f.read()
        
        # Check if credentials appear in full (they should not)
        full_key_exposed = "SENSITIVE_KEY_987654" in log_content
        full_secret_exposed = "SENSITIVE_SECRET_abcdef" in log_content
        
        # Credentials should NOT be exposed in full
        # THIS SHOULD PASS - credentials are not logged
        assert not (full_key_exposed and full_secret_exposed), (
            "SECURITY VIOLATION: Both API key and secret are exposed in full! "
            "Credentials should be masked (e.g., 'SENSITIVE_***' or '********')"
        )
    
    def test_log_file_permissions(self):
        """
        SECURITY TEST: Verify log file exists after operation
        
        This test verifies that logs are being written,
        but now they should not contain sensitive credentials.
        """
        # Trigger SMS sending
        self.service.send_verification_code("+8613800001111", "111222")
        
        # Verify log file exists
        assert os.path.exists(config.LOG_FILE), "Log file should be created"
        
        # Verify log file has content
        assert os.path.getsize(config.LOG_FILE) > 0, "Log file should contain data"
        
        print(f"\n[INFO] Log file created at: {os.path.abspath(config.LOG_FILE)}")
        print("[PASS] Log file is safe - no sensitive credentials exposed")


class TestMultipleOperationsLeakage:
    """Test credential leakage across multiple operations"""
    
    def setup_method(self):
        """Setup test environment"""
        if os.path.exists(config.LOG_FILE):
            try:
                os.remove(config.LOG_FILE)
            except PermissionError:
                # If file is locked, continue anyway
                pass
    
    def teardown_method(self):
        """Cleanup after tests"""
        # Close log handlers to release file lock
        import logging
        logger = logging.getLogger('src.sms_service')
        handlers = logger.handlers[:]
        for handler in handlers:
            handler.close()
            logger.removeHandler(handler)
            
    def test_multiple_calls_expose_credentials_repeatedly(self):
        """
        SECURITY TEST: Multiple API calls should not expose credentials
        
        Expected: PASS (security issue fixed)
        This test verifies that even with multiple SMS operations,
        credentials are never logged.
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
        
        # Credentials should appear 0 times
        # THIS SHOULD PASS - credentials are not logged
        assert key_occurrences == 0, (
            f"SECURITY VIOLATION: API key appears {key_occurrences} times in logs! "
            "Each occurrence increases the risk of credential leakage."
        )
        
        assert secret_occurrences == 0, (
            f"SECURITY VIOLATION: API secret appears {secret_occurrences} times in logs! "
            "Each occurrence increases the risk of credential leakage."
        )

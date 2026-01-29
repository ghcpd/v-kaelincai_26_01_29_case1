"""
Security-focused tests to detect credential leakage in logs

EXPECTED BEHAVIOR: These tests SHOULD PASS after hardening, ensuring credentials are never logged in plain text.

These tests verify that:
1. API credentials are NOT logged in plain text
2. Log files do not contain sensitive information
3. Security best practices are followed
"""

import os
import pytest
from src.sms_service import SMSService, mask_value, reset_logger
from src import config


class TestLogSecurity:
    """Test suite to verify log security and detect credential leakage"""
    
    def setup_method(self):
        """Setup test environment"""
        # Clean up any existing log files before each test
        reset_logger()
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
    
    def test_api_key_not_in_logs(self):
        """
        SECURITY TEST: Verify API key is not logged in plain text
        
        Expected: PASS
        This test ensures the API key is not logged in plain text after hardening.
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
        
        Expected: PASS
        This test ensures the API secret is not logged in plain text after hardening.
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
        
        Expected: PASS
        If credentials must appear in logs, they should be masked like:
        - API Key: SENSITIVE_KEY_*** (showing only prefix)
        - API Secret: ********** (completely masked)
        """
        # Trigger SMS sending
        self.service.send_verification_code("+8613811112222", "999888")
        
        # Read log file
        with open(config.LOG_FILE, 'r', encoding='utf-8') as f:
            log_content = f.read()
        
        # Expected masked representations
        masked_key = mask_value("SENSITIVE_KEY_987654", keep_start=4, keep_end=4)
        masked_secret = mask_value("SENSITIVE_SECRET_abcdef", keep_start=0, keep_end=0)

        assert "SENSITIVE_KEY_987654" not in log_content
        assert "SENSITIVE_SECRET_abcdef" not in log_content
        assert masked_key in log_content
        assert masked_secret in log_content
    
    def test_log_file_permissions(self):
        """
        SECURITY TEST: Verify log file exists after operation
        
        This test passes but demonstrates that logs are being written,
        which coupled with the credential exposure creates a security risk.
        """
        # Trigger SMS sending
        self.service.send_verification_code("+8613800001111", "111222")
        
        # Verify log file exists
        assert os.path.exists(config.LOG_FILE), "Log file should be created"
        
        # Verify log file has content
        assert os.path.getsize(config.LOG_FILE) > 0, "Log file should contain data"
        
        print(f"\n[INFO] Log file created at: {os.path.abspath(config.LOG_FILE)}")
        print("[WARN] Log file may contain sensitive information - review manually")


class TestMultipleOperationsLeakage:
    """Test credential leakage across multiple operations"""
    
    def setup_method(self):
        """Setup test environment"""
        reset_logger()
        if os.path.exists(config.LOG_FILE):
            os.remove(config.LOG_FILE)
            
    def test_multiple_calls_expose_credentials_repeatedly(self):
        """
        SECURITY TEST: Multiple API calls expose credentials multiple times
        
        Expected: PASS
        This ensures repeated operations do not leak credentials.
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
        
        # Credentials should appear 0 times, not 3 times
        assert key_occurrences == 0, (
            f"SECURITY VIOLATION: API key appears {key_occurrences} times in logs! "
            "Each occurrence increases the risk of credential leakage."
        )
        
        assert secret_occurrences == 0, (
            f"SECURITY VIOLATION: API secret appears {secret_occurrences} times in logs! "
            "Each occurrence increases the risk of credential leakage."
        )


class TestErrorPath:
    """Ensure errors do not leak credentials"""

    def setup_method(self):
        reset_logger()
        if os.path.exists(config.LOG_FILE):
            os.remove(config.LOG_FILE)
        self.service = SMSService(
            api_key="ERR_KEY_111222",
            api_secret="ERR_SECRET_333444",
        )

    def test_error_path_does_not_leak_credentials(self):
        # Trigger validation error to exercise error logging path
        self.service.send_verification_code("123", "123456")
        with open(config.LOG_FILE, 'r', encoding='utf-8') as f:
            log_content = f.read()
        assert "ERR_KEY_111222" not in log_content
        assert "ERR_SECRET_333444" not in log_content


class TestRedactionFilter:
    """Verify redaction filter updates with new credentials"""

    def setup_method(self):
        reset_logger()
        if os.path.exists(config.LOG_FILE):
            os.remove(config.LOG_FILE)

    def test_filter_updates_with_new_credentials(self):
        service1 = SMSService(api_key="KEY1_PROD_12345", api_secret="SECRET1_PROD_ABCDE")
        service1.send_verification_code("+8613800001111", "111222")

        service2 = SMSService(api_key="KEY2_PROD_67890", api_secret="SECRET2_PROD_FGHIJ")
        service2.send_verification_code("+8613800003333", "333444")

        with open(config.LOG_FILE, 'r', encoding='utf-8') as f:
            log_content = f.read()

        assert "KEY1_PROD_12345" not in log_content
        assert "KEY2_PROD_67890" not in log_content
        assert "SECRET1_PROD_ABCDE" not in log_content
        assert "SECRET2_PROD_FGHIJ" not in log_content

        assert mask_value("KEY2_PROD_67890", keep_start=4, keep_end=4) in log_content
        assert mask_value("SECRET2_PROD_FGHIJ", keep_start=0, keep_end=0) in log_content

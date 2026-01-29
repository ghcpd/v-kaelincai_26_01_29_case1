"""
Unit tests for SMS Service functionality

These tests verify the basic functionality of the SMS service
and demonstrate the expected behavior.
"""

import os
import pytest
from src.sms_service import SMSService


class TestSMSServiceFunctionality:
    """Test suite for SMS service basic functionality"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.service = SMSService(
            api_key="TEST_API_KEY_123",
            api_secret="TEST_SECRET_456"
        )
        
    def test_service_initialization(self):
        """Test that service initializes with correct credentials"""
        assert self.service.api_key == "TEST_API_KEY_123"
        assert self.service.api_secret == "TEST_SECRET_456"
        
    def test_send_verification_code_success(self):
        """Test successful SMS sending"""
        result = self.service.send_verification_code("+8613812341234", "123456")
        
        assert result["success"] is True
        assert result["message"] == "Verification code sent successfully"
        assert result["phone"] == "+8613812341234"
        assert "timestamp" in result
        
    def test_send_verification_code_invalid_phone(self):
        """Test SMS sending with invalid phone number"""
        result = self.service.send_verification_code("123", "123456")
        
        assert result["success"] is False
        assert "Failed to send verification code" in result["message"]
        
    def test_send_verification_code_invalid_code(self):
        """Test SMS sending with invalid verification code"""
        result = self.service.send_verification_code("+8613812341234", "12")
        
        assert result["success"] is False
        assert "Invalid verification code format" in result["message"]
        
    def test_get_credentials_info(self):
        """Test credentials retrieval"""
        creds = self.service.get_credentials_info()
        
        assert creds["api_key"] == "TEST_API_KEY_123"
        assert creds["api_secret"] == "TEST_SECRET_456"
        assert "endpoint" in creds

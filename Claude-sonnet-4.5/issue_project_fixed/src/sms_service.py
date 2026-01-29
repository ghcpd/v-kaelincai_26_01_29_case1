"""
SMS Service Module - User Registration Verification Code Sender (FIXED)

This module provides functionality to send SMS verification codes 
to users during the registration process.

SECURITY FIX: This implementation has been fixed to prevent credential
leakage in logs. Sensitive information is never logged in plain text.
"""

import logging
import os
import time
from typing import Dict, Optional
from src import config


class SMSService:
    """
    Service class for sending SMS verification codes via third-party API
    
    Security Enhancement: Implements secure logging practices to prevent
    credential exposure while maintaining useful debugging information.
    """
    
    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        """
        Initialize SMS service with API credentials
        
        Args:
            api_key: API key for SMS service provider
            api_secret: API secret for SMS service provider
        """
        self.api_key = api_key or config.SMS_API_KEY
        self.api_secret = api_secret or config.SMS_API_SECRET
        self.api_endpoint = config.SMS_API_ENDPOINT
        
        # Setup logging
        self._setup_logging()
    
    def _setup_logging(self):
        """Configure logging for the service"""
        # Ensure logs directory exists
        os.makedirs("logs", exist_ok=True)
        
        # Configure logger
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(getattr(logging, config.LOG_LEVEL))
        
        # File handler
        file_handler = logging.FileHandler(config.LOG_FILE, mode='a')
        file_handler.setLevel(logging.INFO)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers if not already added
        if not self.logger.handlers:
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
    
    def _mask_credential(self, credential: str, show_prefix: int = 3) -> str:
        """
        Mask sensitive credential for safe logging
        
        Args:
            credential: The sensitive string to mask
            show_prefix: Number of characters to show before masking
            
        Returns:
            Masked credential string (e.g., "AK_****")
        """
        if not credential or len(credential) <= show_prefix:
            return "****"
        
        return credential[:show_prefix] + "****"
    
    def send_verification_code(self, phone_number: str, code: str) -> Dict[str, any]:
        """
        Send SMS verification code to specified phone number
        
        Args:
            phone_number: Target phone number
            code: Verification code to send
            
        Returns:
            Dict containing status and message
        """
        # SECURITY FIX: Log operation details WITHOUT exposing credentials
        # Only log non-sensitive operational information
        self.logger.info(
            f"Initiating SMS API call to send verification code to phone {phone_number}"
        )
        
        # For debugging purposes, we can log masked credentials if absolutely needed
        # But in this case, it's better to not log them at all
        self.logger.debug(
            f"Using API endpoint: {self.api_endpoint}"
        )
        
        # Simulate API call (mock implementation - no actual HTTP request)
        try:
            # In real implementation, this would make an HTTP request
            # For this demo, we simulate success
            response = self._mock_api_call(phone_number, code)
            
            self.logger.info(f"SMS sent successfully to {phone_number}")
            return {
                "success": True,
                "message": "Verification code sent successfully",
                "phone": phone_number,
                "timestamp": time.time()
            }
            
        except Exception as e:
            # SECURITY NOTE: Ensure error messages don't leak credentials either
            self.logger.error(f"Failed to send SMS to {phone_number}: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to send verification code: {str(e)}",
                "phone": phone_number
            }
    
    def _mock_api_call(self, phone_number: str, code: str) -> Dict:
        """
        Mock API call to SMS service provider
        (In production, this would use requests library to make HTTP call)
        
        Security Note: The actual HTTP request would include credentials in
        headers or request body, but they should NEVER be logged.
        """
        # Simulate API behavior
        if not phone_number or len(phone_number) < 10:
            raise ValueError("Invalid phone number")
        
        if not code or len(code) != 6:
            raise ValueError("Invalid verification code format")
        
        # Simulate successful response
        return {
            "status": "success",
            "message_id": f"msg_{int(time.time())}",
            "cost": 0.05
        }
    
    def get_credentials_info(self) -> Dict[str, str]:
        """
        Get API credentials information (for testing purposes)
        
        Returns:
            Dict with credential info
            
        Note: This method is for testing only. In production, consider
        whether you need to expose credentials at all.
        """
        return {
            "api_key": self.api_key,
            "api_secret": self.api_secret,
            "endpoint": self.api_endpoint
        }

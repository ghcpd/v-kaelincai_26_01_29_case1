"""
SMS Service Module - User Registration Verification Code Sender

This module provides functionality to send SMS verification codes 
to users during the registration process.

SECURITY FIX: This implementation removes credential logging vulnerability.
Credentials are never logged in plain text - only masked versions are used.
"""

import logging
import os
import time
from typing import Dict, Optional
from src import config


def mask_credential(credential: str, visible_chars: int = 4) -> str:
    """
    Mask a credential string for safe logging.
    
    Shows only the first few characters followed by asterisks.
    This allows for debugging (identifying which credential is used)
    without exposing the full sensitive value.
    
    Args:
        credential: The sensitive credential to mask
        visible_chars: Number of characters to show (default: 4)
        
    Returns:
        Masked string (e.g., "AK_l****" for "AK_live_abc123xyz789")
    """
    if not credential or not isinstance(credential, str):
        return "****"
    
    if len(credential) <= visible_chars:
        return "****"
    
    return credential[:visible_chars] + "****"


class SMSService:
    """
    Service class for sending SMS verification codes via third-party API
    
    Security: This implementation ensures that API credentials are never
    logged in plain text. All log messages use masked credential values.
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
    
    def send_verification_code(self, phone_number: str, code: str) -> Dict[str, any]:
        """
        Send SMS verification code to specified phone number
        
        Args:
            phone_number: Target phone number
            code: Verification code to send
            
        Returns:
            Dict containing status and message
        """
        # SECURITY FIX: Log only masked credentials for debugging purposes
        # This allows identifying which API key is being used without exposing
        # the full credential value
        masked_key = mask_credential(self.api_key)
        masked_secret = mask_credential(self.api_secret)
        
        self.logger.info(
            f"Calling SMS API with apiKey: {masked_key} and "
            f"apiSecret: {masked_secret} to send code to phone {phone_number}"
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
            # SECURITY: Ensure error messages don't leak credentials either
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
        """
        return {
            "api_key": self.api_key,
            "api_secret": self.api_secret,
            "endpoint": self.api_endpoint
        }

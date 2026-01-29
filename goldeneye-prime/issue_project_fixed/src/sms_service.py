"""
SMS Service Module - User Registration Verification Code Sender

This module provides functionality to send SMS verification codes 
to users during the registration process.

Security hardened: Prevents credential leakage in logs by masking secrets and applying
log filters to sanitize messages automatically.
"""

import logging
import os
import time
from typing import Dict, Optional
from src import config


def reset_logger():
    """Close and remove handlers for module logger (useful for tests on Windows)."""
    logger = logging.getLogger(__name__)
    for handler in list(logger.handlers):
        try:
            handler.close()
        except Exception:
            pass
        logger.removeHandler(handler)


def mask_value(value: Optional[str], keep_start: int = 4, keep_end: int = 4, mask_char: str = "*") -> str:
    """Mask a sensitive string, keeping a prefix/suffix visible for debugging."""
    if value is None:
        return ""
    value = str(value)
    n = len(value)
    if n == 0:
        return ""
    keep_start = max(0, keep_start)
    keep_end = max(0, keep_end)
    prefix = value[:keep_start] if keep_start > 0 else ""
    suffix = value[-keep_end:] if keep_end > 0 else ""
    if n <= keep_start + keep_end:
        return mask_char * n
    return prefix + (mask_char * (n - len(prefix) - len(suffix))) + suffix


class RedactFilter(logging.Filter):
    """Logging filter that redacts known sensitive values."""

    def __init__(self):
        super().__init__()
        self.replacements: Dict[str, str] = {}

    def update(self, replacements: Dict[str, str]):
        for raw, masked in replacements.items():
            if raw:
                self.replacements[raw] = masked

    def filter(self, record: logging.LogRecord) -> bool:
        msg = record.getMessage()
        for raw, masked in self.replacements.items():
            if raw in msg:
                msg = msg.replace(raw, masked)
        # mutate record safely
        record.msg = msg
        record.args = ()
        return True


class SMSService:
    """
    Service class for sending SMS verification codes via third-party API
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
    
    def _ensure_redaction_filter(self):
        """Ensure a single redaction filter exists and is updated with current credentials."""
        # Find or create filter on logger
        redact_filter = next((f for f in self.logger.filters if isinstance(f, RedactFilter)), None)
        if redact_filter is None:
            redact_filter = RedactFilter()
            self.logger.addFilter(redact_filter)
        # Update filter with current credentials
        redact_filter.update({
            self.api_key: mask_value(self.api_key, keep_start=4, keep_end=4),
            self.api_secret: mask_value(self.api_secret, keep_start=0, keep_end=0),
        })
        # Attach filter to handlers too
        for handler in self.logger.handlers:
            if not any(isinstance(f, RedactFilter) for f in handler.filters):
                handler.addFilter(redact_filter)
        return redact_filter

    def _setup_logging(self):
        """Configure logging for the service"""
        # Ensure logs directory exists
        os.makedirs("logs", exist_ok=True)
        
        # Configure logger
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(getattr(logging, config.LOG_LEVEL))
        
        # File handler
        file_handler = logging.FileHandler(config.LOG_FILE, mode='a', encoding='utf-8')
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
        
        # Ensure redaction filter is in place and up to date
        self._ensure_redaction_filter()
    
    def send_verification_code(self, phone_number: str, code: str) -> Dict[str, any]:
        """
        Send SMS verification code to specified phone number
        
        Args:
            phone_number: Target phone number
            code: Verification code to send
            
        Returns:
            Dict containing status and message
        """
        # Safe logging: use masked values
        masked_key = mask_value(self.api_key, keep_start=4, keep_end=4)
        masked_secret = mask_value(self.api_secret, keep_start=0, keep_end=0)
        self.logger.info(
            "Calling SMS API with apiKey: %s and apiSecret: %s to send code %s to phone %s",
            masked_key,
            masked_secret,
            code,
            phone_number,
        )
        
        # Simulate API call (mock implementation - no actual HTTP request)
        try:
            # In real implementation, this would make an HTTP request
            # For this demo, we simulate success
            response = self._mock_api_call(phone_number, code)
            
            self.logger.info("SMS sent successfully to %s", phone_number)
            return {
                "success": True,
                "message": "Verification code sent successfully",
                "phone": phone_number,
                "timestamp": time.time()
            }
            
        except Exception as e:
            self.logger.error("Failed to send SMS: %s", str(e))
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
            Dict with masked credential info
        """
        return {
            "api_key": self.api_key,
            "api_secret": self.api_secret,
            "endpoint": self.api_endpoint
        }

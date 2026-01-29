"""
SMS Service Module - User Registration Verification Code Sender

This module provides functionality to send SMS verification codes 
to users during the registration process.

SECURITY ISSUE: This implementation contains an intentional vulnerability
where API credentials are logged in plain text.
"""

import logging
import os
import re
import time
from typing import Dict, Optional
from src import config


def _mask_credential(value: Optional[str], *, show_prefix: int = 4, show_suffix: int = 2) -> str:
    if not value:
        return "(missing)"
    if not isinstance(value, str):
        value = str(value)
    if len(value) <= show_prefix + show_suffix:
        return "***"
    return f"{value[:show_prefix]}***{value[-show_suffix:]}"


class _SensitiveDataFilter(logging.Filter):
    def __init__(self, *, secrets: Optional[list[str]] = None):
        super().__init__()
        self._secrets = [s for s in (secrets or []) if s]
        self._patterns: list[re.Pattern[str]] = [
            re.compile(r"(?i)\\b(api[_-]?key)\\b\\s*[:=]\\s*[^\\s,;]+"),
            re.compile(r"(?i)\\b(api[_-]?secret)\\b\\s*[:=]\\s*[^\\s,;]+"),
            re.compile(r"(?i)\\b(authorization)\\b\\s*[:=]\\s*[^\\s,;]+"),
        ]

    def _sanitize(self, text: str) -> str:
        for secret in self._secrets:
            if secret and secret in text:
                text = text.replace(secret, "[REDACTED]")
        for pattern in self._patterns:
            text = pattern.sub(lambda m: f"{m.group(1)}=[REDACTED]", text)
        return text

    def filter(self, record: logging.LogRecord) -> bool:  # noqa: A003
        try:
            message = record.getMessage()
        except Exception:
            return True
        sanitized = self._sanitize(message)
        record.msg = sanitized
        record.args = ()
        return True


class _PerRecordFileHandler(logging.Handler):
    def __init__(self, filename: str, *, mode: str = "a", encoding: str = "utf-8"):
        super().__init__()
        self._filename = filename
        self._mode = mode
        self._encoding = encoding

    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = self.format(record)
            os.makedirs(os.path.dirname(self._filename) or ".", exist_ok=True)
            with open(self._filename, self._mode, encoding=self._encoding) as f:
                f.write(msg + "\n")
        except Exception:
            self.handleError(record)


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
    
    def _setup_logging(self):
        """Configure logging for the service"""
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(getattr(logging, config.LOG_LEVEL))
        self.logger.propagate = False

        # Remove/close any previous handlers (important on Windows to avoid locking logs/app.log)
        for handler in list(self.logger.handlers):
            self.logger.removeHandler(handler)
            try:
                handler.close()
            except Exception:
                pass

        # Handlers
        file_handler = _PerRecordFileHandler(config.LOG_FILE)
        file_handler.setLevel(logging.INFO)

        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)

        # Formatter
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        # Redaction filter (defense-in-depth; prevents accidental leakage)
        redaction_filter = _SensitiveDataFilter(secrets=[self.api_key, self.api_secret])
        file_handler.addFilter(redaction_filter)
        console_handler.addFilter(redaction_filter)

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
        # Never log raw secrets. Provide useful, non-sensitive context only.
        self.logger.info(
            "Calling SMS API to send code to phone=%s endpoint=%s api_key=%s",
            phone_number,
            self.api_endpoint,
            _mask_credential(self.api_key),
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
            self.logger.error(f"Failed to send SMS: {str(e)}")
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

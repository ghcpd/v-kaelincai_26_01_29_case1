"""
SMS Service Module - User Registration Verification Code Sender

This module provides functionality to send SMS verification codes 
to users during the registration process.

SECURITY FIX: This implementation prevents API credentials from being logged,
mitigating CWE-532 (Information Exposure Through Log Files).
"""

import logging
import os
import re
import time
from typing import Dict, Optional
from src import config


def mask_value(value: Optional[str], visible_prefix: int = 4, visible_suffix: int = 0, mask_char: str = "*") -> str:
    """
    Mask a sensitive string value to avoid exposing full credentials in logs.

    Examples:
        mask_value("SENSITIVE_KEY_987654", 6) -> "SENSIT***"
        mask_value("Secret_456def789ghi", 2, 2) -> "Se***********hi"
    """
    if value is None:
        return "<none>"
    value_str = str(value)
    if len(value_str) <= visible_prefix + visible_suffix:
        return mask_char * len(value_str)
    prefix = value_str[:visible_prefix]
    suffix = value_str[-visible_suffix:] if visible_suffix else ""
    return f"{prefix}{mask_char * (len(value_str) - len(prefix) - len(suffix))}{suffix}"


def build_redaction_patterns(secrets: Dict[str, str]):
    """
    Build a list of (pattern, replacement) tuples for known secrets and generic tokens.

    This includes:
      - Exact matches for known secrets
      - Generic patterns for common API key/secret shapes to provide defense-in-depth
    """
    patterns = []
    for original, masked in secrets.items():
        if original:
            # Escape for literal replacement
            patterns.append((re.escape(original), masked))
    # Generic defensive patterns (heuristics) — avoid over-masking benign text
    generic_patterns = [
        (r"AK_[A-Za-z0-9_]{6,}", "AK_****"),  # e.g., AK_live_abc123xyz789
        (r"Secret_[A-Za-z0-9_]{4,}", "Secret_****"),
        (r"SENSITIVE_[A-Za-z0-9_]{4,}", "SENSITIVE_****"),
        (r"PROD_KEY_[A-Za-z0-9_]{4,}", "PROD_KEY_****"),
        (r"PROD_SECRET_[A-Za-z0-9_]{4,}", "PROD_SECRET_****"),
    ]
    patterns.extend(generic_patterns)
    return patterns


class RedactSecretsFilter(logging.Filter):
    """
    Logging filter that redacts known secrets from log records.

    It performs a best-effort, in-place sanitization of the log record message.
    """

    def __init__(self, secrets: Dict[str, str]):
        super().__init__()
        self.patterns = build_redaction_patterns(secrets)

    def filter(self, record: logging.LogRecord) -> bool:  # pragma: no cover (covered via integration tests)
        try:
            msg = record.getMessage()
        except Exception:
            msg = getattr(record, "msg", "")
        sanitized = msg
        for pattern, replacement in self.patterns:
            try:
                sanitized = re.sub(pattern, replacement, sanitized)
            except re.error:
                # Fallback: literal replace if regex fails
                sanitized = sanitized.replace(pattern, replacement)
        # Mutate record to ensure downstream formatters/handlers use sanitized content
        record.msg = sanitized
        record.args = ()
        record.message = sanitized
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
    
    def _setup_logging(self):
        """Configure logging for the service with secret redaction"""
        # Ensure logs directory exists
        os.makedirs(os.path.dirname(config.LOG_FILE) or "logs", exist_ok=True)
        
        # Configure logger (module-level logger to share filters/handlers)
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(getattr(logging, config.LOG_LEVEL))
        
        # Redaction filter aware of current credentials
        secrets_map = {
            self.api_key: mask_value(self.api_key, visible_prefix=4),
            self.api_secret: mask_value(self.api_secret, visible_prefix=2, visible_suffix=2),
            # Also include defaults from config to cover other instances
            getattr(config, "SMS_API_KEY", None): mask_value(getattr(config, "SMS_API_KEY", None), visible_prefix=4),
            getattr(config, "SMS_API_SECRET", None): mask_value(getattr(config, "SMS_API_SECRET", None), visible_prefix=2, visible_suffix=2),
        }
        redaction_filter = RedactSecretsFilter(secrets_map)
        
        # Handlers (avoid duplicates)
        if not self.logger.handlers:
            file_handler = logging.FileHandler(config.LOG_FILE, mode='a', encoding='utf-8')
            file_handler.setLevel(logging.INFO)
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            file_handler.setFormatter(formatter)
            console_handler.setFormatter(formatter)
            
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
        
        # Ensure all handlers (existing or new) use redaction
        for handler in self.logger.handlers:
            # Avoid adding duplicate filters of the same type with identical patterns
            if not any(isinstance(flt, RedactSecretsFilter) for flt in handler.filters):
                handler.addFilter(redaction_filter)
        
        # Also add filter to logger itself (covers child handlers not attached yet)
        if not any(isinstance(flt, RedactSecretsFilter) for flt in self.logger.filters):
            self.logger.addFilter(redaction_filter)
    
    def send_verification_code(self, phone_number: str, code: str) -> Dict[str, any]:
        """
        Send SMS verification code to specified phone number
        
        Args:
            phone_number: Target phone number
            code: Verification code to send
            
        Returns:
            Dict containing status and message
        """
        # Log with masked credentials only (never log raw secrets)
        masked_key = mask_value(self.api_key, visible_prefix=4)
        masked_secret = mask_value(self.api_secret, visible_prefix=2, visible_suffix=2)
        masked_code = mask_value(code, visible_prefix=2, visible_suffix=0) if code else "<empty>"
        
        self.logger.info(
            "Calling SMS API at %s using credentials (apiKey=%s, apiSecret=%s) to send code %s to phone %s",
            self.api_endpoint,
            masked_key,
            masked_secret,
            masked_code,
            phone_number,
        )
        
        # Simulate API call (mock implementation - no actual HTTP request)
        try:
            response = self._mock_api_call(phone_number, code)
            
            self.logger.info("SMS sent successfully to %s (message_id=%s)", phone_number, response.get("message_id"))
            return {
                "success": True,
                "message": "Verification code sent successfully",
                "phone": phone_number,
                "timestamp": time.time()
            }
            
        except Exception as e:
            # Ensure exceptions do not leak secrets either
            safe_error = self._sanitize_error(e)
            self.logger.error("Failed to send SMS to %s: %s", phone_number, safe_error)
            return {
                "success": False,
                "message": f"Failed to send verification code: {safe_error}",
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
    
    def _sanitize_error(self, error: Exception) -> str:
        """Convert exception to a safe string without leaking secrets."""
        raw = str(error)
        sanitized = raw
        for secret_candidate in filter(None, [self.api_key, self.api_secret, getattr(config, "SMS_API_KEY", None), getattr(config, "SMS_API_SECRET", None)]):
            sanitized = sanitized.replace(secret_candidate, "***")
        return sanitized
    
    def get_credentials_info(self) -> Dict[str, str]:
        """
        Get API credentials information (for testing purposes)
        
        Returns:
            Dict with raw credential info (intended ONLY for controlled test usage)
        """
        return {
            "api_key": self.api_key,
            "api_secret": self.api_secret,
            "endpoint": self.api_endpoint
        }

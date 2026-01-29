"""SMS service implementation with secure logging."""

from __future__ import annotations

import logging
import os
from typing import Iterable, Mapping

from .config import API_ENDPOINT, API_KEY, API_SECRET

REDACTION = "[REDACTED]"


def _project_root() -> str:
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _default_log_path() -> str:
    return os.path.join(_project_root(), "logs", "app.log")


def mask_secret(value: object, visible: int = 2) -> str:
    """Mask a secret while preserving a small number of leading/trailing chars."""
    if value is None:
        return ""
    text = str(value)
    if len(text) <= visible * 2:
        return "*" * len(text)
    return f"{text[:visible]}***{text[-visible:]}"


def _redact_text(text: str, secrets: Iterable[str]) -> str:
    redacted = text
    for secret in secrets:
        if secret:
            redacted = redacted.replace(secret, REDACTION)
    return redacted


def _redact_value(value: object, secrets: Iterable[str]) -> object:
    if isinstance(value, str):
        return _redact_text(value, secrets)
    if isinstance(value, bytes):
        return _redact_text(value.decode("utf-8", errors="ignore"), secrets)
    if isinstance(value, Mapping):
        return {k: _redact_value(v, secrets) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        converted = [_redact_value(v, secrets) for v in value]
        return type(value)(converted)
    return value


class SensitiveDataFilter(logging.Filter):
    """Redacts sensitive values from log messages and arguments."""

    def __init__(self, secrets: Iterable[str]) -> None:
        super().__init__()
        self._secrets = [s for s in secrets if s]

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            if isinstance(record.msg, str):
                record.msg = _redact_text(record.msg, self._secrets)
            if record.args:
                if isinstance(record.args, tuple):
                    record.args = tuple(
                        _redact_value(arg, self._secrets) for arg in record.args
                    )
                else:
                    record.args = _redact_value(record.args, self._secrets)
        except Exception:
            record.msg = "Log redaction failed"
            record.args = ()
        return True


def _build_logger(api_key: str, api_secret: str) -> logging.Logger:
    logger = logging.getLogger("src.sms_service")
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    log_path = os.environ.get("SMS_LOG_PATH", _default_log_path())
    os.makedirs(os.path.dirname(log_path), exist_ok=True)

    handler = logging.FileHandler(log_path, encoding="utf-8")
    formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    handler.addFilter(SensitiveDataFilter([api_key, api_secret]))

    logger.addHandler(handler)
    logger.propagate = False
    return logger


class SMSService:
    """Service for sending verification codes via SMS."""

    def __init__(self, api_key: str = API_KEY, api_secret: str = API_SECRET) -> None:
        self.api_key = api_key
        self.api_secret = api_secret
        self.endpoint = API_ENDPOINT
        self.logger = _build_logger(api_key, api_secret)

    def send_verification_code(self, phone_number: str, code: str) -> dict:
        if not phone_number or not code:
            raise ValueError("phone_number and code are required")

        masked_key = mask_secret(self.api_key)
        self.logger.info(
            "Sending verification code to %s using api_key=%s",
            phone_number,
            masked_key,
        )

        response = {
            "status": "sent",
            "to": phone_number,
            "code": code,
            "endpoint": self.endpoint,
        }

        self.logger.info(
            "SMS API responded with status=%s for to=%s",
            response["status"],
            phone_number,
        )
        return response

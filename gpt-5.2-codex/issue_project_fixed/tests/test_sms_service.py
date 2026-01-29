import os

import pytest

from src.sms_service import SMSService, mask_secret


@pytest.fixture(autouse=True)
def _clean_log_file():
    log_path = os.environ.get("SMS_LOG_PATH")
    if not log_path:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        log_path = os.path.join(base_dir, "logs", "app.log")

    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    if os.path.exists(log_path):
        os.remove(log_path)
    yield


def test_send_returns_expected_payload():
    service = SMSService()
    result = service.send_verification_code("+8613812341234", "123456")
    assert result["status"] == "sent"
    assert result["to"] == "+8613812341234"
    assert result["code"] == "123456"


def test_invalid_inputs_raise():
    service = SMSService()
    with pytest.raises(ValueError):
        service.send_verification_code("", "123456")
    with pytest.raises(ValueError):
        service.send_verification_code("+8613812341234", "")


def test_mask_secret_hides_sensitive_values():
    masked = mask_secret("SENSITIVE_KEY_987654")
    assert "SENSITIVE_KEY_987654" not in masked
    assert masked.startswith("SE")


def test_log_file_is_created():
    service = SMSService()
    service.send_verification_code("+8613812341234", "123456")
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    log_path = os.path.join(base_dir, "logs", "app.log")
    assert os.path.exists(log_path)


def test_multiple_sends_work():
    service = SMSService()
    for _ in range(3):
        result = service.send_verification_code("+8613812341234", "123456")
        assert result["status"] == "sent"

import os

from src.config import API_KEY, API_SECRET
from src.sms_service import SMSService


def _read_log_contents() -> str:
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    log_path = os.path.join(base_dir, "logs", "app.log")
    if not os.path.exists(log_path):
        return ""
    with open(log_path, "r", encoding="utf-8") as file:
        return file.read()


def _clear_log():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    log_path = os.path.join(base_dir, "logs", "app.log")
    if os.path.exists(log_path):
        os.remove(log_path)


def test_api_key_not_in_logs():
    _clear_log()
    service = SMSService()
    service.send_verification_code("+8613812341234", "123456")
    logs = _read_log_contents()
    assert API_KEY not in logs


def test_api_secret_not_in_logs():
    _clear_log()
    service = SMSService()
    service.send_verification_code("+8613812341234", "123456")
    logs = _read_log_contents()
    assert API_SECRET not in logs


def test_credentials_masked_if_referenced():
    _clear_log()
    service = SMSService()
    service.send_verification_code("+8613812341234", "123456")
    logs = _read_log_contents()
    assert "api_key=" in logs
    assert "***" in logs


def test_multiple_operations_no_leakage():
    _clear_log()
    service = SMSService()
    for _ in range(5):
        service.send_verification_code("+8613812341234", "123456")
    logs = _read_log_contents()
    assert API_KEY not in logs
    assert API_SECRET not in logs


def test_log_file_exists_and_is_safe():
    _clear_log()
    service = SMSService()
    service.send_verification_code("+8613812341234", "123456")
    logs = _read_log_contents()
    assert logs
    assert API_KEY not in logs
    assert API_SECRET not in logs

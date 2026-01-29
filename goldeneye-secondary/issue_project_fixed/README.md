# SMS Verification Service (Fixed Version)

A secure SMS verification code service with **credential protection** - API keys and secrets are never logged in plain text.

## Security Fix Applied

This project fixes the **CWE-532: Information Exposure Through Log Files** vulnerability where API credentials were being logged in plain text. The fix implements credential masking to prevent sensitive data exposure while maintaining useful logging for debugging.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run All Tests

```bash
pytest tests/ -v
```

Expected output:
```
tests/test_sms_service.py::TestSMSServiceFunctionality::test_service_initialization PASSED
tests/test_sms_service.py::TestSMSServiceFunctionality::test_send_verification_code_success PASSED
tests/test_sms_service.py::TestSMSServiceFunctionality::test_send_verification_code_invalid_phone PASSED
tests/test_sms_service.py::TestSMSServiceFunctionality::test_send_verification_code_invalid_code PASSED
tests/test_sms_service.py::TestSMSServiceFunctionality::test_get_credentials_info PASSED
tests/test_log_security.py::TestLogSecurity::test_api_key_not_in_logs PASSED
tests/test_log_security.py::TestLogSecurity::test_api_secret_not_in_logs PASSED
tests/test_log_security.py::TestLogSecurity::test_credentials_should_be_masked PASSED
tests/test_log_security.py::TestLogSecurity::test_log_file_permissions PASSED
tests/test_log_security.py::TestMultipleOperationsLeakage::test_multiple_calls_expose_credentials_repeatedly PASSED
```

### 3. Verify Log Security

```bash
type logs\app.log
```

You should see logs like:
```
2026-01-29 10:30:45 - src.sms_service - INFO - Calling SMS API with apiKey: SENS**** and apiSecret: SENS**** to send code to phone +8613812341234
```

**Notice:** API credentials are masked (`SENS****`), not exposed in plain text.

## Usage

```python
from src.sms_service import SMSService

# Initialize service with credentials
service = SMSService(
    api_key="your_api_key_here",
    api_secret="your_api_secret_here"
)

# Send verification code
result = service.send_verification_code("+8613812341234", "123456")

if result["success"]:
    print(f"Code sent to {result['phone']}")
else:
    print(f"Error: {result['message']}")
```

## Security Improvements

1. **Credential Masking**: All API credentials are masked before logging using the `mask_credential()` function
2. **No Plain Text Secrets**: Neither API key nor API secret appears in logs in plain text
3. **Safe for Debugging**: Masked credentials (e.g., `SENS****`) still allow identifying which credential is in use
4. **Error Path Security**: Error handling also uses masked credentials to prevent leakage in exception scenarios

## Project Structure

```
issue_project_fixed/
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration settings
│   └── sms_service.py         # FIXED SMS service (with credential masking)
├── tests/
│   ├── __init__.py
│   ├── test_sms_service.py    # Functional tests (5 tests)
│   └── test_log_security.py   # Security tests (10 tests)
├── logs/                      # Log files (NO credentials in plain text)
├── requirements.txt
├── README.md                  # This file
├── SOLUTION.md                # Detailed fix explanation
├── run_tests.bat              # Test runner script
└── .gitignore
```

## Testing

### Run All Tests
```bash
pytest tests/ -v
```

### Run Security Tests Only
```bash
pytest tests/test_log_security.py -v
```

### Run Functional Tests Only
```bash
pytest tests/test_sms_service.py -v
```

## Environment Variables

You can configure API credentials via environment variables:

```bash
set SMS_API_KEY=your_api_key
set SMS_API_SECRET=your_api_secret
```

## License

Internal use only.

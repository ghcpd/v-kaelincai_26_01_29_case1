# SMS Verification Service - Security Issue Demo

## Project Overview

This project demonstrates a **credential leakage vulnerability** in a user registration system that sends SMS verification codes. The vulnerability is intentionally planted to illustrate a common security mistake: logging sensitive API credentials in plain text.

## Scenario

**Background**: A user registration system integrates with a third-party SMS service (like Twilio or Aliyun SMS) to send verification codes.

**Security Issue**: The developer added detailed logging for debugging purposes. Each time the SMS API is called, the system logs the complete API key and secret in plain text to `logs/app.log`.

**Risk**: These logs can be accessed by operations staff, developers, and testers. Log files may also be synced to cloud-based log analysis services, exposing credentials to dozens of people and increasing the risk of external leakage.

## Project Structure

```
issue_project/
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration and credentials
│   └── sms_service.py          # SMS service with INTENTIONAL vulnerability
├── tests/
│   ├── __init__.py
│   ├── test_sms_service.py     # Functional tests (pass)
│   └── test_log_security.py    # Security tests (SHOULD FAIL)
├── logs/
│   └── app.log                 # Generated log file (contains sensitive data)
├── requirements.txt
├── README.md
├── KNOWN_ISSUE.md
├── run_tests.bat               # Windows test runner script
└── .gitignore
```

## Intentional Vulnerability

**Issue Type**: Secrets Exposure - Token/Credential Leakage (CWE-532: Information Exposure Through Log Files)

**Problem**: The SMS service implementation contains a logging vulnerability where sensitive API credentials are written to log files without any protection or masking.

## Setup and Running Tests

### Prerequisites
- Python 3.8+ installed
- Windows 11 (PowerShell)

### Quick Start

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run all tests**:
   ```bash
   run_tests.bat
   ```

   Or manually:
   ```bash
   pytest tests/ -v
   ```

3. **Run only security tests** (these should FAIL):
   ```bash
   pytest tests/test_log_security.py -v
   ```

4. **Inspect logs after running tests**:
   ```bash
   type logs\app.log
   ```

## Expected Test Results

### Functional Tests (Should PASS ✅)
- `tests/test_sms_service.py` - All tests pass
  - Service initialization
  - Successful SMS sending
  - Error handling for invalid inputs

### Security Tests (Should FAIL ❌)
- `tests/test_log_security.py` - All tests should fail, demonstrating:
  - `test_api_key_not_in_logs` - API key found in plain text
  - `test_api_secret_not_in_logs` - API secret found in plain text  
  - `test_credentials_should_be_masked` - Credentials not masked
  - `test_multiple_calls_expose_credentials_repeatedly` - Repeated exposure

## Reproducing the Issue

1. Run the security tests:
   ```bash
   pytest tests/test_log_security.py::TestLogSecurity::test_api_key_not_in_logs -v
   ```

2. Observe the test FAILURE with error message:
   ```
   AssertionError: SECURITY VIOLATION: API key found in plain text in log file!
   ```

3. Check the log file:
   ```bash
   type logs\app.log
   ```

4. You will see entries like:
   ```
   2026-01-29 10:30:45 - Calling SMS API with apiKey: SENSITIVE_KEY_987654 
   and apiSecret: SENSITIVE_SECRET_abcdef to send code 123456 to phone +8613812341234
   ```

## Trigger Conditions

**Condition**: Any call to `send_verification_code()` method
**Actual Behavior**: API credentials logged in plain text to file system
**Expected Behavior**: Credentials should never appear in logs, or at minimum should be masked

## Impact

- **Confidentiality Breach**: API credentials exposed to anyone with log access
- **Unauthorized Access**: Leaked credentials can be used to send spam SMS
- **Financial Loss**: Abuse of SMS quota leading to unexpected charges
- **Compliance Violation**: Violates security standards (PCI DSS, SOC 2, etc.)
- **Reputation Damage**: Service suspension by SMS provider

## Additional Notes

- The project uses mock API calls (no real SMS sent)
- Log files persist after tests for manual inspection
- Tests are designed to be clear and educational

## License

MIT License - For educational and demonstration purposes only.

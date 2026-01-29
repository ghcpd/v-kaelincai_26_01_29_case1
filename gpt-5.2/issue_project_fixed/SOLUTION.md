# Solution: Prevent API Credential Leakage in Logs

## Problem Analysis

The SMS verification service wrote highly sensitive authentication material (API key and API secret) into application logs during normal operations. This is a classic **Secrets Exposure** issue (CWE-532) and can lead to credential theft and unauthorized API usage.

## Root Cause

1. **Unsafe log message construction**: `send_verification_code()` logged a message that directly interpolated `self.api_key` and `self.api_secret`.
2. **No sanitization layer**: The logging pipeline had no filter/formatter logic to redact secrets if they accidentally appeared in messages.
3. **Operational side-effect (Windows)**: Using a long-lived file handler can keep `logs/app.log` open across tests, which may prevent the file from being deleted between test cases.

## Solution Approach

A defense-in-depth approach was implemented:

- **Primary fix**: Remove raw credentials from log statements entirely.
- **Secondary control**: Add a logging filter that redacts common credential patterns and also removes any configured secret values if they appear.
- **Reliability improvement**: Use a log handler that does not keep the log file handle open between writes (important for repeated test runs on Windows).

## Implementation Details

Key changes are in [src/sms_service.py](src/sms_service.py):

- The log line that previously included `apiKey`/`apiSecret` now logs only safe context (phone number, endpoint, and a **masked** API key).
- A `_SensitiveDataFilter` sanitizes log records by:
  - replacing known secret values with `[REDACTED]`
  - redacting values following common tokens like `apiKey=...`, `apiSecret=...`, and `Authorization=...`
- A `_PerRecordFileHandler` writes each log record by opening the file, appending, and closing it immediately. This prevents persistent file locks that can interfere with test setup/cleanup.

Additionally, [src/config.py](src/config.py) no longer contains hardcoded default credentials; it reads `SMS_API_KEY` and `SMS_API_SECRET` from environment variables (or callers can pass credentials explicitly to `SMSService`).

## Verification

Run the test suite:

```bash
pytest tests/ -v
```

Then inspect the log output:

```bash
type logs\app.log
```

Expected results:

- No occurrences of raw values like `SENSITIVE_KEY_987654`, `SENSITIVE_SECRET_abcdef`, `PROD_KEY_xyz789`, `PROD_SECRET_123abc`.
- Log messages remain useful for operations/debugging.

## Security Best Practices (Recommendations)

- Treat logs as potentially accessible to many systems/users; never log secrets.
- Prefer structured logging with explicit allowlisted fields.
- Use centralized redaction as a backstop (filters), but don’t rely on it as the only control.
- Consider secret scanning in CI for log fixtures and build artifacts.

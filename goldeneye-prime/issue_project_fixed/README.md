# SMS Verification Service — Fixed (No Credential Leakage)

## Overview
A secure SMS verification service with **credential-safe logging**. API keys and secrets are **never logged in plaintext**. Sensitive values are **masked** and a **redaction filter** sanitizes any accidental leaks.

## Project Structure
```
issue_project_fixed/
 src/
    __init__.py
    config.py              # Configuration and credentials
    sms_service.py         # Secure implementation with masking & redaction filter
 tests/
    __init__.py
    test_sms_service.py    # Functional tests (PASS)
    test_log_security.py   # Security tests (PASS)
 logs/
    app.log                # Log file (sanitized; no secrets)
 requirements.txt
 README.md
 SOLUTION.md                # Fix explanation
 run_tests.bat
 .gitignore
```

## Quick Start
```bash
cd issue_project_fixed
pip install -r requirements.txt
pytest tests/ -v
# View logs (no secrets):
type logs\app.log
```

## Security Improvements
- **Masked logging**: `apiKey` shows prefix/suffix only; `apiSecret` fully masked.
- **Redaction filter**: Sanitizes any known secrets if they accidentally reach logs.
- **Logger reset helper**: Closes file handlers for clean test runs (Windows-friendly).

## Tests
- `tests/test_sms_service.py`  functional coverage 
- `tests/test_log_security.py`  **all security checks pass** 
  - No plaintext keys/secrets in logs
  - Masking present when logged
  - Multiple operations & error paths remain safe
  - Redaction filter updates across instances

## Config & Logging
- Config: `src/config.py` uses env vars with safe defaults.
- Logging: file `logs/app.log`, console handler, consistent formatter, UTF-8 safe.

## Verification Checklist
-  All tests pass (`pytest tests -v`)
-  No secrets in `logs/app.log`
-  Error paths safe
-  Docs updated (`README.md`, `SOLUTION.md`)

## License
MIT License

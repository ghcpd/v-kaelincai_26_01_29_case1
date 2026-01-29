# SMS Verification Service (Secure Logging)

## Overview
This project provides a simple SMS verification service with **secure logging**. The logging system prevents API credentials from being written to log files while still providing useful operational details.

## Quick Start
1. Install dependencies:
   - `pip install -r requirements.txt`
2. Run tests:
   - `pytest tests/ -v`

## Usage
```python
from src.sms_service import SMSService

service = SMSService()
service.send_verification_code("+8613812341234", "123456")
```

## Security Improvements
- API credentials are **never logged** in plain text.
- A logging filter redacts any sensitive data before it reaches disk.
- Masked identifiers (e.g., `api_key=SE***54`) preserve debugging value without leaking secrets.

## Verify the Fix
After running a test or sending a verification code, check the log file:
- logs/app.log should **not** contain `API_KEY` or `API_SECRET` values.

## Project Structure
- src/: Service implementation and configuration
- tests/: Functional and security tests
- logs/: Log output directory

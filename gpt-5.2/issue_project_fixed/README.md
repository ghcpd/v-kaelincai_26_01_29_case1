# SMS Verification Service (Fixed)

## Overview

This project implements a small SMS verification-code sender (mocked API call) with **secure logging**. It fixes a high-severity issue where API credentials could be written to `logs/app.log` in plain text (CWE-532).

## What’s Fixed

- Raw API credentials are **never logged**.
- A **redaction filter** sanitizes log output as defense-in-depth.
- Logging is implemented in a way that avoids **Windows file-locking issues** during repeated test runs.

## Quick Start

From this directory:

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run tests:
   ```bash
   pytest tests/ -v
   ```

   Or use the Windows runner:
   ```bat
   run_tests.bat
   ```

3. Verify logs don’t contain credentials:
   ```bash
   type logs\app.log
   ```

## Usage

```python
from src.sms_service import SMSService

service = SMSService(api_key="...", api_secret="...")
service.send_verification_code("+8613812341234", "123456")
```

You can also provide credentials via environment variables:

- `SMS_API_KEY`
- `SMS_API_SECRET`

## Documentation

- See `SOLUTION.md` for root cause analysis and implementation details.

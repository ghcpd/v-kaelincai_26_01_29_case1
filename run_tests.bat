@echo off
REM Windows batch script to run tests for SMS Service Security Demo
REM This script installs dependencies and runs pytest

echo ========================================
echo SMS Service Security Test Runner
echo ========================================
echo.

echo [1/3] Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    exit /b 1
)
echo.

echo [2/3] Running all tests...
echo.
pytest tests/ -v --tb=short
set TEST_RESULT=%errorlevel%
echo.

echo [3/3] Test Summary
echo ========================================
if %TEST_RESULT% equ 0 (
    echo All tests PASSED
    echo Note: Security tests SHOULD FAIL to demonstrate the vulnerability
) else (
    echo Some tests FAILED
    echo Expected: Security tests should FAIL demonstrating credential leakage
    echo Check logs/app.log to see exposed credentials
)
echo.

echo Log file location: %CD%\logs\app.log
echo.
echo To view logs, run: type logs\app.log
echo.

exit /b %TEST_RESULT%

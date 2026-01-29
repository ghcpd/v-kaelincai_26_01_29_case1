@echo off
echo ========================================
echo Running SMS Service Tests
echo ========================================
echo.

cd /d "%~dp0"

echo Installing dependencies...
pip install -r requirements.txt

echo.
echo ========================================
echo Running All Tests
echo ========================================
pytest tests/ -v

echo.
echo ========================================
echo Test Run Complete
echo ========================================
pause

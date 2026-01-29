"""
Configuration module for SMS service
"""
import os

# SMS API Configuration - Simulating third-party SMS service credentials
SMS_API_KEY = os.getenv("SMS_API_KEY", "AK_live_abc123xyz789")
SMS_API_SECRET = os.getenv("SMS_API_SECRET", "Secret_456def789ghi")
SMS_API_ENDPOINT = "https://api.sms-service.example.com/v1/send"

# Logging Configuration
LOG_FILE = "logs/app.log"
LOG_LEVEL = "INFO"

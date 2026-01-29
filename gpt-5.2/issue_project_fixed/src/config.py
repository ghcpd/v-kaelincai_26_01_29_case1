"""
Configuration module for SMS service
"""
import os

# SMS API Configuration
# Credentials must come from the environment (or be provided explicitly to SMSService).
SMS_API_KEY = os.getenv("SMS_API_KEY", "")
SMS_API_SECRET = os.getenv("SMS_API_SECRET", "")
SMS_API_ENDPOINT = "https://api.sms-service.example.com/v1/send"

# Logging Configuration
LOG_FILE = "logs/app.log"
LOG_LEVEL = "INFO"

# 🔐 Smart Vision Sentinel - Private Credentials

**⚠️ CONFIDENTIAL - DO NOT SHARE PUBLICLY**

This file contains the actual credentials for the Smart Vision Sentinel system.

---

## Azure Custom Vision

```bash
ENDPOINT=https://southcentralus.api.cognitive.microsoft.com
PREDICTION_KEY=26a33723860043d2be8d686388177f57
TRAINING_KEY=26a33723860043d2be8d686388177f57
PROJECT_ID=20253808-76da-4fa7-9646-5e3c59fd4e2f
```

---

## Azure Blob Storage

```bash
ACCOUNT_NAME=mlcohort
STORAGE_ACCOUNT_KEY=6t+WKtUU0+XIvnzUdn5PPR66KsMuilQMT00qrFT7TVN+k7UAjtWE2nVX1ifJfAojR47re74OoTKv+AStpe1eGA==
CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=mlcohort;AccountKey=6t+WKtUU0+XIvnzUdn5PPR66KsMuilQMT00qrFT7TVN+k7UAjtWE2nVX1ifJfAojR47re74OoTKv+AStpe1eGA==;EndpointSuffix=core.windows.net
```

---

## Twilio SMS Credentials

```bash
TWILIO_ACCOUNT_SID=AC0cdf2c66ba460ed8afe692505b0c97b1
TWILIO_AUTH_TOKEN=6c0c6849c48a728e2774ccd3f8a6c1d8
TWILIO_PHONE_NUMBER=+18449400463
TO_PHONE_NUMBER=+14152657850
TWILIO_SMS_BODY=Package delivery detected at your doorstep! Check the app for details.
```

---

## Camera Configuration

```bash
SOURCE=rtsp://lagosland:Lag0s123@192.168.68.62/live
TIME_DELAY=10
MANUAL_MODE=0
```

---

## Complete .env File Format

Copy this entire section into your `.env` file:

```bash
# Azure Custom Vision
ENDPOINT=https://southcentralus.api.cognitive.microsoft.com
PREDICTION_KEY=26a33723860043d2be8d686388177f57
TRAINING_KEY=26a33723860043d2be8d686388177f57
PROJECT_ID=20253808-76da-4fa7-9646-5e3c59fd4e2f

# Azure Blob Storage
ACCOUNT_NAME=mlcohort
STORAGE_ACCOUNT_KEY=6t+WKtUU0+XIvnzUdn5PPR66KsMuilQMT00qrFT7TVN+k7UAjtWE2nVX1ifJfAojR47re74OoTKv+AStpe1eGA==
CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=mlcohort;AccountKey=6t+WKtUU0+XIvnzUdn5PPR66KsMuilQMT00qrFT7TVN+k7UAjtWE2nVX1ifJfAojR47re74OoTKv+AStpe1eGA==;EndpointSuffix=core.windows.net

# Twilio SMS
TWILIO_ACCOUNT_SID=AC0cdf2c66ba460ed8afe692505b0c97b1
TWILIO_AUTH_TOKEN=6c0c6849c48a728e2774ccd3f8a6c1d8
TWILIO_PHONE_NUMBER=+18449400463
TO_PHONE_NUMBER=+14152657850
TWILIO_SMS_BODY=Package delivery detected at your doorstep! Check the app for details.

# Camera Configuration
SOURCE=rtsp://lagosland:Lag0s123@192.168.68.62/live
TIME_DELAY=10
MANUAL_MODE=0
```

---

**Last Updated**: November 7, 2025
**Status**: Active credentials for production system

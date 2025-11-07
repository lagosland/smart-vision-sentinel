# 🚀 Smart Vision Sentinel - Setup & Running Instructions

This guide explains how to set up and run the Smart Vision Sentinel application with your real credentials.

---

## 📋 Prerequisites

- Python 3.7+
- Git
- Your credentials (see `CREDENTIALS_BACKUP.txt`)
- Camera (RTSP or USB)

---

## 🔧 Setup Process

### Step 1: Clone/Download the Repository

```bash
# If you haven't cloned yet
git clone https://github.com/yourusername/smart-vision-sentinel.git
cd smart-vision-sentinel
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure Credentials

**Option A: Copy from Example Template**

```bash
# Copy the example template
cp .env.example .env

# Edit with your favorite editor
nano .env
# or
code .env
# or
vim .env
```

**Option B: Use Your Backup File**

If you have your `CREDENTIALS_BACKUP.txt` file, manually create `.env`:

```bash
# Create new .env file
touch .env
nano .env
```

Then copy the credential values from `CREDENTIALS_BACKUP.txt` into the `.env` file using the format below.

---

## 📝 Creating Your .env File

Create a file named `.env` in the project root with this content:

```bash
# ============================================
# Azure Custom Vision Configuration
# ============================================
ENDPOINT=https://southcentralus.api.cognitive.microsoft.com
PREDICTION_KEY=YOUR_PREDICTION_KEY_HERE
TRAINING_KEY=YOUR_TRAINING_KEY_HERE
PROJECT_ID=YOUR_PROJECT_ID_HERE
PREDICTION_RESOURCE_ID=/subscriptions/YOUR_SUBSCRIPTION/resourceGroups/YOUR_RESOURCE_GROUP/providers/Microsoft.CognitiveServices/accounts/YOUR_ACCOUNT

# ============================================
# Azure Blob Storage Configuration
# ============================================
ACCOUNT_NAME=your_storage_account_name
STORAGE_ACCOUNT_KEY=your_storage_account_key_here
CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=YOUR_ACCOUNT;AccountKey=YOUR_KEY;EndpointSuffix=core.windows.net

# ============================================
# Camera/Video Source Configuration
# ============================================
# For RTSP: rtsp://username:password@camera_ip:port/live
# For USB camera: usb
SOURCE=rtsp://username:password@camera_ip/live

# Time delay between captures in seconds
TIME_DELAY=10

# Manual mode: 1 for manual (press SPACE to capture), 0 for automatic
MANUAL_MODE=0

# ============================================
# Twilio SMS Alert Configuration
# ============================================
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1234567890
TWILIO_SMS_BODY=A Box is detected at your door! View the image here:
TO_PHONE_NUMBER=+1234567890

# ============================================
# Image Scraping Configuration (Optional)
# ============================================
IMAGES_URL=https://www.google.com/search?q=box+on+doorstep&tbm=isch
```

### Step 4: Replace Placeholders with Real Values

Open `CREDENTIALS_BACKUP.txt` and copy each value to the corresponding field in `.env`:

#### Azure Custom Vision
```bash
PREDICTION_KEY=26a33723860043d2be8d686388177f57  # Copy from backup
TRAINING_KEY=26a33723860043d2be8d686388177f57    # Copy from backup
PROJECT_ID=20253808-76da-4fa7-9646-5e3c59fd4e2f  # Copy from backup
```

#### Azure Blob Storage
```bash
ACCOUNT_NAME=mlcohort  # Copy from backup
STORAGE_ACCOUNT_KEY=6t+WKtUU0+XIvnzUdn5PPR66KsMuilQMT00qrFT7TVN+k7UAjtWE2nVX1ifJfAojR47re74OoTKv+AStpe1eGA==  # Copy from backup
CONNECTION_STRING="DefaultEndpointsProtocol=https;AccountName=mlcohort;AccountKey=6t+WKtUU0+XIvnzUdn5PPR66KsMuilQMT00qrFT7TVN+k7UAjtWE2nVX1ifJfAojR47re74OoTKv+AStpe1eGA==;EndpointSuffix=core.windows.net"  # Copy from backup
```

#### Twilio
```bash
TWILIO_ACCOUNT_SID=AC0cdf2c66ba460ed8afe692505b0c97b1  # Copy from backup
TWILIO_AUTH_TOKEN=6c0c6849c48a728e2774ccd3f8a6c1d8    # Copy from backup
TWILIO_PHONE_NUMBER=+18449400463                     # Copy from backup
TO_PHONE_NUMBER=+14152657850                         # Copy from backup
```

#### Camera
```bash
SOURCE=rtsp://lagosland:Lag0s123@192.168.68.62/live  # Copy from backup
```

---

## ▶️ Running the Application

### Test Mode (Manual Capture)

Good for testing the setup:

```bash
# Set MANUAL_MODE=1 in .env first
python edge_to_blob.py

# Press SPACE to capture an image
# Press ESC to quit
```

### Production Mode (Automatic Detection)

Runs continuously and detects boxes automatically:

```bash
# Set MANUAL_MODE=0 in .env
python edge_to_blob.py

# The system will:
# 1. Connect to your camera
# 2. Run inference on each frame
# 3. Detect boxes automatically
# 4. Send SMS when box detected
# 5. Upload images to Azure Blob Storage
```

---

## 🧪 Testing Inference Only

To test if your Azure Custom Vision model works:

```bash
# Test with a static image
python box_detector_test.py

# This will:
# 1. Load an image from Images/test/ directory
# 2. Run inference
# 3. Display the image with bounding boxes
# 4. Print confidence scores
```

---

## 📍 File Locations

```
smart-vision-sentinel/
├── .env                      ← YOUR CREDENTIALS (local only, never commit!)
├── .env.example              ← Template (safe to commit)
├── CREDENTIALS_BACKUP.txt    ← Your backup (keep secure!)
├── SETUP_INSTRUCTIONS.md     ← This file
├── edge_to_blob.py           ← Main application
└── requirements.txt          ← Dependencies
```

---

## ✅ Verification Checklist

Before running, verify:

- [ ] `.env` file exists in project root
- [ ] All placeholders replaced with real values
- [ ] No syntax errors (no extra quotes or spaces)
- [ ] Camera URL is correct and accessible
- [ ] Azure keys are valid (not expired/revoked)
- [ ] Twilio credentials are active
- [ ] Dependencies installed (`pip install -r requirements.txt`)

---

## 🚨 Security Best Practices

### ✅ DO:
- Keep `.env` file on your local machine only
- Store `CREDENTIALS_BACKUP.txt` in a password manager or encrypted drive
- Use different credentials for development and production
- Rotate credentials regularly

### ❌ DON'T:
- Never commit `.env` to git
- Never share `.env` in emails or messages
- Never screenshot `.env` with real credentials
- Never push `.env` to GitHub, even in private repos

---

## 🔄 Deploying to Jetson Nano

If deploying to edge device:

```bash
# On your computer, copy the .env file
scp .env user@jetson-nano-ip:/home/user/smart-vision-sentinel/.env

# SSH into Jetson Nano
ssh user@jetson-nano-ip

# Navigate to project
cd /home/user/smart-vision-sentinel

# Verify .env exists
ls -la .env

# Run the application
python3 edge_to_blob.py
```

---

## 🐛 Troubleshooting

### Issue: "No module named 'dotenv'"
```bash
pip install python-dotenv
```

### Issue: "Unable to capture frame from source"
- Verify RTSP URL format in `.env`
- Test camera with VLC: `vlc rtsp://username:password@ip/live`
- Check camera is on same network

### Issue: "Azure authentication failed"
- Verify keys haven't been rotated
- Check for extra spaces in `.env`
- Ensure keys aren't expired

### Issue: "Twilio authentication failed"
- Verify Account SID and Auth Token
- Check Twilio account is active
- Ensure phone numbers include country code (+1)

---

## 📞 Support

For issues:
1. Check troubleshooting section above
2. Verify all credentials are correct
3. Test components individually (camera, Azure, Twilio)
4. Check Azure portal for service health

---

## 🔐 Credentials Rotation Guide

If you need to rotate credentials (recommended before going public):

### Azure Custom Vision
1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to your Custom Vision resource
3. Go to "Keys and Endpoint"
4. Click "Regenerate Key 1" and "Regenerate Key 2"
5. Copy new keys to `.env`

### Azure Storage
1. Azure Portal → Your Storage Account
2. "Access keys" section
3. Click "Rotate key"
4. Copy new key and connection string to `.env`

### Twilio
1. Go to [Twilio Console](https://www.twilio.com/console)
2. Account → Settings
3. "Auth Token" section → "View/Reset"
4. Copy new token to `.env`

### Camera Password
1. Access camera web interface
2. Go to Settings → Security/Users
3. Change password
4. Update `SOURCE` in `.env` with new password

---

## ✨ Quick Start Checklist

1. [ ] Clone repository
2. [ ] Install dependencies: `pip install -r requirements.txt`
3. [ ] Create `.env` file
4. [ ] Copy credentials from `CREDENTIALS_BACKUP.txt`
5. [ ] Verify camera connection
6. [ ] Test in manual mode first
7. [ ] Run in production mode

---

**Ready to run!** 🚀

```bash
python edge_to_blob.py
```

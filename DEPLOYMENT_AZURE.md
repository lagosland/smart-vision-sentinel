# ☁️ Azure Cloud Deployment Guide

**Smart Vision Sentinel - Cloud Testing Deployment**

This guide explains how to deploy the Smart Vision Sentinel application to Azure for cloud-based testing before edge deployment. This ensures all Azure services work correctly in a production environment.

---

## 📋 Prerequisites

### Azure Account & Subscription
- Active Azure subscription ([Free tier available](https://azure.microsoft.com/free/))
- Azure CLI installed ([Download here](https://docs.microsoft.com/en-us/cli/azure/install-azure-cli))
- Owner or Contributor access to subscription

### Local Development Machine
- Python 3.11+ installed
- Git installed
- Text editor (VS Code, PyCharm, etc.)
- Terminal/Command Prompt access

---

## 🔧 Azure Services Required

### 1. Azure Custom Vision
**Purpose**: AI model training and inference

**Setup Steps**:
```bash
# Login to Azure
az login

# Create resource group
az group create --name smart-vision-rg --location southcentralus

# Create Custom Vision training resource
az cognitiveservices account create \
  --name smart-vision-training \
  --resource-group smart-vision-rg \
  --kind CustomVision.Training \
  --sku F0 \
  --location southcentralus \
  --yes

# Create Custom Vision prediction resource
az cognitiveservices account create \
  --name smart-vision-prediction \
  --resource-group smart-vision-rg \
  --kind CustomVision.Prediction \
  --sku F0 \
  --location southcentralus \
  --yes

# Get training key
az cognitiveservices account keys list \
  --name smart-vision-training \
  --resource-group smart-vision-rg

# Get prediction key
az cognitiveservices account keys list \
  --name smart-vision-prediction \
  --resource-group smart-vision-rg
```

**Or via Azure Portal**:
1. Go to [Azure Portal](https://portal.azure.com)
2. Create new resource → AI + Machine Learning → Custom Vision
3. Create both Training and Prediction resources
4. Note down: Endpoint URL, Training Key, Prediction Key

---

### 2. Azure Storage Account
**Purpose**: Store captured images

**Setup Steps**:
```bash
# Create storage account
az storage account create \
  --name smartvisionstorage \
  --resource-group smart-vision-rg \
  --location southcentralus \
  --sku Standard_LRS

# Get connection string
az storage account show-connection-string \
  --name smartvisionstorage \
  --resource-group smart-vision-rg

# Get account key
az storage account keys list \
  --account-name smartvisionstorage \
  --resource-group smart-vision-rg
```

**Or via Azure Portal**:
1. Storage Accounts → + Create
2. Name: `smartvisionstorage` (must be globally unique)
3. Performance: Standard
4. Replication: LRS (Locally Redundant Storage)
5. After creation: Settings → Access keys → Copy connection string

---

### 3. Twilio Account
**Purpose**: SMS notifications

**Setup Steps**:
1. Sign up at [Twilio](https://www.twilio.com/try-twilio)
2. Get a phone number (free trial provides one)
3. Note down:
   - Account SID
   - Auth Token
   - Twilio Phone Number
4. Add your personal phone number to verified caller IDs (trial accounts)

---

## 🚀 Deployment Steps

### Step 1: Clone Repository

```bash
# Clone the repository
git clone https://github.com/yourusername/smart-vision-sentinel.git
cd smart-vision-sentinel

# Or if already cloned, pull latest
git pull origin main
```

---

### Step 2: Set Up Python Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

---

### Step 3: Configure Environment Variables

```bash
# Copy example template
cp .env.example .env

# Edit .env file
nano .env  # or use your favorite editor
```

**Fill in your Azure & Twilio credentials**:

```bash
# ============================================
# Azure Custom Vision Configuration
# ============================================
ENDPOINT=https://southcentralus.api.cognitive.microsoft.com
PREDICTION_KEY=your_prediction_key_from_azure
TRAINING_KEY=your_training_key_from_azure
PROJECT_ID=your_project_id_after_training
PREDICTION_RESOURCE_ID=/subscriptions/YOUR_SUBSCRIPTION/resourceGroups/smart-vision-rg/providers/Microsoft.CognitiveServices/accounts/smart-vision-prediction

# ============================================
# Azure Blob Storage Configuration
# ============================================
ACCOUNT_NAME=smartvisionstorage
STORAGE_ACCOUNT_KEY=your_storage_account_key
CONNECTION_STRING="DefaultEndpointsProtocol=https;AccountName=smartvisionstorage;AccountKey=YOUR_KEY;EndpointSuffix=core.windows.net"

# ============================================
# Camera/Video Source Configuration
# ============================================
# For Azure testing, use a video file or test RTSP stream
SOURCE=test_video.mp4  # Or your RTSP URL

TIME_DELAY=10
MANUAL_MODE=0

# ============================================
# Twilio SMS Alert Configuration
# ============================================
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1234567890
TWILIO_SMS_BODY=A Box is detected! View the image here:
TO_PHONE_NUMBER=+1234567890

# ============================================
# Image Scraping Configuration (Optional)
# ============================================
IMAGES_URL=https://www.google.com/search?q=box+on+doorstep&tbm=isch
```

---

### Step 4: Train Azure Custom Vision Model

**Option A: Use Azure Custom Vision Portal (Recommended for first time)**

1. **Collect Training Images**:
```bash
# Run image collection script (optional)
python collect_training_data.py
```

2. **Upload to Azure Custom Vision Portal**:
   - Go to [Custom Vision Portal](https://www.customvision.ai)
   - Sign in with your Azure account
   - Create New Project:
     - Name: `Box Detection`
     - Project Type: Object Detection
     - Domain: General (compact) for edge deployment
   - Upload images (50-200 recommended)
   - Tag images with bounding boxes around boxes
   - Label as "Box"

3. **Train Model**:
   - Click "Train" button
   - Choose "Quick Training"
   - Wait for training to complete (5-10 minutes)
   - Click "Publish" → Name: `BoxDetection` → Select prediction resource

4. **Get Project ID**:
   - Settings (gear icon) → Copy Project ID
   - Add to `.env` file as `PROJECT_ID`

**Option B: Use Training Script**:
```bash
# Ensure images are in Images/Box/ directory
python train_model.py
```

---

### Step 5: Test Inference

```bash
# Test with static image first
python test_inference.py

# Expected output:
# Loading image from Images/test/
# Running inference...
# Box: 87.3% (bbox coordinates)
```

---

### Step 6: Deploy to Azure Container Instance (Optional)

**Create Dockerfile** (if not exists):
```dockerfile
FROM python:3.11-slim-bookworm

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Run the application
CMD ["python", "main.py"]
```

**Build and deploy**:
```bash
# Build Docker image
docker build -t smart-vision-sentinel:latest .

# Test locally
docker run --env-file .env smart-vision-sentinel:latest

# Push to Azure Container Registry
az acr create --resource-group smart-vision-rg --name smartvisionacr --sku Basic
az acr login --name smartvisionacr
docker tag smart-vision-sentinel:latest smartvisionacr.azurecr.io/smart-vision-sentinel:latest
docker push smartvisionacr.azurecr.io/smart-vision-sentinel:latest

# Deploy to Azure Container Instance
az container create \
  --resource-group smart-vision-rg \
  --name smart-vision-app \
  --image smartvisionacr.azurecr.io/smart-vision-sentinel:latest \
  --registry-login-server smartvisionacr.azurecr.io \
  --registry-username $(az acr credential show --name smartvisionacr --query username -o tsv) \
  --registry-password $(az acr credential show --name smartvisionacr --query passwords[0].value -o tsv) \
  --environment-variables \
    ENDPOINT="$ENDPOINT" \
    PREDICTION_KEY="$PREDICTION_KEY" \
    # ... (pass all env vars)
```

---

### Step 7: Run Application (Local Testing)

```bash
# Activate virtual environment if not already
source venv/bin/activate

# Run in manual mode for testing
# Set MANUAL_MODE=1 in .env
python main.py

# Press SPACE to capture, ESC to quit
# Check Azure Blob Storage for uploaded images
# Check your phone for SMS alerts
```

```bash
# Run in automatic mode for production
# Set MANUAL_MODE=0 in .env
python main.py

# Application will:
# 1. Connect to camera/video source
# 2. Run inference on each frame
# 3. Detect boxes automatically
# 4. Send SMS when box detected
# 5. Upload images to Azure Blob Storage
```

---

## ✅ Verification Steps

### 1. Verify Azure Custom Vision
```bash
# Check if model is published
python test_inference.py
# Should show detection results
```

### 2. Verify Azure Blob Storage
```bash
# List containers
az storage container list \
  --connection-string "$CONNECTION_STRING"

# Should see container created: fromcamera{timestamp}
```

### 3. Verify SMS Sending
```bash
# Run SMS test
python sms_notifier.py

# Check your phone for test message
```

### 4. Verify End-to-End
```bash
# Run main application
python main.py

# Expected flow:
# 1. "Starting video capture and inference..."
# 2. "Created stream"
# 3. Detection messages with probabilities
# 4. "Total files stored :: 1"
# 5. SMS sent to your phone
```

---

## 📊 Monitoring & Debugging

### Check Azure Blob Storage
```bash
# Via Azure CLI
az storage blob list \
  --container-name fromcamera20251107-143025 \
  --connection-string "$CONNECTION_STRING"

# Via Azure Portal
# Storage Account → Containers → Click container → View blobs
```

### Check Custom Vision Predictions
```bash
# Via Custom Vision Portal
# Your Project → Predictions tab
# View all predictions made by your model
```

### Check Application Logs
```bash
# If running locally
# Logs output to console

# If running in Azure Container Instance
az container logs \
  --resource-group smart-vision-rg \
  --name smart-vision-app
```

---

## 🐛 Troubleshooting

### Issue: "No published iteration found"
**Solution**:
```bash
# Go to Custom Vision Portal
# Your Project → Performance tab
# Click "Publish" button
# Enter iteration name and select prediction resource
```

### Issue: Azure authentication failed
**Solution**:
```bash
# Verify keys are correct
az cognitiveservices account keys list \
  --name smart-vision-prediction \
  --resource-group smart-vision-rg

# Regenerate keys if needed
az cognitiveservices account keys regenerate \
  --name smart-vision-prediction \
  --resource-group smart-vision-rg \
  --key-name key1
```

### Issue: Twilio authentication failed
**Solution**:
- Verify Account SID and Auth Token in Twilio Console
- Check if trial account has verified the recipient phone number
- Ensure phone numbers include country code (+1)

### Issue: Unable to connect to camera
**Solution**:
```bash
# For testing, use a video file
SOURCE=test_video.mp4

# Or use test RTSP stream
SOURCE=rtsp://wowzaec2demo.streamlock.net/vod/mp4:BigBuckBunny_115k.mp4
```

---

## 💰 Cost Estimation

### Free Tier Usage
- **Azure Custom Vision**: F0 tier - 2 projects, 5,000 training images, 10,000 predictions/month - **FREE**
- **Azure Storage**: 5 GB free, then ~$0.02/GB - **~$0-2/month**
- **Twilio Trial**: $15.50 credit, $0.0075/SMS - **FREE for testing**

### Production Usage (Estimated)
- **Azure Custom Vision**: S0 tier - $1.50/1,000 transactions - **~$5-10/month**
- **Azure Storage**: ~$0.02/GB + $0.004/10,000 operations - **~$2-5/month**
- **Twilio**: $0.0075/SMS - **~$10-20/month** (depending on alerts)

**Total estimated cost**: **$15-35/month** for production usage

---

## 🔒 Security Best Practices

### 1. Rotate Credentials Regularly
```bash
# Rotate Azure keys every 90 days
az cognitiveservices account keys regenerate \
  --name smart-vision-prediction \
  --resource-group smart-vision-rg \
  --key-name key1
```

### 2. Use Azure Key Vault (Production)
```bash
# Create Key Vault
az keyvault create \
  --name smart-vision-kv \
  --resource-group smart-vision-rg \
  --location southcentralus

# Store secrets
az keyvault secret set \
  --vault-name smart-vision-kv \
  --name PredictionKey \
  --value your_prediction_key
```

### 3. Enable Azure Monitor
```bash
# Enable diagnostics
az monitor diagnostic-settings create \
  --resource smart-vision-prediction \
  --resource-group smart-vision-rg \
  --name diagnostics \
  --logs '[{"category": "Audit", "enabled": true}]'
```

---

## 🧹 Cleanup (After Testing)

### Stop Running Services
```bash
# Stop container instance
az container stop \
  --resource-group smart-vision-rg \
  --name smart-vision-app

# Or delete entirely
az container delete \
  --resource-group smart-vision-rg \
  --name smart-vision-app \
  --yes
```

### Delete All Resources
```bash
# Delete entire resource group (CAUTION: Deletes everything)
az group delete --name smart-vision-rg --yes --no-wait
```

### Keep Resources but Minimize Costs
```bash
# Downgrade to free tier
# Delete old blob containers
az storage container delete \
  --name fromcamera20251107-143025 \
  --connection-string "$CONNECTION_STRING"
```

---

## 📚 Additional Resources

- [Azure Custom Vision Documentation](https://docs.microsoft.com/en-us/azure/cognitive-services/custom-vision-service/)
- [Azure Storage Documentation](https://docs.microsoft.com/en-us/azure/storage/)
- [Azure Container Instances Documentation](https://docs.microsoft.com/en-us/azure/container-instances/)
- [Twilio Python SDK](https://www.twilio.com/docs/libraries/python)

---

## ✅ Next Steps

After successful Azure deployment:
1. ✅ Verify all services work in cloud environment
2. ✅ Test end-to-end detection and SMS alerts
3. ✅ Optimize model if needed (retrain with more images)
4. 🚀 Proceed to [Jetson Nano Edge Deployment](DEPLOYMENT_JETSON.md)

---

**Deployment Complete!** Your Smart Vision Sentinel is now running in Azure Cloud. 🎉

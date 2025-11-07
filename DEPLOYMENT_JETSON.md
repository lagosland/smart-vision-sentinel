# 🤖 NVIDIA Jetson Nano Deployment Guide (Docker)

**Smart Vision Sentinel - Edge AI Deployment**

This guide explains how to deploy the Smart Vision Sentinel application to NVIDIA Jetson Nano using Docker for production edge inference.

---

## 📋 Prerequisites

### Hardware Required
- **NVIDIA Jetson Nano Developer Kit** (4GB recommended)
- **MicroSD Card**: 64GB+ (Class 10 or UHS-I recommended)
- **Power Supply**: 5V 4A barrel jack power adapter
- **Camera**: RTSP IP camera OR USB webcam
- **Wireless Adapter** (optional): If not using Ethernet
  - Compatible: Intel 8265NGW, Edimax EW-7811Un
- **Cooling**: Heatsink + fan recommended for continuous operation
- **Monitor + Keyboard + Mouse** (for initial setup)

### Software Prerequisites
- **JetPack SDK 4.6+** (includes Ubuntu 18.04, CUDA, Docker)
- **Docker** pre-installed on Jetson Nano
- **SSH access** configured (for remote deployment)

---

## 🔧 Hardware Setup

### Step 1: Flash JetPack to microSD Card

**On your computer**:

```bash
# Download JetPack SD Card Image
# https://developer.nvidia.com/embedded/jetpack

# Flash using Etcher (recommended)
# 1. Download Etcher: https://www.balena.io/etcher/
# 2. Select JetPack image (.zip file)
# 3. Select microSD card
# 4. Flash!

# Or use dd command (Linux/Mac)
unzip jetson-nano-jp46-sd-card-image.zip
sudo dd if=sd-blob.img of=/dev/sdX bs=1M status=progress
sync
```

### Step 2: Initial Jetson Nano Boot

1. Insert microSD card into Jetson Nano
2. Connect monitor, keyboard, mouse
3. Connect Ethernet cable
4. Insert barrel jack power supply (recommended) OR use Micro-USB
5. Boot and complete initial setup:
   - Username: `nano` (or your choice)
   - Password: Create secure password
   - Accept licenses

### Step 3: Install Wireless Adapter (Optional)

**If using Intel 8265NGW M.2 card**:
```bash
# Check if detected
lsusb
nmcli device

# Connect to WiFi
nmcli device wifi list
nmcli device wifi connect "YOUR_SSID" password "YOUR_PASSWORD"

# Verify connection
ping google.com
```

**If using USB WiFi adapter**:
```bash
# Most USB adapters work out of the box
# Check with:
ifconfig
nmcli device
```

### Step 4: Enable SSH (For Remote Access)

```bash
# Enable SSH
sudo systemctl enable ssh
sudo systemctl start ssh

# Get IP address
hostname -I

# From your computer, test SSH
ssh nano@JETSON_IP_ADDRESS
```

---

## 🐋 Docker Setup on Jetson Nano

### Verify Docker Installation

```bash
# Check Docker version
docker --version
# Should show: Docker version 20.10+

# Check if Docker is running
sudo systemctl status docker

# Add user to docker group (avoid sudo)
sudo usermod -aG docker $USER
newgrp docker

# Test Docker
docker run hello-world
```

### Verify GPU Access in Docker

```bash
# Check CUDA version
nvcc --version

# Test GPU in Docker
docker run --runtime nvidia --rm nvidia/cuda:10.2-base nvidia-smi

# Should show Jetson Nano GPU info
```

---

## 🚀 Deployment Steps

### Step 1: Transfer Code to Jetson Nano

**Option A: Git Clone (Recommended)**:
```bash
# SSH into Jetson Nano
ssh nano@JETSON_IP

# Install git if not present
sudo apt-get update
sudo apt-get install -y git

# Clone repository
cd ~/
git clone https://github.com/yourusername/smart-vision-sentinel.git
cd smart-vision-sentinel
```

**Option B: SCP from your computer**:
```bash
# From your local machine
scp -r smart-vision-sentinel/ nano@JETSON_IP:~/
```

---

### Step 2: Create Dockerfile for Jetson Nano

The Jetson Nano requires specific CUDA-enabled images. Create `Dockerfile.jetson`:

```dockerfile
# Use NVIDIA's L4T (Linux for Tegra) base image with CUDA support
FROM nvcr.io/nvidia/l4t-ml:r32.7.1-py3

# Set working directory
WORKDIR /app

# Install system dependencies for OpenCV
RUN apt-get update && apt-get install -y \
    python3-pip \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgl1-mesa-glx \
    libgstreamer1.0-0 \
    gstreamer1.0-plugins-base \
    gstreamer1.0-plugins-good \
    gstreamer1.0-plugins-bad \
    gstreamer1.0-plugins-ugly \
    gstreamer1.0-libav \
    gstreamer1.0-tools \
    libgstreamer-plugins-base1.0-dev \
    v4l-utils \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
# Note: opencv-python may conflict with L4T's pre-installed OpenCV
# Use opencv-python-headless or rely on system OpenCV
RUN pip3 install --upgrade pip && \
    pip3 install --no-cache-dir \
    azure-cognitiveservices-vision-customvision==3.1.1 \
    azure-common==1.1.28 \
    azure-core==1.36.0 \
    azure-storage-blob==12.27.1 \
    azure-storage-queue==12.14.1 \
    ImageHash==4.3.2 \
    Pillow==12.0.0 \
    selenium==4.38.0 \
    beautifulsoup4==4.14.2 \
    requests==2.32.5 \
    python-dotenv==1.1.1 \
    twilio==9.8.5 \
    msrest==0.7.1

# Note: OpenCV is pre-installed in L4T base image with CUDA support
# If needed: pip3 install opencv-python==4.12.0.88

# Copy application code
COPY . .

# Create test directory for local image storage
RUN mkdir -p test/

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run the application
CMD ["python3", "main.py"]
```

---

### Step 3: Create Environment File

```bash
# Copy template
cp .env.example .env

# Edit with your credentials
nano .env
```

**Configure for Jetson Nano**:
```bash
# ============================================
# Azure Custom Vision Configuration
# ============================================
ENDPOINT=https://southcentralus.api.cognitive.microsoft.com
PREDICTION_KEY=your_prediction_key_here
TRAINING_KEY=your_training_key_here
PROJECT_ID=your_project_id_here
PREDICTION_RESOURCE_ID=/subscriptions/YOUR_SUB/resourceGroups/YOUR_RG/providers/Microsoft.CognitiveServices/accounts/YOUR_ACCOUNT

# ============================================
# Azure Blob Storage Configuration
# ============================================
ACCOUNT_NAME=smartvisionstorage
STORAGE_ACCOUNT_KEY=your_storage_key_here
CONNECTION_STRING="DefaultEndpointsProtocol=https;AccountName=smartvisionstorage;AccountKey=YOUR_KEY;EndpointSuffix=core.windows.net"

# ============================================
# Camera/Video Source Configuration
# ============================================
# For RTSP camera (most common for edge deployment)
SOURCE=rtsp://username:password@192.168.1.100:554/live

# For USB webcam
# SOURCE=usb

# Time between captures (seconds)
TIME_DELAY=10

# Manual mode: 0 for automatic (production)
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

---

### Step 4: Build Docker Image

```bash
# Build Docker image for Jetson Nano
docker build -f Dockerfile.jetson -t smart-vision-sentinel:jetson .

# This will take 10-20 minutes on Jetson Nano
# Be patient!

# Verify image was created
docker images | grep smart-vision
```

---

### Step 5: Test Docker Container

```bash
# Test run (manual mode for testing)
# Set MANUAL_MODE=1 in .env first
docker run --rm -it \
  --runtime nvidia \
  --network host \
  --device /dev/video0:/dev/video0 \
  --env-file .env \
  smart-vision-sentinel:jetson

# Press SPACE to capture, ESC to quit
```

---

### Step 6: Run in Production Mode

**Option A: Run with docker run**:
```bash
# Run in detached mode (background)
docker run -d \
  --name smart-vision-app \
  --runtime nvidia \
  --restart unless-stopped \
  --network host \
  --device /dev/video0:/dev/video0 \
  --env-file .env \
  -v ~/smart-vision-sentinel/test:/app/test \
  smart-vision-sentinel:jetson

# Check logs
docker logs -f smart-vision-app

# Stop container
docker stop smart-vision-app

# Start container
docker start smart-vision-app

# Remove container
docker rm -f smart-vision-app
```

**Option B: Use Docker Compose (Recommended)**:

Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  smart-vision-sentinel:
    image: smart-vision-sentinel:jetson
    container_name: smart-vision-app
    runtime: nvidia
    restart: unless-stopped
    network_mode: host
    devices:
      - /dev/video0:/dev/video0  # USB camera
    env_file:
      - .env
    volumes:
      - ./test:/app/test  # Local image storage
    environment:
      - PYTHONUNBUFFERED=1
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

Run with Docker Compose:
```bash
# Install docker-compose if not present
sudo apt-get install -y docker-compose

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Restart services
docker-compose restart
```

---

## 🔧 Configuration for Different Cameras

### RTSP Camera Configuration

```bash
# Test RTSP connection first
ffplay rtsp://username:password@192.168.1.100:554/live

# Or use VLC
vlc rtsp://username:password@192.168.1.100:554/live

# In .env:
SOURCE=rtsp://username:password@192.168.1.100:554/live
```

### USB Camera Configuration

```bash
# List available cameras
ls -l /dev/video*

# Test USB camera
ffplay /dev/video0

# In .env:
SOURCE=usb

# In docker run, add:
--device /dev/video0:/dev/video0
```

---

## 🚀 Auto-Start on Boot

### Option A: Docker Restart Policy (Already configured)

```bash
# Container will auto-start with --restart unless-stopped
docker update --restart unless-stopped smart-vision-app
```

### Option B: Systemd Service

Create `/etc/systemd/system/smart-vision.service`:

```ini
[Unit]
Description=Smart Vision Sentinel Service
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/nano/smart-vision-sentinel
ExecStart=/usr/bin/docker-compose up -d
ExecStop=/usr/bin/docker-compose down
User=nano
Group=docker

[Install]
WantedBy=multi-user.target
```

Enable service:
```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service
sudo systemctl enable smart-vision.service

# Start service
sudo systemctl start smart-vision.service

# Check status
sudo systemctl status smart-vision.service

# View logs
journalctl -u smart-vision.service -f
```

---

## ⚡ Performance Optimization

### 1. Set Power Mode to Maximum (10W)

```bash
# Check current power mode
sudo nvpmodel -q

# Set to max performance (10W mode)
sudo nvpmodel -m 0

# Set to 5W mode (power saving)
sudo nvpmodel -m 1

# Make persistent across reboots
# Edit /etc/nvpmodel.conf if needed
```

### 2. Increase Jetson Clocks

```bash
# Maximum clock speeds
sudo jetson_clocks

# Check current frequencies
sudo jetson_clocks --show

# Make persistent:
# Add to /etc/rc.local:
# /usr/bin/jetson_clocks
```

### 3. Monitor GPU Usage

```bash
# Install jtop (jetson-stats)
sudo -H pip3 install jetson-stats

# Run jtop
sudo jtop

# Monitor while app is running
# You should see GPU utilization for inference
```

### 4. Optimize Docker Image Size

```bash
# Remove unused images
docker system prune -a

# Check image size
docker images

# Optimize Dockerfile (reduce layers, clean apt cache)
```

---

## 📊 Monitoring & Debugging

### View Container Logs

```bash
# Real-time logs
docker logs -f smart-vision-app

# Last 100 lines
docker logs --tail 100 smart-vision-app

# Logs since timestamp
docker logs --since 10m smart-vision-app
```

### Access Running Container

```bash
# Open shell in running container
docker exec -it smart-vision-app /bin/bash

# Check Python environment
docker exec smart-vision-app python3 --version

# Check environment variables
docker exec smart-vision-app env
```

### Monitor System Resources

```bash
# Install monitoring tools
sudo apt-get install -y htop

# Monitor CPU/RAM
htop

# Monitor GPU (jetson-stats)
sudo jtop

# Docker stats
docker stats smart-vision-app
```

---

## 🐛 Troubleshooting

### Issue: Camera not accessible

**Solution**:
```bash
# Check if camera device exists
ls -l /dev/video*

# Test camera outside Docker
v4l2-ctl --list-devices
v4l2-ctl --device=/dev/video0 --all

# Ensure device is passed to container
docker run ... --device /dev/video0:/dev/video0 ...
```

### Issue: CUDA not available in Docker

**Solution**:
```bash
# Ensure nvidia runtime is installed
docker info | grep nvidia

# Check runtime in docker run
docker run --runtime nvidia ...

# Verify GPU access
docker exec smart-vision-app python3 -c "import cv2; print(cv2.getBuildInformation())"
```

### Issue: Out of memory errors

**Solution**:
```bash
# Check available memory
free -h

# Increase swap space
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Make persistent
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# Reduce image quality in code (edit main.py)
# cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
```

### Issue: Network connectivity in Docker

**Solution**:
```bash
# Use host network mode
docker run --network host ...

# Or configure Docker DNS
# Edit /etc/docker/daemon.json:
{
  "dns": ["8.8.8.8", "8.8.4.4"]
}

# Restart Docker
sudo systemctl restart docker
```

### Issue: Slow inference speed

**Solution**:
```bash
# 1. Ensure max performance mode
sudo nvpmodel -m 0
sudo jetson_clocks

# 2. Monitor GPU utilization
sudo jtop

# 3. Reduce frame rate (edit main.py)
# Add frame skip logic
# Process every Nth frame only

# 4. Reduce image resolution before inference
# frame_resized = cv2.resize(frame, (640, 480))
```

---

## 🔒 Security Hardening

### 1. Secure SSH Access

```bash
# Disable password authentication
sudo nano /etc/ssh/sshd_config
# Set: PasswordAuthentication no

# Use SSH keys only
ssh-keygen -t ed25519
ssh-copy-id nano@JETSON_IP

# Restart SSH
sudo systemctl restart ssh
```

### 2. Firewall Configuration

```bash
# Install ufw
sudo apt-get install -y ufw

# Allow SSH
sudo ufw allow 22/tcp

# Enable firewall
sudo ufw enable

# Check status
sudo ufw status
```

### 3. Secure Credentials

```bash
# Never commit .env file
echo ".env" >> .gitignore

# Use encrypted storage for credentials
# Or mount from external secure storage:
docker run -v /secure/path/.env:/app/.env ...
```

---

## 💰 Power Consumption

### Power Usage Estimates

- **Idle**: ~2-3W
- **Running inference**: ~7-10W (with 10W power mode)
- **Peak**: ~10W

### Monthly Power Cost

```
10W × 24 hours × 30 days = 7.2 kWh/month
At $0.12/kWh = ~$0.86/month
```

**Very cost-effective for 24/7 edge AI operation!**

---

## 🧹 Maintenance

### Regular Updates

```bash
# Update system packages
sudo apt-get update
sudo apt-get upgrade

# Update Docker images
docker pull nvcr.io/nvidia/l4t-ml:r32.7.1-py3

# Rebuild application
docker-compose down
docker-compose build
docker-compose up -d
```

### Backup Configuration

```bash
# Backup .env file
cp .env .env.backup

# Backup entire project
tar -czf smart-vision-backup-$(date +%Y%m%d).tar.gz \
  ~/smart-vision-sentinel/

# Copy to external storage
scp smart-vision-backup-*.tar.gz user@backup-server:~/backups/
```

### Clean Up Storage

```bash
# Check disk usage
df -h

# Clean Docker
docker system prune -a --volumes

# Clean old images from test/ directory
find ~/smart-vision-sentinel/test -name "*.jpg" -mtime +7 -delete
```

---

## 📊 Performance Benchmarks

### Expected Performance on Jetson Nano

- **Inference Time**: 150-300ms per frame (depends on model complexity)
- **Frame Rate**: 3-6 FPS with Azure Custom Vision API calls
- **Detection Accuracy**: 85-95% (depends on model training)
- **Power Consumption**: 7-10W continuous
- **Memory Usage**: ~1.5-2GB RAM

---

## 🎯 Production Checklist

- [ ] JetPack flashed and system updated
- [ ] Docker installed and GPU access verified
- [ ] Camera connected and tested
- [ ] Network connectivity configured (WiFi/Ethernet)
- [ ] `.env` file configured with all credentials
- [ ] Azure services tested (Custom Vision, Blob Storage)
- [ ] Twilio SMS tested and working
- [ ] Docker image built successfully
- [ ] Container runs without errors
- [ ] Auto-start on boot configured
- [ ] Monitoring tools installed (jtop)
- [ ] Power mode set to maximum
- [ ] Remote SSH access configured
- [ ] Firewall configured
- [ ] Backup strategy in place

---

## 📚 Additional Resources

- [NVIDIA Jetson Nano Developer Kit User Guide](https://developer.nvidia.com/embedded/learn/get-started-jetson-nano-devkit)
- [JetPack SDK Documentation](https://docs.nvidia.com/jetpack/)
- [L4T Container Documentation](https://catalog.ngc.nvidia.com/orgs/nvidia/containers/l4t-ml)
- [Docker on Jetson Platforms](https://github.com/NVIDIA-AI-IOT/jetson-containers)
- [Jetson Community Forums](https://forums.developer.nvidia.com/c/agx-autonomous-machines/jetson-embedded-systems/)

---

## ✅ Next Steps

After successful Jetson Nano deployment:
1. ✅ Monitor system for 24-48 hours
2. ✅ Fine-tune detection thresholds if needed
3. ✅ Optimize performance based on jtop metrics
4. ✅ Set up remote monitoring/alerts
5. 🎉 Enjoy your production edge AI system!

---

**Deployment Complete!** Your Smart Vision Sentinel is now running on Jetson Nano at the edge. 🤖🚀

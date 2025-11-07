# 🎯 Smart Vision Sentinel

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![Azure](https://img.shields.io/badge/Azure-Custom%20Vision-0078D4.svg)](https://azure.microsoft.com/en-us/services/cognitive-services/custom-vision-service/)
[![Edge AI](https://img.shields.io/badge/Edge%20AI-NVIDIA%20Jetson-76B900.svg)](https://developer.nvidia.com/embedded/jetson-nano-developer-kit)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **An intelligent edge-deployed vision AI system** for real-time object detection and monitoring. Built with Azure Custom Vision and deployed on NVIDIA Jetson Nano, this system demonstrates end-to-end AI product development from model training to edge inference with smart alerting capabilities.

![System Architecture](https://via.placeholder.com/800x300.png?text=Package+Detection+System+Architecture)

---

## 🎯 Project Overview

This project showcases a production-ready edge AI monitoring system designed to solve real-world detection challenges. Originally built for doorstep package monitoring, the architecture is flexible and can be adapted for various computer vision use cases.

**Key Challenge Solved**: Traditional monitoring solutions are either expensive proprietary systems ($200+), cloud-dependent with latency issues, or generic motion detectors with high false-positive rates.

**Solution**: A cost-effective edge AI system that runs custom-trained models locally on edge hardware, providing real-time detection with intelligent alerting and minimal false positives.

---

## ✨ Key Features

- 🤖 **Custom AI Model**: Trained Azure Custom Vision model specifically for package detection
- ⚡ **Edge Deployment**: Runs locally on NVIDIA Jetson Nano (no cloud latency)
- 📱 **Instant SMS Alerts**: Real-time notifications via Twilio with image URLs
- 🔍 **Smart Deduplication**: Perceptual hashing prevents duplicate alerts for the same box
- 📸 **Dual Image Storage**: Saves images with and without bounding boxes
- ☁️ **Cloud Archival**: Images stored in Azure Blob Storage
- 🎛️ **Flexible Modes**: Manual (testing) or automatic (production) operation
- 🔒 **Privacy-First**: Edge processing keeps video streams local

---

## 🏗️ Architecture

### System Components

```
┌─────────────────┐
│   RTSP Camera   │ (Monitoring doorstep)
└────────┬────────┘
         │ Video Stream
         ▼
┌─────────────────────────────────┐
│   NVIDIA Jetson Nano (Edge)     │
│  ┌──────────────────────────┐   │
│  │  edge_to_blob.py         │   │
│  │  - Video Capture (OpenCV)│   │
│  │  - AI Inference (Local)  │   │
│  │  - Hash Comparison       │   │
│  └──────────┬───────────────┘   │
└─────────────┼───────────────────┘
              │
         ┌────┴─────┐
         ▼          ▼
    ┌────────┐  ┌──────────┐
    │ Azure  │  │  Twilio  │
    │  Blob  │  │   SMS    │
    │Storage │  │   API    │
    └────────┘  └──────────┘
                     │
                     ▼
                ┌─────────┐
                │ Your 📱 │
                └─────────┘
```

### Technology Stack

#### Cloud Services
- **Azure Custom Vision**: Object detection model training and inference
- **Azure Blob Storage**: Image archival and storage
- **Twilio API**: SMS notifications

#### Edge Computing
- **NVIDIA Jetson Nano**: Edge AI platform with GPU acceleration
- **Ubuntu Linux**: Operating system (configured manually)
- **Wireless Card**: Custom hardware installation for WiFi connectivity

#### Software
- **Python 3.7+**: Core programming language
- **OpenCV**: Video capture and image processing
- **ImageHash**: Perceptual hashing for duplicate detection
- **python-dotenv**: Environment configuration management

---

## 🚀 Getting Started

### Prerequisites

#### Hardware (for Edge Deployment)
- NVIDIA Jetson Nano Developer Kit
- RTSP-compatible IP camera or USB webcam
- Wireless card (if not using Ethernet)
- MicroSD card (64GB+ recommended)
- 5V 4A power supply

#### Cloud Services
- Azure subscription ([Free tier available](https://azure.microsoft.com/free/))
- Twilio account ([Free trial available](https://www.twilio.com/try-twilio))

### Installation

#### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/smart-vision-sentinel.git
cd smart-vision-sentinel
```

#### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 3. Configure Environment Variables
```bash
cp .env.example .env
# Edit .env with your credentials
nano .env
```

Required credentials:
- Azure Custom Vision API keys ([Get them here](https://portal.azure.com))
- Azure Storage account credentials
- Twilio Account SID, Auth Token, and phone numbers
- Camera RTSP URL or `usb` for USB cameras

#### 4. Train Your Custom Vision Model (Optional)

If you want to train your own model:

```bash
# Collect training images
python scrape-boxes.py  # Downloads sample images

# Train model using Azure portal or:
python box_detector_endpoint.py
```

Alternatively, use the pre-trained model by setting `PROJECT_ID` in `.env`.

#### 5. Run the System

```bash
# Automatic mode (production)
python edge_to_blob.py

# Manual mode (testing - press SPACE to capture)
# Set MANUAL_MODE=1 in .env first
python edge_to_blob.py
```

---

## 📁 Project Structure

```
smart-vision-sentinel/
├── edge_to_blob.py              # Main application (production-ready)
├── edge_to_blob_deprecated.py   # Legacy version
├── box_detector_endpoint.py     # Azure Custom Vision training script
├── box_detector_test.py         # Testing utilities
├── alert.py                     # SMS notification module
├── scrape-boxes.py              # Training data collection
├── get_images_from_web.py       # Image scraping (Selenium)
├── scrape_images_21.py          # Alternative scraper
├── scrape_images_21_mahesh.py   # Alternative scraper variant
├── rename_images.py             # Batch image renaming utility
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment template
├── SETUP_INSTRUCTIONS.md        # Detailed setup guide
└── README.md                    # This file
```

### Key Files Explained

| File | Purpose |
|------|---------|
| `edge_to_blob.py` | **Main application** - Runs inference, detects boxes, sends alerts |
| `box_detector_endpoint.py` | Azure Custom Vision model training script |
| `alert.py` | Twilio SMS notification wrapper |
| `box_detector_test.py` | Test inference on static images |
| `scrape-*.py` | Utilities for collecting training images from Google |

---

## 🎛️ Configuration

### Environment Variables (.env)

| Variable | Description | Example |
|----------|-------------|---------|
| `SOURCE` | Camera source | `rtsp://user:pass@192.168.1.100/live` or `usb` |
| `TIME_DELAY` | Seconds between captures | `10` |
| `MANUAL_MODE` | `1` for manual, `0` for auto | `0` |
| `PREDICTION_KEY` | Azure Custom Vision key | `abc123...` |
| `PROJECT_ID` | Azure project ID | `12345-67890-...` |
| `TWILIO_ACCOUNT_SID` | Twilio Account SID | `ACxxxxxxx` |
| `TO_PHONE_NUMBER` | Your phone (for alerts) | `+14155551234` |

See `.env.example` for complete configuration template.

---

## 🔧 Edge Deployment (Jetson Nano)

### Hardware Setup

1. **Install Jetson Nano OS**
   - Download [JetPack SDK](https://developer.nvidia.com/embedded/jetpack)
   - Flash to microSD card using Etcher
   - Boot and complete initial setup

2. **Install Wireless Card** (if needed)
   - Compatible cards: Intel 8265, Edimax EW-7811Un
   - Insert into M.2 slot
   - Configure WiFi:
     ```bash
     nmcli device wifi list
     nmcli device wifi connect "SSID" password "PASSWORD"
     ```

3. **Install Dependencies**
   ```bash
   # Install system packages
   sudo apt-get update
   sudo apt-get install python3-pip python3-opencv

   # Install Python packages
   pip3 install -r requirements.txt
   ```

4. **Configure Auto-Start** (Optional)
   ```bash
   # Create systemd service
   sudo nano /etc/systemd/system/smart-vision-sentinel.service
   ```

   ```ini
   [Unit]
   Description=Smart Vision Sentinel Service
   After=network.target

   [Service]
   ExecStart=/usr/bin/python3 /home/user/smart-vision-sentinel/edge_to_blob.py
   WorkingDirectory=/home/user/smart-vision-sentinel
   StandardOutput=inherit
   StandardError=inherit
   Restart=always
   User=user

   [Install]
   WantedBy=multi-user.target
   ```

   ```bash
   sudo systemctl enable smart-vision-sentinel
   sudo systemctl start smart-vision-sentinel
   ```

### Performance Optimization

- **GPU Acceleration**: Jetson Nano's CUDA cores enable real-time inference (<2s latency)
- **Power Mode**: Use 10W mode for better performance
  ```bash
  sudo nvpmodel -m 0  # Max performance
  ```
- **Monitoring**: Check GPU usage
  ```bash
  tegrastats
  ```

---

## 📊 How It Works

### Detection Pipeline

1. **Video Capture**: OpenCV captures frames from RTSP/USB camera
2. **AI Inference**: Each frame is sent to Azure Custom Vision model
3. **Detection Logic**:
   - If confidence > 50% and tag == "Box":
     - Calculate perceptual hash
     - Compare with previous detection
     - If different (hash diff > 10):
       - Draw bounding box
       - Upload to Azure Blob
       - Send SMS via Twilio
       - Wait TIME_DELAY seconds
4. **Deduplication**: Prevents alerts for the same box using image hashing

### Sample Detection Output

```
Box detected with 87.3% confidence
bbox.left = 0.23, bbox.top = 0.45, bbox.width = 0.35, bbox.height = 0.28
Uploading image to Azure Blob Storage...
Sending SMS to +14155551234...
SMS sent successfully!
```

---

## 🎨 Customization

### Adjusting Detection Sensitivity

In `edge_to_blob.py`, line 93:
```python
probability_threshold = 0.5  # Increase for fewer false positives (0.0-1.0)
```

### Changing Alert Frequency

In `edge_to_blob.py`, line 30:
```python
self.threshold_difference = 10  # Hash difference threshold (higher = less sensitive)
```

### Training on Custom Objects

1. Collect 50+ images of your object
2. Upload to Azure Custom Vision portal
3. Label with bounding boxes
4. Train model (takes ~5-10 minutes)
5. Update `PROJECT_ID` in `.env`

---

## 🧪 Testing

### Test Inference on Static Images

```bash
# Test with a single image
python box_detector_test.py

# The script will:
# 1. Load the image from Images/test/ directory
# 2. Run inference
# 3. Display image with bounding boxes
# 4. Print confidence scores
```

### Manual Capture Mode

```bash
# Set in .env
MANUAL_MODE=1

# Run and press SPACE to capture, ESC to quit
python edge_to_blob.py
```

---

## 🚧 Troubleshooting

### Common Issues

**Issue**: `Unable to capture frame from source`
- **Solution**: Verify RTSP URL format: `rtsp://username:password@ip:port/path`
- Test with VLC Media Player first

**Issue**: `No published iteration found`
- **Solution**: Publish your model in Azure Custom Vision portal (Performance → Publish)

**Issue**: `Twilio authentication failed`
- **Solution**: Verify `TWILIO_ACCOUNT_SID` and `TWILIO_AUTH_TOKEN` in `.env`

**Issue**: Jetson Nano WiFi not working
- **Solution**: Check driver installation:
  ```bash
  lsusb  # Verify card is detected
  sudo apt-get install linux-firmware
  ```

---

## 📈 Future Enhancements

- [ ] Multiple object class support (envelopes, people, vehicles)
- [ ] WebUI dashboard for live monitoring
- [ ] Historical analytics and reporting
- [ ] Integration with home automation (Home Assistant, SmartThings)
- [ ] On-device model training (TensorFlow Lite)
- [ ] Multi-camera support
- [ ] Mobile app for configuration

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Azure Custom Vision for providing the ML infrastructure
- NVIDIA for Jetson Nano platform and documentation
- Twilio for reliable SMS API
- OpenCV community for excellent documentation

---

## 📧 Contact

**Project Maintainer**: [Your Name]
- LinkedIn: [Your LinkedIn Profile]
- Email: your.email@example.com

**Project Link**: https://github.com/yourusername/smart-vision-sentinel

---

## 📚 Additional Resources

- [Azure Custom Vision Documentation](https://docs.microsoft.com/en-us/azure/cognitive-services/custom-vision-service/)
- [NVIDIA Jetson Nano Getting Started](https://developer.nvidia.com/embedded/learn/get-started-jetson-nano-devkit)
- [Twilio Python Quickstart](https://www.twilio.com/docs/sms/quickstart/python)
- [OpenCV RTSP Streaming Guide](https://docs.opencv.org/master/d8/dfe/classcv_1_1VideoCapture.html)

---

<p align="center">
  Made with ❤️ for making package delivery monitoring accessible to everyone
</p>

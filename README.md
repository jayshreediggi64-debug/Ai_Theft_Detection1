# Real-Time Theft Detection System for CCTV Cameras 🎥🔒

A sophisticated AI-powered theft detection system that monitors CCTV camera feeds in real-time and identifies suspicious activities using computer vision and deep learning.

## 🌟 Features

### Core Detection Capabilities
- **Real-time Object Detection**: Uses YOLOv8 for fast and accurate detection of people and objects
- **Behavior Analysis**: Identifies suspicious patterns including:
  - Grab-and-run behavior
  - Loitering/dwelling
  - Rapid movement (fleeing)
  - Object interaction monitoring
  - After-hours activity detection
  - Restricted zone violations
  
### Advanced Features
- **Multi-Camera Support**: Monitor multiple camera feeds simultaneously
- **Restricted Zone Monitoring**: Define areas that trigger alerts when accessed
- **Person Tracking**: Track individuals across frames to analyze behavior over time
- **Alert System**: Multiple severity levels (LOW, MEDIUM, HIGH)
- **Auto-Recording**: Automatically records video when alerts are triggered
- **Notification System**: 
  - Email alerts with snapshots
  - Webhook integration for custom systems
  - Telegram bot notifications
  
### Privacy & Compliance
- Optional face blurring
- Data retention policies
- GDPR-compliant logging

## 📋 Requirements

### System Requirements
- Python 3.8 or higher
- CUDA-capable GPU (recommended for better performance)
- Webcam or IP camera (RTSP support)
- 4GB RAM minimum (8GB recommended)

### Software Dependencies
See `requirements.txt` for full list:
- OpenCV
- PyTorch
- YOLOv8 (Ultralytics)
- NumPy

## 🚀 Installation

### 1. Clone or Download the Repository

```bash
# Create project directory
mkdir theft-detection
cd theft-detection
```

### 2. Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download YOLO Model

The YOLOv8 model will be automatically downloaded on first run. Alternatively, download manually:

```bash
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
```

## 💻 Usage

### Basic Usage

Run the basic theft detection system:

```bash
python theft_detection_system.py
```

This will:
- Open your default webcam (camera index 0)
- Start detecting people and objects
- Display live video feed with detections
- Alert when suspicious behavior is detected
- Save alert recordings to the `alerts/` folder

### Advanced Usage

For the advanced system with notifications:

```bash
python advanced_theft_detection.py
```

### Camera Configuration

#### Using Webcam
```python
detector = TheftDetectionSystem(camera_source=0)  # 0 for default webcam
```

#### Using IP Camera (RTSP)
```python
detector = TheftDetectionSystem(
    camera_source='rtsp://username:password@192.168.1.100:554/stream'
)
```

#### Using Video File
```python
detector = TheftDetectionSystem(camera_source='path/to/video.mp4')
```

### Adding Restricted Zones

Define areas that should trigger alerts when accessed:

```python
detector = TheftDetectionSystem(camera_source=0)

# Add restricted zone: (x1, y1, x2, y2)
detector.add_restricted_zone(100, 100, 300, 300)  # Top-left area
detector.add_restricted_zone(400, 200, 600, 400)  # Right area

detector.run()
```

### Configuring Notifications

#### Email Alerts

```python
from advanced_theft_detection import AdvancedTheftDetector

detector = AdvancedTheftDetector(camera_source=0)

detector.notifier.configure_email(
    smtp_server='smtp.gmail.com',
    smtp_port=587,
    sender_email='your_email@gmail.com',
    sender_password='your_app_password',  # Use App Password for Gmail
    recipients=['security@company.com', 'admin@company.com']
)

detector.run()
```

**Gmail App Password Setup:**
1. Enable 2-Factor Authentication in your Google Account
2. Go to Google Account → Security → App Passwords
3. Generate a new app password for "Mail"
4. Use this 16-character password in the configuration

#### Webhook Integration

```python
detector.notifier.configure_webhook('https://your-server.com/api/alerts')
```

The webhook will receive POST requests with this payload:
```json
{
  "event": "theft_alert",
  "data": {
    "type": "GRAB_AND_RUN",
    "severity": "HIGH",
    "description": "Possible grab-and-run behavior detected",
    "timestamp": "2024-01-29T14:30:45.123456",
    "camera_id": "STORE_ENTRANCE",
    "confidence": 0.87
  },
  "timestamp": "2024-01-29T14:30:45.123456"
}
```

#### Telegram Notifications

```python
detector.notifier.configure_telegram(
    bot_token='YOUR_BOT_TOKEN',
    chat_id='YOUR_CHAT_ID'
)
```

**Setting up Telegram Bot:**
1. Open Telegram and search for @BotFather
2. Send `/newbot` and follow instructions
3. Copy the bot token
4. Start a chat with your bot
5. Get your chat ID from https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates

## 🎯 Detection Types

### 1. Grab-and-Run
**Indicators:**
- Person approaches object
- Rapid movement detected
- Quick departure

**Severity:** HIGH

### 2. Loitering
**Indicators:**
- Person stays in area for extended period (>10s)
- Minimal movement
- Suspicious positioning

**Severity:** MEDIUM

### 3. Rapid Movement
**Indicators:**
- Fast movement exceeding threshold
- Possible fleeing behavior

**Severity:** HIGH

### 4. Restricted Zone Violation
**Indicators:**
- Entry into pre-defined restricted areas
- Unauthorized access

**Severity:** HIGH

### 5. After-Hours Activity
**Indicators:**
- Activity detected outside business hours (before 6 AM or after 10 PM)

**Severity:** HIGH

### 6. Crowd Detection
**Indicators:**
- Large group of people (>5)
- Potential organized theft

**Severity:** MEDIUM

## ⚙️ Configuration Options

### Basic Configuration

```python
config = {
    'camera_id': 'STORE_ENTRANCE',        # Camera identifier
    'confidence_threshold': 0.5,           # Detection confidence (0-1)
    'alert_cooldown': 5,                   # Seconds between alerts
    'enable_face_blur': True,              # Privacy protection
    'enable_license_plate_blur': False     # Vehicle privacy
}

detector = AdvancedTheftDetector(camera_source=0, config=config)
```

### Customizing Detection Parameters

Edit the class initialization in the script:

```python
# Loitering threshold (seconds)
self.loitering_threshold = 15

# Rapid movement threshold (pixels per frame)
self.rapid_movement_threshold = 50

# Alert cooldown (seconds)
self.alert_cooldown = 5

# Recording duration (seconds)
self.recording_duration = 10
```

## 📁 Output Files

The system creates the following files:

```
theft-detection/
├── alerts/
│   ├── theft_alert_20240129_143045.mp4     # Alert video recordings
│   ├── alert_20240129_143045.json          # Alert metadata
│   └── snapshot_GRAB_AND_RUN_20240129.jpg  # Alert snapshots
├── alert_summary.json                       # Summary of all alerts
└── alert_history.json                       # Detailed alert history
```

### Alert JSON Format

```json
{
  "type": "GRAB_AND_RUN",
  "severity": "HIGH",
  "confidence": 0.87,
  "description": "Possible grab-and-run behavior detected",
  "timestamp": "2024-01-29T14:30:45.123456",
  "camera_id": "STORE_ENTRANCE",
  "bbox": [245, 180, 340, 450],
  "indicators": {
    "proximity": 65.3,
    "velocity": 42.8
  }
}
```

## 🎮 Keyboard Controls

While the system is running:

- **'q'** - Quit the application
- **'r'** - Add restricted zone (interactive)
- **'p'** - Pause/Resume detection
- **'s'** - Take screenshot

## 🔧 Troubleshooting

### Camera Not Opening
```python
# Test camera connection
import cv2
cap = cv2.VideoCapture(0)
print(cap.isOpened())  # Should print True
cap.release()
```

### CUDA/GPU Issues
If you don't have a GPU or CUDA installed, the system will automatically use CPU:
```bash
# Force CPU usage
export CUDA_VISIBLE_DEVICES=""
python theft_detection_system.py
```

### Model Download Issues
```bash
# Manually download model
pip install ultralytics
python -c "from ultralytics import YOLO; model = YOLO('yolov8n.pt')"
```

### Low FPS Performance

**Solutions:**
1. Use lighter model: Change `yolov8n.pt` to `yolov8n.pt` (already the lightest)
2. Reduce frame size:
   ```python
   frame = cv2.resize(frame, (640, 480))
   ```
3. Skip frames:
   ```python
   if frame_count % 2 == 0:  # Process every other frame
       # Run detection
   ```

## 📊 Performance Optimization

### For High FPS
- Use NVIDIA GPU with CUDA
- Use YOLOv8n (nano) model
- Reduce input resolution
- Process every Nth frame

### For Higher Accuracy
- Use YOLOv8l (large) or YOLOv8x (extra large) models
- Increase confidence threshold
- Process every frame
- Use higher resolution input

## 🔒 Security & Privacy

### Best Practices
1. **Data Retention**: Automatically delete old recordings
2. **Access Control**: Implement user authentication
3. **Encryption**: Encrypt stored videos and alerts
4. **Privacy Zones**: Blur faces in non-critical areas
5. **Audit Logs**: Keep logs of who accesses the system

### GDPR Compliance
- Inform people about CCTV monitoring
- Limit data retention period
- Implement right to access/deletion
- Secure data storage and transmission

## 🌐 Multi-Camera Setup

```python
import threading

def run_camera(camera_id, rtsp_url):
    config = {'camera_id': camera_id}
    detector = AdvancedTheftDetector(camera_source=rtsp_url, config=config)
    detector.run()

# Run multiple cameras
cameras = [
    ('ENTRANCE', 'rtsp://192.168.1.100:554/stream'),
    ('CHECKOUT', 'rtsp://192.168.1.101:554/stream'),
    ('STORAGE', 'rtsp://192.168.1.102:554/stream')
]

threads = []
for cam_id, url in cameras:
    t = threading.Thread(target=run_camera, args=(cam_id, url))
    t.start()
    threads.append(t)

for t in threads:
    t.join()
```

## 🤝 Integration Examples

### Integration with Home Assistant

```yaml
# configuration.yaml
camera:
  - platform: generic
    still_image_url: http://localhost:5000/snapshot
    name: Theft Detection

automation:
  - alias: "Theft Alert"
    trigger:
      platform: webhook
      webhook_id: theft_alert
    action:
      - service: notify.mobile_app
        data:
          message: "Theft detected!"
```

### Integration with Discord

```python
import requests

def send_discord_alert(alert_data, webhook_url):
    payload = {
        "content": f"🚨 **SECURITY ALERT**",
        "embeds": [{
            "title": alert_data['type'],
            "description": alert_data['description'],
            "color": 16711680,  # Red
            "fields": [
                {"name": "Severity", "value": alert_data['severity']},
                {"name": "Time", "value": alert_data['timestamp']}
            ]
        }]
    }
    requests.post(webhook_url, json=payload)
```

## 📈 Future Enhancements

- [ ] Deep learning-based behavior prediction
- [ ] Integration with access control systems
- [ ] Cloud storage for recordings
- [ ] Mobile app for remote monitoring
- [ ] AI-powered false positive reduction
- [ ] License plate recognition
- [ ] Facial recognition (with consent)
- [ ] Heat mapping of high-risk areas
- [ ] Integration with alarm systems

## 📄 License

This project is provided as-is for educational and commercial use. Please ensure compliance with local surveillance laws.

## ⚠️ Legal Disclaimer

- **Surveillance Laws**: Ensure compliance with local CCTV and surveillance regulations
- **Privacy Rights**: Respect privacy laws and inform people about monitoring
- **Data Protection**: Comply with GDPR, CCPA, and other data protection regulations
- **Use Responsibly**: This tool is for legitimate security purposes only

## 🆘 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the configuration options
3. Test with a simple webcam setup first
4. Check camera connectivity and permissions

## 🙏 Acknowledgments

- YOLOv8 by Ultralytics
- OpenCV community
- PyTorch team

---

**Remember**: Always use this system ethically and in compliance with applicable laws and regulations.

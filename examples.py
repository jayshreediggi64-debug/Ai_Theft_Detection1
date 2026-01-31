"""
Example Usage Scripts for Theft Detection System

This file contains various usage examples and code snippets
"""

# ============================================================================
# EXAMPLE 1: Basic Setup with Webcam
# ============================================================================

def example_basic_webcam():
    """Simplest possible setup - just detect with webcam"""
    from theft_detection_system import TheftDetectionSystem
    
    detector = TheftDetectionSystem(camera_source=0)
    detector.run()


# ============================================================================
# EXAMPLE 2: IP Camera (RTSP Stream)
# ============================================================================

def example_ip_camera():
    """Connect to IP camera using RTSP"""
    from theft_detection_system import TheftDetectionSystem
    
    # RTSP URL format: rtsp://username:password@ip:port/stream
    camera_url = 'rtsp://admin:password123@192.168.1.100:554/stream1'
    
    detector = TheftDetectionSystem(camera_source=camera_url)
    detector.run()


# ============================================================================
# EXAMPLE 3: With Restricted Zones
# ============================================================================

def example_restricted_zones():
    """Monitor specific areas like cash registers or storage"""
    from theft_detection_system import TheftDetectionSystem
    
    detector = TheftDetectionSystem(camera_source=0)
    
    # Define restricted zones (x1, y1, x2, y2)
    # You'll need to adjust these coordinates based on your camera view
    detector.add_restricted_zone(100, 100, 300, 300)  # Cash register area
    detector.add_restricted_zone(400, 150, 600, 350)  # Storage room entrance
    
    detector.run()


# ============================================================================
# EXAMPLE 4: Advanced System with Email Notifications
# ============================================================================

def example_email_alerts():
    """Send email alerts when theft is detected"""
    from advanced_theft_detection import AdvancedTheftDetector
    
    config = {
        'camera_id': 'STORE_MAIN',
        'confidence_threshold': 0.6
    }
    
    detector = AdvancedTheftDetector(camera_source=0, config=config)
    
    # Configure email alerts
    detector.notifier.configure_email(
        smtp_server='smtp.gmail.com',
        smtp_port=587,
        sender_email='security@yourstore.com',
        sender_password='your_app_password',  # Use App Password for Gmail
        recipients=['manager@yourstore.com', 'security@yourstore.com']
    )
    
    detector.run()


# ============================================================================
# EXAMPLE 5: Multiple Notification Channels
# ============================================================================

def example_multiple_notifications():
    """Send alerts via email, webhook, and Telegram"""
    from advanced_theft_detection import AdvancedTheftDetector
    
    config = {
        'camera_id': 'JEWELRY_STORE',
        'confidence_threshold': 0.5,
        'alert_cooldown': 3  # 3 seconds between alerts
    }
    
    detector = AdvancedTheftDetector(camera_source=0, config=config)
    
    # Email notifications
    detector.notifier.configure_email(
        smtp_server='smtp.gmail.com',
        smtp_port=587,
        sender_email='alerts@jewelry.com',
        sender_password='app_password_here',
        recipients=['owner@jewelry.com']
    )
    
    # Webhook for custom integrations
    detector.notifier.configure_webhook(
        'https://your-server.com/api/theft-alerts'
    )
    
    # Telegram bot
    detector.notifier.configure_telegram(
        bot_token='123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11',
        chat_id='123456789'
    )
    
    # Add restricted zones
    detector.add_restricted_zone('Display Case', 200, 150, 500, 450)
    detector.add_restricted_zone('Safe Area', 50, 50, 250, 200)
    
    detector.run()


# ============================================================================
# EXAMPLE 6: Multi-Camera Setup
# ============================================================================

def example_multi_camera():
    """Monitor multiple cameras simultaneously"""
    import threading
    from advanced_theft_detection import AdvancedTheftDetector
    
    cameras = [
        {
            'id': 'ENTRANCE',
            'source': 'rtsp://192.168.1.100:554/stream',
            'zones': [('Main Door', 100, 100, 400, 500)]
        },
        {
            'id': 'CHECKOUT',
            'source': 'rtsp://192.168.1.101:554/stream',
            'zones': [('Cash Register', 200, 150, 600, 400)]
        },
        {
            'id': 'STORAGE',
            'source': 'rtsp://192.168.1.102:554/stream',
            'zones': [('Stock Room', 50, 50, 700, 600)]
        }
    ]
    
    def monitor_camera(camera_info):
        config = {
            'camera_id': camera_info['id'],
            'confidence_threshold': 0.5
        }
        
        detector = AdvancedTheftDetector(
            camera_source=camera_info['source'],
            config=config
        )
        
        # Add zones
        for zone_name, x1, y1, x2, y2 in camera_info['zones']:
            detector.add_restricted_zone(zone_name, x1, y1, x2, y2)
        
        detector.run()
    
    # Start monitoring threads
    threads = []
    for camera in cameras:
        thread = threading.Thread(target=monitor_camera, args=(camera,))
        thread.start()
        threads.append(thread)
    
    # Wait for all threads
    for thread in threads:
        thread.join()


# ============================================================================
# EXAMPLE 7: Process Recorded Video File
# ============================================================================

def example_video_file():
    """Analyze a recorded video file"""
    from theft_detection_system import TheftDetectionSystem
    
    # Path to video file
    video_path = 'path/to/your/recording.mp4'
    
    detector = TheftDetectionSystem(camera_source=video_path)
    detector.run()


# ============================================================================
# EXAMPLE 8: Custom Detection Threshold
# ============================================================================

def example_custom_threshold():
    """Adjust detection sensitivity"""
    from theft_detection_system import TheftDetectionSystem
    
    # Higher threshold = fewer detections but more accurate
    # Lower threshold = more detections but more false positives
    
    detector = TheftDetectionSystem(
        camera_source=0,
        confidence_threshold=0.7  # 70% confidence required
    )
    
    # Adjust behavior parameters
    detector.loitering_threshold = 20  # 20 seconds before loitering alert
    detector.rapid_movement_threshold = 60  # Pixels per frame for fleeing
    
    detector.run()


# ============================================================================
# EXAMPLE 9: After-Hours Monitoring
# ============================================================================

def example_after_hours():
    """Special monitoring for after business hours"""
    from advanced_theft_detection import AdvancedTheftDetector
    from datetime import datetime
    
    config = {
        'camera_id': 'NIGHT_WATCH',
        'confidence_threshold': 0.4,  # More sensitive at night
        'alert_cooldown': 2  # Faster alerts
    }
    
    detector = AdvancedTheftDetector(camera_source=0, config=config)
    
    # Configure for immediate alerts
    detector.notifier.configure_email(
        smtp_server='smtp.gmail.com',
        smtp_port=587,
        sender_email='night.security@store.com',
        sender_password='password',
        recipients=['emergency@store.com', 'police@local.gov']
    )
    
    # Run monitoring
    hour = datetime.now().hour
    if hour < 6 or hour > 22:
        print("After-hours mode: Enhanced sensitivity")
        detector.run()
    else:
        print("Currently business hours")


# ============================================================================
# EXAMPLE 10: Discord Integration
# ============================================================================

def example_discord_webhook():
    """Send alerts to Discord channel"""
    from advanced_theft_detection import AdvancedTheftDetector
    import requests
    
    def send_discord_alert(alert_data):
        """Custom Discord notification"""
        webhook_url = 'YOUR_DISCORD_WEBHOOK_URL'
        
        # Format message
        embed = {
            "title": f"🚨 {alert_data['type']}",
            "description": alert_data['description'],
            "color": 16711680,  # Red
            "fields": [
                {
                    "name": "Severity",
                    "value": alert_data['severity'],
                    "inline": True
                },
                {
                    "name": "Camera",
                    "value": alert_data.get('camera_id', 'Unknown'),
                    "inline": True
                },
                {
                    "name": "Timestamp",
                    "value": alert_data['timestamp'],
                    "inline": False
                }
            ],
            "footer": {
                "text": "Automated Security System"
            }
        }
        
        payload = {
            "embeds": [embed]
        }
        
        requests.post(webhook_url, json=payload)
    
    # Use the detector
    detector = AdvancedTheftDetector(camera_source=0)
    
    # You would need to modify the detector to call send_discord_alert
    # when alerts are generated
    
    detector.run()


# ============================================================================
# EXAMPLE 11: Test Camera Connection
# ============================================================================

def example_test_camera():
    """Test if your camera is working"""
    import cv2
    
    # Test different camera indices
    for i in range(5):
        print(f"\nTesting camera index {i}...")
        cap = cv2.VideoCapture(i)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"✓ Camera {i} works! Resolution: {frame.shape[1]}x{frame.shape[0]}")
                cv2.imshow(f'Camera {i}', frame)
                cv2.waitKey(2000)  # Show for 2 seconds
                cv2.destroyAllWindows()
            cap.release()
        else:
            print(f"✗ Camera {i} not available")


# ============================================================================
# EXAMPLE 12: Logging Configuration
# ============================================================================

def example_with_logging():
    """Enable detailed logging for debugging"""
    import logging
    from theft_detection_system import TheftDetectionSystem
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('theft_detection.log'),
            logging.StreamHandler()
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Starting theft detection system")
    
    detector = TheftDetectionSystem(camera_source=0)
    detector.run()


# ============================================================================
# Run Examples
# ============================================================================

if __name__ == "__main__":
    print("""
    Available Examples:
    
    1. Basic Webcam Detection
    2. IP Camera (RTSP)
    3. With Restricted Zones
    4. Email Alerts
    5. Multiple Notifications
    6. Multi-Camera Setup
    7. Process Video File
    8. Custom Threshold
    9. After-Hours Monitoring
    10. Discord Integration
    11. Test Camera
    12. With Logging
    
    Uncomment the example you want to run below:
    """)
    
    # Uncomment one of these to run:
    # example_basic_webcam()
    # example_ip_camera()
    # example_restricted_zones()
    # example_email_alerts()
    # example_multiple_notifications()
    # example_multi_camera()
    # example_video_file()
    # example_custom_threshold()
    # example_after_hours()
    # example_discord_webhook()
    example_test_camera()
    # example_with_logging()

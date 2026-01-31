"""
Advanced Theft Detection System with Alert Notifications
Includes email, webhook, and telegram notifications
"""

import cv2
import numpy as np
from ultralytics import YOLO
import time
from collections import deque
from datetime import datetime
import threading
import json
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
import requests
from typing import List, Dict, Optional

class AlertNotificationSystem:
    """Handles various notification methods for theft alerts"""
    
    def __init__(self):
        self.email_config = None
        self.webhook_url = None
        self.telegram_config = None
    
    def configure_email(self, smtp_server, smtp_port, sender_email, sender_password, recipients):
        """Configure email notifications"""
        self.email_config = {
            'server': smtp_server,
            'port': smtp_port,
            'sender': sender_email,
            'password': sender_password,
            'recipients': recipients
        }
    
    def configure_webhook(self, webhook_url):
        """Configure webhook for custom integrations"""
        self.webhook_url = webhook_url
    
    def configure_telegram(self, bot_token, chat_id):
        """Configure Telegram bot notifications"""
        self.telegram_config = {
            'token': bot_token,
            'chat_id': chat_id
        }
    
    def send_email_alert(self, alert_data, image_path=None):
        """Send email notification"""
        if not self.email_config:
            return False
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_config['sender']
            msg['To'] = ', '.join(self.email_config['recipients'])
            msg['Subject'] = f"🚨 SECURITY ALERT: {alert_data['type']}"
            
            # Email body
            body = f"""
SECURITY ALERT DETECTED

Alert Type: {alert_data['type']}
Severity: {alert_data['severity']}
Description: {alert_data['description']}
Timestamp: {alert_data['timestamp']}
Location: Camera {alert_data.get('camera_id', 'Unknown')}

This is an automated alert from your theft detection system.
Please review the attached image and take appropriate action.

---
Automated Security System
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach image if provided
            if image_path and os.path.exists(image_path):
                with open(image_path, 'rb') as f:
                    img = MIMEImage(f.read())
                    img.add_header('Content-Disposition', 'attachment', 
                                 filename=os.path.basename(image_path))
                    msg.attach(img)
            
            # Send email
            with smtplib.SMTP(self.email_config['server'], self.email_config['port']) as server:
                server.starttls()
                server.login(self.email_config['sender'], self.email_config['password'])
                server.send_message(msg)
            
            print("✅ Email alert sent successfully")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return False
    
    def send_webhook_alert(self, alert_data):
        """Send webhook notification"""
        if not self.webhook_url:
            return False
        
        try:
            payload = {
                'event': 'theft_alert',
                'data': alert_data,
                'timestamp': datetime.now().isoformat()
            }
            
            response = requests.post(
                self.webhook_url,
                json=payload,
                timeout=5
            )
            
            if response.status_code == 200:
                print("✅ Webhook alert sent successfully")
                return True
            else:
                print(f"⚠️  Webhook returned status {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Failed to send webhook: {e}")
            return False
    
    def send_telegram_alert(self, alert_data, image_path=None):
        """Send Telegram notification"""
        if not self.telegram_config:
            return False
        
        try:
            # Send text message
            message = f"""
🚨 *SECURITY ALERT*

*Type:* {alert_data['type']}
*Severity:* {alert_data['severity']}
*Description:* {alert_data['description']}
*Time:* {alert_data['timestamp']}
            """
            
            url = f"https://api.telegram.org/bot{self.telegram_config['token']}/sendMessage"
            payload = {
                'chat_id': self.telegram_config['chat_id'],
                'text': message,
                'parse_mode': 'Markdown'
            }
            
            response = requests.post(url, json=payload, timeout=5)
            
            # Send image if provided
            if image_path and os.path.exists(image_path):
                url = f"https://api.telegram.org/bot{self.telegram_config['token']}/sendPhoto"
                with open(image_path, 'rb') as photo:
                    files = {'photo': photo}
                    data = {'chat_id': self.telegram_config['chat_id']}
                    requests.post(url, files=files, data=data, timeout=10)
            
            print("✅ Telegram alert sent successfully")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send Telegram alert: {e}")
            return False


class AdvancedTheftDetector:
    """Advanced theft detection with ML-based behavior analysis"""
    
    def __init__(self, camera_source=0, config=None):
        self.camera_source = camera_source
        self.config = config or {}
        
        # Initialize YOLO model
        print("Loading YOLO model...")
        self.model = YOLO('yolov8n.pt')
        
        # Initialize notification system
        self.notifier = AlertNotificationSystem()
        
        # Detection parameters
        self.confidence_threshold = self.config.get('confidence_threshold', 0.5)
        
        # Behavior tracking
        self.person_tracks = {}
        self.object_interactions = deque(maxlen=100)
        self.alert_history = []
        
        # Advanced features
        self.enable_face_blur = self.config.get('enable_face_blur', False)
        self.enable_license_plate_blur = self.config.get('enable_license_plate_blur', False)
        
        # Multi-camera support
        self.camera_id = self.config.get('camera_id', 'CAM_001')
        
        # Alert cooldown
        self.last_alert_time = {}
        self.alert_cooldown = self.config.get('alert_cooldown', 5)
        
        # Recording
        self.recording = False
        self.video_writer = None
        
        # Restricted zones
        self.restricted_zones = []
        
        # Theft patterns
        self.theft_patterns = {
            'grab_and_run': {
                'indicators': ['rapid_movement', 'object_interaction'],
                'threshold': 0.7
            },
            'loitering': {
                'indicators': ['long_duration', 'minimal_movement'],
                'threshold': 0.6
            },
            'after_hours': {
                'indicators': ['time_violation', 'presence'],
                'threshold': 0.9
            }
        }
    
    def add_restricted_zone(self, name, x1, y1, x2, y2):
        """Add a named restricted zone"""
        self.restricted_zones.append({
            'name': name,
            'coords': (x1, y1, x2, y2),
            'violations': []
        })
    
    def detect_suspicious_behavior(self, detections, frame_shape, timestamp):
        """
        Advanced behavior analysis using multiple indicators
        
        Returns:
            List of alerts with confidence scores
        """
        alerts = []
        current_time = time.time()
        
        # Extract persons and objects
        persons = self._extract_persons(detections)
        objects = self._extract_objects(detections)
        
        # 1. Object interaction analysis
        for person in persons:
            for obj in objects:
                distance = self._calculate_distance(person['center'], obj['center'])
                
                if distance < 80:  # Close proximity
                    # Check velocity
                    person_id = self._track_person(person)
                    
                    if person_id in self.person_tracks:
                        velocity = self._calculate_velocity(person_id)
                        
                        if velocity > 40:  # Fast movement
                            confidence = min(0.9, velocity / 50)
                            alerts.append({
                                'type': 'GRAB_AND_RUN',
                                'severity': 'HIGH',
                                'confidence': confidence,
                                'description': f'Possible grab-and-run behavior detected',
                                'bbox': person['bbox'],
                                'timestamp': timestamp,
                                'camera_id': self.camera_id,
                                'indicators': {
                                    'proximity': distance,
                                    'velocity': velocity
                                }
                            })
        
        # 2. Dwelling/Loitering analysis
        for person in persons:
            person_id = self._track_person(person)
            
            if person_id in self.person_tracks:
                track = self.person_tracks[person_id]
                duration = current_time - track['first_seen']
                
                if duration > 15:  # 15 seconds
                    movement_variance = self._calculate_movement_variance(person_id)
                    
                    if movement_variance < 20:  # Low movement
                        alerts.append({
                            'type': 'LOITERING',
                            'severity': 'MEDIUM',
                            'confidence': 0.7,
                            'description': f'Person loitering for {duration:.0f} seconds',
                            'bbox': person['bbox'],
                            'timestamp': timestamp,
                            'camera_id': self.camera_id,
                            'indicators': {
                                'duration': duration,
                                'movement_variance': movement_variance
                            }
                        })
        
        # 3. Restricted zone monitoring
        for person in persons:
            for zone in self.restricted_zones:
                if self._is_in_zone(person['center'], zone['coords']):
                    alerts.append({
                        'type': 'ZONE_VIOLATION',
                        'severity': 'HIGH',
                        'confidence': 0.95,
                        'description': f'Unauthorized access to {zone["name"]}',
                        'bbox': person['bbox'],
                        'timestamp': timestamp,
                        'camera_id': self.camera_id,
                        'zone': zone['name']
                    })
        
        # 4. After-hours detection
        hour = datetime.now().hour
        if (hour < 6 or hour > 22) and len(persons) > 0:
            alerts.append({
                'type': 'AFTER_HOURS',
                'severity': 'HIGH',
                'confidence': 0.85,
                'description': f'Activity detected at {datetime.now().strftime("%H:%M")}',
                'bbox': persons[0]['bbox'],
                'timestamp': timestamp,
                'camera_id': self.camera_id
            })
        
        # 5. Crowd behavior analysis
        if len(persons) > 5:
            alerts.append({
                'type': 'CROWD_DETECTED',
                'severity': 'MEDIUM',
                'confidence': 0.6,
                'description': f'Large group detected ({len(persons)} people)',
                'timestamp': timestamp,
                'camera_id': self.camera_id
            })
        
        return alerts
    
    def _extract_persons(self, detections):
        """Extract person detections"""
        persons = []
        for det in detections:
            if det['class'] == 0:  # Person class
                persons.append({
                    'bbox': det['bbox'],
                    'confidence': det['confidence'],
                    'center': self._get_bbox_center(det['bbox'])
                })
        return persons
    
    def _extract_objects(self, detections):
        """Extract object detections (bags, laptops, etc.)"""
        valuable_classes = [24, 26, 28, 63, 67]  # backpack, handbag, suitcase, laptop, phone
        objects = []
        
        for det in detections:
            if det['class'] in valuable_classes:
                objects.append({
                    'class': det['class'],
                    'bbox': det['bbox'],
                    'confidence': det['confidence'],
                    'center': self._get_bbox_center(det['bbox'])
                })
        return objects
    
    def _track_person(self, person):
        """Track person across frames"""
        person_center = person['center']
        current_time = time.time()
        
        # Find matching track
        min_distance = float('inf')
        matched_id = None
        
        for track_id, track in self.person_tracks.items():
            if current_time - track['last_seen'] < 1.0:  # Active track
                last_pos = track['positions'][-1]
                distance = np.linalg.norm(
                    np.array(person_center) - np.array(last_pos)
                )
                
                if distance < min_distance and distance < 100:
                    min_distance = distance
                    matched_id = track_id
        
        if matched_id is not None:
            self.person_tracks[matched_id]['positions'].append(person_center)
            self.person_tracks[matched_id]['last_seen'] = current_time
            return matched_id
        else:
            new_id = len(self.person_tracks)
            self.person_tracks[new_id] = {
                'positions': deque([person_center], maxlen=50),
                'first_seen': current_time,
                'last_seen': current_time
            }
            return new_id
    
    def _calculate_velocity(self, person_id):
        """Calculate person's velocity"""
        track = self.person_tracks[person_id]
        
        if len(track['positions']) < 2:
            return 0
        
        recent_positions = list(track['positions'])[-5:]
        
        if len(recent_positions) < 2:
            return 0
        
        total_distance = 0
        for i in range(1, len(recent_positions)):
            distance = np.linalg.norm(
                np.array(recent_positions[i]) - np.array(recent_positions[i-1])
            )
            total_distance += distance
        
        return total_distance / len(recent_positions)
    
    def _calculate_movement_variance(self, person_id):
        """Calculate variance in person's movement"""
        track = self.person_tracks[person_id]
        positions = np.array(list(track['positions']))
        
        if len(positions) < 2:
            return 0
        
        return np.var(positions, axis=0).mean()
    
    def _calculate_distance(self, point1, point2):
        """Calculate Euclidean distance between two points"""
        return np.linalg.norm(np.array(point1) - np.array(point2))
    
    def _get_bbox_center(self, bbox):
        """Get center point of bounding box"""
        x1, y1, x2, y2 = bbox
        return ((x1 + x2) / 2, (y1 + y2) / 2)
    
    def _is_in_zone(self, point, zone_coords):
        """Check if point is inside zone"""
        x1, y1, x2, y2 = zone_coords
        px, py = point
        return x1 <= px <= x2 and y1 <= py <= y2
    
    def handle_alerts(self, alerts, frame):
        """Process and send alerts"""
        if not alerts:
            return
        
        current_time = time.time()
        
        # Filter high-priority alerts
        high_priority = [a for a in alerts if a['severity'] == 'HIGH']
        
        for alert in high_priority:
            alert_type = alert['type']
            
            # Check cooldown
            if alert_type in self.last_alert_time:
                if current_time - self.last_alert_time[alert_type] < self.alert_cooldown:
                    continue
            
            # Update cooldown
            self.last_alert_time[alert_type] = current_time
            
            # Save alert snapshot
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            snapshot_path = f"alerts/snapshot_{alert_type}_{timestamp}.jpg"
            os.makedirs("alerts", exist_ok=True)
            cv2.imwrite(snapshot_path, frame)
            
            # Send notifications
            print(f"\n🚨 HIGH PRIORITY ALERT: {alert_type}")
            print(f"   Description: {alert['description']}")
            print(f"   Confidence: {alert.get('confidence', 0):.2%}")
            
            # Email notification
            if self.notifier.email_config:
                threading.Thread(
                    target=self.notifier.send_email_alert,
                    args=(alert, snapshot_path)
                ).start()
            
            # Webhook notification
            if self.notifier.webhook_url:
                threading.Thread(
                    target=self.notifier.send_webhook_alert,
                    args=(alert,)
                ).start()
            
            # Telegram notification
            if self.notifier.telegram_config:
                threading.Thread(
                    target=self.notifier.send_telegram_alert,
                    args=(alert, snapshot_path)
                ).start()
            
            # Store in history
            self.alert_history.append(alert)
    
    def draw_visualization(self, frame, detections, alerts):
        """Draw all visualizations on frame"""
        # Draw detections
        for det in detections:
            x1, y1, x2, y2 = map(int, det['bbox'])
            class_id = det['class']
            conf = det['confidence']
            
            color = (0, 255, 0) if class_id == 0 else (255, 165, 0)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            label = f"{self.model.names[class_id]}: {conf:.2f}"
            cv2.putText(frame, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Draw restricted zones
        for zone in self.restricted_zones:
            x1, y1, x2, y2 = map(int, zone['coords'])
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
            cv2.putText(frame, zone['name'], (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        
        # Draw alerts
        y_offset = 30
        for alert in alerts:
            color = (0, 0, 255) if alert['severity'] == 'HIGH' else (0, 165, 255)
            text = f"[{alert['severity']}] {alert['type']}"
            cv2.putText(frame, text, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            y_offset += 30
        
        return frame
    
    def run(self):
        """Main detection loop"""
        print(f"Starting Advanced Theft Detection System")
        print(f"Camera ID: {self.camera_id}")
        
        cap = cv2.VideoCapture(self.camera_source)
        
        if not cap.isOpened():
            print("Error: Could not open camera")
            return
        
        fps_time = time.time()
        frame_count = 0
        fps = 0
        
        try:
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    break
                
                frame_count += 1
                timestamp = datetime.now().isoformat()
                
                # Calculate FPS
                if frame_count % 30 == 0:
                    fps = 30 / (time.time() - fps_time)
                    fps_time = time.time()
                
                # Run detection
                results = self.model(frame, conf=self.confidence_threshold, verbose=False)
                
                # Extract detections
                detections = []
                for result in results:
                    for box in result.boxes:
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        detections.append({
                            'bbox': (x1, y1, x2, y2),
                            'confidence': float(box.conf[0]),
                            'class': int(box.cls[0])
                        })
                
                # Analyze behavior
                alerts = self.detect_suspicious_behavior(
                    detections, frame.shape, timestamp
                )
                
                # Handle alerts
                self.handle_alerts(alerts, frame)
                
                # Visualize
                display_frame = self.draw_visualization(
                    frame.copy(), detections, alerts
                )
                
                # Add status
                status = f"FPS: {fps:.1f} | Camera: {self.camera_id} | Alerts: {len(self.alert_history)}"
                cv2.putText(display_frame, status, (10, frame.shape[0] - 20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                cv2.imshow('Advanced Theft Detection', display_frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
            
            # Save summary
            if self.alert_history:
                with open('alert_history.json', 'w') as f:
                    json.dump(self.alert_history, f, indent=2)
                print(f"\nSaved {len(self.alert_history)} alerts")


# Example usage
if __name__ == "__main__":
    # Configuration
    config = {
        'camera_id': 'STORE_ENTRANCE',
        'confidence_threshold': 0.5,
        'alert_cooldown': 5,
        'enable_face_blur': True
    }
    
    # Initialize detector
    detector = AdvancedTheftDetector(camera_source=0, config=config)
    
    # Configure notifications (optional)
    # detector.notifier.configure_email(
    #     smtp_server='smtp.gmail.com',
    #     smtp_port=587,
    #     sender_email='your_email@gmail.com',
    #     sender_password='your_app_password',
    #     recipients=['security@company.com']
    # )
    
    # detector.notifier.configure_webhook('https://your-webhook-url.com/alerts')
    
    # detector.notifier.configure_telegram(
    #     bot_token='YOUR_BOT_TOKEN',
    #     chat_id='YOUR_CHAT_ID'
    # )
    
    # Add restricted zones
    # detector.add_restricted_zone('Cash Register', 100, 100, 300, 300)
    # detector.add_restricted_zone('Storage Room', 400, 200, 600, 400)
    
    # Run detection
    detector.run()

"""
Real-Time Theft Detection System for CCTV Cameras
Uses computer vision and AI to detect suspicious activities in real-time
"""

import cv2
import numpy as np
# import torch
from ultralytics import YOLO
import time
from collections import deque
from datetime import datetime
import threading
import json
import os

class TheftDetectionSystem:
    def __init__(self, camera_source=0, confidence_threshold=0.5):
        """
        Initialize the theft detection system
        
        Args:
            camera_source: Camera index (0 for webcam) or RTSP URL for IP camera
            confidence_threshold: Minimum confidence for object detection
        """
        self.camera_source = camera_source
        self.confidence_threshold = confidence_threshold
        
        # Load YOLO model for object detection
        print("Loading YOLO model...")
        self.model = YOLO('yolov8n.pt')  # Using YOLOv8 nano for speed
        
        # Define suspicious object classes (COCO dataset indices)
        self.suspicious_objects = {
            'person': 0,
            'backpack': 24,
            'handbag': 26,
            'suitcase': 28,
            'bottle': 39,
            'knife': 43,
            'laptop': 63,
            'cell phone': 67
        }
        
        # Tracking data structures
        self.person_tracks = {}  # Track people movement
        self.object_history = deque(maxlen=100)  # Recent detections
        self.alert_history = []
        
        # Behavior analysis parameters
        self.loitering_threshold = 10  # seconds
        self.rapid_movement_threshold = 50  # pixels per frame
        self.restricted_zones = []  # Define restricted areas
        
        # Alert system
        self.alert_cooldown = 5  # seconds between alerts
        self.last_alert_time = 0
        
        # Video recording
        self.record_on_alert = True
        self.recording = False
        self.video_writer = None
        
    def add_restricted_zone(self, x1, y1, x2, y2):
        """Add a restricted zone to monitor"""
        self.restricted_zones.append({
            'coords': (x1, y1, x2, y2),
            'violations': 0
        })
    
    def detect_theft_indicators(self, detections, frame_shape):
        """
        Analyze detections for theft indicators
        
        Returns:
            list of alerts with severity levels
        """
        alerts = []
        current_time = time.time()
        
        # Extract persons and objects
        persons = []
        suspicious_items = []
        
        for detection in detections:
            class_id = int(detection['class'])
            bbox = detection['bbox']
            confidence = detection['confidence']
            
            if class_id == 0:  # Person
                persons.append({
                    'bbox': bbox,
                    'confidence': confidence,
                    'center': self._get_bbox_center(bbox)
                })
            elif class_id in self.suspicious_objects.values():
                suspicious_items.append({
                    'class': class_id,
                    'bbox': bbox,
                    'confidence': confidence
                })
        
        # Behavior Analysis
        
        # 1. Check for grabbing/reaching behavior (person near objects)
        for person in persons:
            person_center = person['center']
            
            for item in suspicious_items:
                item_center = self._get_bbox_center(item['bbox'])
                distance = np.linalg.norm(
                    np.array(person_center) - np.array(item_center)
                )
                
                # If person is very close to valuable item
                if distance < 100:  # pixels
                    alerts.append({
                        'type': 'SUSPICIOUS_INTERACTION',
                        'severity': 'MEDIUM',
                        'description': 'Person in close proximity to item',
                        'bbox': person['bbox'],
                        'timestamp': datetime.now().isoformat()
                    })
        
        # 2. Loitering detection
        for person in persons:
            person_id = self._track_person(person)
            
            if person_id in self.person_tracks:
                track = self.person_tracks[person_id]
                duration = current_time - track['first_seen']
                
                # Check if person has been loitering
                if duration > self.loitering_threshold:
                    movement = np.linalg.norm(
                        np.array(person['center']) - np.array(track['positions'][-1])
                    )
                    
                    if movement < 30:  # Not moving much
                        alerts.append({
                            'type': 'LOITERING',
                            'severity': 'LOW',
                            'description': f'Person loitering for {duration:.1f}s',
                            'bbox': person['bbox'],
                            'timestamp': datetime.now().isoformat()
                        })
        
        # 3. Rapid movement detection (running/fleeing)
        for person in persons:
            person_id = self._track_person(person)
            
            if person_id in self.person_tracks:
                track = self.person_tracks[person_id]
                
                if len(track['positions']) >= 2:
                    recent_movement = np.linalg.norm(
                        np.array(person['center']) - np.array(track['positions'][-2])
                    )
                    
                    if recent_movement > self.rapid_movement_threshold:
                        alerts.append({
                            'type': 'RAPID_MOVEMENT',
                            'severity': 'HIGH',
                            'description': 'Rapid movement detected (possible fleeing)',
                            'bbox': person['bbox'],
                            'timestamp': datetime.now().isoformat()
                        })
        
        # 4. Restricted zone violation
        for person in persons:
            person_center = person['center']
            
            for zone in self.restricted_zones:
                x1, y1, x2, y2 = zone['coords']
                
                if x1 < person_center[0] < x2 and y1 < person_center[1] < y2:
                    alerts.append({
                        'type': 'RESTRICTED_ZONE_VIOLATION',
                        'severity': 'HIGH',
                        'description': 'Unauthorized access to restricted area',
                        'bbox': person['bbox'],
                        'timestamp': datetime.now().isoformat()
                    })
        
        # 5. After-hours detection
        current_hour = datetime.now().hour
        if current_hour < 6 or current_hour > 22:  # Outside business hours
            if len(persons) > 0:
                alerts.append({
                    'type': 'AFTER_HOURS_ACTIVITY',
                    'severity': 'HIGH',
                    'description': 'Activity detected outside business hours',
                    'bbox': persons[0]['bbox'],
                    'timestamp': datetime.now().isoformat()
                })
        
        return alerts
    
    def _track_person(self, person):
        """Simple person tracking based on position"""
        person_center = person['center']
        
        # Find closest existing track
        min_distance = float('inf')
        closest_id = None
        
        for track_id, track in self.person_tracks.items():
            if len(track['positions']) > 0:
                last_pos = track['positions'][-1]
                distance = np.linalg.norm(
                    np.array(person_center) - np.array(last_pos)
                )
                
                if distance < min_distance and distance < 150:  # Max tracking distance
                    min_distance = distance
                    closest_id = track_id
        
        if closest_id is not None:
            # Update existing track
            self.person_tracks[closest_id]['positions'].append(person_center)
            self.person_tracks[closest_id]['last_seen'] = time.time()
            return closest_id
        else:
            # Create new track
            new_id = len(self.person_tracks)
            self.person_tracks[new_id] = {
                'positions': deque([person_center], maxlen=30),
                'first_seen': time.time(),
                'last_seen': time.time()
            }
            return new_id
    
    def _get_bbox_center(self, bbox):
        """Calculate center point of bounding box"""
        x1, y1, x2, y2 = bbox
        return ((x1 + x2) / 2, (y1 + y2) / 2)
    
    def _cleanup_old_tracks(self):
        """Remove tracks that haven't been updated recently"""
        current_time = time.time()
        tracks_to_remove = []
        
        for track_id, track in self.person_tracks.items():
            if current_time - track['last_seen'] > 2.0:  # 2 seconds
                tracks_to_remove.append(track_id)
        
        for track_id in tracks_to_remove:
            del self.person_tracks[track_id]
    
    def start_recording(self, frame, alert_info):
        """Start recording video when alert is triggered"""
        if not self.record_on_alert or self.recording:
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"alerts/theft_alert_{timestamp}.mp4"
        
        os.makedirs("alerts", exist_ok=True)
        
        height, width = frame.shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.video_writer = cv2.VideoWriter(filename, fourcc, 20.0, (width, height))
        
        self.recording = True
        print(f"Started recording: {filename}")
        
        # Also save alert info
        with open(f"alerts/alert_{timestamp}.json", 'w') as f:
            json.dump(alert_info, f, indent=2)
    
    def stop_recording(self):
        """Stop video recording"""
        if self.recording and self.video_writer is not None:
            self.video_writer.release()
            self.video_writer = None
            self.recording = False
            print("Stopped recording")
    
    def draw_detections(self, frame, detections, alerts):
        """Draw bounding boxes and alerts on frame"""
        # Draw detections
        for detection in detections:
            x1, y1, x2, y2 = detection['bbox']
            x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
            
            class_id = int(detection['class'])
            confidence = detection['confidence']
            
            # Color based on object type
            if class_id == 0:  # Person
                color = (0, 255, 0)  # Green
            else:
                color = (255, 165, 0)  # Orange for objects
            
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            label = f"{self.model.names[class_id]}: {confidence:.2f}"
            cv2.putText(frame, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Draw restricted zones
        for zone in self.restricted_zones:
            x1, y1, x2, y2 = zone['coords']
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
            cv2.putText(frame, "RESTRICTED", (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        # Draw alerts
        alert_y = 30
        for alert in alerts:
            severity_color = {
                'LOW': (255, 255, 0),    # Yellow
                'MEDIUM': (0, 165, 255), # Orange
                'HIGH': (0, 0, 255)      # Red
            }
            
            color = severity_color.get(alert['severity'], (255, 255, 255))
            
            # Alert text
            alert_text = f"[{alert['severity']}] {alert['type']}: {alert['description']}"
            cv2.putText(frame, alert_text, (10, alert_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
            # Highlight bbox of alert
            if 'bbox' in alert:
                x1, y1, x2, y2 = alert['bbox']
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
            
            alert_y += 30
        
        # Status info
        status_text = f"Tracking: {len(self.person_tracks)} persons | Alerts: {len(self.alert_history)}"
        cv2.putText(frame, status_text, (10, frame.shape[0] - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return frame
    
    def run(self):
        """Main detection loop"""
        print(f"Starting theft detection system on camera: {self.camera_source}")
        
        # Open camera
        cap = cv2.VideoCapture(self.camera_source)
        
        if not cap.isOpened():
            print("Error: Could not open camera")
            return
        
        print("Camera opened successfully. Press 'q' to quit, 'r' to add restricted zone")
        
        frame_count = 0
        fps_start_time = time.time()
        fps = 0
        
        try:
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    print("Error: Could not read frame")
                    break
                
                frame_count += 1
                
                # Calculate FPS
                if frame_count % 30 == 0:
                    fps = 30 / (time.time() - fps_start_time)
                    fps_start_time = time.time()
                
                # Run object detection
                results = self.model(frame, conf=self.confidence_threshold, verbose=False)
                
                # Extract detections
                detections = []
                for result in results:
                    boxes = result.boxes
                    for box in boxes:
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = float(box.conf[0])
                        class_id = int(box.cls[0])
                        
                        detections.append({
                            'bbox': (x1, y1, x2, y2),
                            'confidence': confidence,
                            'class': class_id
                        })
                
                # Analyze for theft indicators
                alerts = self.detect_theft_indicators(detections, frame.shape)
                
                # Handle alerts
                if alerts:
                    current_time = time.time()
                    
                    # Check if we should trigger new alert
                    if current_time - self.last_alert_time > self.alert_cooldown:
                        self.last_alert_time = current_time
                        
                        # Log high severity alerts
                        high_alerts = [a for a in alerts if a['severity'] == 'HIGH']
                        if high_alerts:
                            self.alert_history.extend(high_alerts)
                            print(f"\n⚠️  THEFT ALERT DETECTED!")
                            for alert in high_alerts:
                                print(f"   {alert['type']}: {alert['description']}")
                            
                            # Start recording
                            self.start_recording(frame, high_alerts)
                
                # Stop recording after 10 seconds
                if self.recording and (time.time() - self.last_alert_time) > 10:
                    self.stop_recording()
                
                # Draw visualization
                display_frame = self.draw_detections(frame.copy(), detections, alerts)
                
                # Add FPS counter
                cv2.putText(display_frame, f"FPS: {fps:.1f}", (10, frame.shape[0] - 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                
                # Show frame
                cv2.imshow('Theft Detection System', display_frame)
                
                # Save frame if recording
                if self.recording and self.video_writer is not None:
                    self.video_writer.write(display_frame)
                
                # Cleanup old tracks
                self._cleanup_old_tracks()
                
                # Key controls
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('r'):
                    print("Click two points to define restricted zone")
                    # This would need mouse callback implementation
        
        finally:
            # Cleanup
            if self.recording:
                self.stop_recording()
            cap.release()
            cv2.destroyAllWindows()
            
            # Save alert history
            if self.alert_history:
                with open('alert_summary.json', 'w') as f:
                    json.dump(self.alert_history, f, indent=2)
                print(f"\nSaved {len(self.alert_history)} alerts to alert_summary.json")


# Example usage
if __name__ == "__main__":
    # Initialize system
    detector = TheftDetectionSystem(
        camera_source=0,  # Use 0 for webcam, or provide RTSP URL for IP camera
        confidence_threshold=0.5
    )
    
    # Add restricted zones (x1, y1, x2, y2)
    # detector.add_restricted_zone(100, 100, 300, 300)
    
    # Start detection
    detector.run()

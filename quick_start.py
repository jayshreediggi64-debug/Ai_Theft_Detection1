"""
Quick Start Script for Theft Detection System
Run this for a simple test of the system
"""

import cv2
import sys
import os

def check_dependencies():
    """Check if all required packages are installed"""
    print("Checking dependencies...")
    
    required_packages = {
        'cv2': 'opencv-python',
        'torch': 'torch',
        'ultralytics': 'ultralytics',
        'numpy': 'numpy'
    }
    
    missing = []
    for package, pip_name in required_packages.items():
        try:
            __import__(package)
            print(f"✓ {pip_name} is installed")
        except ImportError:
            print(f"✗ {pip_name} is NOT installed")
            missing.append(pip_name)
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print(f"\nInstall them with:")
        print(f"pip install {' '.join(missing)}")
        return False
    
    print("\n✅ All dependencies are installed!\n")
    return True


def test_camera(camera_index=0):
    """Test if camera is accessible"""
    print(f"Testing camera {camera_index}...")
    
    cap = cv2.VideoCapture(camera_index)
    
    if not cap.isOpened():
        print(f"❌ Could not open camera {camera_index}")
        print("\nTroubleshooting:")
        print("1. Make sure your camera is connected")
        print("2. Close other applications using the camera")
        print("3. Try a different camera index (0, 1, 2, etc.)")
        print("4. Check camera permissions")
        return False
    
    # Try to read a frame
    ret, frame = cap.read()
    cap.release()
    
    if not ret:
        print(f"❌ Could not read from camera {camera_index}")
        return False
    
    print(f"✅ Camera {camera_index} is working!")
    print(f"   Resolution: {frame.shape[1]}x{frame.shape[0]}")
    return True


def download_yolo_model():
    """Download YOLO model if not present"""
    print("Checking YOLO model...")
    
    if os.path.exists('yolov8n.pt'):
        print("✓ YOLOv8 model already downloaded")
        return True
    
    print("Downloading YOLOv8 model (this may take a few minutes)...")
    
    try:
        from ultralytics import YOLO
        model = YOLO('yolov8n.pt')
        print("✅ YOLOv8 model downloaded successfully!")
        return True
    except Exception as e:
        print(f"❌ Failed to download model: {e}")
        return False


def run_simple_demo():
    """Run a simple demo of the detection system"""
    print("\n" + "="*60)
    print("Starting Simple Theft Detection Demo")
    print("="*60)
    print("\nInstructions:")
    print("- The system will open your camera")
    print("- It will detect people and objects in real-time")
    print("- Try moving around to trigger different detections")
    print("- Press 'q' to quit")
    print("\nStarting in 3 seconds...")
    print("="*60 + "\n")
    
    import time
    time.sleep(3)
    
    try:
        from theft_detection_system import TheftDetectionSystem
        
        # Create detector with basic settings
        detector = TheftDetectionSystem(
            camera_source=0,
            confidence_threshold=0.5
        )
        
        # Run detection
        detector.run()
        
    except KeyboardInterrupt:
        print("\n\n✅ Demo stopped by user")
    except Exception as e:
        print(f"\n\n❌ Error running demo: {e}")
        print("\nPlease check:")
        print("1. All dependencies are installed")
        print("2. Camera is accessible")
        print("3. YOLO model is downloaded")


def interactive_menu():
    """Show interactive menu for user choices"""
    print("\n" + "="*60)
    print("Theft Detection System - Quick Start")
    print("="*60)
    
    while True:
        print("\nOptions:")
        print("1. Check dependencies")
        print("2. Test camera")
        print("3. Download YOLO model")
        print("4. Run simple demo")
        print("5. Run full system (with all features)")
        print("6. Exit")
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == '1':
            check_dependencies()
        
        elif choice == '2':
            camera_index = input("Enter camera index (default 0): ").strip()
            camera_index = int(camera_index) if camera_index else 0
            test_camera(camera_index)
        
        elif choice == '3':
            download_yolo_model()
        
        elif choice == '4':
            if not check_dependencies():
                continue
            if not test_camera():
                continue
            if not download_yolo_model():
                continue
            run_simple_demo()
        
        elif choice == '5':
            print("\nRunning advanced system...")
            print("You can configure notifications in advanced_theft_detection.py")
            try:
                from advanced_theft_detection import AdvancedTheftDetector
                
                config = {
                    'camera_id': 'QUICK_START',
                    'confidence_threshold': 0.5
                }
                
                detector = AdvancedTheftDetector(camera_source=0, config=config)
                detector.run()
            except Exception as e:
                print(f"Error: {e}")
        
        elif choice == '6':
            print("\n👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please enter 1-6.")


def main():
    """Main entry point"""
    print("""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║     🎥  Real-Time Theft Detection System  🔒             ║
║                                                           ║
║     AI-Powered CCTV Monitoring                           ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
    """)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return
    
    print(f"✓ Python version: {sys.version.split()[0]}\n")
    
    # Run interactive menu
    interactive_menu()


if __name__ == "__main__":
    main()

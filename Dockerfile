# Dockerfile for Theft Detection System
# Allows easy deployment in Docker containers

FROM python:3.10-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgstreamer1.0-0 \
    libgstreamer-plugins-base1.0-0 \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY theft_detection_system.py .
COPY advanced_theft_detection.py .
COPY config_template.json .

# Create directories for alerts and logs
RUN mkdir -p /app/alerts /app/logs

# Download YOLO model
RUN python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"

# Environment variables
ENV PYTHONUNBUFFERED=1
ENV DISPLAY=:0


# Usage:
# Build: docker build -t theft-detection .
# Run with webcam: docker run --rm --device=/dev/video0 -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix theft-detection
# Run with RTSP: docker run --rm -e CAMERA_URL=rtsp://your-camera-url theft-detection

#!/bin/bash
# Setup script for Theft Detection System - Linux/Mac

echo "========================================"
echo "Theft Detection System - Setup"
echo "========================================"
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "[1/4] Python found"
python3 --version

# Create virtual environment
echo ""
echo "[2/4] Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo ""
echo "[3/4] Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "[4/4] Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "To run the system:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Run: python quick_start.py"
echo ""
echo "Or simply run: ./run.sh"
echo ""

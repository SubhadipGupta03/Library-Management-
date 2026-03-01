#!/bin/bash
# Installation script for UML Diagram Generator (Linux/Mac)

echo "========================================"
echo "UML Diagram Generator - Setup Script"
echo "========================================"
echo

# Check Python installation
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi
python3 --version
echo

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
echo

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo

# Upgrade pip
echo "Upgrading pip..."
python -m pip install --upgrade pip
echo

# Install requirements
echo "Installing required packages..."
pip install -r requirements.txt
echo

# Download spaCy model
echo "Downloading spaCy language model..."
python -m spacy download en_core_web_sm
echo

# Run test script
echo "Running system tests..."
python test_system.py
echo

echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo
echo "To use the system:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Run: python main.py examples/sample_srs.txt"
echo

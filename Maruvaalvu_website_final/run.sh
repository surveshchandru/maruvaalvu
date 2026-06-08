#!/bin/bash

# Maruvaalvu AI Chatbot - Unix/Linux/macOS Startup Script

echo "==================================="
echo "Maruvaalvu AI - Addiction Recovery Chatbot"
echo "==================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed or not in PATH"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "Python found: $(python3 --version)"
echo ""

# Check and install requirements
echo "Checking dependencies..."
if python3 -c "import flask" 2>/dev/null; then
    echo "All dependencies are installed!"
else
    echo "Installing required packages..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "Error: Failed to install requirements"
        exit 1
    fi
    echo "Dependencies installed successfully!"
fi

echo ""
echo "Starting Maruvaalvu AI Chatbot..."
echo ""
echo "==================================="
echo "Server will be available at:"
echo "http://localhost:5000"
echo "==================================="
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run the Flask app
python3 app.py

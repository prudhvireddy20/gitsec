#!/bin/bash

# Quick start script for GitHub Security Intelligence Data Collector

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/venv"

echo "=========================================="
echo "GitHub Security Intelligence Data Collector"
echo "=========================================="
echo ""

# Check if venv exists
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
    echo "✓ Virtual environment created"
fi

# Activate venv
echo "Activating virtual environment..."
source "$VENV_DIR/bin/activate"
echo "✓ Virtual environment activated"

# Check if dependencies are installed
if ! python3 -c "import requests" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r "$PROJECT_DIR/requirements.txt" > /dev/null
    echo "✓ Dependencies installed"
fi

echo ""
echo "=========================================="
echo "Ready to use!"
echo "=========================================="
echo ""
echo "Usage:"
echo "  python main.py                      # Run collector with defaults"
echo "  python main.py --help               # Show all options"
echo "  python main.py --stats              # Run with statistics"
echo ""
echo "To exit the virtual environment later, type: deactivate"
echo ""

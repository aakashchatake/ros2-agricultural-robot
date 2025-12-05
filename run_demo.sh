#!/bin/bash
# Quick Launch Script for Harvesting Demo
# Run this to see the agricultural robot harvesting vegetables!

echo "🤖 Agricultural Robot - Harvesting Demo"
echo "========================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3."
    exit 1
fi

# Check pygame
if ! python3 -c "import pygame" 2>/dev/null; then
    echo "⚠️  pygame not installed"
    echo ""
    read -p "Install pygame now? (y/n): " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        pip3 install pygame
    else
        echo "Install pygame with: pip3 install pygame"
        exit 1
    fi
fi

# Set DISPLAY for Docker VNC if needed
if [ -z "$DISPLAY" ]; then
    echo "⚠️  DISPLAY not set. Setting to :1 for Docker VNC..."
    export DISPLAY=:1
fi

echo ""
echo "Starting demo..."
echo "Controls:"
echo "  SPACE or R - Restart demo"
echo "  ESC - Exit"
echo ""

python3 harvesting_visualization.py --auto-loop

#!/bin/bash

# AI Orchestra - Start Script
echo "🎼 Starting AI Orchestra..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📋 Installing dependencies..."
pip install -r requirements.txt

# Check for API keys setup
if [ ! -f ".env" ]; then
    echo "🔑 Setting up free API keys..."
    python setup_free_apis.py
fi

# Start the application
echo "🚀 Starting AI Orchestra Web Interface..."
echo "📱 Access at: http://localhost:8000"
echo "⌨️  Press Ctrl+C to stop"
python main.py --web
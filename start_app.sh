#!/bin/bash

echo "🚀 Starting AI Code Review Assistant..."

# Navigate to project directory
cd /Users/skashaud/Hackathon_POC

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "⚡ Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📚 Installing dependencies..."
pip install flask flask-cors python-dotenv

# Run the Flask app
echo "🎯 Starting Flask application..."
echo "📊 Your AI Code Review Assistant will be available at:"
echo "   http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

export FLASK_APP=app.py
export FLASK_ENV=development
python app.py

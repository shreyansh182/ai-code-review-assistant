#!/usr/bin/env python3
"""
Simple test script to verify Flask server setup and start it manually
"""
import sys
import os
from pathlib import Path

# Add the src directory to Python path
sys.path.append(str(Path(__file__).parent / 'src'))

try:
    from flask import Flask
    from flask_cors import CORS
    print("✅ Flask and CORS imported successfully")
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please install dependencies: pip install flask flask-cors python-dotenv requests")
    sys.exit(1)

try:
    from src.cisco_ai_service import CiscoAIService
    print("✅ CiscoAIService imported successfully")
except ImportError as e:
    print(f"❌ CiscoAIService import error: {e}")

# Test basic Flask setup
app = Flask(__name__)
CORS(app)

@app.route('/health')
def health():
    return {"status": "ok", "message": "AI Code Review Assistant is running"}

@app.route('/analyze-pr', methods=['POST'])
def analyze_pr():
    return {"message": "Test endpoint working", "status": "success"}

if __name__ == '__main__':
    print("🚀 Starting test Flask server...")
    print("📊 Server will be available at: http://localhost:8080")
    print("🔍 Test health endpoint: http://localhost:8080/health")
    print("Press Ctrl+C to stop")
    
    app.run(host='0.0.0.0', port=8080, debug=True)

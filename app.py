from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
from dotenv import load_dotenv
from src.cisco_ai_service import CiscoAIService

load_dotenv()

app = Flask(__name__)
CORS(app)

# Initialize Cisco AI service
cisco_ai = CiscoAIService()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/analyze-pr', methods=['POST'])
def analyze_pr():
    """Analyze a pull request using Cisco CircuIT API"""
    try:
        data = request.json
        pr_diff = data.get('diff', '')
        pr_metadata = data.get('metadata', {})
        
        print(f"🔍 Received diff analysis request: {len(pr_diff)} characters")
        print(f"📄 PR metadata: {pr_metadata}")
        
        # Use Cisco AI service for analysis
        review_result = cisco_ai.analyze_code_diff(pr_diff, pr_metadata)
        
        return jsonify(review_result)
    
    except Exception as e:
        print(f"❌ Error in analyze_pr: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle interactive chat queries about the code review"""
    try:
        data = request.json
        message = data.get('message', '')
        context = data.get('context', {})
        
        # Simple chat response for now
        return jsonify({
            'success': True,
            'response': f"Chat functionality will be implemented with Cisco CircuIT API. You asked: {message}",
            'references': []
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)

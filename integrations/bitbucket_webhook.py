"""
Bitbucket Webhook Integration for AI Code Review Assistant
Handles PR events and automatically triggers AI analysis
"""

import asyncio
import json
import logging
from datetime import datetime
from flask import Flask, request, jsonify
from typing import Dict, Any, List
import requests
import base64
import hmac
import hashlib

from src.ai_engine import AIReviewEngine
from src.pr_analyzer import PRAnalyzer
from src.context_retriever import ContextRetriever

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BitbucketWebhookHandler:
    """Handles Bitbucket webhook events for AI code review integration"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.ai_engine = AIReviewEngine()
        self.pr_analyzer = PRAnalyzer()
        self.context_retriever = ContextRetriever()
        
        # Bitbucket API configuration
        self.bitbucket_base_url = "https://api.bitbucket.org/2.0"
        self.access_token = config.get('bitbucket_access_token')
        
    def verify_webhook_signature(self, payload: bytes, signature: str) -> bool:
        """Verify webhook signature for security"""
        webhook_secret = self.config.get('webhook_secret', '').encode()
        expected_signature = hmac.new(
            webhook_secret,
            payload,
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(f"sha256={expected_signature}", signature)
    
    async def handle_pr_created(self, webhook_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle pull request created event"""
        try:
            pr_info = self.extract_pr_info(webhook_data)
            logger.info(f"Processing new PR: {pr_info['title']} in {pr_info['repository']}")
            
            # Get PR diff from Bitbucket API
            diff_content = await self.get_pr_diff(pr_info)
            
            # Analyze with AI
            analysis_result = await self.analyze_pr_with_ai(pr_info, diff_content)
            
            # Post results to Bitbucket
            await self.post_analysis_to_bitbucket(pr_info, analysis_result)
            
            # Update PR status check
            await self.update_pr_status(pr_info, analysis_result)
            
            return {
                'status': 'success',
                'pr_id': pr_info['id'],
                'analysis_posted': True,
                'comments_count': len(analysis_result.get('comments', []))
            }
            
        except Exception as e:
            logger.error(f"Error processing PR webhook: {str(e)}")
            return {'status': 'error', 'message': str(e)}
    
    def extract_pr_info(self, webhook_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract relevant PR information from webhook payload"""
        pr = webhook_data['pullrequest']
        repository = webhook_data['repository']
        
        return {
            'id': pr['id'],
            'title': pr['title'],
            'description': pr.get('description', ''),
            'source_branch': pr['source']['branch']['name'],
            'destination_branch': pr['destination']['branch']['name'],
            'repository': repository['full_name'],
            'repository_uuid': repository['uuid'],
            'author': pr['author']['display_name'],
            'author_uuid': pr['author']['uuid'],
            'created_on': pr['created_on'],
            'updated_on': pr['updated_on'],
            'links': pr['links']
        }
    
    async def get_pr_diff(self, pr_info: Dict[str, Any]) -> str:
        """Fetch PR diff from Bitbucket API"""
        try:
            diff_url = f"{self.bitbucket_base_url}/repositories/{pr_info['repository']}/pullrequests/{pr_info['id']}/diff"
            
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Accept': 'text/plain'
            }
            
            response = requests.get(diff_url, headers=headers)
            response.raise_for_status()
            
            return response.text
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch PR diff: {str(e)}")
            return ""
    
    async def analyze_pr_with_ai(self, pr_info: Dict[str, Any], diff_content: str) -> Dict[str, Any]:
        """Analyze PR using AI engine"""
        try:
            # Parse the diff
            parsed_diff = self.pr_analyzer.parse_diff(diff_content)
            
            # Get additional context
            context = self.context_retriever.get_context({
                'repository': pr_info['repository'],
                'title': pr_info['title'],
                'description': pr_info['description'],
                'author': pr_info['author']
            })
            
            # Run AI analysis
            analysis = self.ai_engine.analyze_code(parsed_diff, context)
            
            # Enhance with Bitbucket-specific information
            analysis['pr_info'] = pr_info
            analysis['analysis_timestamp'] = datetime.utcnow().isoformat()
            
            return analysis
            
        except Exception as e:
            logger.error(f"AI analysis failed: {str(e)}")
            return {
                'summary': 'AI analysis encountered an error',
                'comments': [],
                'risks': ['Analysis failed - manual review recommended'],
                'error': str(e)
            }
    
    async def post_analysis_to_bitbucket(self, pr_info: Dict[str, Any], analysis: Dict[str, Any]) -> None:
        """Post AI analysis results as PR comments"""
        try:
            # Post main summary comment
            await self.post_summary_comment(pr_info, analysis)
            
            # Post inline comments for specific issues
            await self.post_inline_comments(pr_info, analysis)
            
        except Exception as e:
            logger.error(f"Failed to post analysis to Bitbucket: {str(e)}")
    
    async def post_summary_comment(self, pr_info: Dict[str, Any], analysis: Dict[str, Any]) -> None:
        """Post main AI review summary comment"""
        
        # Calculate metrics
        total_comments = len(analysis.get('comments', []))
        security_issues = len([c for c in analysis.get('comments', []) if c.get('type') == 'security'])
        performance_issues = len([c for c in analysis.get('comments', []) if c.get('type') == 'performance'])
        
        # Determine overall risk level
        risk_level = self.calculate_risk_level(analysis)
        risk_emoji = {'low': '🟢', 'medium': '🟡', 'high': '🔴'}.get(risk_level, '⚪')
        
        summary_comment = f"""## 🤖 AI Code Review Summary

{analysis.get('summary', 'Analysis completed')}

### 📊 Analysis Results
- **Overall Risk**: {risk_emoji} {risk_level.title()}
- **Total Suggestions**: {total_comments}
- **Security Issues**: {security_issues}
- **Performance Issues**: {performance_issues}

### 🎯 Key Recommendations
"""
        
        # Add top 3 most important comments
        important_comments = sorted(
            analysis.get('comments', []),
            key=lambda x: {'security': 3, 'performance': 2, 'style': 1}.get(x.get('type'), 0),
            reverse=True
        )[:3]
        
        for i, comment in enumerate(important_comments, 1):
            summary_comment += f"\n{i}. **{comment.get('type', 'General').title()}**: {comment.get('suggestion', '')}"
        
        if analysis.get('risks'):
            summary_comment += "\n\n### ⚠️ Identified Risks\n"
            for risk in analysis['risks'][:3]:  # Show top 3 risks
                summary_comment += f"- {risk}\n"
        
        summary_comment += f"""

---
*🔍 Analysis completed at {analysis.get('analysis_timestamp', 'unknown time')}*
*💬 Have questions? Ask me in the comments using @ai-reviewer*
"""
        
        # Post the comment
        await self.post_pr_comment(pr_info, summary_comment)
    
    async def post_inline_comments(self, pr_info: Dict[str, Any], analysis: Dict[str, Any]) -> None:
        """Post inline comments for specific code issues"""
        
        for comment in analysis.get('comments', []):
            if comment.get('line_number') and comment.get('file_path'):
                inline_comment = f"""💡 **{comment.get('type', 'Suggestion').title()}**: {comment.get('suggestion', '')}

{comment.get('explanation', '')}

**Severity**: {comment.get('severity', 'Medium')}
"""
                
                if comment.get('references'):
                    inline_comment += "\n**References**:\n"
                    for ref in comment['references'][:2]:  # Limit to 2 references
                        inline_comment += f"- [{ref.get('title', 'Reference')}]({ref.get('url', '#')})\n"
                
                await self.post_inline_comment(
                    pr_info,
                    comment['file_path'],
                    comment['line_number'],
                    inline_comment
                )
    
    async def post_pr_comment(self, pr_info: Dict[str, Any], comment_text: str) -> None:
        """Post a general PR comment"""
        try:
            comment_url = f"{self.bitbucket_base_url}/repositories/{pr_info['repository']}/pullrequests/{pr_info['id']}/comments"
            
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'content': {
                    'raw': comment_text
                }
            }
            
            response = requests.post(comment_url, headers=headers, json=payload)
            response.raise_for_status()
            
            logger.info(f"Posted summary comment to PR {pr_info['id']}")
            
        except requests.RequestException as e:
            logger.error(f"Failed to post PR comment: {str(e)}")
    
    async def post_inline_comment(self, pr_info: Dict[str, Any], file_path: str, line_number: int, comment_text: str) -> None:
        """Post an inline comment on specific line"""
        try:
            comment_url = f"{self.bitbucket_base_url}/repositories/{pr_info['repository']}/pullrequests/{pr_info['id']}/comments"
            
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'content': {
                    'raw': comment_text
                },
                'inline': {
                    'to': line_number,
                    'path': file_path
                }
            }
            
            response = requests.post(comment_url, headers=headers, json=payload)
            response.raise_for_status()
            
            logger.info(f"Posted inline comment to {file_path}:{line_number}")
            
        except requests.RequestException as e:
            logger.error(f"Failed to post inline comment: {str(e)}")
    
    async def update_pr_status(self, pr_info: Dict[str, Any], analysis: Dict[str, Any]) -> None:
        """Update PR status check based on analysis results"""
        try:
            risk_level = self.calculate_risk_level(analysis)
            
            # Determine status based on risk level
            if risk_level == 'high':
                state = 'FAILED'
                description = 'High-risk issues found - review recommended'
            elif risk_level == 'medium':
                state = 'SUCCESSFUL'
                description = 'Medium-risk issues found - consider addressing'
            else:
                state = 'SUCCESSFUL'
                description = 'No significant issues found'
            
            status_url = f"{self.bitbucket_base_url}/repositories/{pr_info['repository']}/commit/{pr_info['source_branch']}/statuses/build"
            
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'key': 'ai-code-review',
                'state': state,
                'name': 'AI Code Review',
                'description': description,
                'url': f"https://your-app-domain.com/analysis/{pr_info['repository']}/{pr_info['id']}"
            }
            
            response = requests.post(status_url, headers=headers, json=payload)
            response.raise_for_status()
            
            logger.info(f"Updated PR status: {state}")
            
        except requests.RequestException as e:
            logger.error(f"Failed to update PR status: {str(e)}")
    
    def calculate_risk_level(self, analysis: Dict[str, Any]) -> str:
        """Calculate overall risk level based on analysis results"""
        comments = analysis.get('comments', [])
        risks = analysis.get('risks', [])
        
        # Count high-severity issues
        high_severity = len([c for c in comments if c.get('severity') == 'High'])
        security_issues = len([c for c in comments if c.get('type') == 'security'])
        
        if high_severity > 0 or security_issues > 2 or len(risks) > 3:
            return 'high'
        elif security_issues > 0 or len(comments) > 5:
            return 'medium'
        else:
            return 'low'


# Flask app for webhook endpoints
app = Flask(__name__)

# Configuration - in production, use environment variables
CONFIG = {
    'bitbucket_access_token': 'your_bitbucket_access_token',
    'webhook_secret': 'your_webhook_secret',
    'openai_api_key': 'your_openai_api_key'
}

webhook_handler = BitbucketWebhookHandler(CONFIG)

@app.route('/webhooks/bitbucket', methods=['POST'])
async def handle_bitbucket_webhook():
    """Main webhook endpoint for Bitbucket events"""
    try:
        # Verify webhook signature
        signature = request.headers.get('X-Hub-Signature-256', '')
        if not webhook_handler.verify_webhook_signature(request.data, signature):
            return jsonify({'error': 'Invalid signature'}), 401
        
        webhook_data = request.json
        event_type = request.headers.get('X-Event-Key', '')
        
        logger.info(f"Received webhook: {event_type}")
        
        # Handle different event types
        if event_type == 'pullrequest:created':
            result = await webhook_handler.handle_pr_created(webhook_data)
            return jsonify(result)
        
        elif event_type == 'pullrequest:updated':
            # Handle PR updates (optional - could re-analyze if significant changes)
            return jsonify({'status': 'acknowledged', 'action': 'update_ignored'})
        
        else:
            return jsonify({'status': 'ignored', 'event': event_type})
    
    except Exception as e:
        logger.error(f"Webhook processing error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'service': 'bitbucket-ai-review-webhook'
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=False)

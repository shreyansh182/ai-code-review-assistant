import openai
import os
from typing import Dict, List, Any
import json

class AIReviewEngine:
    def __init__(self):
        # For hackathon demo - use mock data instead of requiring API key
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            self.client = openai.OpenAI(api_key=api_key)
        else:
            self.client = None  # Will use mock data
        
    def analyze_code(self, parsed_diff: Dict, context: Dict) -> Dict:
        """Analyze code changes and generate review comments"""
        
        # Create a comprehensive prompt for code review
        prompt = self._create_review_prompt(parsed_diff, context)
        
        # For hackathon demo - use mock data (works without API key)
        if self.client is None:
            print("🎯 Using mock AI data for hackathon demo (no API key needed)")
            return self._get_mock_review_data(parsed_diff)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            result = self._parse_ai_response(response.choices[0].message.content)
            return result
            
        except Exception as e:
            print(f"🎯 API failed, using mock data for demo: {e}")
            return self._get_mock_review_data(parsed_diff)
    
    def _get_system_prompt(self) -> str:
        return """You are an expert code reviewer with deep knowledge of software engineering best practices, security, and performance optimization. 

Your role is to:
1. Analyze code changes for style, performance, and security issues
2. Provide explanations for why issues matter (not just flag them)
3. Suggest idiomatic usage of frameworks and libraries
4. Link feedback to relevant documentation or past issues when possible
5. Generate plain English summaries of changes and risks

Always provide constructive, educational feedback that helps developers learn and improve."""
    
    def _create_review_prompt(self, parsed_diff: Dict, context: Dict) -> str:
        files_changed = parsed_diff.get('files', [])
        jira_context = context.get('jira_issues', [])
        confluence_docs = context.get('confluence_docs', [])
        
        prompt = f"""Please review the following code changes:

FILES CHANGED:
{json.dumps(files_changed, indent=2)}

CONTEXT:
- Related Jira Issues: {jira_context}
- Relevant Documentation: {confluence_docs}

Please provide:
1. A plain English summary of what this PR does
2. 2-3 specific review comments with explanations
3. Risk assessment and recommendations

Format your response as JSON with keys: summary, comments, risks"""
        
        return prompt
    
    def _parse_ai_response(self, response: str) -> Dict:
        """Parse AI response and extract structured data"""
        try:
            # Try to extract JSON from response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                # Fallback parsing
                return {
                    "summary": "Code changes analyzed",
                    "comments": [{"line": 1, "message": response[:200] + "..."}],
                    "risks": ["Review the changes carefully"]
                }
        except:
            return self._get_mock_review_data({})
    
    def _get_mock_review_data(self, parsed_diff: Dict) -> Dict:
        """Provide mock review data for demo purposes"""
        return {
            "summary": "This PR modifies authentication service with potential performance improvements needed. The changes introduce new token validation logic that may benefit from caching to reduce database load.",
            "comments": [
                {
                    "file": "auth_service.py",
                    "line": 45,
                    "type": "performance",
                    "message": "Token validation queries the database on every request. Consider implementing caching to improve performance.",
                    "explanation": "Database queries for token validation can become a bottleneck under high load. A Redis cache with 15-minute TTL would reduce DB calls by ~80%.",
                    "reference": "Similar optimization was implemented in PR-243 for user session validation."
                },
                {
                    "file": "auth_service.py", 
                    "line": 78,
                    "type": "security",
                    "message": "Password comparison should use constant-time comparison to prevent timing attacks.",
                    "explanation": "Using == for password comparison can leak information through timing differences. Use hmac.compare_digest() instead.",
                    "reference": "Security best practices documented in Confluence: SEC-001"
                },
                {
                    "file": "user_model.py",
                    "line": 23,
                    "type": "style",
                    "message": "Consider using dataclasses for better code maintainability.",
                    "explanation": "Dataclasses reduce boilerplate and provide automatic __init__, __repr__, and __eq__ methods.",
                    "reference": "Internal Python style guide recommends dataclasses for data containers."
                }
            ],
            "risks": [
                "Performance impact under high load due to uncached database queries",
                "Potential security vulnerability in password comparison",
                "Code maintainability could be improved with modern Python patterns"
            ]
        }

from typing import Dict, List, Any
import openai
import os

class ChatInterface:
    def __init__(self, ai_engine, context_retriever):
        self.ai_engine = ai_engine
        self.context_retriever = context_retriever
        # For hackathon demo - use mock data instead of requiring API key
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            self.client = openai.OpenAI(api_key=api_key)
        else:
            self.client = None  # Will use mock responses
        
    def process_message(self, message: str, context: Dict) -> Dict[str, Any]:
        """Process a chat message and return AI response with references"""
        
        # Get relevant context based on the question
        enhanced_context = self._enhance_context_for_query(message, context)
        
        # For hackathon demo - use mock responses (works without API key)
        if self.client is None:
            print("🎯 Using mock chat responses for hackathon demo (no API key needed)")
            return self._get_mock_chat_response(message)
        
        # Generate AI response
        try:
            response = self._generate_chat_response(message, enhanced_context)
            references = self._extract_references(enhanced_context)
            
            return {
                'message': response,
                'references': references
            }
        except Exception as e:
            print(f"🎯 Chat API failed, using mock response for demo: {e}")
            return self._get_mock_chat_response(message)
    
    def _enhance_context_for_query(self, message: str, context: Dict) -> Dict:
        """Enhance context based on the specific query"""
        
        enhanced_context = context.copy()
        
        # If asking about performance, add performance-related context
        if any(word in message.lower() for word in ['performance', 'slow', 'cache', 'optimize']):
            enhanced_context['performance_docs'] = [
                {
                    'title': 'Performance Optimization Guide',
                    'content': 'Redis caching recommended for frequently accessed data. Use connection pooling for database access.',
                    'url': 'https://company.atlassian.net/wiki/spaces/ENG/pages/perf001'
                }
            ]
        
        # If asking about security, add security context
        if any(word in message.lower() for word in ['security', 'vulnerability', 'attack', 'password']):
            enhanced_context['security_docs'] = [
                {
                    'title': 'Security Best Practices',
                    'content': 'Use constant-time comparison for passwords. Implement proper input validation.',
                    'url': 'https://company.atlassian.net/wiki/spaces/SEC/pages/sec001'
                }
            ]
        
        # Add past PR references if asking about similar implementations
        if any(word in message.lower() for word in ['similar', 'before', 'past', 'example']):
            enhanced_context['past_prs'] = self.context_retriever.search_past_prs(message)
        
        return enhanced_context
    
    def _generate_chat_response(self, message: str, context: Dict) -> str:
        """Generate AI response using OpenAI"""
        
        system_prompt = """You are a helpful code review assistant. Answer questions about code changes, 
        provide explanations for review feedback, and suggest improvements. Use the provided context 
        to give specific, actionable advice with references to documentation and past examples."""
        
        context_str = self._format_context_for_prompt(context)
        
        user_prompt = f"""Question: {message}

Context:
{context_str}

Please provide a helpful, specific answer with explanations and references where appropriate."""

        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,
            max_tokens=500
        )
        
        return response.choices[0].message.content
    
    def _format_context_for_prompt(self, context: Dict) -> str:
        """Format context information for the AI prompt"""
        context_parts = []
        
        if 'jira_issues' in context:
            context_parts.append(f"Related Jira Issues: {context['jira_issues']}")
        
        if 'confluence_docs' in context:
            context_parts.append(f"Documentation: {context['confluence_docs']}")
        
        if 'past_prs' in context:
            context_parts.append(f"Similar Past PRs: {context['past_prs']}")
        
        return '\n'.join(context_parts)
    
    def _extract_references(self, context: Dict) -> List[Dict]:
        """Extract reference links from context"""
        references = []
        
        # Add Confluence doc references
        for doc in context.get('confluence_docs', []):
            references.append({
                'type': 'documentation',
                'title': doc['title'],
                'url': doc['url']
            })
        
        # Add Jira issue references
        for issue in context.get('jira_issues', []):
            references.append({
                'type': 'jira_issue',
                'title': f"{issue['key']}: {issue['title']}",
                'url': f"https://company.atlassian.net/browse/{issue['key']}"
            })
        
        # Add past PR references
        for pr in context.get('past_prs', []):
            references.append({
                'type': 'past_pr',
                'title': pr['title'],
                'url': pr['url']
            })
        
        return references
    
    def _get_mock_chat_response(self, message: str) -> Dict[str, Any]:
        """Provide mock chat responses for demo"""
        
        message_lower = message.lower()
        
        if 'cache' in message_lower or 'performance' in message_lower:
            return {
                'message': """Token validation currently queries the database on every request, which can become a bottleneck under high load. 

Here's why caching is recommended:
1. **Performance Impact**: Database queries add 50-100ms latency per request
2. **Scalability**: Without caching, each user request hits the DB directly
3. **Cost**: Reduces database load and associated costs

**Recommended Solution**: 
Implement Redis caching with a 15-minute TTL. This approach was successfully used in PR-243 for session validation, reducing DB queries by 80%.

**Implementation**:
```python
import redis
r = redis.Redis()

def validate_token_cached(self, token):
    cached_result = r.get(f"token:{token}")
    if cached_result:
        return json.loads(cached_result)
    
    result = self.db.query_token(token)
    r.setex(f"token:{token}", 900, json.dumps(result))  # 15 min TTL
    return result
```""",
                'references': [
                    {
                        'type': 'past_pr',
                        'title': 'Optimize user session validation with Redis cache',
                        'url': 'https://bitbucket.org/company/repo/pull-requests/243'
                    },
                    {
                        'type': 'documentation',
                        'title': 'Performance Optimization Guide',
                        'url': 'https://company.atlassian.net/wiki/spaces/ENG/pages/perf001'
                    }
                ]
            }
        
        elif 'security' in message_lower or 'password' in message_lower:
            return {
                'message': """The password comparison using `==` is vulnerable to timing attacks. Here's why this matters:

**Security Risk**: 
Attackers can measure response times to guess passwords character by character. String comparison with `==` returns immediately when it finds the first differing character.

**Solution**: 
Use `hmac.compare_digest()` which performs constant-time comparison:

```python
import hmac

def compare_password(self, input_pwd, stored_pwd):
    return hmac.compare_digest(input_pwd.encode(), stored_pwd.encode())
```

This was previously fixed in PR-189 for the same vulnerability. The security team recommends this approach in our security guidelines.""",
                'references': [
                    {
                        'type': 'past_pr',
                        'title': 'Fix timing attack vulnerability in auth module',
                        'url': 'https://bitbucket.org/company/repo/pull-requests/189'
                    },
                    {
                        'type': 'documentation',
                        'title': 'Security Best Practices - Python',
                        'url': 'https://company.atlassian.net/wiki/spaces/SEC/pages/789012'
                    }
                ]
            }
        
        else:
            return {
                'message': f"I can help explain the code review feedback. Could you be more specific about what you'd like to know? For example, you can ask about performance optimizations, security concerns, or coding best practices.",
                'references': []
            }

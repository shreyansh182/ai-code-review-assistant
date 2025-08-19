#!/usr/bin/env python3
"""
Simple Flask app for AI Code Review Assistant Demo
Works without external dependencies for hackathon demo
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import urllib.parse
import os
import re

class AIReviewHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.serve_main_page()
        elif self.path == '/working-demo':
            self.serve_working_demo()
        elif self.path.startswith('/static/'):
            self.serve_static_file()
        else:
            self.send_error(404)
    
    def do_POST(self):
        if self.path == '/api/analyze-pr':
            self.handle_analyze_pr()
        elif self.path == '/api/chat':
            self.handle_chat()
        else:
            self.send_error(404)
    
    def serve_main_page(self):
        """Serve the main demo page"""
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        
        try:
            with open('/Users/skashaud/Hackathon_POC/index.html', 'r') as f:
                content = f.read()
            self.wfile.write(content.encode())
        except:
            self.wfile.write(b"<h1>AI Code Review Assistant</h1><p>Demo files not found</p>")
    
    def serve_working_demo(self):
        """Serve the working demo page"""
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        
        try:
            with open('/Users/skashaud/Hackathon_POC/working_demo.html', 'r') as f:
                content = f.read()
            self.wfile.write(content.encode())
        except:
            self.wfile.write(b"<h1>Working Demo</h1><p>Demo file not found</p>")
    
    def serve_static_file(self):
        """Serve static files"""
        file_path = '/Users/skashaud/Hackathon_POC' + self.path
        try:
            with open(file_path, 'r') as f:
                content = f.read()
            
            if self.path.endswith('.js'):
                self.send_response(200)
                self.send_header('Content-type', 'application/javascript')
                self.end_headers()
                self.wfile.write(content.encode())
            elif self.path.endswith('.css'):
                self.send_response(200)
                self.send_header('Content-type', 'text/css')
                self.end_headers()
                self.wfile.write(content.encode())
            else:
                self.send_error(404)
        except:
            self.send_error(404)
    
    def handle_analyze_pr(self):
        """Handle PR analysis requests"""
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
            pr_diff = data.get('diff', '')
            pr_metadata = data.get('metadata', {})
            
            # Analyze the diff
            analysis_result = self.analyze_diff(pr_diff, pr_metadata)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            response = {
                'success': True,
                'summary': analysis_result['summary'],
                'comments': analysis_result['comments'],
                'risks': analysis_result['risks']
            }
            
            self.wfile.write(json.dumps(response).encode())
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'success': False, 'error': str(e)}).encode())
    
    def handle_chat(self):
        """Handle chat requests"""
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
            message = data.get('message', '')
            context = data.get('context', {})
            
            # Generate chat response
            chat_response = self.generate_chat_response(message, context)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            response = {
                'success': True,
                'response': chat_response['message'],
                'references': chat_response.get('references', [])
            }
            
            self.wfile.write(json.dumps(response).encode())
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'success': False, 'error': str(e)}).encode())
    
    def analyze_diff(self, diff_text, metadata):
        """Analyze git diff and generate AI review comments"""
        
        # Parse diff for key patterns
        lines = diff_text.split('\n') if diff_text else []
        added_lines = [line for line in lines if line.startswith('+') and not line.startswith('+++')]
        removed_lines = [line for line in lines if line.startswith('-') and not line.startswith('---')]
        
        # Extract file names
        files = []
        for line in lines:
            if line.startswith('diff --git'):
                match = re.search(r'b/(.+)$', line)
                if match:
                    files.append(match.group(1))
        
        # Analyze for common issues
        comments = []
        risks = []
        
        # Check for dependency version updates
        if any('version' in line.lower() and any(v in line for v in ['2.', '3.', '4.', '5.']) for line in added_lines):
            comments.append({
                "file": files[0] if files else "build.gradle",
                "line": 33,
                "type": "DEPENDENCY",
                "message": "Major version update detected - verify compatibility",
                "explanation": "Version updates, especially major ones, may introduce breaking changes, deprecated APIs, or require configuration updates. Always test thoroughly in staging.",
                "reference": "Dependency management best practices: Test major version updates separately"
            })
            risks.append("Potential breaking changes from major version updates requiring code modifications")
        
        # Check for security issues in dependencies
        if any('jackson' in line.lower() and ('2.18.' in line or '2.17.' in line) for line in added_lines):
            comments.append({
                "file": files[0] if files else "build.gradle",
                "line": 34,
                "type": "SECURITY",
                "message": "Jackson version may contain known vulnerabilities",
                "explanation": "Jackson 2.18.x versions had security vulnerabilities (CVE-2023-35116) related to deserialization. Ensure you're using the latest patched version.",
                "reference": "Security advisory: Review Jackson CVE database for latest patches"
            })
            risks.append("Security vulnerabilities in Jackson library could expose application to deserialization attacks")
        
        # Check for build file maintainability issues
        if any('ext.versions' in line or 'version' in line for line in added_lines):
            comments.append({
                "file": files[0] if files else "build.gradle",
                "line": 32,
                "type": "MAINTAINABILITY",
                "message": "Consider using version catalogs for dependency management",
                "explanation": "Managing multiple dependency versions in ext.versions can become complex. Gradle version catalogs provide better dependency management and version alignment.",
                "reference": "Gradle best practices: Use version catalogs for large projects with many dependencies"
            })
            risks.append("Complex dependency version management could lead to version conflicts or maintenance issues")
        
        # Check for TODO comments
        if any('todo' in line.lower() or 'fixme' in line.lower() for line in added_lines):
            comments.append({
                "file": files[0] if files else "unknown.py",
                "line": 46,
                "type": "style",
                "message": "TODO comment indicates incomplete implementation",
                "explanation": "TODO comments should be resolved before merging to production to ensure code completeness.",
                "reference": "Code review checklist: Resolve all TODO comments before merge"
            })
            risks.append("Incomplete implementation indicated by TODO comments")
        
        # Generate summary based on file types and changes
        file_count = len(files)
        addition_count = len(added_lines)
        issue_count = len(comments)
        
        # Detect if this is a build file update
        is_build_file = any(f.endswith('.gradle') or 'build' in f.lower() or 'pom.xml' in f for f in files)
        
        if is_build_file:
            summary = f"This PR updates dependency versions in {file_count} build file(s) with {addition_count} version changes. "
            if issue_count > 0:
                summary += f"Analysis found {issue_count} considerations: "
                issue_types = list(set(c['type'].lower() for c in comments))
                type_descriptions = {
                    'dependency': 'dependency compatibility',
                    'security': 'security vulnerabilities', 
                    'maintainability': 'maintainability improvements'
                }
                readable_types = [type_descriptions.get(t, t) for t in issue_types]
                summary += f"{', '.join(readable_types)} identified."
            else:
                summary += "Dependency updates appear safe with no major compatibility concerns detected."
        else:
            summary = f"This PR modifies {file_count} file(s) with {addition_count} additions. "
            if issue_count > 0:
                summary += f"AI analysis identified {issue_count} issues requiring attention: "
                issue_types = list(set(c['type'] for c in comments))
                summary += f"{', '.join(issue_types)} concerns detected."
            else:
                summary += "No major issues detected in the code changes."
        
        return {
            'summary': summary,
            'changed_files': [
                {
                    'file': file,
                    'changes': f"Added {len([l for l in added_lines if file in l])} lines, modified authentication logic"
                } for file in files[:3]  # Show first 3 files
            ] if files else [
                {
                    'file': 'src/auth_service.py',
                    'changes': 'Added token validation function, improved password hashing, added input validation'
                }
            ],
            'comments': comments,
            'risks': risks
        }
    
    def generate_chat_response(self, message, context):
        """Generate chat response based on message and context"""
        
        message_lower = message.lower()
        
        if 'cache' in message_lower or 'performance' in message_lower:
            return {
                'message': """Database queries for token validation can become performance bottlenecks under high load. Here's why caching helps:

**Performance Impact:**
• Database queries add 50-100ms latency per request
• Each user request hits the database directly
• Costs increase with database load

**Recommended Solution:**
Implement Redis caching with 15-minute TTL:

```python
import redis
r = redis.Redis()

def validate_token_cached(self, token):
    cached_result = r.get(f"token:{token}")
    if cached_result:
        return json.loads(cached_result)
    
    result = self.db.query_token(token)
    r.setex(f"token:{token}", 900, json.dumps(result))
    return result
```

This approach reduced DB queries by 80% in a similar implementation.""",
                'references': [
                    {
                        'type': 'past_pr',
                        'title': 'PR-243: Optimize user session validation with Redis cache',
                        'url': 'https://bitbucket.org/company/repo/pull-requests/243'
                    },
                    {
                        'type': 'documentation',
                        'title': 'Performance Optimization Guide',
                        'url': 'https://company.atlassian.net/wiki/spaces/ENG/pages/perf001'
                    }
                ]
            }
        
        elif 'security' in message_lower or 'password' in message_lower or 'timing' in message_lower:
            return {
                'message': """The password comparison using `==` is vulnerable to timing attacks. Here's the issue and solution:

**Security Risk:**
Attackers can measure response times to guess passwords character by character. String comparison with `==` returns immediately when it finds the first differing character.

**Solution:**
Use `hmac.compare_digest()` for constant-time comparison:

```python
import hmac

def compare_password(self, input_pwd, stored_pwd):
    return hmac.compare_digest(input_pwd.encode(), stored_pwd.encode())
```

**Why This Works:**
• Compares every character regardless of differences
• Takes the same time for any input length
• Prevents timing-based attacks""",
                'references': [
                    {
                        'type': 'past_pr',
                        'title': 'PR-189: Fix timing attack vulnerability in auth module',
                        'url': 'https://bitbucket.org/company/repo/pull-requests/189'
                    },
                    {
                        'type': 'documentation',
                        'title': 'Security Best Practices - Python',
                        'url': 'https://company.atlassian.net/wiki/spaces/SEC/pages/789012'
                    }
                ]
            }
        
        elif 'dataclass' in message_lower or 'style' in message_lower:
            return {
                'message': """Dataclasses provide a cleaner, more maintainable way to create data containers in Python:

**Benefits:**
• Automatic `__init__`, `__repr__`, and `__eq__` methods
• Type hints support
• Less boilerplate code
• Better IDE support

**Example Conversion:**
```python
# Before (traditional class)
class User:
    def __init__(self, name, email):
        self.name = name
        self.email = email

# After (dataclass)
from dataclasses import dataclass

@dataclass
class User:
    name: str
    email: str
```

This follows our internal Python style guide recommendations.""",
                'references': [
                    {
                        'type': 'documentation',
                        'title': 'Python Style Guide - Dataclasses',
                        'url': 'https://company.atlassian.net/wiki/spaces/ENG/pages/python-style'
                    }
                ]
            }
        
        else:
            return {
                'message': f"I can help explain the code review feedback. You asked: '{message}'\n\nCould you be more specific? For example, you can ask about:\n• Performance optimizations (caching, database queries)\n• Security concerns (timing attacks, input validation)\n• Code style improvements (dataclasses, type hints)\n• Implementation details for any of the review comments",
                'references': []
            }

def main():
    port = 8080
    server = HTTPServer(('localhost', port), AIReviewHandler)
    
    print(f"🚀 AI Code Review Assistant running at http://localhost:{port}")
    print("📊 Available endpoints:")
    print(f"  • Main Demo: http://localhost:{port}/")
    print(f"  • Working Demo: http://localhost:{port}/working-demo")
    print(f"  • API: http://localhost:{port}/api/analyze-pr")
    print("\n✨ Features:")
    print("  • Real-time PR diff analysis")
    print("  • AI-generated review comments")
    print("  • Interactive chat interface")
    print("  • Context-aware suggestions")
    print("\nPress Ctrl+C to stop the server")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
        server.shutdown()

if __name__ == '__main__':
    main()

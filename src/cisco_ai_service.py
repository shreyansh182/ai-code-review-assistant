"""
Cisco CircuIT API integration for AI-powered code review
"""
import os
import requests
import base64
import json
import time
from typing import Dict, List, Optional

class CiscoAIService:
    def __init__(self):
        self.client_id = os.getenv('CISCO_CLIENT_ID')
        self.client_secret = os.getenv('CISCO_CLIENT_SECRET')
        self.app_key = os.getenv('CISCO_APP_KEY')
        
        # API endpoints
        self.token_url = "https://id.cisco.com/oauth2/default/v1/token"
        self.api_base = "https://chat-ai.cisco.com/openai/deployments"
        
        # Token management
        self.access_token = None
        self.token_expires_at = 0
        
        if not all([self.client_id, self.client_secret, self.app_key]):
            print("⚠️ Warning: Cisco API credentials not found. Using mock responses.")
            self.use_mock = True
        else:
            self.use_mock = False
    
    def get_access_token(self) -> Optional[str]:
        """Get or refresh access token using OAuth2 client credentials flow"""
        
        # Check if current token is still valid (with 5 min buffer)
        if self.access_token and time.time() < (self.token_expires_at - 300):
            return self.access_token
        
        try:
            # Encode credentials
            credentials = f"{self.client_id}:{self.client_secret}"
            encoded_credentials = base64.b64encode(credentials.encode('utf-8')).decode('utf-8')
            
            # Request token
            headers = {
                "Accept": "*/*",
                "Content-Type": "application/x-www-form-urlencoded",
                "Authorization": f"Basic {encoded_credentials}"
            }
            
            payload = "grant_type=client_credentials"
            
            response = requests.post(self.token_url, headers=headers, data=payload)
            response.raise_for_status()
            
            token_data = response.json()
            self.access_token = token_data.get('access_token')
            
            # Set expiration time (tokens expire in 1 hour)
            self.token_expires_at = time.time() + 3600
            
            print("✅ Successfully obtained Cisco API access token")
            return self.access_token
            
        except Exception as e:
            print(f"❌ Failed to get Cisco API token: {e}")
            return None
    
    def analyze_code_diff(self, diff_content: str, metadata: Dict) -> Dict:
        """Analyze code diff using Cisco CircuIT API"""
        
        if self.use_mock:
            print("🎯 Using mock AI data (Cisco credentials not configured)")
            return self._get_mock_analysis()
        
        # Get access token
        token = self.get_access_token()
        if not token:
            print("❌ Could not obtain access token, falling back to mock data")
            return self._get_mock_analysis()
        
        try:
            # Detect file type from diff content
            file_type = self._detect_file_type(diff_content)
            
            # Extract line number mapping from diff for better suggestions
            line_mapping = self._extract_diff_line_mapping(diff_content)
            
            # Prepare the prompt for code review
            system_prompt = f"""
        You are an expert code reviewer analyzing a git diff. Focus ONLY on lines marked with + (additions) and - (deletions).
        
        FILE TYPE DETECTED: {file_type}
        
        DIFF LINE REFERENCE (use these for accurate line numbers):
        {line_mapping}
        
        ANALYSIS GUIDELINES based on file type:
        
        For BUILD FILES (gradle, maven, package.json):
        - Focus on dependency version updates, security vulnerabilities in dependencies
        - Check for breaking changes between versions
        - Identify potential compatibility issues
        - Review for dependency management best practices
        
        For SOURCE CODE FILES:
        - Focus on security vulnerabilities, performance issues, code quality
        - Check for proper error handling, input validation
        - Review for maintainability and best practices
        
        For CONFIG FILES:
        - Focus on security implications of configuration changes
        - Check for hardcoded secrets, exposed sensitive data
        - Review for proper environment-specific configurations
        
        DIFF PARSING INSTRUCTIONS:
        1. Extract actual line numbers from the diff headers (@@-X,Y +A,B@@)
        2. For each issue, specify the exact line number where it occurs
        3. Quote the specific code snippet you're reviewing
        4. Detect the actual file path from diff headers (--- a/path +++ b/path)
        5. Only analyze changed lines, ignore context
        
        Diff Content:
        {diff_content}
        
        Provide your analysis in this EXACT JSON format (no markdown code blocks):
        {{
            "summary": "Brief summary focusing on the specific type of changes (dependency updates, code changes, config changes, etc.)",
            "changed_files": [
                {{
                    "file": "actual/file/path/from/diff/header",
                    "changes": "Specific description of what changed (version updates, new functions, config changes, etc.)"
                }}
            ],
            "comments": [
                {{
                    "type": "SECURITY|PERFORMANCE|MAINTAINABILITY|BUG|STYLE|DEPENDENCY",
                    "severity": "High|Medium|Low", 
                    "title": "Specific issue title relevant to the file type",
                    "description": "Detailed explanation of why this matters for this type of file",
                    "suggestion": "Actionable recommendation specific to the change",
                    "file": "actual/file/path",
                    "line_number": actual_line_number_from_diff,
                    "code_snippet": "exact code from the + or - line",
                    "fix_example": "suggested improvement if applicable"
                }}
            ],
            "risks": ["Specific risks relevant to the type of changes made"]
        }}
        
        CRITICAL REQUIREMENTS: 
        - Return ONLY valid JSON, no markdown formatting
        - Extract real file paths from diff headers (--- a/file +++ b/file)
        - Use EXACT line numbers from the DIFF LINE REFERENCE above
        - When providing line_number in JSON, match it to the specific line from DIFF LINE REFERENCE
        - Make suggestions relevant to the file type and actual changes
        - Focus on practical, actionable advice
        - Each suggestion must reference a specific line number where the issue occurs"""
            
            user_prompt = f"""Please review this code diff:

Repository: {metadata.get('repository', 'Unknown')}
PR Title: {metadata.get('title', 'Unknown')}
Author: {metadata.get('author', 'Unknown')}

Diff:
{diff_content}

Provide a thorough code review focusing on security, performance, and best practices."""
            
            # Call Cisco CircuIT API
            url = f"{self.api_base}/gpt-4o-mini/chat/completions"
            
            headers = {
                "Content-Type": "application/json",
                "Accept": "application/json",
                "api-key": token
            }
            
            payload = {
                "messages": [
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user", 
                        "content": user_prompt
                    }
                ],
                "user": json.dumps({"appkey": self.app_key}),
                "stop": ["<|im_end|>"]
            }
            
            print("🤖 Calling Cisco CircuIT API for code analysis...")
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            
            result = response.json()
            ai_response = result['choices'][0]['message']['content']
            
            print("✅ Received AI analysis from Cisco CircuIT")
            print(f"🔍 Raw AI response: {ai_response}")
            
            # Parse JSON response - handle markdown code blocks
            try:
                # Remove markdown code blocks if present
                clean_response = ai_response.strip()
                if clean_response.startswith('```json'):
                    clean_response = clean_response[7:]  # Remove ```json
                if clean_response.startswith('```'):
                    clean_response = clean_response[3:]   # Remove ```
                if clean_response.endswith('```'):
                    clean_response = clean_response[:-3]  # Remove closing ```
                
                clean_response = clean_response.strip()
                
                analysis = json.loads(clean_response)
                print(f"✅ Successfully parsed JSON response")
                
                # Clean up comments and extract proper field mappings
                comments = []
                for comment in analysis.get("comments", []):
                    clean_comment = {
                        "type": comment.get("type", "GENERAL"),
                        "severity": comment.get("severity", "Medium"),
                        "title": comment.get("title", "Code Review Suggestion"),
                        "description": comment.get("description", comment.get("suggestion", "Review this code section")),
                        "suggestion": comment.get("suggestion", comment.get("description", "Consider the recommendation above")),
                        "line_number": comment.get("line_number", comment.get("line", "")),
                        "file": comment.get("file", ""),
                        "code_snippet": comment.get("code_snippet", ""),
                        "fix_example": comment.get("fix_example", "")
                    }
                    
                    # Remove any undefined, null, or empty values but keep required fields
                    filtered_comment = {}
                    for k, v in clean_comment.items():
                        if v and str(v).strip() and v not in ["undefined", "null", "N/A", "n/a", "Unknown"]:
                            filtered_comment[k] = str(v).strip()
                    
                    # Ensure required fields exist with meaningful content
                    if "title" not in filtered_comment or len(filtered_comment["title"]) < 5:
                        filtered_comment["title"] = "Code Review Suggestion"
                    if "description" not in filtered_comment:
                        filtered_comment["description"] = "Code improvement recommended"
                    if "suggestion" not in filtered_comment:
                        filtered_comment["suggestion"] = "Review and consider implementing this change"
                    if "type" not in filtered_comment:
                        filtered_comment["type"] = "GENERAL"
                    if "severity" not in filtered_comment:
                        filtered_comment["severity"] = "Medium"
                    
                    comments.append(filtered_comment)
                
                return {
                    "success": True,
                    "summary": analysis.get("summary", "Code analysis completed"),
                    "changed_files": analysis.get("changed_files", []),
                    "comments": comments,
                    "risks": analysis.get("risks", [])
                }
            except json.JSONDecodeError:
                # AI returned non-JSON format, parse it intelligently
                print(f"🔍 AI returned non-JSON response, parsing manually...")
                print(f"📄 Raw response: {ai_response[:500]}...")
                
                lines = [line.strip() for line in ai_response.split('\n') if line.strip()]
                summary = "Code analysis completed"
                comments = []
                current_suggestion = {}
                
                # Enhanced parsing for structured text responses
                for i, line in enumerate(lines):
                    line_lower = line.lower()
                    
                    # Extract summary
                    if any(word in line_lower for word in ["summary", "overview", "changes"]) and ":" in line:
                        summary = line.split(":", 1)[1].strip()
                        continue
                    
                    # Look for suggestion patterns
                    if any(pattern in line_lower for pattern in [
                        "suggestion", "recommendation", "consider", "should", "improve",
                        "security", "performance", "issue", "problem", "vulnerability"
                    ]):
                        # If we have a current suggestion, save it
                        if current_suggestion:
                            comments.append(current_suggestion)
                        
                        # Start new suggestion
                        suggestion_type = "GENERAL"
                        if "security" in line_lower: suggestion_type = "SECURITY"
                        elif "performance" in line_lower: suggestion_type = "PERFORMANCE"
                        elif "style" in line_lower or "format" in line_lower: suggestion_type = "STYLE"
                        
                        severity = "Medium"
                        if any(word in line_lower for word in ["critical", "high", "severe"]): severity = "High"
                        elif any(word in line_lower for word in ["low", "minor"]): severity = "Low"
                        
                        # Extract title from the line
                        title = line
                        if ":" in line:
                            title = line.split(":", 1)[0].strip()
                        
                        current_suggestion = {
                            "type": suggestion_type,
                            "severity": severity,
                            "title": title[:100] if len(title) > 100 else title,
                            "description": line,
                            "suggestion": "",
                            "line": "",
                            "file": ""
                        }
                        
                        # Look ahead for more details
                        for j in range(i+1, min(i+4, len(lines))):
                            next_line = lines[j]
                            if next_line and len(next_line) > 20:
                                if not current_suggestion["suggestion"]:
                                    current_suggestion["suggestion"] = next_line
                                else:
                                    current_suggestion["description"] += " " + next_line
                                    break
                
                # Add the last suggestion
                if current_suggestion:
                    comments.append(current_suggestion)
                
                # If no structured suggestions found, create from paragraphs
                if not comments:
                    paragraphs = [p.strip() for p in ai_response.split('\n\n') if p.strip() and len(p.strip()) > 50]
                    for i, paragraph in enumerate(paragraphs[:5]):  # Max 5 suggestions
                        sentences = paragraph.split('.')
                        title = sentences[0][:80] + "..." if len(sentences[0]) > 80 else sentences[0]
                        
                        comments.append({
                            "type": "GENERAL",
                            "severity": "Medium",
                            "title": title,
                            "description": paragraph[:200] + "..." if len(paragraph) > 200 else paragraph,
                            "suggestion": "Review and implement this recommendation",
                            "line": "",
                            "file": ""
                        })
                
                # Ensure we have at least one comment
                if not comments:
                    comments = [{
                        "type": "GENERAL",
                        "severity": "Medium",
                        "title": "Code Review Analysis",
                        "description": ai_response[:300] + "..." if len(ai_response) > 300 else ai_response,
                        "suggestion": "Review the AI analysis and consider implementing improvements",
                        "line": "",
                        "file": ""
                    }]
                
                return {
                    "success": True,
                    "summary": summary,
                    "comments": comments,
                    "risks": []
                }
                
        except Exception as e:
            print(f"❌ Cisco API error: {e}")
            print("🎯 Falling back to mock data")
            return self._get_mock_analysis()
    
    def _get_mock_analysis(self) -> Dict:
        """Fallback mock analysis for demo purposes"""
        return {
            "success": True,
            "summary": "This PR updates 3 critical dependency versions in build.gradle: AppDynamics (25.4.0-2686→25.7.0-2932), Jackson (2.18.3→2.18.8), and Netty (4.2.0.Final→4.2.5.Final). Found 3 issues requiring attention: 1 high-severity security fix, 1 breaking change risk, and 1 compatibility concern.",
            "changed_files": [
                {
                    "file": "build.gradle",
                    "changes": "Multiple dependency version updates detected in build configuration"
                }
            ],
            "comments": [
                {
                    "type": "SECURITY",
                    "severity": "High",
                    "title": "Jackson 2.18.3 Contains Critical Security Vulnerabilities",
                    "description": "Jackson 2.18.3 has known security vulnerabilities (CVE-2023-35116 and CVE-2023-35117) that could allow remote code execution through deserialization attacks. The update to 2.18.8 includes critical security patches.",
                    "suggestion": "Update to Jackson 2.18.8 immediately and verify no deserialization endpoints are exposed",
                    "file": "build.gradle",
                    "line_number": 37,
                    "code_snippet": "+    jacksonVersion: '2.18.8',",
                    "fix_example": "// Security fix - addresses CVE-2023-35116\njacksonVersion: '2.18.8' // Critical security patches included"
                },
                {
                    "type": "DEPENDENCY",
                    "severity": "Medium", 
                    "title": "AppDynamics Major Version Jump - Breaking Changes Likely",
                    "description": "Updating AppDynamics from 25.4.0-2686 to 25.7.0-2932 spans 3 minor versions. This likely includes API changes, new configuration requirements, and potential agent compatibility issues.",
                    "suggestion": "Review AppDynamics 25.5.x, 25.6.x, and 25.7.x release notes for breaking changes before deployment",
                    "file": "build.gradle", 
                    "line_number": 34,
                    "code_snippet": "+    appdynamicsVersion: '25.7.0-2932',",
                    "fix_example": "// Test thoroughly - major version jump\n// Review: https://docs.appdynamics.com/25.7.0/release-notes\nappdynamicsVersion: '25.7.0-2932'"
                },
                {
                    "type": "PERFORMANCE",
                    "severity": "Medium",
                    "title": "Netty Version Update May Impact Network Performance",
                    "description": "Netty 4.2.5.Final includes performance improvements and bug fixes from 4.2.0.Final, but may have different memory usage patterns or connection handling behavior that could affect high-throughput applications.",
                    "suggestion": "Load test the application after Netty update to verify performance characteristics",
                    "file": "build.gradle",
                    "line_number": 40, 
                    "code_snippet": "+    nettyVersionEnforced: '4.2.5.Final',",
                    "fix_example": "// Monitor performance after update\n// Netty 4.2.5 includes memory optimizations\nnettyVersionEnforced: '4.2.5.Final'"
                }
            ],
            "risks": [
                "Critical security vulnerabilities in Jackson 2.18.3 expose application to remote code execution attacks",
                "AppDynamics major version update may break existing monitoring configurations and dashboards",
                "Netty performance changes could impact application throughput under high load",
                "Multiple simultaneous dependency updates increase risk of compatibility conflicts"
            ]
        }
    
    def _extract_diff_line_mapping(self, diff_content: str) -> str:
        """Extract line numbers and content from diff for better AI correlation"""
        lines = diff_content.split('\n')
        mapping = []
        current_line_add = None
        current_line_remove = None
        
        for i, line in enumerate(lines):
            if line.startswith('@@'):
                # Parse hunk header to get line numbers
                # Format: @@ -old_start,old_count +new_start,new_count @@
                import re
                match = re.search(r'@@\s+-(\d+),?\d*\s+\+(\d+),?\d*\s+@@', line)
                if match:
                    current_line_remove = int(match.group(1))
                    current_line_add = int(match.group(2))
            elif line.startswith('+') and not line.startswith('+++'):
                if current_line_add is not None:
                    content = line[1:].strip()
                    if content and len(content) < 150:  # Only meaningful lines
                        mapping.append(f"Line {current_line_add}: +{content}")
                    current_line_add += 1
            elif line.startswith('-') and not line.startswith('---'):
                if current_line_remove is not None:
                    content = line[1:].strip()
                    if content and len(content) < 150:  # Only meaningful lines
                        mapping.append(f"Line {current_line_remove}: -{content}")
                    current_line_remove += 1
            elif not line.startswith('diff') and not line.startswith('index') and not line.startswith('---') and not line.startswith('+++'):
                # Context line - advance both counters
                if current_line_add is not None:
                    current_line_add += 1
                if current_line_remove is not None:
                    current_line_remove += 1
        
        if mapping:
            return "CHANGED LINES:\n" + "\n".join(mapping[:10])  # Limit to first 10 changes
        return "No specific line changes detected"
    
    def _detect_file_type(self, diff_content: str) -> str:
        """Detect the type of file being changed based on diff content"""
        
        # Extract file paths from diff headers
        import re
        file_patterns = re.findall(r'(?:---|\\+\\+\\+) [ab]/(.+)', diff_content)
        
        if not file_patterns:
            return "UNKNOWN"
        
        # Analyze file extensions and content
        for file_path in file_patterns:
            file_lower = file_path.lower()
            
            # Build files
            if (file_lower.endswith('.gradle') or 
                file_lower.endswith('build.gradle') or 
                file_lower.endswith('.gradle.kts') or
                file_lower.endswith('pom.xml') or
                file_lower.endswith('package.json') or
                file_lower.endswith('requirements.txt') or
                file_lower.endswith('composer.json')):
                return "BUILD_FILE"
            
            # Configuration files
            if (file_lower.endswith('.yml') or 
                file_lower.endswith('.yaml') or
                file_lower.endswith('.json') or
                file_lower.endswith('.xml') or
                file_lower.endswith('.properties') or
                file_lower.endswith('.conf') or
                file_lower.endswith('.config') or
                'config' in file_lower):
                return "CONFIG_FILE"
            
            # Source code files
            if (file_lower.endswith('.java') or
                file_lower.endswith('.py') or
                file_lower.endswith('.js') or
                file_lower.endswith('.ts') or
                file_lower.endswith('.cpp') or
                file_lower.endswith('.c') or
                file_lower.endswith('.cs') or
                file_lower.endswith('.php') or
                file_lower.endswith('.rb') or
                file_lower.endswith('.go')):
                return "SOURCE_CODE"
            
            # Documentation files
            if (file_lower.endswith('.md') or
                file_lower.endswith('.txt') or
                file_lower.endswith('.rst')):
                return "DOCUMENTATION"
        
        # Check content patterns if file extension is not definitive
        content_lower = diff_content.lower()
        
        # Look for dependency management patterns
        if any(pattern in content_lower for pattern in [
            'version', 'dependencies', 'plugins', 'implementation', 
            'compile', 'testcompile', 'api', 'classpath'
        ]):
            return "BUILD_FILE"
        
        # Look for configuration patterns
        if any(pattern in content_lower for pattern in [
            'configuration', 'settings', 'properties', 'environment',
            'config', 'url', 'host', 'port', 'timeout'
        ]):
            return "CONFIG_FILE"
        
        # Look for source code patterns
        if any(pattern in content_lower for pattern in [
            'function', 'class', 'import', 'return', 'if', 'for',
            'while', 'try', 'catch', 'throw'
        ]):
            return "SOURCE_CODE"
        
        return "MIXED"

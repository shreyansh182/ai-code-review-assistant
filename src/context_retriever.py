from typing import Dict, List, Any
import json

class ContextRetriever:
    def __init__(self):
        # Mock data for Jira and Confluence integration
        self.mock_jira_issues = [
            {
                "key": "AUTH-123",
                "title": "Implement token caching for performance",
                "description": "Database queries for token validation are causing performance bottlenecks",
                "status": "In Progress",
                "assignee": "john.doe@company.com"
            },
            {
                "key": "SEC-456", 
                "title": "Security review of authentication module",
                "description": "Review password comparison and token validation for security vulnerabilities",
                "status": "Open",
                "assignee": "security.team@company.com"
            }
        ]
        
        self.mock_confluence_docs = [
            {
                "title": "Authentication Service Design",
                "url": "https://company.atlassian.net/wiki/spaces/ENG/pages/123456",
                "content": "Token validation should implement Redis caching with 15-minute TTL to reduce database load",
                "last_updated": "2024-01-15"
            },
            {
                "title": "Security Best Practices - Python",
                "url": "https://company.atlassian.net/wiki/spaces/SEC/pages/789012", 
                "content": "Use hmac.compare_digest() for password comparison to prevent timing attacks",
                "last_updated": "2024-01-10"
            },
            {
                "title": "Python Style Guide",
                "url": "https://company.atlassian.net/wiki/spaces/ENG/pages/345678",
                "content": "Prefer dataclasses over traditional classes for data containers. Use type hints consistently.",
                "last_updated": "2024-01-20"
            }
        ]
    
    def get_context(self, pr_metadata: Dict) -> Dict[str, Any]:
        """Retrieve relevant context from Jira and Confluence"""
        
        # Extract keywords from PR metadata
        title = pr_metadata.get('title', '').lower()
        description = pr_metadata.get('description', '').lower()
        files_changed = pr_metadata.get('files', [])
        
        # Find relevant Jira issues
        relevant_jira = self._find_relevant_jira_issues(title, description, files_changed)
        
        # Find relevant Confluence docs
        relevant_docs = self._find_relevant_confluence_docs(title, description, files_changed)
        
        return {
            'jira_issues': relevant_jira,
            'confluence_docs': relevant_docs,
            'pr_metadata': pr_metadata
        }
    
    def _find_relevant_jira_issues(self, title: str, description: str, files: List[str]) -> List[Dict]:
        """Find Jira issues relevant to the PR"""
        relevant_issues = []
        
        # Simple keyword matching (in real implementation, use semantic search)
        keywords = ['auth', 'token', 'security', 'password', 'performance', 'cache']
        
        for issue in self.mock_jira_issues:
            issue_text = (issue['title'] + ' ' + issue['description']).lower()
            
            if any(keyword in title or keyword in description or keyword in issue_text 
                   for keyword in keywords):
                relevant_issues.append(issue)
        
        return relevant_issues
    
    def _find_relevant_confluence_docs(self, title: str, description: str, files: List[str]) -> List[Dict]:
        """Find Confluence docs relevant to the PR"""
        relevant_docs = []
        
        # Simple keyword matching
        keywords = ['auth', 'security', 'python', 'style', 'performance']
        
        for doc in self.mock_confluence_docs:
            doc_text = (doc['title'] + ' ' + doc['content']).lower()
            
            if any(keyword in title or keyword in description or keyword in doc_text 
                   for keyword in keywords):
                relevant_docs.append(doc)
        
        return relevant_docs
    
    def search_past_prs(self, query: str) -> List[Dict]:
        """Search for similar past PRs (mocked for demo)"""
        return [
            {
                "pr_number": "PR-243",
                "title": "Optimize user session validation with Redis cache",
                "url": "https://bitbucket.org/company/repo/pull-requests/243",
                "summary": "Implemented Redis caching for session validation, reduced DB queries by 80%"
            },
            {
                "pr_number": "PR-189", 
                "title": "Fix timing attack vulnerability in auth module",
                "url": "https://bitbucket.org/company/repo/pull-requests/189",
                "summary": "Replaced string comparison with hmac.compare_digest for secure password validation"
            }
        ]

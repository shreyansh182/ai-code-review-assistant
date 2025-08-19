import re
from typing import Dict, List, Any
from diff_match_patch import diff_match_patch

class PRAnalyzer:
    def __init__(self):
        self.dmp = diff_match_patch()
    
    def parse_diff(self, diff_text: str) -> Dict[str, Any]:
        """Parse git diff text and extract structured information"""
        
        if not diff_text:
            return self._get_mock_diff_data()
        
        files = []
        current_file = None
        
        lines = diff_text.split('\n')
        
        for line in lines:
            # File header
            if line.startswith('diff --git'):
                if current_file:
                    files.append(current_file)
                current_file = {
                    'name': self._extract_filename(line),
                    'changes': [],
                    'additions': 0,
                    'deletions': 0
                }
            
            # Line changes
            elif line.startswith('+') and not line.startswith('+++'):
                if current_file:
                    current_file['changes'].append({
                        'type': 'addition',
                        'content': line[1:],
                        'line_number': self._get_line_number(line)
                    })
                    current_file['additions'] += 1
            
            elif line.startswith('-') and not line.startswith('---'):
                if current_file:
                    current_file['changes'].append({
                        'type': 'deletion',
                        'content': line[1:],
                        'line_number': self._get_line_number(line)
                    })
                    current_file['deletions'] += 1
        
        if current_file:
            files.append(current_file)
        
        return {
            'files': files,
            'total_additions': sum(f['additions'] for f in files),
            'total_deletions': sum(f['deletions'] for f in files),
            'files_changed': len(files)
        }
    
    def _extract_filename(self, diff_line: str) -> str:
        """Extract filename from git diff header"""
        match = re.search(r'b/(.+)$', diff_line)
        return match.group(1) if match else 'unknown_file'
    
    def _get_line_number(self, line: str) -> int:
        """Extract line number from diff context (simplified)"""
        # This is a simplified implementation
        # In a real implementation, you'd track line numbers more accurately
        return 1
    
    def _get_mock_diff_data(self) -> Dict[str, Any]:
        """Provide mock diff data for demo purposes"""
        return {
            'files': [
                {
                    'name': 'src/auth_service.py',
                    'changes': [
                        {
                            'type': 'addition',
                            'content': '    def validate_token(self, token):',
                            'line_number': 45
                        },
                        {
                            'type': 'addition',
                            'content': '        # TODO: Add caching here',
                            'line_number': 46
                        },
                        {
                            'type': 'addition',
                            'content': '        return self.db.query_token(token)',
                            'line_number': 47
                        },
                        {
                            'type': 'addition',
                            'content': '    def compare_password(self, input_pwd, stored_pwd):',
                            'line_number': 78
                        },
                        {
                            'type': 'addition',
                            'content': '        return input_pwd == stored_pwd  # Security issue!',
                            'line_number': 79
                        }
                    ],
                    'additions': 5,
                    'deletions': 0
                },
                {
                    'name': 'src/user_model.py',
                    'changes': [
                        {
                            'type': 'addition',
                            'content': 'class User:',
                            'line_number': 23
                        },
                        {
                            'type': 'addition',
                            'content': '    def __init__(self, name, email):',
                            'line_number': 24
                        },
                        {
                            'type': 'addition',
                            'content': '        self.name = name',
                            'line_number': 25
                        },
                        {
                            'type': 'addition',
                            'content': '        self.email = email',
                            'line_number': 26
                        }
                    ],
                    'additions': 4,
                    'deletions': 0
                }
            ],
            'total_additions': 9,
            'total_deletions': 0,
            'files_changed': 2
        }

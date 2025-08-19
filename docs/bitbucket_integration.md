# Bitbucket Integration Architecture
## AI-Powered Code Review Assistant

### Overview
This document outlines the integration strategy for seamlessly embedding our AI-powered code review assistant into Bitbucket workflows.

## Integration Options

### Option 1: Bitbucket Connect App (Recommended)
**Best for: Production deployment with native Bitbucket experience**

#### Architecture
```
Bitbucket PR → Webhook → AI Service → Analysis → Bitbucket API → Inline Comments
```

#### Implementation Steps
1. **Bitbucket Connect Descriptor** (`atlassian-connect.json`)
2. **Webhook Endpoints** for PR events
3. **UI Extensions** for custom panels
4. **OAuth 2.0** for secure API access

#### Benefits
- Native Bitbucket UI integration
- Automatic PR analysis
- Inline comment suggestions
- Repository-level configuration
- Enterprise security compliance

#### Code Structure
```
bitbucket-app/
├── atlassian-connect.json     # App descriptor
├── webhooks/
│   ├── pr_created.py         # New PR webhook
│   ├── pr_updated.py         # PR update webhook
│   └── pr_commented.py       # Comment webhook
├── ui/
│   ├── pr_panel.html         # Custom PR panel
│   └── settings.html         # App configuration
└── api/
    ├── analysis.py           # Analysis endpoint
    └── auth.py              # OAuth handling
```

### Option 2: Browser Extension
**Best for: Quick deployment and testing**

#### Architecture
```
Browser Extension → Inject UI → Bitbucket Page → API Call → AI Service
```

#### Implementation
- **Content Script** to detect PR pages
- **Popup Interface** for manual analysis
- **Background Script** for API communication
- **Storage API** for user preferences

#### Benefits
- No server infrastructure needed
- Works with existing Bitbucket
- Easy user installation
- Rapid prototyping

### Option 3: Webhook Bot Integration
**Best for: Automated workflow integration**

#### Architecture
```
Bitbucket Webhook → Analysis Service → Bot Comments + Status Checks
```

#### Features
- **Automatic PR analysis** on creation
- **Bot user** posts review comments
- **Status checks** (✅/❌) based on risk level
- **Integration** with Slack/Teams/Email

## Detailed Implementation Plan

### Phase 1: Bitbucket Connect App Development

#### 1. App Registration & Setup
```javascript
// atlassian-connect.json
{
  "key": "ai-code-review-assistant",
  "name": "AI Code Review Assistant",
  "description": "Context-aware code review with AI explanations",
  "vendor": {
    "name": "Your Company",
    "url": "https://your-domain.com"
  },
  "baseUrl": "https://your-app-domain.com",
  "authentication": {
    "type": "jwt"
  },
  "lifecycle": {
    "installed": "/installed",
    "uninstalled": "/uninstalled"
  },
  "modules": {
    "webhooks": [
      {
        "event": "pullrequest:created",
        "url": "/webhooks/pr-created"
      },
      {
        "event": "pullrequest:updated", 
        "url": "/webhooks/pr-updated"
      }
    ],
    "webPanels": [
      {
        "key": "ai-review-panel",
        "location": "bitbucket.repository.pullrequest.right",
        "url": "/panels/pr-review?pr={pullrequest.id}&repo={repository.full_name}",
        "name": {
          "value": "AI Review"
        }
      }
    ]
  },
  "scopes": [
    "repository:read",
    "pullrequest:read",
    "pullrequest:write"
  ]
}
```

#### 2. Webhook Handler Implementation
```python
# webhooks/pr_created.py
from flask import Flask, request, jsonify
import asyncio
from src.ai_engine import AIReviewEngine
from src.bitbucket_client import BitbucketClient

app = Flask(__name__)

@app.route('/webhooks/pr-created', methods=['POST'])
async def handle_pr_created():
    """Handle new PR creation webhook"""
    data = request.json
    
    # Extract PR information
    pr_data = {
        'id': data['pullrequest']['id'],
        'title': data['pullrequest']['title'],
        'description': data['pullrequest']['description'],
        'source_branch': data['pullrequest']['source']['branch']['name'],
        'destination_branch': data['pullrequest']['destination']['branch']['name'],
        'repository': data['repository']['full_name'],
        'author': data['pullrequest']['author']['display_name']
    }
    
    # Get PR diff
    bitbucket_client = BitbucketClient()
    diff_content = await bitbucket_client.get_pr_diff(
        pr_data['repository'], 
        pr_data['id']
    )
    
    # Analyze with AI
    ai_engine = AIReviewEngine()
    analysis = await ai_engine.analyze_code(diff_content, pr_data)
    
    # Post results as PR comments
    await post_ai_comments(bitbucket_client, pr_data, analysis)
    
    return jsonify({'status': 'success'})

async def post_ai_comments(client, pr_data, analysis):
    """Post AI analysis as inline PR comments"""
    
    # Post summary comment
    summary_comment = f"""
    ## 🤖 AI Code Review Summary
    
    {analysis['summary']}
    
    ### 📊 Analysis Results
    - **Comments**: {len(analysis['comments'])}
    - **Risk Level**: {analysis['risk_level']}
    - **Security Issues**: {len([c for c in analysis['comments'] if c['type'] == 'security'])}
    
    *Powered by AI Code Review Assistant*
    """
    
    await client.post_pr_comment(
        pr_data['repository'],
        pr_data['id'],
        summary_comment
    )
    
    # Post inline comments for specific issues
    for comment in analysis['comments']:
        if comment.get('line_number'):
            await client.post_inline_comment(
                pr_data['repository'],
                pr_data['id'],
                comment['file_path'],
                comment['line_number'],
                f"💡 **{comment['type'].title()}**: {comment['suggestion']}\n\n{comment['explanation']}"
            )
```

#### 3. Custom UI Panel
```html
<!-- ui/pr_panel.html -->
<!DOCTYPE html>
<html>
<head>
    <title>AI Review Panel</title>
    <link rel="stylesheet" href="https://unpkg.com/@atlaskit/css-reset@6.0.0/dist/bundle.css">
    <style>
        .ai-panel {
            padding: 16px;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto;
        }
        .status-badge {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: bold;
        }
        .status-success { background: #e3fcef; color: #006644; }
        .status-warning { background: #fff4e6; color: #974f0c; }
        .status-error { background: #ffebe6; color: #ae2a19; }
    </style>
</head>
<body>
    <div class="ai-panel">
        <h3>🤖 AI Code Review</h3>
        
        <div id="analysis-status">
            <span class="status-badge status-warning">Analyzing...</span>
        </div>
        
        <div id="analysis-results" style="display: none;">
            <div class="summary-section">
                <h4>Summary</h4>
                <p id="summary-text"></p>
            </div>
            
            <div class="metrics-section">
                <h4>Metrics</h4>
                <div id="metrics-grid"></div>
            </div>
            
            <div class="actions-section">
                <button id="reanalyze-btn" class="aui-button">Re-analyze</button>
                <button id="chat-btn" class="aui-button aui-button-primary">Ask AI</button>
            </div>
        </div>
        
        <!-- Chat Interface -->
        <div id="chat-interface" style="display: none;">
            <div id="chat-messages"></div>
            <input type="text" id="chat-input" placeholder="Ask about the review...">
            <button id="send-chat">Send</button>
        </div>
    </div>
    
    <script>
        // Initialize panel with PR data
        const urlParams = new URLSearchParams(window.location.search);
        const prId = urlParams.get('pr');
        const repoName = urlParams.get('repo');
        
        // Load analysis results
        loadAnalysis(prId, repoName);
        
        async function loadAnalysis(prId, repo) {
            try {
                const response = await fetch(`/api/analysis/${repo}/${prId}`);
                const data = await response.json();
                displayResults(data);
            } catch (error) {
                console.error('Failed to load analysis:', error);
            }
        }
        
        function displayResults(data) {
            document.getElementById('analysis-status').style.display = 'none';
            document.getElementById('analysis-results').style.display = 'block';
            
            document.getElementById('summary-text').textContent = data.summary;
            
            // Display metrics
            const metricsGrid = document.getElementById('metrics-grid');
            metricsGrid.innerHTML = `
                <div>Comments: ${data.comments.length}</div>
                <div>Risk Level: ${data.risk_level}</div>
                <div>Security Issues: ${data.security_count}</div>
            `;
        }
    </script>
</body>
</html>
```

### Phase 2: Advanced Features

#### 1. Repository Configuration
- **Settings page** for enabling/disabling AI review
- **Custom rules** and thresholds
- **Team preferences** and review styles
- **Integration** with existing code standards

#### 2. Machine Learning Improvements
- **Repository-specific** model fine-tuning
- **Historical PR data** for better suggestions
- **Team coding patterns** recognition
- **False positive** reduction over time

#### 3. Enterprise Features
- **LDAP/SSO integration**
- **Audit logging** and compliance
- **Custom deployment** options
- **SLA monitoring** and alerting

## Deployment Strategy

### Development Environment
```bash
# Local development setup
docker-compose up -d  # Start services
ngrok http 3000      # Expose local app to Bitbucket
```

### Production Deployment
```yaml
# docker-compose.prod.yml
version: '3.8'
services:
  ai-review-app:
    image: ai-review:latest
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - BITBUCKET_CLIENT_ID=${BITBUCKET_CLIENT_ID}
    ports:
      - "80:8080"
  
  redis:
    image: redis:alpine
    
  postgres:
    image: postgres:13
    environment:
      - POSTGRES_DB=ai_review
```

### Scaling Considerations
- **Queue system** (Redis/RabbitMQ) for async processing
- **Load balancing** for multiple app instances
- **Database optimization** for large repositories
- **Caching strategy** for repeated analyses

## Security & Compliance

### Data Protection
- **Encrypted** API communications (HTTPS/TLS)
- **Minimal data retention** policy
- **GDPR compliance** for EU users
- **SOC 2** compliance for enterprise

### Access Control
- **Repository permissions** respected
- **User authentication** via Bitbucket OAuth
- **Rate limiting** to prevent abuse
- **Audit trails** for all actions

## Rollout Plan

### Phase 1: Beta Testing (2-4 weeks)
- Deploy to select repositories
- Gather user feedback
- Performance optimization
- Bug fixes and improvements

### Phase 2: Limited Release (4-6 weeks)
- Gradual rollout to more teams
- Monitor system performance
- Refine AI model accuracy
- Add requested features

### Phase 3: Full Deployment (6-8 weeks)
- Organization-wide availability
- Enterprise features
- Advanced analytics
- Long-term monitoring

## Success Metrics

### User Adoption
- **Active users** per week/month
- **PR analysis** completion rate
- **User retention** and engagement
- **Feature usage** analytics

### Code Quality Impact
- **Defect reduction** in reviewed PRs
- **Review time** improvement
- **Developer satisfaction** scores
- **Code standard** compliance increase

### Technical Performance
- **Analysis speed** (target: <30 seconds)
- **System uptime** (target: 99.9%)
- **API response times**
- **Error rates** and resolution

This integration strategy transforms your hackathon demo into a production-ready solution that seamlessly integrates with developer workflows while providing immediate value through AI-powered code insights.

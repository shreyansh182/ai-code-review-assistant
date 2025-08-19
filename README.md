# 🚀 AI-Powered Code Review Assistant

An intelligent code review assistant that goes beyond traditional static analysis tools by providing context-aware, interactive feedback with explanations and references to internal documentation.

## 🎯 Key Features

- **Context-Aware Analysis**: Links code changes to Jira issues and Confluence documentation
- **Interactive Chat**: Ask questions about review feedback and get detailed explanations
- **Plain English Summaries**: Understand what PRs do and their potential risks
- **Smart References**: Connects to past PRs, design docs, and best practices
- **Multiple Review Types**: Performance, security, and style analysis with explanations

## 🏗️ Architecture

```
[ Pull Request Input ] 
        │
        ▼
[ PR Analyzer ]  ──→  Parse diff and extract changes
        │
        ▼
[ Context Retriever ]  ──→  Get relevant Jira/Confluence context
        │
        ▼
[ AI Engine ]  ──→  Generate review comments with explanations
        │
        ▼
[ Chat Interface ]  ──→  Interactive Q&A about feedback
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- OpenAI API key (optional - demo works with mock data)

### Installation

1. **Clone and setup**:
   ```bash
   cd /Users/skashaud/Hackathon_POC
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment** (optional):
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Open your browser**: http://localhost:8080

## 🎮 Demo Usage

### 1. Analyze a Pull Request
- The demo comes pre-loaded with sample PR data
- Click "Analyze Pull Request" to see AI-generated review comments
- View the summary, detailed comments, and risk assessment

### 2. Interactive Chat
Try asking questions like:
- "Why is caching needed for performance?"
- "How do I fix the password security issue?"
- "What are the risks of these changes?"
- "Show me similar examples from past PRs"

### 3. Review Features
- **Performance Issues**: Database query optimization suggestions
- **Security Vulnerabilities**: Timing attack prevention
- **Code Style**: Modern Python patterns (dataclasses, type hints)
- **References**: Links to Jira issues, Confluence docs, and past PRs

## 🔧 API Endpoints

### `POST /api/analyze-pr`
Analyze a pull request and generate review comments.

**Request:**
```json
{
  "diff": "git diff content...",
  "metadata": {
    "title": "PR title",
    "description": "PR description",
    "files": ["file1.py", "file2.py"]
  }
}
```

**Response:**
```json
{
  "success": true,
  "summary": "Plain English summary of changes",
  "comments": [
    {
      "file": "auth_service.py",
      "line": 45,
      "type": "performance",
      "message": "Review comment",
      "explanation": "Why this matters",
      "reference": "Link to docs/past PRs"
    }
  ],
  "risks": ["Risk 1", "Risk 2"]
}
```

### `POST /api/chat`
Interactive chat about code review feedback.

**Request:**
```json
{
  "message": "Why is caching needed?",
  "context": {
    "summary": "...",
    "comments": [...],
    "risks": [...]
  }
}
```

## 🎯 Hackathon Demo Flow

1. **Developer opens PR** → Assistant analyzes and posts contextual comments
2. **Developer asks questions** → Assistant provides explanations with references
3. **Assistant links context** → Shows related Jira issues, Confluence docs, past PRs

## 🔍 Differentiation from Existing Tools

| Feature | SonarQube/Traditional | AI Code Review Assistant |
|---------|----------------------|---------------------------|
| Analysis Type | Syntax, linting, generic rules | Context-aware with explanations |
| Feedback Style | Red flags and warnings | Educational explanations |
| Context Integration | None | Jira + Confluence + Past PRs |
| Interactivity | Static reports | Interactive chat interface |
| Framework Knowledge | Generic patterns | Internal library best practices |

## 🛠️ Technology Stack

- **Backend**: Flask, Python
- **AI**: OpenAI GPT-4 (with fallback mock data)
- **Frontend**: HTML, Tailwind CSS, Vanilla JavaScript
- **Integrations**: Git diff parsing, Mock Jira/Confluence APIs

## 📈 Future Enhancements

- Real Bitbucket/GitHub integration
- Actual Jira and Confluence API connections
- Semantic search for better context retrieval
- Custom rule engine for company-specific patterns
- Slack/Teams notifications
- Performance metrics and analytics

## 🎪 Hackathon Presentation Points

1. **Problem**: Traditional tools don't explain WHY issues matter
2. **Solution**: AI assistant with context and explanations
3. **Demo**: Live PR analysis with interactive Q&A
4. **Value**: Faster reviews, better learning, reduced back-and-forth
5. **Scalability**: Easy integration with existing dev workflows

---

**Built for Hackathon** - Ready to revolutionize code reviews! 🚀

class CodeReviewApp {
    constructor() {
        this.initializeElements();
        this.bindEvents();
        this.initializeDarkMode();
        this.currentContext = {};
    }

    initializeElements() {
        this.analyzeBtn = document.getElementById('analyzeBtn');
        this.loadingState = document.getElementById('loadingState');
        this.resultsContainer = document.getElementById('resultsContainer');
        this.summaryContent = document.getElementById('summaryContent');
        this.commentsContainer = document.getElementById('commentsContainer');
        this.risksContainer = document.getElementById('risksContainer');
        this.chatContainer = document.getElementById('chatContainer');
        this.chatInput = document.getElementById('chatInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.themeToggle = document.getElementById('themeToggle');
        this.themeIcon = document.getElementById('themeIcon');
    }

    bindEvents() {
        this.analyzeBtn.addEventListener('click', () => this.analyzePR());
        this.sendBtn.addEventListener('click', () => this.sendChatMessage());
        this.chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.sendChatMessage();
        });
        this.themeToggle.addEventListener('click', () => this.toggleDarkMode());
    }

    async analyzePR() {
        const prTitle = document.getElementById('prTitle').value;
        const prDescription = document.getElementById('prDescription').value;
        const diffInput = document.getElementById('diffInput').value;

        this.showLoading();

        try {
            const response = await fetch('/api/analyze-pr', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    diff: diffInput,
                    metadata: {
                        title: prTitle,
                        description: prDescription,
                        files: ['src/auth_service.py', 'src/user_model.py']
                    }
                })
            });

            const data = await response.json();

            if (data.success) {
                this.displayResults(data);
                this.enableChat();
                this.currentContext = {
                    summary: data.summary,
                    comments: data.comments,
                    risks: data.risks
                };
            } else {
                this.showError(data.error);
            }
        } catch (error) {
            this.showError('Failed to analyze PR: ' + error.message);
        }
    }

    showLoading() {
        this.loadingState.classList.remove('hidden');
        this.resultsContainer.classList.add('hidden');
        this.analyzeBtn.disabled = true;
        this.analyzeBtn.textContent = 'Analyzing...';
    }

    displayResults(data) {
        this.loadingState.classList.add('hidden');
        this.resultsContainer.classList.remove('hidden');
        this.analyzeBtn.disabled = false;
        this.analyzeBtn.innerHTML = '<i class="fas fa-magic mr-2"></i>Analyze with AI';

        // Display summary
        this.summaryContent.textContent = data.summary;

        // Display comments
        this.commentsContainer.innerHTML = '';
        data.comments.forEach(comment => {
            const commentEl = this.createCommentElement(comment);
            this.commentsContainer.appendChild(commentEl);
        });

        // Display risks
        this.risksContainer.innerHTML = '';
        data.risks.forEach(risk => {
            const riskEl = document.createElement('div');
            riskEl.className = 'bg-red-50 border border-red-200 rounded-md p-3 mb-2';
            riskEl.innerHTML = `<span class="text-red-700">• ${risk}</span>`;
            this.risksContainer.appendChild(riskEl);
        });
    }

    createCommentElement(comment) {
        const commentEl = document.createElement('div');
        commentEl.className = 'border border-gray-200 rounded-md p-4 mb-3';
        
        const typeColors = {
            'performance': 'bg-yellow-100 text-yellow-800',
            'security': 'bg-red-100 text-red-800',
            'style': 'bg-blue-100 text-blue-800'
        };

        const typeColor = typeColors[comment.type] || 'bg-gray-100 text-gray-800';

        commentEl.innerHTML = `
            <div class="flex items-center justify-between mb-2">
                <div class="flex items-center gap-2">
                    <span class="px-2 py-1 rounded-full text-xs font-medium ${typeColor}">
                        ${comment.type?.toUpperCase() || 'GENERAL'}
                    </span>
                    <span class="text-sm text-gray-600">${comment.file}:${comment.line}</span>
                </div>
            </div>
            <div class="mb-2">
                <p class="font-medium text-gray-800">${comment.message}</p>
            </div>
            <div class="text-sm text-gray-600 mb-2">
                <strong>Why this matters:</strong> ${comment.explanation}
            </div>
            ${comment.reference ? `
                <div class="text-sm text-blue-600">
                    <strong>Reference:</strong> ${comment.reference}
                </div>
            ` : ''}
        `;

        return commentEl;
    }

    enableChat() {
        this.chatInput.disabled = false;
        this.sendBtn.disabled = false;
        this.chatContainer.innerHTML = `
            <div class="text-gray-600 mb-4">
                <p><strong>💡 AI Assistant is ready!</strong> Ask me about the review feedback.</p>
                <p class="text-sm mt-2">Try: "Why is caching needed?" or "How do I fix the security issue?"</p>
            </div>
        `;
    }

    async sendChatMessage() {
        const message = this.chatInput.value.trim();
        if (!message) return;

        this.addChatMessage('user', message);
        this.chatInput.value = '';
        this.chatInput.disabled = true;
        this.sendBtn.disabled = true;

        // Add typing indicator
        const typingEl = this.addChatMessage('assistant', '💭 Thinking...');

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    context: this.currentContext
                })
            });

            const data = await response.json();

            // Remove typing indicator
            typingEl.remove();

            if (data.success) {
                this.addChatMessage('assistant', data.response, data.references);
            } else {
                this.addChatMessage('assistant', 'Sorry, I encountered an error: ' + data.error);
            }
        } catch (error) {
            typingEl.remove();
            this.addChatMessage('assistant', 'Sorry, I encountered an error: ' + error.message);
        }

        this.chatInput.disabled = false;
        this.sendBtn.disabled = false;
        this.chatInput.focus();
    }

    addChatMessage(sender, content, references = []) {
        const messageEl = document.createElement('div');
        messageEl.className = `mb-4 ${sender === 'user' ? 'text-right' : 'text-left'}`;

        const bubbleClass = sender === 'user' 
            ? 'bg-blue-600 text-white ml-12' 
            : 'bg-white border border-gray-200 mr-12';

        let referencesHtml = '';
        if (references && references.length > 0) {
            referencesHtml = `
                <div class="mt-3 pt-3 border-t border-gray-200">
                    <p class="text-sm font-medium text-gray-700 mb-2">📚 References:</p>
                    ${references.map(ref => `
                        <div class="text-sm text-blue-600 mb-1">
                            <span class="inline-block w-2 h-2 bg-blue-400 rounded-full mr-2"></span>
                            <a href="${ref.url}" target="_blank" class="hover:underline">${ref.title}</a>
                            <span class="text-gray-500 ml-1">(${ref.type.replace('_', ' ')})</span>
                        </div>
                    `).join('')}
                </div>
            `;
        }

        messageEl.innerHTML = `
            <div class="inline-block max-w-full p-3 rounded-lg ${bubbleClass}">
                <div class="whitespace-pre-wrap">${this.formatMessage(content)}</div>
                ${referencesHtml}
            </div>
        `;

        this.chatContainer.appendChild(messageEl);
        this.chatContainer.scrollTop = this.chatContainer.scrollHeight;

        return messageEl;
    }

    formatMessage(content) {
        // Simple markdown-like formatting
        return content
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/`([^`]+)`/g, '<code class="bg-gray-100 px-1 rounded">$1</code>')
            .replace(/```(\w+)?\n([\s\S]*?)```/g, '<pre class="bg-gray-100 p-2 rounded mt-2 mb-2 overflow-x-auto"><code>$2</code></pre>');
    }

    initializeDarkMode() {
        // Check for saved dark mode preference or default to light mode
        const isDarkMode = localStorage.getItem('darkMode') === 'true';
        if (isDarkMode) {
            document.documentElement.classList.add('dark');
            this.themeIcon.className = 'fas fa-sun';
        } else {
            document.documentElement.classList.remove('dark');
            this.themeIcon.className = 'fas fa-moon';
        }
    }

    toggleDarkMode() {
        const isDarkMode = document.documentElement.classList.contains('dark');
        
        if (isDarkMode) {
            // Switch to light mode
            document.documentElement.classList.remove('dark');
            this.themeIcon.className = 'fas fa-moon';
            localStorage.setItem('darkMode', 'false');
        } else {
            // Switch to dark mode
            document.documentElement.classList.add('dark');
            this.themeIcon.className = 'fas fa-sun';
            localStorage.setItem('darkMode', 'true');
        }
        
        // Add a subtle animation effect
        this.themeToggle.style.transform = 'scale(0.9)';
        setTimeout(() => {
            this.themeToggle.style.transform = 'scale(1)';
        }, 150);
    }

    showError(message) {
        this.loadingState.classList.add('hidden');
        this.resultsContainer.classList.add('hidden');
        this.analyzeBtn.disabled = false;
        this.analyzeBtn.innerHTML = '<i class="fas fa-magic mr-2"></i>Analyze with AI';
        
        alert('Error: ' + message);
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new CodeReviewApp();
});

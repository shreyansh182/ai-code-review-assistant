/**
 * Popup JavaScript for AI Code Review Assistant Browser Extension
 */

class ExtensionPopup {
    constructor() {
        this.init();
    }
    
    async init() {
        // Check if we're on a Bitbucket PR page
        await this.checkCurrentPage();
        
        // Bind event listeners
        this.bindEvents();
        
        // Load saved settings
        await this.loadSettings();
    }
    
    async checkCurrentPage() {
        try {
            const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
            const isBitbucketPR = tab.url.includes('bitbucket.org') && 
                                 tab.url.includes('/pull-requests/');
            
            const statusDiv = document.getElementById('status');
            const statusText = document.getElementById('status-text');
            const analyzeBtn = document.getElementById('analyze-btn');
            const toggleBtn = document.getElementById('toggle-panel-btn');
            
            if (isBitbucketPR) {
                statusDiv.className = 'status active';
                statusText.textContent = '✅ Ready to analyze PR';
                analyzeBtn.disabled = false;
                toggleBtn.disabled = false;
            } else {
                statusDiv.className = 'status inactive';
                statusText.textContent = '❌ Not on a Bitbucket PR page';
                analyzeBtn.disabled = true;
                toggleBtn.disabled = true;
            }
        } catch (error) {
            console.error('Failed to check current page:', error);
        }
    }
    
    bindEvents() {
        // Analyze button
        document.getElementById('analyze-btn').addEventListener('click', () => {
            this.analyzeCurrentPR();
        });
        
        // Toggle panel button
        document.getElementById('toggle-panel-btn').addEventListener('click', () => {
            this.toggleAIPanel();
        });
        
        // Open demo button
        document.getElementById('open-demo-btn').addEventListener('click', () => {
            this.openDemoPage();
        });
        
        // Settings toggles
        document.getElementById('auto-analyze-toggle').addEventListener('click', () => {
            this.toggleSetting('autoAnalyze');
        });
        
        document.getElementById('notifications-toggle').addEventListener('click', () => {
            this.toggleSetting('notifications');
        });
        
        document.getElementById('dark-mode-toggle').addEventListener('click', () => {
            this.toggleSetting('darkMode');
        });
    }
    
    async analyzeCurrentPR() {
        try {
            const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
            
            // Send message to content script to analyze PR
            await chrome.tabs.sendMessage(tab.id, {
                action: 'analyzePR'
            });
            
            // Show feedback
            const analyzeBtn = document.getElementById('analyze-btn');
            const originalText = analyzeBtn.textContent;
            analyzeBtn.textContent = '🔄 Analyzing...';
            analyzeBtn.disabled = true;
            
            setTimeout(() => {
                analyzeBtn.textContent = originalText;
                analyzeBtn.disabled = false;
            }, 3000);
            
            // Close popup after initiating analysis
            window.close();
            
        } catch (error) {
            console.error('Failed to analyze PR:', error);
            alert('Failed to analyze PR. Make sure you\'re on a Bitbucket PR page.');
        }
    }
    
    async toggleAIPanel() {
        try {
            const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
            
            // Send message to content script to toggle panel
            await chrome.tabs.sendMessage(tab.id, {
                action: 'togglePanel'
            });
            
            window.close();
            
        } catch (error) {
            console.error('Failed to toggle panel:', error);
        }
    }
    
    openDemoPage() {
        chrome.tabs.create({
            url: 'http://localhost:8080'
        });
        window.close();
    }
    
    async loadSettings() {
        try {
            const settings = await chrome.storage.sync.get([
                'autoAnalyze',
                'notifications', 
                'darkMode'
            ]);
            
            // Update toggle states
            this.updateToggle('auto-analyze-toggle', settings.autoAnalyze !== false);
            this.updateToggle('notifications-toggle', settings.notifications !== false);
            this.updateToggle('dark-mode-toggle', settings.darkMode === true);
            
        } catch (error) {
            console.error('Failed to load settings:', error);
        }
    }
    
    async toggleSetting(settingName) {
        try {
            const settings = await chrome.storage.sync.get([settingName]);
            const currentValue = settings[settingName];
            const newValue = !currentValue;
            
            await chrome.storage.sync.set({
                [settingName]: newValue
            });
            
            // Update UI
            const toggleId = settingName.replace(/([A-Z])/g, '-$1').toLowerCase() + '-toggle';
            this.updateToggle(toggleId, newValue);
            
            // Send message to content script about setting change
            const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
            if (tab.url.includes('bitbucket.org')) {
                chrome.tabs.sendMessage(tab.id, {
                    action: 'settingChanged',
                    setting: settingName,
                    value: newValue
                }).catch(() => {
                    // Ignore errors if content script not loaded
                });
            }
            
        } catch (error) {
            console.error('Failed to toggle setting:', error);
        }
    }
    
    updateToggle(toggleId, isActive) {
        const toggle = document.getElementById(toggleId);
        if (toggle) {
            if (isActive) {
                toggle.classList.add('active');
            } else {
                toggle.classList.remove('active');
            }
        }
    }
}

// Initialize popup when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ExtensionPopup();
});

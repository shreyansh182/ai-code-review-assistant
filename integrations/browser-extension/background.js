/**
 * Background Script for AI Code Review Assistant Browser Extension
 */

// Extension installation/update handler
chrome.runtime.onInstalled.addListener((details) => {
    console.log('AI Code Review Assistant installed/updated');
    
    // Set default settings
    chrome.storage.sync.set({
        autoAnalyze: false,
        notifications: true,
        darkMode: false,
        aiServiceUrl: 'http://localhost:8080'
    });
});

// Handle messages from content scripts and popup
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    switch (message.action) {
        case 'showNotification':
            showNotification(message.title, message.message);
            break;
            
        case 'openOptionsPage':
            chrome.runtime.openOptionsPage();
            break;
            
        case 'getSettings':
            getSettings().then(sendResponse);
            return true; // Keep message channel open for async response
            
        default:
            console.log('Unknown message action:', message.action);
    }
});

// Show notification to user
function showNotification(title, message) {
    chrome.notifications.create({
        type: 'basic',
        title: title,
        message: message
    });
}

// Get all extension settings
async function getSettings() {
    try {
        const settings = await chrome.storage.sync.get([
            'autoAnalyze',
            'notifications',
            'darkMode',
            'aiServiceUrl'
        ]);
        
        return {
            autoAnalyze: settings.autoAnalyze !== false,
            notifications: settings.notifications !== false,
            darkMode: settings.darkMode === true,
            aiServiceUrl: settings.aiServiceUrl || 'http://localhost:8080'
        };
    } catch (error) {
        console.error('Failed to get settings:', error);
        return {
            autoAnalyze: false,
            notifications: true,
            darkMode: false,
            aiServiceUrl: 'http://localhost:8080'
        };
    }
}

// Handle tab updates to check for Bitbucket PR pages
chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
    if (changeInfo.status === 'complete' && tab.url) {
        const isBitbucketPR = tab.url.includes('bitbucket.org') && 
                             tab.url.includes('/pull-requests/');
        
        if (isBitbucketPR) {
            // Inject content script if not already injected
            try {
                await chrome.scripting.executeScript({
                    target: { tabId: tabId },
                    files: ['content-script.js']
                });
                
                // Check if auto-analyze is enabled
                const settings = await getSettings();
                if (settings.autoAnalyze) {
                    // Send message to auto-analyze after a short delay
                    setTimeout(() => {
                        chrome.tabs.sendMessage(tabId, {
                            action: 'autoAnalyze'
                        }).catch(() => {
                            // Ignore errors if content script not ready
                        });
                    }, 2000);
                }
                
            } catch (error) {
                // Content script might already be injected
                console.log('Content script injection skipped:', error.message);
            }
        }
    }
});

// Context menu for quick actions
chrome.contextMenus.create({
    id: 'analyze-pr',
    title: '🤖 Analyze with AI',
    contexts: ['page'],
    documentUrlPatterns: [
        'https://bitbucket.org/*/pull-requests/*',
        'https://*.bitbucket.org/*/pull-requests/*'
    ]
});

chrome.contextMenus.onClicked.addListener((info, tab) => {
    if (info.menuItemId === 'analyze-pr') {
        chrome.tabs.sendMessage(tab.id, {
            action: 'analyzePR'
        }).catch((error) => {
            console.error('Failed to send analyze message:', error);
        });
    }
});

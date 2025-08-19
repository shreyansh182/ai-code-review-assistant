# AI Code Review Assistant - Browser Extension

## Quick Test Setup (5 minutes)

### Step 1: Start Your Flask App
```bash
cd /Users/skashaud/Hackathon_POC
python3 app.py
```
Make sure it's running on `http://localhost:8080`

### Step 2: Load Extension in Chrome
1. Open Chrome and go to `chrome://extensions/`
2. Enable "Developer mode" (toggle in top right)
3. Click "Load unpacked"
4. Select the folder: `/Users/skashaud/Hackathon_POC/integrations/browser-extension/`
5. The extension should appear with a robot icon

### Step 3: Test on Bitbucket
1. Go to any Bitbucket repository
2. Open any Pull Request (or create a test one)
3. You should see:
   - 🤖 "Analyze with AI" button in the PR toolbar
   - AI Review panel floating on the right side
4. Click the extension icon in Chrome toolbar to see the popup

### Step 4: Test the Analysis
1. Click "🤖 Analyze with AI" button
2. The panel should show "AI is analyzing your code..."
3. After a few seconds, you'll see:
   - Summary of the PR
   - AI-generated comments and suggestions
   - Risk assessment
   - Interactive chat interface

### Step 5: Test the Chat
1. After analysis completes, try asking questions like:
   - "Why is caching needed?"
   - "How do I fix the security issue?"
   - "Explain the performance problem"

## Features

### ✅ What Works Now
- **Auto-detection** of Bitbucket PR pages
- **Floating AI panel** with modern UI
- **One-click analysis** using your Flask backend
- **Interactive chat** with AI explanations
- **Settings panel** with toggles
- **Dark mode support**
- **Responsive design** for different screen sizes

### 🔧 Extension Controls
- **Extension popup**: Click the robot icon in Chrome toolbar
- **Right-click menu**: Right-click on PR page → "🤖 Analyze with AI"
- **Panel toggle**: Use popup or keyboard shortcut
- **Settings**: Auto-analyze, notifications, dark mode

## Troubleshooting

### Extension Not Loading
- Make sure you're in Developer mode
- Check for errors in `chrome://extensions/`
- Reload the extension after making changes

### Analysis Not Working
- Ensure Flask app is running on `localhost:8080`
- Check browser console for CORS errors
- Verify you're on a Bitbucket PR page

### Panel Not Appearing
- Try refreshing the Bitbucket page
- Click the extension icon and use "Toggle AI Panel"
- Check if panel is hidden behind other elements

## Development

### File Structure
```
browser-extension/
├── manifest.json          # Extension configuration
├── content-script.js      # Injected into Bitbucket pages
├── popup.html            # Extension popup interface
├── popup.js              # Popup functionality
├── background.js         # Background service worker
├── styles.css            # Extension styling
└── README.md            # This file
```

### Making Changes
1. Edit the files
2. Go to `chrome://extensions/`
3. Click the refresh icon on your extension
4. Reload the Bitbucket page to test

### Adding Icons
Place icon files in an `icons/` folder:
- `icon16.png` (16x16)
- `icon32.png` (32x32) 
- `icon48.png` (48x48)
- `icon128.png` (128x128)

## Next Steps

### Immediate Improvements
- [ ] Add proper error handling for network failures
- [ ] Implement caching for repeated analyses
- [ ] Add keyboard shortcuts for common actions
- [ ] Improve mobile responsiveness

### Advanced Features
- [ ] Integrate with Bitbucket API for better diff parsing
- [ ] Add user authentication for personalized reviews
- [ ] Implement review history and analytics
- [ ] Add team-specific coding standards

### Production Deployment
- [ ] Package for Chrome Web Store
- [ ] Add Firefox support
- [ ] Implement proper API authentication
- [ ] Add usage analytics and error reporting

## Demo Script

### For Hackathon Presentation
1. **Show the problem**: Open a complex PR in Bitbucket
2. **Install extension**: Quick 30-second installation demo
3. **Analyze PR**: Click button, show real-time analysis
4. **Highlight insights**: Point out security issues, performance tips
5. **Interactive demo**: Ask AI questions about the code
6. **Show settings**: Toggle features, dark mode
7. **Emphasize value**: "Zero workflow disruption, immediate insights"

### Key Talking Points
- "Works with existing Bitbucket - no infrastructure changes"
- "AI explains WHY, not just WHAT - educational, not just critical"
- "Interactive chat lets developers learn from the AI"
- "Respects developer workflow - appears when needed"
- "Ready for production with enterprise features planned"

## Technical Notes

### CORS Handling
The extension handles CORS by running the Flask app locally. For production:
- Deploy Flask app with proper CORS headers
- Use HTTPS for security
- Implement proper authentication

### Performance
- Analysis typically takes 2-5 seconds
- Uses mock data when OpenAI API unavailable
- Caches results to avoid repeated analysis
- Minimal impact on Bitbucket page performance

### Security
- No sensitive data stored in extension
- All API calls go through your controlled Flask backend
- User settings stored locally in Chrome storage
- No external tracking or analytics

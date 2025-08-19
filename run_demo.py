#!/usr/bin/env python3
"""
Simple demo runner for the AI Code Review Assistant
This version works without external dependencies for basic demo
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import urllib.parse
import os
import sys

class DemoHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory="/Users/skashaud/Hackathon_POC", **kwargs)
    
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            # Serve a simplified demo page
            demo_html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Code Review Assistant - Demo</title>
    <link href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css" rel="stylesheet">
</head>
<body class="bg-gray-50 min-h-screen">
    <div class="container mx-auto px-4 py-8">
        <div class="text-center mb-8">
            <h1 class="text-4xl font-bold text-gray-800 mb-2">🚀 AI Code Review Assistant</h1>
            <p class="text-gray-600">Context-aware code review with interactive explanations</p>
        </div>

        <div class="bg-white rounded-lg shadow-lg p-6 mb-8">
            <h2 class="text-2xl font-semibold mb-4">📊 Demo Results</h2>
            
            <div class="mb-6">
                <h3 class="text-lg font-semibold text-gray-800 mb-2">📋 Summary</h3>
                <div class="bg-blue-50 p-4 rounded-md text-gray-700">
                    This PR modifies authentication service with potential performance improvements needed. 
                    The changes introduce new token validation logic that may benefit from caching to reduce database load.
                </div>
            </div>

            <div class="mb-6">
                <h3 class="text-lg font-semibold text-gray-800 mb-2">💬 Review Comments</h3>
                
                <div class="border border-gray-200 rounded-md p-4 mb-3">
                    <div class="flex items-center gap-2 mb-2">
                        <span class="px-2 py-1 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">PERFORMANCE</span>
                        <span class="text-sm text-gray-600">auth_service.py:45</span>
                    </div>
                    <p class="font-medium text-gray-800 mb-2">Token validation queries the database on every request. Consider implementing caching to improve performance.</p>
                    <p class="text-sm text-gray-600 mb-2"><strong>Why this matters:</strong> Database queries for token validation can become a bottleneck under high load. A Redis cache with 15-minute TTL would reduce DB calls by ~80%.</p>
                    <p class="text-sm text-blue-600"><strong>Reference:</strong> Similar optimization was implemented in PR-243 for user session validation.</p>
                </div>

                <div class="border border-gray-200 rounded-md p-4 mb-3">
                    <div class="flex items-center gap-2 mb-2">
                        <span class="px-2 py-1 rounded-full text-xs font-medium bg-red-100 text-red-800">SECURITY</span>
                        <span class="text-sm text-gray-600">auth_service.py:78</span>
                    </div>
                    <p class="font-medium text-gray-800 mb-2">Password comparison should use constant-time comparison to prevent timing attacks.</p>
                    <p class="text-sm text-gray-600 mb-2"><strong>Why this matters:</strong> Using == for password comparison can leak information through timing differences. Use hmac.compare_digest() instead.</p>
                    <p class="text-sm text-blue-600"><strong>Reference:</strong> Security best practices documented in Confluence: SEC-001</p>
                </div>

                <div class="border border-gray-200 rounded-md p-4 mb-3">
                    <div class="flex items-center gap-2 mb-2">
                        <span class="px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">STYLE</span>
                        <span class="text-sm text-gray-600">user_model.py:23</span>
                    </div>
                    <p class="font-medium text-gray-800 mb-2">Consider using dataclasses for better code maintainability.</p>
                    <p class="text-sm text-gray-600 mb-2"><strong>Why this matters:</strong> Dataclasses reduce boilerplate and provide automatic __init__, __repr__, and __eq__ methods.</p>
                    <p class="text-sm text-blue-600"><strong>Reference:</strong> Internal Python style guide recommends dataclasses for data containers.</p>
                </div>
            </div>

            <div class="mb-6">
                <h3 class="text-lg font-semibold text-gray-800 mb-2">⚠️ Risk Assessment</h3>
                <div class="bg-red-50 border border-red-200 rounded-md p-3 mb-2">
                    <span class="text-red-700">• Performance impact under high load due to uncached database queries</span>
                </div>
                <div class="bg-red-50 border border-red-200 rounded-md p-3 mb-2">
                    <span class="text-red-700">• Potential security vulnerability in password comparison</span>
                </div>
                <div class="bg-red-50 border border-red-200 rounded-md p-3 mb-2">
                    <span class="text-red-700">• Code maintainability could be improved with modern Python patterns</span>
                </div>
            </div>
        </div>

        <div class="bg-white rounded-lg shadow-lg p-6 mb-8">
            <h2 class="text-2xl font-semibold mb-4">💬 Interactive Chat Demo</h2>
            
            <div class="bg-gray-50 border rounded-md p-4 mb-4">
                <div class="mb-4">
                    <div class="text-right mb-2">
                        <span class="inline-block bg-blue-600 text-white px-3 py-2 rounded-lg">Why is caching needed for performance?</span>
                    </div>
                    <div class="text-left">
                        <div class="inline-block bg-white border border-gray-200 px-3 py-2 rounded-lg max-w-4xl">
                            <p class="mb-2">Token validation currently queries the database on every request, which can become a bottleneck under high load.</p>
                            <p class="mb-2"><strong>Performance Impact:</strong> Database queries add 50-100ms latency per request</p>
                            <p class="mb-2"><strong>Recommended Solution:</strong> Implement Redis caching with a 15-minute TTL. This approach was successfully used in PR-243 for session validation, reducing DB queries by 80%.</p>
                            <div class="mt-3 pt-3 border-t border-gray-200">
                                <p class="text-sm font-medium text-gray-700 mb-2">📚 References:</p>
                                <div class="text-sm text-blue-600">
                                    <span class="inline-block w-2 h-2 bg-blue-400 rounded-full mr-2"></span>
                                    <a href="#" class="hover:underline">Optimize user session validation with Redis cache</a>
                                    <span class="text-gray-500 ml-1">(past pr)</span>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
            <h3 class="text-lg font-semibold text-yellow-800 mb-2">🎯 Key Features Demonstrated</h3>
            <div class="text-yellow-700 space-y-2">
                <p><strong>✅ Context-Aware Analysis:</strong> Links to Jira issues and Confluence docs</p>
                <p><strong>✅ Explanatory Feedback:</strong> Not just "what" but "why" issues matter</p>
                <p><strong>✅ Interactive Chat:</strong> Ask questions and get detailed explanations</p>
                <p><strong>✅ Past PR References:</strong> Learn from similar implementations</p>
                <p><strong>✅ Risk Assessment:</strong> Plain English summary of potential issues</p>
            </div>
        </div>
    </div>
</body>
</html>
            """
            
            self.wfile.write(demo_html.encode())
        else:
            super().do_GET()

if __name__ == '__main__':
    port = 8000
    server = HTTPServer(('localhost', port), DemoHandler)
    print(f"🚀 AI Code Review Assistant Demo running at http://localhost:{port}")
    print("📊 Demo shows:")
    print("  • Context-aware code review comments")
    print("  • Performance, security, and style analysis")
    print("  • Interactive chat with explanations")
    print("  • References to Jira issues and past PRs")
    print("\nPress Ctrl+C to stop the server")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Demo stopped")
        server.shutdown()

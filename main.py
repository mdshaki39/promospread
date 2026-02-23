#!/usr/bin/env python3
"""
PromoSpread — Automated Promotion Tool
Run this file to start the server.
Open http://127.0.0.1:5000 in your browser.
"""

import os
import sys
import webbrowser
import time
from threading import Timer

def main():
    # Ensure all directories exist
    dirs = [
        'database',
        'static/css',
        'static/js', 
        'static/generated_images',
        'templates',
        'engines'
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
    
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║       🚀  PromoSpread — Automated Promotion Tool  🚀     ║
    ║                                                          ║
    ╠══════════════════════════════════════════════════════════╣
    ║                                                          ║
    ║   Server starting...                                     ║
    ║                                                          ║
    ║   Dashboard URL:  http://127.0.0.1:5000                  ║
    ║                                                          ║
    ║   Pages:                                                 ║
    ║     • Dashboard:    http://127.0.0.1:5000/               ║
    ║     • Add Link:     http://127.0.0.1:5000/add-link       ║
    ║     • Live Feed:    http://127.0.0.1:5000/live           ║
    ║     • History:      http://127.0.0.1:5000/history        ║
    ║                                                          ║
    ║   API Endpoints:                                         ║
    ║     • GET  /api/stats          — Dashboard stats         ║
    ║     • GET  /api/links          — All links               ║
    ║     • POST /api/add-link       — Add new link            ║
    ║     • POST /api/start          — Start scheduler         ║
    ║     • POST /api/stop           — Stop scheduler          ║
    ║     • GET  /api/scheduler-status                         ║
    ║     • GET  /api/recent-posts                             ║
    ║     • GET  /api/activity-log                             ║
    ║     • GET  /api/history/<date>                           ║
    ║                                                          ║
    ║   Press Ctrl+C to stop the server                        ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # Auto-open browser
    def open_browser():
        webbrowser.open('http://127.0.0.1:5000')
    
    Timer(2.0, open_browser).start()
    
    # Import and run
    from server import app, socketio
    
    socketio.run(
        app, 
        host='127.0.0.1', 
        port=5000, 
        debug=False,
        allow_unsafe_werkzeug=True
    )

if __name__ == "__main__":
    main()
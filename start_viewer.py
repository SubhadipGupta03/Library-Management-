"""
Simple HTTP server to view UML diagrams
Run this to start a local web server
"""

import http.server
import socketserver
import webbrowser
import os

PORT = 8000

os.chdir('output')

Handler = http.server.SimpleHTTPRequestHandler
Handler.extensions_map.update({
    '.puml': 'text/plain',
    '.json': 'application/json'
})

with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"🌐 Server running at http://localhost:{PORT}/")
    print(f"📊 View diagrams at: http://localhost:{PORT}/view_diagrams.html")
    print("\n✨ Opening in browser...")
    print("\nPress Ctrl+C to stop the server")
    
    # Open browser
    webbrowser.open(f"http://localhost:{PORT}/view_diagrams.html")
    
    # Start server
    httpd.serve_forever()

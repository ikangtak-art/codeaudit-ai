#!/usr/bin/env python3
import http.server
import socketserver
import json
import os
from urllib.parse import parse_qs, urlparse

PORT = int(os.getenv("PORT", 8000))

class AuditHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.path = '/static/index.html'
            return super().do_GET()
        elif self.path.startswith('/static/'):
            return super().do_GET()
        elif self.path == '/api/stats':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({
                "total_audits": 5,
                "total_vulns": 12,
                "avg_risk": 65.4
            }).encode())
        elif self.path == '/api/audits':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            audits = [
                {"id": 1, "filename": "app.py", "language": "Python", "risk_score": 78, "vulns_found": 4, "status": "completed", "created_at": "2026-05-22 10:30:00"},
                {"id": 2, "filename": "server.js", "language": "JavaScript", "risk_score": 65, "vulns_found": 3, "status": "completed", "created_at": "2026-05-22 11:15:00"},
                {"id": 3, "filename": "main.go", "language": "Go", "risk_score": 45, "vulns_found": 2, "status": "completed", "created_at": "2026-05-22 12:00:00"},
                {"id": 4, "filename": "api.rb", "language": "Ruby", "risk_score": 82, "vulns_found": 5, "status": "completed", "created_at": "2026-05-22 13:45:00"},
                {"id": 5, "filename": "config.yaml", "language": "YAML", "risk_score": 35, "vulns_found": 1, "status": "completed", "created_at": "2026-05-22 14:20:00"},
            ]
            self.wfile.write(json.dumps(audits).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == '/api/audit':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            result = {
                "audits": [{
                    "id": 6,
                    "filename": "uploaded_file.py",
                    "language": "Python",
                    "risk_score": 72,
                    "vulns_found": 3,
                    "result": {
                        "vulnerabilities": [
                            {"type": "Hardcoded Secrets", "severity": "Critical", "line": 3, "description": "API key found in source code", "fix": "Use environment variables instead"},
                            {"type": "SQL Injection", "severity": "High", "line": 15, "description": "Unsanitized input in query", "fix": "Use parameterized queries"},
                            {"type": "XSS", "severity": "Medium", "line": 28, "description": "User input rendered without escaping", "fix": "Enable template auto-escaping"},
                        ],
                        "risk_score": 72,
                        "summary": "Found 3 potential issues. Critical issues require immediate attention.",
                        "refactoring": ["Extract database logic", "Add input validation", "Implement rate limiting"]
                    }
                }]
            }
            self.wfile.write(json.dumps(result).encode())
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    with socketserver.TCPServer(("", PORT), AuditHandler) as httpd:
        print(f"CodeAudit AI running on http://localhost:{PORT}")
        httpd.serve_forever()

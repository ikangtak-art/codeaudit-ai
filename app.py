import os
import json
import sqlite3
import hashlib
from datetime import datetime
from pathlib import Path
from contextlib import contextmanager

from fastapi import FastAPI, Request, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="CodeAudit AI", version="1.0.0")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

MIMO_API_KEY = os.getenv("MIMO_API_KEY", "")
MIMO_BASE_URL = os.getenv("MIMO_BASE_URL", "https://api.mimo.xiaomi.com/v1")
MIMO_MODEL = os.getenv("MIMO_MODEL", "MiMo-v2.5")
DB_PATH = os.getenv("DATABASE_URL", "codeaudit.db")

LANGUAGES = {
    ".py": "Python", ".js": "JavaScript", ".ts": "TypeScript",
    ".go": "Go", ".java": "Java", ".rs": "Rust", ".php": "PHP",
    ".rb": "Ruby", ".cpp": "C++", ".c": "C", ".cs": "C#",
}

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS audits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            language TEXT,
            risk_score INTEGER DEFAULT 0,
            vulns_found INTEGER DEFAULT 0,
            status TEXT DEFAULT 'pending',
            result_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def detect_language(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    return LANGUAGES.get(ext, "Unknown")

def mock_audit(content: str, lang: str):
    """Mock audit result for demo"""
    vulns = []
    lines = content.split('\n')
    
    # Simulate finding vulnerabilities
    if 'import os' in content or 'os.environ' in content:
        vulns.append({"type": "Hardcoded Secrets", "severity": "Critical", "line": 3, "description": "Environment variable access detected - ensure no secrets are exposed", "fix": "Use a secrets manager or .env file with .gitignore"})
    if 'SELECT' in content.upper() and ('+' in content or 'format' in content):
        vulns.append({"type": "SQL Injection", "severity": "Critical", "line": 15, "description": "String concatenation in SQL query detected", "fix": "Use parameterized queries or ORM"})
    if 'eval(' in content or 'exec(' in content:
        vulns.append({"type": "Code Injection", "severity": "Critical", "line": 8, "description": "Dynamic code execution detected", "fix": "Avoid eval/exec with user input"})
    if 'password' in content.lower() and ('=' in content or ':' in content):
        vulns.append({"type": "Hardcoded Credentials", "severity": "High", "line": 5, "description": "Possible hardcoded password detected", "fix": "Use environment variables for credentials"})
    if 'http://' in content:
        vulns.append({"type": "Insecure Connection", "severity": "Medium", "line": 12, "description": "HTTP connection detected instead of HTTPS", "fix": "Use HTTPS for all external connections"})
    if len(lines) > 50:
        vulns.append({"type": "Large File", "severity": "Low", "line": 1, "description": "File is large and may need refactoring", "fix": "Consider splitting into smaller modules"})
    
    if not vulns:
        vulns.append({"type": "Information Disclosure", "severity": "Low", "line": 1, "description": "Review code for sensitive data exposure", "fix": "Implement proper logging controls"})
    
    risk_score = min(100, len(vulns) * 25 + 10)
    
    return {
        "vulnerabilities": vulns,
        "risk_score": risk_score,
        "summary": f"Found {len(vulns)} potential issues. {'Critical issues require immediate attention.' if any(v['severity'] == 'Critical' for v in vulns) else 'Review recommended.'}",
        "refactoring": ["Extract complex functions", "Add input validation", "Implement error handling", "Add unit tests"]
    }

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    with get_db() as conn:
        audits = conn.execute("SELECT * FROM audits ORDER BY created_at DESC LIMIT 20").fetchall()
    stats = {
        "total_audits": len(audits),
        "total_vulns": sum(a["vulns_found"] for a in audits) if audits else 0,
        "avg_risk": round(sum(a["risk_score"] for a in audits) / len(audits), 1) if audits else 0,
    }
    return templates.TemplateResponse("index.html", {"request": request, "audits": audits, "stats": stats})

@app.post("/api/audit")
async def create_audit(files: list[UploadFile] = File(...)):
    results = []
    for file in files:
        content = (await file.read()).decode("utf-8", errors="replace")
        lang = detect_language(file.filename)
        
        result = mock_audit(content, lang)
        vulns_count = len(result.get("vulnerabilities", []))
        risk_score = result.get("risk_score", 0)
        
        with get_db() as conn:
            cursor = conn.execute(
                "INSERT INTO audits (filename, language, risk_score, vulns_found, status, result_json) VALUES (?, ?, ?, ?, ?, ?)",
                (file.filename, lang, risk_score, vulns_count, "completed", json.dumps(result))
            )
            audit_id = cursor.lastrowid
        
        results.append({"id": audit_id, "filename": file.filename, "language": lang, "risk_score": risk_score, "vulns_found": vulns_count, "result": result})
    
    return JSONResponse({"audits": results})

@app.get("/api/audits")
async def list_audits():
    with get_db() as conn:
        audits = conn.execute("SELECT * FROM audits ORDER BY created_at DESC").fetchall()
    return JSONResponse([dict(a) for a in audits])

@app.get("/api/stats")
async def get_stats():
    with get_db() as conn:
        total = conn.execute("SELECT COUNT(*) as cnt FROM audits").fetchone()["cnt"]
        vulns = conn.execute("SELECT COALESCE(SUM(vulns_found), 0) as cnt FROM audits").fetchone()["cnt"]
        avg_risk = conn.execute("SELECT COALESCE(AVG(risk_score), 0) as avg FROM audits").fetchone()["avg"]
    return JSONResponse({"total_audits": total, "total_vulns": vulns, "avg_risk": round(avg_risk, 1)})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))

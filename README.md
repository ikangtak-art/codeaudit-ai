# 🔍 CodeAudit AI

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB.svg)](https://python.org)
[![MiMo v2.5](https://img.shields.io/badge/MiMo-v2.5-orange.svg)](https://mimo.xiaomi.com)

> **AI-powered codebase security auditor with vulnerability detection and refactoring suggestions — built on Xiaomi MiMo v2.5.**

Upload your source code or connect a repository. CodeAudit AI performs deep security analysis, detects vulnerabilities, suggests refactoring, and generates comprehensive audit reports — all powered by MiMo's reasoning engine.

**[Live Demo](https://codeaudit-demo.trycloudflare.com)** · **[Report Bug](../../issues)** · **[Request Feature](../../issues)**

---

## 📸 Screenshots

| Dashboard | Audit Results | Vulnerability Details | Report Export |
|-----------|--------------|----------------------|---------------|
| ![Dashboard](docs/screenshots/dashboard.png) | ![Audit](docs/screenshots/audit.png) | ![Vuln](docs/screenshots/vuln.png) | ![Report](docs/screenshots/report.png) |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      CodeAudit AI                                │
│                (Python FastAPI + Jinja2 + HTMX)                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐       │
│  │   Upload     │    │   Parsers    │    │   MiMo API   │       │
│  │   Source     │───►│  Multi-Lang  │───►│   Analysis   │       │
│  └──────────────┘    └──────┬───────┘    └──────┬───────┘       │
│                              │                    │               │
│                              ▼                    ▼               │
│                     ┌──────────────┐    ┌──────────────┐        │
│                     │  AST Parser  │    │  Vulnerability│        │
│                     │  (Language   │    │  Database     │        │
│                     │  Detection)  │    │  (CVE/CWE)   │        │
│                     └──────┬───────┘    └──────┬───────┘        │
│                            │                    │                 │
│                            └────────┬───────────┘                │
│                                     ▼                            │
│                            ┌──────────────┐                     │
│                            │   SQLite     │                     │
│                            │  (History)   │                     │
│                            └──────────────┘                     │
└─────────────────────────────────────────────────────────────────┘
```

### Analysis Pipeline

1. **Upload** — Drag & drop files or paste code directly
2. **Parse** — Auto-detect language, extract functions, imports, dependencies
3. **AI Audit** — MiMo scans for SQL injection, XSS, hardcoded secrets, insecure patterns
4. **Score** — Assign risk score (0-100) with severity breakdown
5. **Remediate** — Generate fix suggestions with code examples

---

## ✨ Features

- 🔍 **Multi-Language Support** — Python, JavaScript, Go, Java, Rust, PHP
- 🛡️ **Vulnerability Detection** — SQL injection, XSS, CSRF, hardcoded secrets, insecure deserialization
- 📦 **Dependency Audit** — Check for known CVEs in package dependencies
- 🔧 **Refactoring Suggestions** — AI-powered code improvement recommendations
- 📊 **Risk Scoring** — 0-100 risk score with severity breakdown
- 📋 **Audit Reports** — Exportable PDF/JSON audit reports
- 🔗 **REST API** — CI/CD integration for automated security gates
- 📈 **Audit History** — Track security improvements over time
- 🐳 **Docker Ready** — Single command deployment

---

## 🔥 Token Economics

| Audit Type | Code Size | Tokens/Audit | Audits/Day | Daily Tokens |
|-----------|-----------|-------------|-----------|--------------|
| Single File | ~500 LOC | 5K–8K | 100–200 | ~1.2M |
| Small Project | ~5K LOC | 15K–25K | 30–50 | ~1M |
| Medium Project | ~20K LOC | 40K–60K | 10–20 | ~1M |
| Large Monorepo | ~100K LOC | 80K–150K | 3–5 | ~600K |
| CI/CD per PR | ~2K LOC diff | 10K–20K | 100+ | ~2M |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- MiMo API key ([get one here](https://mimo.xiaomi.com))

### Build & Run

```bash
git clone https://github.com/YOUR_USERNAME/codeaudit-ai.git
cd codeaudit-ai
pip install -r requirements.txt
cp .env.example .env
# Edit .env — set MIMO_API_KEY

python app.py
```

Open [http://localhost:8000](http://localhost:8000)

### Docker

```bash
docker build -t codeaudit-ai .
docker run -p 8000:8000 -e MIMO_API_KEY=your-key codeaudit-ai
```

### Run Tests

```bash
pytest tests/
```

---

## 📖 API Documentation

### Start Audit

```bash
curl -X POST http://localhost:8000/api/audit \
  -H "Content-Type: application/json" \
  -d '{
    "files": [{"name": "app.py", "content": "import os\nprint(os.environ)"}],
    "language": "python",
    "audit_type": "full"
  }'
```

### List Audits

```bash
curl http://localhost:8000/api/audits
```

### Get Report

```bash
curl http://localhost:8000/api/audits/1/report
```

---

## ⚙️ Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `MIMO_API_KEY` | MiMo API key | — (required) |
| `MIMO_BASE_URL` | MiMo API endpoint | `https://api.mimo.xiaomi.com/v1` |
| `MIMO_MODEL` | Model identifier | `MiMo-v2.5` |
| `PORT` | Server port | `8000` |
| `DATABASE_URL` | SQLite database path | `codeaudit.db` |

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

MIT — see [LICENSE](LICENSE)

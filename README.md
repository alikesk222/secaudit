# secaudit

> Free website security scanner — grades any domain A+ to F across SSL/TLS, HTTP security headers, DNS, open ports, and reputation/malware blocklists. FastAPI backend + Next.js dashboard, downloadable PDF report.

[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Next.js](https://img.shields.io/badge/Next.js-15-black?style=flat-square&logo=nextdotjs)](https://nextjs.org)

Point it at any domain and get an instant security report — no signup, no agent to install.

---

## What it checks

| Check | Weight | What it looks at |
|---|---|---|
| **SSL/TLS Certificate** | 25% | Certificate validity, expiry, TLS protocol version |
| **HTTP Security Headers** | 30% | HSTS, CSP, X-Frame-Options, and other hardening headers |
| **DNS Configuration** | 20% | SPF/DMARC records, DNS hygiene |
| **Open Ports** | 15% | Common port exposure beyond 80/443 |
| **Reputation & Malware** | 10% | Google Safe Browsing blocklist status |

Results are combined into a weighted 0-100 score and an A+ to F letter grade.

---

## Architecture

```
secaudit/
├── api/          FastAPI backend — runs checks, scores results, generates PDF reports
│   └── checks/   One module per check category (ssl, headers, dns, ports, reputation)
└── frontend/     Next.js 15 + Tailwind dashboard — submit a scan, watch it run, view results
```

Scans run as background tasks and are polled from the frontend until complete.

---

## Running locally

### API

```bash
cd api
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The dashboard runs on `http://localhost:3001` and talks to the API on `http://localhost:8000`.

---

## API

```bash
# Start a scan
curl -X POST http://localhost:8000/api/scan -H "Content-Type: application/json" \
  -d '{"url": "example.com"}'
# -> {"scan_id": "a1b2c3d4"}

# Poll for results
curl http://localhost:8000/api/scan/a1b2c3d4

# Download PDF report
curl http://localhost:8000/api/scan/a1b2c3d4/pdf -o report.pdf
```

---

## License

MIT — See [LICENSE](LICENSE)

---

> Built by [Ali Kesik](https://github.com/alikesk222)

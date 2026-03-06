import uuid
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from contextlib import asynccontextmanager

from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.responses import Response, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from models import ScanRequest, ScanResult, ScanStatus
from checks.ssl_check import check_ssl
from checks.headers_check import check_headers
from checks.dns_check import check_dns
from checks.ports_check import check_ports
from checks.reputation_check import check_reputation
from pdf_report import generate_pdf

# ── In-memory store (sufficient for MVP) ──────────────────────────────────────
SCANS: dict[str, dict] = {}

DB_FILE = Path(__file__).parent / "scans.json"


def load_scans():
    if DB_FILE.exists():
        try:
            return json.loads(DB_FILE.read_text())
        except Exception:
            pass
    return {}


def save_scans():
    try:
        DB_FILE.write_text(json.dumps(SCANS, indent=2))
    except Exception:
        pass


@asynccontextmanager
async def lifespan(app: FastAPI):
    global SCANS
    SCANS = load_scans()
    yield
    save_scans()


# ── App ────────────────────────────────────────────────────────────────────────
app = FastAPI(title="SecAudit API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def normalize_url(raw: str) -> str:
    raw = raw.strip()
    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw
    return raw


def extract_hostname(url: str) -> str:
    return urlparse(url).hostname or ""


def calc_grade(score: int) -> str:
    if score >= 95: return "A+"
    if score >= 85: return "A"
    if score >= 75: return "B"
    if score >= 60: return "C"
    if score >= 40: return "D"
    return "F"


def run_scan(scan_id: str):
    record = SCANS[scan_id]
    record["status"] = ScanStatus.running
    save_scans()

    url = record["url"]
    hostname = extract_hostname(url)
    checks = []

    try:
        # Run all checks
        checks.append(check_ssl(hostname))
        checks.append(check_headers(url))
        checks.append(check_dns(hostname))
        checks.append(check_ports(hostname))
        checks.append(check_reputation(url, hostname))

        # Weighted score
        weights = [25, 30, 20, 15, 10]
        total = sum(c["score"] * w for c, w in zip(checks, weights))
        score = round(total / sum(weights))

        record.update({
            "status":      ScanStatus.done,
            "score":       score,
            "grade":       calc_grade(score),
            "checks":      checks,
            "finished_at": datetime.now(timezone.utc).isoformat(),
        })
    except Exception as e:
        record.update({
            "status": ScanStatus.error,
            "error":  str(e),
        })

    save_scans()


# ── Endpoints ──────────────────────────────────────────────────────────────────

@app.post("/api/scan")
async def create_scan(body: ScanRequest, background: BackgroundTasks):
    url = normalize_url(body.url)
    hostname = extract_hostname(url)

    if not hostname or not re.match(r"^[a-zA-Z0-9._-]+\.[a-zA-Z]{2,}$", hostname):
        raise HTTPException(status_code=422, detail="Invalid URL or hostname")

    scan_id = str(uuid.uuid4())[:8]
    SCANS[scan_id] = {
        "id":         scan_id,
        "url":        url,
        "status":     ScanStatus.pending,
        "score":      None,
        "grade":      None,
        "checks":     [],
        "error":      None,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "finished_at": None,
    }
    save_scans()
    background.add_task(run_scan, scan_id)
    return {"scan_id": scan_id}


@app.get("/api/scan/{scan_id}")
async def get_scan(scan_id: str):
    if scan_id not in SCANS:
        raise HTTPException(status_code=404, detail="Scan not found")
    return SCANS[scan_id]


@app.get("/api/scan/{scan_id}/pdf")
async def get_pdf(scan_id: str):
    if scan_id not in SCANS:
        raise HTTPException(status_code=404, detail="Scan not found")
    scan = SCANS[scan_id]
    if scan["status"] != ScanStatus.done:
        raise HTTPException(status_code=400, detail="Scan not completed yet")

    pdf_bytes = generate_pdf(scan)
    hostname = extract_hostname(scan["url"])
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="secaudit-{hostname}.pdf"'},
    )


@app.get("/api/health")
async def health():
    return {"status": "ok", "scans": len(SCANS)}

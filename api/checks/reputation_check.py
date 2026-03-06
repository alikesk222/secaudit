import requests
import socket


def check_reputation(url: str, hostname: str) -> dict:
    name = "Reputation & Malware"
    details = []
    issues = []

    # 1 — Google Safe Browsing (Transparency Report lookup via public API)
    gsb_ok = True
    try:
        resp = requests.get(
            f"https://transparencyreport.google.com/transparencyreport/api/v3/safebrowsing/status?site={hostname}",
            timeout=8,
            headers={"User-Agent": "SecAudit/1.0"}
        )
        if resp.status_code == 200:
            text = resp.text
            if '"SOCIAL_ENGINEERING"' in text or '"MALWARE"' in text or '"UNWANTED_SOFTWARE"' in text:
                issues.append("Google Safe Browsing: site flagged as dangerous")
                gsb_ok = False
            else:
                details.append("Google Safe Browsing: no threats detected")
    except Exception:
        details.append("Google Safe Browsing: check skipped (timeout)")

    # 2 — Check if domain resolves (basic validation)
    try:
        ip = socket.gethostbyname(hostname)
        details.append(f"Domain resolves to: {ip}")
    except Exception:
        issues.append("Domain does not resolve — may be inactive")

    # 3 — HTTPS redirect check
    try:
        http_url = f"http://{hostname}/"
        resp = requests.get(http_url, timeout=8, allow_redirects=False,
                            headers={"User-Agent": "SecAudit/1.0"})
        if resp.status_code in (301, 302, 307, 308):
            loc = resp.headers.get("Location", "")
            if loc.startswith("https://"):
                details.append("HTTP → HTTPS redirect: correctly configured")
            else:
                issues.append(f"HTTP redirect goes to: {loc} (not HTTPS)")
        elif resp.status_code == 200:
            issues.append("HTTP serves content without redirecting to HTTPS")
    except Exception:
        pass

    details.extend([f"Issue: {i}" for i in issues])

    if issues:
        score = max(0, 60 - len(issues) * 20)
        status = "fail" if not gsb_ok else "warn"
        summary = f"{len(issues)} reputation issue(s) found"
    else:
        score = 100
        status = "pass"
        summary = "No known malware or reputation issues"

    return {"name": name, "status": status, "score": score,
            "summary": summary, "details": details}

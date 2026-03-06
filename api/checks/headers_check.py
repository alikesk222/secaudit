# -*- coding: utf-8 -*-
import requests

HEADERS = {
    "strict-transport-security": {
        "name": "HSTS",
        "desc": "Forces HTTPS connections (Strict-Transport-Security)",
        "weight": 20,
    },
    "content-security-policy": {
        "name": "Content Security Policy",
        "desc": "Restricts resource loading, prevents XSS (Content-Security-Policy)",
        "weight": 25,
    },
    "x-frame-options": {
        "name": "X-Frame-Options",
        "desc": "Prevents clickjacking attacks",
        "weight": 15,
    },
    "x-content-type-options": {
        "name": "X-Content-Type-Options",
        "desc": "Prevents MIME type sniffing",
        "weight": 15,
    },
    "referrer-policy": {
        "name": "Referrer Policy",
        "desc": "Controls referrer information sent with requests",
        "weight": 10,
    },
    "permissions-policy": {
        "name": "Permissions Policy",
        "desc": "Controls access to browser features (camera, mic, etc.)",
        "weight": 15,
    },
}


def check_headers(url: str) -> dict:
    name = "HTTP Security Headers"
    try:
        resp = requests.get(url, timeout=10, allow_redirects=True,
                            headers={"User-Agent": "SecAudit/1.0 (+https://secaudit.dev)"})
        headers_lower = {k.lower(): v for k, v in resp.headers.items()}

        present = []
        missing = []
        total_weight = sum(h["weight"] for h in HEADERS.values())
        earned = 0

        for key, meta in HEADERS.items():
            if key in headers_lower:
                present.append(f"{meta['name']}: {headers_lower[key][:80]}")
                earned += meta["weight"]
            else:
                missing.append(f"Missing: {meta['name']} - {meta['desc']}")

        score = round(earned / total_weight * 100)

        # Check for server/x-powered-by leakage
        details = present.copy()
        if "server" in headers_lower:
            details.append(f"Server header exposed: {headers_lower['server']}")
        if "x-powered-by" in headers_lower:
            details.append(f"X-Powered-By exposed: {headers_lower['x-powered-by']}")
            score = max(0, score - 10)
        details.extend(missing)

        if score >= 80:
            status = "pass"
            summary = f"{len(present)}/{len(HEADERS)} security headers present"
        elif score >= 50:
            status = "warn"
            summary = f"{len(present)}/{len(HEADERS)} headers present - {len(missing)} missing"
        else:
            status = "fail"
            summary = f"Only {len(present)}/{len(HEADERS)} headers present - significant gaps"

        return {"name": name, "status": status, "score": score,
                "summary": summary, "details": details}

    except requests.Timeout:
        return {"name": name, "status": "fail", "score": 0,
                "summary": "Request timed out", "details": []}
    except Exception as e:
        return {"name": name, "status": "fail", "score": 0,
                "summary": "Headers check failed", "details": [str(e)]}

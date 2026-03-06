# -*- coding: utf-8 -*-
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed

PORTS = {
    21:   ("FTP",         "warn",  "FTP is unencrypted - use SFTP instead"),
    22:   ("SSH",         "info",  "SSH open - ensure key-based auth, disable root login"),
    23:   ("Telnet",      "fail",  "Telnet is unencrypted and insecure - disable immediately"),
    25:   ("SMTP",        "info",  "SMTP open"),
    80:   ("HTTP",        "info",  "HTTP open - ensure redirect to HTTPS"),
    443:  ("HTTPS",       "pass",  "HTTPS open"),
    3306: ("MySQL",       "fail",  "MySQL exposed to the internet - restrict to localhost"),
    3389: ("RDP",         "warn",  "RDP exposed - high risk of brute-force attacks"),
    5432: ("PostgreSQL",  "fail",  "PostgreSQL exposed to the internet - restrict to localhost"),
    6379: ("Redis",       "fail",  "Redis exposed - often unauthenticated by default"),
    8080: ("HTTP-Alt",    "warn",  "Alternate HTTP port open - may expose dev/admin services"),
    8443: ("HTTPS-Alt",   "info",  "Alternate HTTPS port open"),
    27017:("MongoDB",     "fail",  "MongoDB exposed - often unauthenticated, high risk"),
}


def _scan_port(host: str, port: int, timeout: float = 2.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def check_ports(hostname: str) -> dict:
    name = "Open Ports"
    details = []
    critical_open = []
    warn_open = []
    info_open = []

    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(_scan_port, hostname, port): port for port in PORTS}
        for future in as_completed(futures):
            port = futures[future]
            is_open = future.result()
            if is_open:
                service, severity, note = PORTS[port]
                entry = f"Port {port} ({service}) open - {note}"
                if severity == "fail":
                    critical_open.append(entry)
                elif severity == "warn":
                    warn_open.append(entry)
                else:
                    info_open.append(entry)

    details = critical_open + warn_open + info_open

    if not details:
        details.append("No commonly risky ports are publicly exposed")

    if critical_open:
        score = max(0, 40 - len(critical_open) * 20)
        status = "fail"
        summary = f"{len(critical_open)} critical port(s) exposed to the internet"
    elif warn_open:
        score = 65
        status = "warn"
        summary = f"{len(warn_open)} potentially risky port(s) open"
    else:
        score = 95
        status = "pass"
        summary = "No risky ports publicly exposed"

    return {"name": name, "status": status, "score": score,
            "summary": summary, "details": details}

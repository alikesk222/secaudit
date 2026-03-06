# -*- coding: utf-8 -*-
import ssl
import socket
from datetime import datetime, timezone
from cryptography import x509
from cryptography.hazmat.backends import default_backend


def check_ssl(hostname: str) -> dict:
    name = "SSL/TLS Certificate"
    try:
        context = ssl.create_default_context()
        sock = socket.create_connection((hostname, 443), timeout=10)
        tls_sock = context.wrap_socket(sock, server_hostname=hostname)
        tls_version = tls_sock.version()

        cert_der = tls_sock.getpeercert(binary_form=True)
        tls_sock.close()

        cert = x509.load_der_x509_certificate(cert_der, default_backend())

        expiry = cert.not_valid_after_utc
        now = datetime.now(timezone.utc)
        days_left = (expiry - now).days

        issuer = cert.issuer.get_attributes_for_oid(x509.NameOID.ORGANIZATION_NAME)
        issuer_name = issuer[0].value if issuer else "Unknown"

        details = [
            f"Issuer: {issuer_name}",
            f"Expires: {expiry.strftime('%Y-%m-%d')} ({days_left} days left)",
            f"TLS Version: {tls_version}",
        ]

        # Collect SANs
        try:
            san_ext = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName)
            sans = san_ext.value.get_values_for_type(x509.DNSName)
            if sans:
                details.append(f"SANs: {', '.join(sans[:5])}{'...' if len(sans) > 5 else ''}")
        except Exception:
            pass

        if days_left <= 0:
            return {"name": name, "status": "fail", "score": 0,
                    "summary": "Certificate is EXPIRED", "details": details}
        if days_left <= 14:
            return {"name": name, "status": "fail", "score": 10,
                    "summary": f"Certificate expires in {days_left} days - renew immediately", "details": details}
        if days_left <= 30:
            return {"name": name, "status": "warn", "score": 60,
                    "summary": f"Certificate expires in {days_left} days", "details": details}

        if tls_version in ("TLSv1", "TLSv1.0", "SSLv3"):
            return {"name": name, "status": "warn", "score": 50,
                    "summary": f"Using outdated {tls_version}", "details": details}

        return {"name": name, "status": "pass", "score": 100,
                "summary": f"Valid certificate, {days_left} days remaining", "details": details}

    except ssl.SSLCertVerificationError as e:
        return {"name": name, "status": "fail", "score": 0,
                "summary": "Certificate verification failed", "details": [str(e)]}
    except ConnectionRefusedError:
        return {"name": name, "status": "fail", "score": 0,
                "summary": "Port 443 not open - HTTPS not available", "details": []}
    except Exception as e:
        return {"name": name, "status": "fail", "score": 0,
                "summary": "SSL check failed", "details": [str(e)]}

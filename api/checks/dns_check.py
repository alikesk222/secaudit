import dns.resolver
import dns.exception


def check_dns(hostname: str) -> dict:
    name = "DNS Configuration"
    details = []
    score = 0
    issues = []

    resolver = dns.resolver.Resolver()
    resolver.timeout = 5
    resolver.lifetime = 5

    # A record
    try:
        a_records = resolver.resolve(hostname, "A")
        ips = [str(r) for r in a_records]
        details.append(f"A records: {', '.join(ips)}")
        score += 20
    except Exception:
        issues.append("No A record found")

    # MX record
    try:
        mx_records = resolver.resolve(hostname, "MX")
        mx = sorted(mx_records, key=lambda r: r.preference)
        details.append(f"MX: {str(mx[0].exchange)} (priority {mx[0].preference})")
        score += 15
    except Exception:
        details.append("No MX record (email not configured for this domain)")

    # SPF (TXT)
    spf_found = False
    try:
        txt_records = resolver.resolve(hostname, "TXT")
        for record in txt_records:
            txt = str(record).strip('"')
            if txt.startswith("v=spf1"):
                details.append(f"SPF: {txt[:100]}")
                score += 20
                spf_found = True
                break
    except Exception:
        pass
    if not spf_found:
        issues.append("No SPF record — email spoofing is possible")

    # DMARC
    dmarc_found = False
    try:
        dmarc_records = resolver.resolve(f"_dmarc.{hostname}", "TXT")
        for record in dmarc_records:
            txt = str(record).strip('"')
            if txt.startswith("v=DMARC1"):
                details.append(f"DMARC: {txt[:100]}")
                score += 25
                dmarc_found = True
                # Check policy
                if "p=reject" in txt:
                    details.append("DMARC policy: reject (strongest)")
                elif "p=quarantine" in txt:
                    details.append("DMARC policy: quarantine")
                elif "p=none" in txt:
                    issues.append("DMARC policy=none — emails are not rejected/quarantined")
                    score -= 10
                break
    except Exception:
        pass
    if not dmarc_found:
        issues.append("No DMARC record — phishing emails using your domain won't be blocked")

    # DNSSEC (basic check)
    try:
        resolver.resolve(hostname, "DNSKEY")
        details.append("DNSSEC: enabled")
        score += 20
    except Exception:
        details.append("DNSSEC: not configured")

    details.extend([f"Issue: {i}" for i in issues])
    score = max(0, min(100, score))

    if score >= 75:
        status = "pass"
        summary = "DNS configuration is solid"
    elif score >= 40:
        status = "warn"
        summary = f"DNS has {len(issues)} issue(s) to address"
    else:
        status = "fail"
        summary = f"DNS configuration has critical gaps ({len(issues)} issues)"

    return {"name": name, "status": status, "score": score,
            "summary": summary, "details": details}

from fpdf import FPDF
from datetime import datetime


STATUS_COLORS = {
    "pass": (34, 197, 94),
    "warn": (234, 179, 8),
    "fail": (239, 68, 68),
    "info": (96, 165, 250),
}

GRADE_COLORS = {
    "A+": (34, 197, 94),
    "A":  (34, 197, 94),
    "B":  (132, 204, 22),
    "C":  (234, 179, 8),
    "D":  (249, 115, 22),
    "F":  (239, 68, 68),
}


def _safe(text: str) -> str:
    """Strip characters outside Latin-1 range so Helvetica doesn't crash."""
    return text.encode("latin-1", errors="replace").decode("latin-1")


def generate_pdf(scan: dict) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Header
    pdf.set_fill_color(10, 15, 26)
    pdf.rect(0, 0, 210, 40, "F")
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(239, 68, 68)
    pdf.set_xy(10, 10)
    pdf.cell(30, 10, "Sec")
    pdf.set_text_color(255, 255, 255)
    x = pdf.get_x()
    pdf.set_xy(x - 2, 10)
    pdf.cell(30, 10, "Audit")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(200, 200, 200)
    pdf.set_xy(10, 22)
    pdf.cell(190, 8, "Web Application Security Report", align="L")
    pdf.set_xy(10, 30)
    pdf.cell(190, 8, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}", align="L")

    pdf.set_xy(0, 45)
    pdf.set_text_color(30, 30, 30)

    # Target
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 10, _safe(f"Target: {scan['url']}"), ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, _safe(f"Scan completed: {scan.get('finished_at', 'N/A')}"), ln=True)
    pdf.ln(4)

    # Score box
    score = scan.get("score", 0)
    grade = scan.get("grade", "F")
    g_color = GRADE_COLORS.get(grade, (239, 68, 68))
    pdf.set_fill_color(*g_color)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 36)
    pdf.cell(40, 20, grade, align="C", fill=True)
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(30, 30, 30)
    pdf.set_x(60)
    pdf.cell(0, 10, f"Overall Security Score: {score}/100", ln=True)
    pdf.set_x(60)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, _score_label(score), ln=True)
    pdf.ln(8)

    # Checks
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 8, "Security Checks", ln=True)
    pdf.set_draw_color(200, 200, 200)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)

    for check in scan.get("checks", []):
        color = STATUS_COLORS.get(check["status"], (150, 150, 150))

        pdf.set_fill_color(*color)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 10)
        label = check["status"].upper()
        pdf.cell(18, 7, label, align="C", fill=True)

        pdf.set_text_color(30, 30, 30)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(10, 7, "")
        pdf.cell(0, 7, _safe(check["name"]), ln=True)

        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(60, 60, 60)
        pdf.set_x(30)
        pdf.cell(0, 6, _safe(check["summary"]), ln=True)

        for detail in check.get("details", [])[:6]:
            pdf.set_x(32)
            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(100, 100, 100)
            pdf.multi_cell(170, 5, _safe(f"* {detail}"), ln=True)

        pdf.ln(3)

    # Footer
    pdf.set_y(-20)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 5, "SecAudit - Web Application Security Scanner | github.com/alikesk222/secaudit", align="C")

    return bytes(pdf.output())


def _score_label(score: int) -> str:
    if score >= 90: return "Excellent security posture"
    if score >= 75: return "Good - minor improvements recommended"
    if score >= 50: return "Fair - several issues need attention"
    if score >= 25: return "Poor - significant security gaps"
    return "Critical - immediate action required"

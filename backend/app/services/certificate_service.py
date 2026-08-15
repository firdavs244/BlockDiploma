"""PDF certificate generation service with QR code."""

import io
from datetime import datetime, timezone

import qrcode
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from app.models.diploma import Diploma

# Page dimensions
_W, _H = A4


def _degree_label(degree: str) -> str:
    labels = {
        "BACHELOR": "Bakalavr / Bachelor",
        "MASTER": "Magistr / Master",
        "PHD": "PhD",
        "DSC": "DSc",
    }
    return labels.get(degree, degree)


def _education_form_label(form: str) -> str:
    labels = {
        "KUNDUZGI": "Kunduzgi / Full-time",
        "SIRTQI": "Sirtqi / Part-time",
        "KECHKI": "Kechki / Evening",
    }
    return labels.get(form, form)


def _make_qr_image(data: str) -> io.BytesIO:
    qr = qrcode.QRCode(version=1, box_size=6, border=2)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


def generate_certificate_pdf(
    diploma: Diploma,
    verify_base_url: str = "http://localhost",
) -> bytes:
    """Generate a PDF certificate for a diploma. Returns PDF bytes."""
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle(f"BlockDiploma Certificate - {diploma.diploma_number}")

    # --- Border ---
    margin = 15 * mm
    c.setStrokeColor(colors.HexColor("#1e3a5f"))
    c.setLineWidth(3)
    c.rect(margin, margin, _W - 2 * margin, _H - 2 * margin)
    c.setLineWidth(1)
    c.rect(margin + 3 * mm, margin + 3 * mm, _W - 2 * margin - 6 * mm, _H - 2 * margin - 6 * mm)

    # --- Header ---
    y = _H - 35 * mm
    c.setFont("Helvetica-Bold", 22)
    c.setFillColor(colors.HexColor("#1e3a5f"))
    c.drawCentredString(_W / 2, y, "BLOCKDIPLOMA")
    y -= 8 * mm
    c.setFont("Helvetica", 10)
    c.setFillColor(colors.gray)
    c.drawCentredString(_W / 2, y, "Blockchain-based Diploma Verification System")

    # --- University ---
    y -= 15 * mm
    uni_name = getattr(diploma.university, "name", "") if diploma.university else ""
    if uni_name:
        c.setFont("Helvetica-Bold", 14)
        c.setFillColor(colors.HexColor("#1e3a5f"))
        c.drawCentredString(_W / 2, y, uni_name)
        y -= 7 * mm

    # --- Title ---
    y -= 8 * mm
    c.setFont("Helvetica-Bold", 18)
    c.setFillColor(colors.black)
    c.drawCentredString(_W / 2, y, "DIPLOMA CERTIFICATE")
    y -= 5 * mm
    c.setStrokeColor(colors.HexColor("#1e3a5f"))
    c.setLineWidth(1.5)
    c.line(_W / 2 - 60 * mm, y, _W / 2 + 60 * mm, y)

    # --- Student name ---
    y -= 15 * mm
    c.setFont("Helvetica", 11)
    c.setFillColor(colors.gray)
    c.drawCentredString(_W / 2, y, "This is to certify that")
    y -= 10 * mm
    c.setFont("Helvetica-Bold", 16)
    c.setFillColor(colors.black)
    c.drawCentredString(_W / 2, y, diploma.student_full_name)

    # --- Info table ---
    y -= 18 * mm
    left_x = 45 * mm
    val_x = 95 * mm

    rows = [
        ("Diploma Number:", diploma.diploma_number),
        ("Degree:", _degree_label(diploma.degree)),
        ("Education Form:", _education_form_label(diploma.education_form)),
        ("Graduation Year:", str(diploma.graduation_year)),
    ]
    if diploma.faculty:
        rows.append(("Faculty:", diploma.faculty))
    if diploma.specialization_name:
        rows.append(("Specialization:", diploma.specialization_name))
    if diploma.gpa:
        rows.append(("GPA:", diploma.gpa))

    for label, value in rows:
        c.setFont("Helvetica", 10)
        c.setFillColor(colors.gray)
        c.drawString(left_x, y, label)
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(colors.black)
        c.drawString(val_x, y, value)
        y -= 7 * mm

    # --- Blockchain info ---
    y -= 8 * mm
    c.setStrokeColor(colors.HexColor("#e0e0e0"))
    c.setLineWidth(0.5)
    c.line(left_x, y + 3 * mm, _W - 45 * mm, y + 3 * mm)

    if diploma.blockchain_diploma_hash:
        y -= 3 * mm
        c.setFont("Helvetica", 8)
        c.setFillColor(colors.gray)
        c.drawString(left_x, y, "Blockchain Hash:")
        y -= 5 * mm
        c.setFont("Courier", 7)
        c.setFillColor(colors.HexColor("#1e3a5f"))
        c.drawString(left_x, y, diploma.blockchain_diploma_hash)

    if diploma.blockchain_tx_hash:
        y -= 6 * mm
        c.setFont("Helvetica", 8)
        c.setFillColor(colors.gray)
        c.drawString(left_x, y, "Transaction Hash:")
        y -= 5 * mm
        c.setFont("Courier", 7)
        c.setFillColor(colors.HexColor("#1e3a5f"))
        c.drawString(left_x, y, diploma.blockchain_tx_hash)

    # --- QR code ---
    verify_url = f"{verify_base_url}/verify?hash={diploma.blockchain_diploma_hash or ''}"
    qr_buf = _make_qr_image(verify_url)
    from reportlab.lib.utils import ImageReader

    qr_size = 30 * mm
    qr_x = _W - 45 * mm - qr_size
    qr_y = margin + 25 * mm
    c.drawImage(ImageReader(qr_buf), qr_x, qr_y, width=qr_size, height=qr_size)
    c.setFont("Helvetica", 7)
    c.setFillColor(colors.gray)
    c.drawCentredString(qr_x + qr_size / 2, qr_y - 4 * mm, "Scan to verify")

    # --- Footer ---
    footer_y = margin + 20 * mm
    c.setFont("Helvetica", 8)
    c.setFillColor(colors.gray)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    c.drawString(left_x, footer_y, f"Generated: {now}")
    c.drawString(left_x, footer_y - 4 * mm, f"Status: {diploma.status}")

    c.showPage()
    c.save()
    return buf.getvalue()

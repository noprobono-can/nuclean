from __future__ import annotations

from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from nuclean.data import CATALOGUE, COUNTRIES
from nuclean.i18n import lang, loc


def build_brief_pdf(news_rows: list[dict]) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
    styles = getSampleStyleSheet()
    story = []
    title = "NUCLEAN SMR bilgi özeti" if lang() == "tr" else "NUCLEAN SMR intelligence brief"
    story.append(Paragraph(title, styles["Title"]))
    story.append(Paragraph(
        "Planlama notu. Lisans veya güvenlik analizi değildir." if lang() == "tr" else "Planning note. Not a licence or safety analysis.",
        styles["Normal"],
    ))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Katalog aileleri" if lang() == "tr" else "Catalogue families", styles["Heading2"]))
    for row in CATALOGUE:
        story.append(Paragraph(f"{loc(row, 'family')} · {row['design']} · {row['mwe']} MWe", styles["Normal"]))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Ülke notları" if lang() == "tr" else "Country notes", styles["Heading2"]))
    for row in COUNTRIES:
        story.append(Paragraph(f"{loc(row, 'name')}: {loc(row, 'auth')}", styles["Normal"]))
        story.append(Spacer(1, 3))
    story.append(Paragraph("Son haberler" if lang() == "tr" else "Latest news", styles["Heading2"]))
    for row in news_rows[:12]:
        story.append(Paragraph(str(row.get("title") or ""), styles["Normal"]))
        story.append(Spacer(1, 2))
    doc.build(story)
    return buf.getvalue()

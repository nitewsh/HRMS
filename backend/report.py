from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from datetime import datetime
import os
import re


# =========================================================
# SAFE FILENAME
# =========================================================

def clean_filename(name):
    return re.sub(r"[^\w\-_.]", "_", name)


# =========================================================
# ENTERPRISE CONSOLIDATED REPORT
# =========================================================

def generate_enterprise_pdf(
    results,
    jd_text,
    required_qualification,
    required_experience,
    output_path="enterprise_resume_report.pdf"
):

    doc = SimpleDocTemplate(output_path, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Custom Style
    small_style = ParagraphStyle(
        name="Small",
        parent=styles["Normal"],
        fontSize=9,
        leading=12
    )

    # ===== TITLE =====
    elements.append(Paragraph(
        "Enterprise AI Resume Intelligence Report",
        styles["Title"]
    ))
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph(
        f"Generated On: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        styles["Normal"]
    ))
    elements.append(Spacer(1, 0.4 * inch))

    # ===== JOB DESCRIPTION =====
    elements.append(Paragraph("Job Description", styles["Heading2"]))
    elements.append(Spacer(1, 0.2 * inch))
    elements.append(Paragraph(jd_text, small_style))
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph(
        f"<b>Required Qualification:</b> {required_qualification or 'Not Specified'}",
        styles["Normal"]
    ))
    elements.append(Paragraph(
        f"<b>Required Experience:</b> {required_experience} years",
        styles["Normal"]
    ))
    elements.append(Spacer(1, 0.5 * inch))

    # ===== SUMMARY TABLE =====
    table_data = [
        ["Candidate", "Score (%)", "Recommendation"]
    ]

    for r in results:
        table_data.append([
            r.get("name", ""),
            str(r.get("final_score", "")),
            r.get("recommendation", "")
        ])

    table = Table(table_data, colWidths=[2.5 * inch, 1.2 * inch, 2 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E5E7EB")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (1, 1), (1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    elements.append(Paragraph("Candidate Summary", styles["Heading2"]))
    elements.append(Spacer(1, 0.2 * inch))
    elements.append(table)
    elements.append(PageBreak())

    # ===== DETAILED SECTIONS =====
    for r in results:

        elements.append(Paragraph(
            f"Candidate: {r.get('name')}",
            styles["Heading2"]
        ))
        elements.append(Spacer(1, 0.2 * inch))

        elements.append(Paragraph(
            f"<b>Final Score:</b> {r.get('final_score')}%",
            styles["Normal"]
        ))
        elements.append(Spacer(1, 0.1 * inch))

        elements.append(Paragraph(
            f"<b>Qualification Match:</b> {'Yes' if r.get('qualification_match') else 'No'}",
            styles["Normal"]
        ))

        elements.append(Paragraph(
            f"<b>Experience Match:</b> {'Yes' if r.get('experience_match') else 'No'}",
            styles["Normal"]
        ))
        elements.append(Spacer(1, 0.2 * inch))

        elements.append(Paragraph(
            f"<b>Matched Skills:</b> {', '.join(r.get('matched', [])) or 'None'}",
            small_style
        ))
        elements.append(Spacer(1, 0.1 * inch))

        elements.append(Paragraph(
            f"<b>Missing Skills:</b> {', '.join(r.get('missing', [])) or 'None'}",
            small_style
        ))
        elements.append(Spacer(1, 0.2 * inch))

        elements.append(Paragraph("<b>AI Detailed Evaluation:</b>", styles["Heading3"]))
        elements.append(Spacer(1, 0.1 * inch))
        elements.append(Paragraph(
            r.get("explanation", ""),
            small_style
        ))
        elements.append(Spacer(1, 0.2 * inch))

        elements.append(Paragraph(
            f"<b>Final Recommendation:</b> {r.get('recommendation')}",
            styles["Normal"]
        ))

        elements.append(PageBreak())

    doc.build(elements)
    return output_path


# =========================================================
# INDIVIDUAL CANDIDATE REPORT
# =========================================================

def generate_candidate_pdf(
    candidate,
    jd_text,
    required_qualification,
    required_experience,
    output_folder="candidate_reports"
):

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    safe_name = clean_filename(candidate.get("name", "candidate"))
    filename = f"{safe_name}_report.pdf"
    path = os.path.join(output_folder, filename)

    doc = SimpleDocTemplate(path, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    small_style = ParagraphStyle(
        name="Small",
        parent=styles["Normal"],
        fontSize=9,
        leading=12
    )

    elements.append(Paragraph("Candidate Evaluation Report", styles["Title"]))
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph(
        f"Candidate: {candidate.get('name')}",
        styles["Heading2"]
    ))
    elements.append(Spacer(1, 0.2 * inch))

    elements.append(Paragraph(
        f"<b>Final Score:</b> {candidate.get('final_score')}%",
        styles["Normal"]
    ))
    elements.append(Spacer(1, 0.2 * inch))

    elements.append(Paragraph(
        f"<b>Qualification Match:</b> {'Yes' if candidate.get('qualification_match') else 'No'}",
        styles["Normal"]
    ))
    elements.append(Paragraph(
        f"<b>Experience Match:</b> {'Yes' if candidate.get('experience_match') else 'No'}",
        styles["Normal"]
    ))
    elements.append(Spacer(1, 0.2 * inch))

    elements.append(Paragraph(
        f"<b>Matched Skills:</b> {', '.join(candidate.get('matched', [])) or 'None'}",
        small_style
    ))
    elements.append(Spacer(1, 0.2 * inch))

    elements.append(Paragraph(
        f"<b>Missing Skills:</b> {', '.join(candidate.get('missing', [])) or 'None'}",
        small_style
    ))
    elements.append(Spacer(1, 0.2 * inch))

    elements.append(Paragraph("<b>Detailed AI Evaluation:</b>", styles["Heading3"]))
    elements.append(Spacer(1, 0.2 * inch))
    elements.append(Paragraph(
        candidate.get("explanation", ""),
        small_style
    ))
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph(
        f"<b>Final Recommendation:</b> {candidate.get('recommendation')}",
        styles["Normal"]
    ))

    doc.build(elements)

    return path

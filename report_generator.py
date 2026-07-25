"""
report_generator.py
Report Generator module (optional).
Builds a downloadable PDF summary of the analysis using ReportLab.
"""

import io
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)


def generate_pdf_report(match_score: float, method: str, matched_skills, missing_skills,
                         recommendations: dict) -> bytes:
    """Build a PDF summary report in memory and return it as bytes."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleStyle", parent=styles["Title"], fontSize=20)
    heading_style = styles["Heading2"]
    body_style = styles["BodyText"]

    story = []
    story.append(Paragraph("AI Resume Skill Gap Analyzer — Report", title_style))
    story.append(Paragraph(datetime.now().strftime("Generated on %B %d, %Y at %H:%M"), body_style))
    story.append(Spacer(1, 0.6 * cm))

    story.append(Paragraph(f"<b>Resume Match Score:</b> {match_score}% ({method})", heading_style))
    story.append(Spacer(1, 0.4 * cm))

    story.append(Paragraph(f"<b>Matched Skills ({len(matched_skills)})</b>", heading_style))
    story.append(Paragraph(", ".join(matched_skills) if matched_skills else "None found.", body_style))
    story.append(Spacer(1, 0.4 * cm))

    story.append(Paragraph(f"<b>Missing Skills ({len(missing_skills)})</b>", heading_style))
    story.append(Paragraph(", ".join(missing_skills) if missing_skills else "None — great match!", body_style))
    story.append(Spacer(1, 0.6 * cm))

    if recommendations:
        story.append(Paragraph("<b>Recommendations</b>", heading_style))
        table_data = [["Skill", "Suggested Course", "Suggested Project"]]
        for skill, rec in recommendations.items():
            course = rec["courses"][0] if rec["courses"] else "-"
            project = rec["projects"][0] if rec["projects"] else "-"
            table_data.append([skill, course, project])

        table = Table(table_data, colWidths=[3.5 * cm, 6.5 * cm, 6.5 * cm])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4B4BFF")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F2F7")]),
        ]))
        story.append(table)

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

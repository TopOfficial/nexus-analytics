import os
import tempfile
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, HRFlowable, PageBreak
)
from reportlab.lib.enums import TA_LEFT


def generate_pdf(report_markdown: str, charts: list, output_path: str) -> str:
    chart_paths = []
    tmp_dir = tempfile.mkdtemp()

    for i, fig in enumerate(charts):
        try:
            img_path = os.path.join(tmp_dir, f"chart_{i}.png")
            fig.write_image(img_path, engine="kaleido", width=900, height=500, scale=1.5)
            chart_paths.append(img_path)
        except Exception as e:
            print(f"[pdf_generator] chart {i} export failed: {e}")

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )

    styles = getSampleStyleSheet()
    style_normal = ParagraphStyle(
        "normal_custom",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#222222"),
    )
    style_h1 = ParagraphStyle(
        "h1_custom",
        parent=styles["Heading1"],
        fontSize=18,
        leading=22,
        spaceBefore=12,
        spaceAfter=6,
        textColor=colors.HexColor("#1a1a2e"),
    )
    style_h2 = ParagraphStyle(
        "h2_custom",
        parent=styles["Heading2"],
        fontSize=14,
        leading=18,
        spaceBefore=10,
        spaceAfter=4,
        textColor=colors.HexColor("#16213e"),
    )

    story = []

    # Parse markdown lines into ReportLab flowables (simple parser)
    for line in report_markdown.splitlines():
        stripped = line.strip()
        if not stripped:
            story.append(Spacer(1, 6))
            continue
        if stripped.startswith("# "):
            story.append(Paragraph(stripped[2:], style_h1))
            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cccccc")))
        elif stripped.startswith("## "):
            story.append(Paragraph(stripped[3:], style_h2))
        elif stripped.startswith("### "):
            story.append(Paragraph(f"<b>{stripped[4:]}</b>", style_normal))
        elif stripped.startswith("- ") or stripped.startswith("* "):
            story.append(Paragraph(f"• {stripped[2:]}", style_normal))
        elif stripped.startswith("**") and stripped.endswith("**"):
            story.append(Paragraph(f"<b>{stripped[2:-2]}</b>", style_normal))
        else:
            # escape special chars for ReportLab
            safe = stripped.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            story.append(Paragraph(safe, style_normal))

    # Embed charts
    if chart_paths:
        story.append(PageBreak())
        story.append(Paragraph("Charts", style_h1))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cccccc")))
        page_width = A4[0] - 40 * mm
        for path in chart_paths:
            story.append(Spacer(1, 8))
            story.append(Image(path, width=page_width, height=page_width * 500 / 900))
            story.append(Spacer(1, 8))

    doc.build(story)
    return output_path

from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import LongTable, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from utils.analysis import descriptive_stats, quality_report


def _cell(value, style):
    if pd.isna(value) if not isinstance(value, (list, dict, tuple)) else False:
        value = ""
    return Paragraph(escape(str(value)).replace("\n", "<br/>"), style)


def _add_dataframe(story, title, frame, styles, max_rows=80):
    story.append(Paragraph(escape(title), styles["Heading2"]))
    if frame is None or frame.empty:
        story.append(Paragraph("No results available.", styles["Normal"]))
        return
    frame = frame.head(max_rows).copy()
    cell_style = ParagraphStyle("table_cell", parent=styles["BodyText"], fontName="Helvetica", fontSize=6, leading=7)
    header_style = ParagraphStyle("table_header", parent=cell_style, textColor=colors.white)
    data = [[_cell(c, header_style) for c in frame.columns]]
    for row in frame.itertuples(index=False, name=None):
        data.append([_cell(v, cell_style) for v in row])
    widths = [260 * mm / max(1, len(frame.columns))] * len(frame.columns)
    table = LongTable(data, repeatRows=1, colWidths=widths, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#183B56")),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#B8C4D1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTSIZE", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(table)
    story.append(Spacer(1, 7))


def build_pdf_report(df, filename, original_df=None, cleaning_log=None):
    """Create a PDF report with data quality, descriptive statistics, EDA answers and cleaning history."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), rightMargin=14*mm,
                            leftMargin=14*mm, topMargin=14*mm, bottomMargin=14*mm)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Automated Data Analysis Report", styles["Title"]),
        Paragraph(f"Dataset: {escape(str(filename))}", styles["Normal"]),
        Paragraph(f"Generated: {datetime.now():%Y-%m-%d %H:%M}", styles["Normal"]),
        Spacer(1, 10),
    ]
    summary = [["Metric", "Value"], ["Rows", f"{len(df):,}"], ["Columns", f"{len(df.columns):,}"],
               ["Missing cells", f"{int(df.isna().sum().sum()):,}"], ["Exact duplicate rows", f"{int(df.duplicated().sum()):,}"]]
    table = Table(summary, colWidths=[55*mm, 35*mm])
    table.setStyle(TableStyle([("BACKGROUND", (0,0),(-1,0),colors.HexColor("#183B56")),
                               ("TEXTCOLOR",(0,0),(-1,0),colors.white), ("GRID",(0,0),(-1,-1),.4,colors.grey),
                               ("PADDING",(0,0),(-1,-1),6)]))
    story += [table, Spacer(1, 10)]
    _add_dataframe(story, "Data Quality by Column", quality_report(df), styles)
    _add_dataframe(story, "Descriptive Statistics", descriptive_stats(df), styles)

    if original_df is not None:
        story.append(Paragraph("Original Dataset Comparison", styles["Heading2"]))
        comparison = pd.DataFrame({"Metric": ["Original rows", "Cleaned rows", "Rows removed", "Original missing cells", "Cleaned missing cells"],
                                  "Value": [len(original_df), len(df), len(original_df)-len(df),
                                            int(original_df.isna().sum().sum()), int(df.isna().sum().sum())]})
        _add_dataframe(story, "Cleaning impact", comparison, styles)
    if cleaning_log:
        story.append(Paragraph("Cleaning Operations History", styles["Heading2"]))
        for item in cleaning_log:
            story.append(Paragraph("• " + escape(str(item)), styles["Normal"]))
        story.append(Spacer(1, 8))
    doc.build(story)
    return buffer.getvalue()

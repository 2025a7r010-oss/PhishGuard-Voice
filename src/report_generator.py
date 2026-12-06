"""Professional PDF report generation using ReportLab with Privacy Shield summary."""

from __future__ import annotations

import html
import io
from typing import Any

from reportlab.graphics.shapes import Drawing, Path as RLPath, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from src.config import APP_NAME, DISCLAIMER_TEXT, PRIVACY_LIMITATIONS_TEXT
from src.risk_engine import format_timestamp_label


def _risk_badge_color(classification: str) -> colors.Color:
    label = (classification or "").lower()
    if "high" in label:
        return colors.HexColor("#B91C1C")
    if "medium" in label:
        return colors.HexColor("#B45309")
    return colors.HexColor("#047857")


def _shield_logo_drawing() -> Drawing:
    """Create a crisp vector shield logo for the PDF report header."""
    d = Drawing(28, 28)
    shield = RLPath(
        fillColor=colors.HexColor("#2563EB"),
        strokeColor=colors.HexColor("#60A5FA"),
        strokeWidth=1.4,
    )
    shield.moveTo(14, 26)
    shield.lineTo(4, 22)
    shield.lineTo(4, 13)
    shield.curveTo(4, 7, 9, 3, 14, 2)
    shield.curveTo(19, 3, 24, 7, 24, 13)
    shield.lineTo(24, 22)
    shield.closePath()
    d.add(shield)
    d.add(String(9.2, 10.5, "PG", fontSize=7.5, fillColor=colors.white, fontName="Helvetica-Bold"))
    return d


def generate_pdf_report(record: dict[str, Any]) -> bytes:
    """Build a structured, privacy-protected PDF report for a completed call analysis record."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=f"{APP_NAME} - {record.get('id', 'Report')}",
        author=APP_NAME,
    )

    styles = getSampleStyleSheet()
    navy = colors.HexColor("#0B162C")
    blue = colors.HexColor("#1D4ED8")
    slate = colors.HexColor("#334155")
    muted = colors.HexColor("#64748B")
    surface = colors.HexColor("#F8FAFC")
    border = colors.HexColor("#CBD5E1")

    title_style = ParagraphStyle(
        "PGTitle",
        parent=styles["Heading1"],
        fontSize=14.5,
        leading=18.5,
        textColor=colors.white,
        spaceAfter=2,
    )
    subtitle_style = ParagraphStyle(
        "PGSubtitle",
        parent=styles["Normal"],
        fontSize=9.2,
        leading=12.5,
        textColor=colors.HexColor("#DBEAFE"),
    )
    section_style = ParagraphStyle(
        "PGSection",
        parent=styles["Heading2"],
        fontSize=11.5,
        leading=15.5,
        textColor=navy,
        spaceBefore=10,
        spaceAfter=5,
    )
    body_style = ParagraphStyle(
        "PGBody",
        parent=styles["Normal"],
        fontSize=9.2,
        leading=13.5,
        textColor=slate,
    )
    small_style = ParagraphStyle(
        "PGSmall",
        parent=styles["Normal"],
        fontSize=8.3,
        leading=11.8,
        textColor=muted,
    )

    story: list[Any] = []

    # Project Name, Vector Shield Logo & Report Title Banner
    banner_text = [
        Paragraph(html.escape(APP_NAME), title_style),
        Paragraph("Call Phishing Risk Assessment &amp; Privacy Shield Report", subtitle_style),
    ]
    header_table = Table(
        [[_shield_logo_drawing(), banner_text]],
        colWidths=[14 * mm, 160 * mm],
    )
    header_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), navy),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (0, 0), 10),
                ("RIGHTPADDING", (1, 0), (1, 0), 12),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    story.append(header_table)
    story.append(Spacer(1, 8))

    # Metadata & Classification Table
    risk_score = int(record.get("risk_score", 0))
    risk_class = str(record.get("risk_classification", "Low Risk"))
    risk_color = _risk_badge_color(risk_class)
    created_label = format_timestamp_label(str(record.get("created_at", "")))
    duration_sec = float(record.get("duration_sec", 0.0))

    meta_rows = [
        ["Analysis ID", str(record.get("id", "N/A")), "Date & Time", created_label or "N/A"],
        [
            "Audio Identifier",
            str(record.get("filename", "N/A")),
            "Format / Duration",
            f"{str(record.get('file_format', '')).upper()} ({duration_sec:.1f}s)",
        ],
        [
            "Risk Score",
            f"{risk_score} / 100",
            "Risk Classification",
            risk_class,
        ],
        [
            "Call Type",
            str(record.get("call_type", "Unknown or General")),
            "Analysis Status",
            str(record.get("analysis_status", "Completed")),
        ],
    ]
    formatted_rows = [
        [
            Paragraph(f"<b>{html.escape(c0)}</b>", body_style),
            Paragraph(html.escape(c1), body_style),
            Paragraph(f"<b>{html.escape(c2)}</b>", body_style),
            Paragraph(
                f'<font color="{risk_color.hexval()}"><b>{html.escape(c3)}</b></font>'
                if c2 == "Risk Classification"
                else html.escape(c3),
                body_style,
            ),
        ]
        for c0, c1, c2, c3 in meta_rows
    ]
    meta_table = Table(formatted_rows, colWidths=[34 * mm, 53 * mm, 36 * mm, 51 * mm])
    meta_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), surface),
                ("GRID", (0, 0), (-1, -1), 0.5, border),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 5.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5.5),
            ]
        )
    )
    story.append(meta_table)

    call_reason = str(record.get("call_type_reason", ""))
    scoring_reason = str(record.get("scoring_reasoning", ""))
    if call_reason:
        story.append(Spacer(1, 4))
        story.append(Paragraph(f"<b>Call-Type Basis:</b> {html.escape(call_reason)}", small_style))
    if scoring_reason:
        story.append(Paragraph(f"<b>Scoring Reasoning:</b> {html.escape(scoring_reason)}", small_style))

    # Privacy Shield Protection Summary (never includes raw PII!)
    story.append(Paragraph("Privacy Shield – Personal Information Protection Summary", section_style))
    priv = record.get("privacy_summary") or {}
    priv_status = str(priv.get("status", "Active — Protected Transcript Analyzed"))
    items_detected = int(priv.get("items_detected", 0))
    items_redacted = int(priv.get("items_redacted", 0))
    protected_types = ", ".join(priv.get("protected_types", [])) or "None detected"
    used_redacted = "Yes (redacted transcript analyzed & stored)" if priv.get("used_redacted_transcript", True) else "No"

    priv_rows = [
        [
            Paragraph("<b>Protection Status</b>", body_style),
            Paragraph(html.escape(priv_status), body_style),
            Paragraph("<b>Redacted Transcript Used</b>", body_style),
            Paragraph(html.escape(used_redacted), body_style),
        ],
        [
            Paragraph("<b>PII Items Detected / Redacted</b>", body_style),
            Paragraph(f"{items_detected} detected / {items_redacted} redacted", body_style),
            Paragraph("<b>Protected Categories</b>", body_style),
            Paragraph(html.escape(protected_types), body_style),
        ],
    ]
    priv_table = Table(priv_rows, colWidths=[40 * mm, 47 * mm, 40 * mm, 47 * mm])
    priv_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#ECFDF5")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#A7F3D0")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(priv_table)
    story.append(Spacer(1, 3))
    story.append(Paragraph(html.escape(str(priv.get("limitations_note", PRIVACY_LIMITATIONS_TEXT))), small_style))

    # Redacted Transcription
    story.append(Paragraph("Privacy-Protected Call Transcription", section_style))
    transcript = str(record.get("transcript", "")).strip() or "No transcript text available."
    transcript_box = Table(
        [[Paragraph(html.escape(transcript), body_style)]],
        colWidths=[174 * mm],
    )
    transcript_box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), surface),
                ("BOX", (0, 0), (-1, -1), 0.6, border),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story.append(transcript_box)

    # Detected Suspicious Phrases & Contributions
    story.append(Paragraph("Detected Suspicious Indicators & Contributions", section_style))
    indicators = record.get("indicators", [])
    if indicators:
        ind_rows = [
            [
                Paragraph("<b>Category &amp; Phrase</b>", body_style),
                Paragraph("<b>Contribution</b>", body_style),
                Paragraph("<b>Explanation &amp; Excerpt</b>", body_style),
            ]
        ]
        for ind in indicators:
            cat = html.escape(str(ind.get("category", "")))
            phrase = html.escape(str(ind.get("matched_phrase", "")))
            weight = int(ind.get("weight", 0))
            contrib = float(ind.get("contribution_pct", 0.0))
            severity = html.escape(str(ind.get("severity", "")))
            explanation = html.escape(str(ind.get("explanation", "")))
            excerpt = html.escape(str(ind.get("excerpt", "")))
            contrib_label = f"+{weight} pts<br/>({contrib:.0f}% · {severity})" if contrib else f"+{weight} pts<br/>({severity})"
            ind_rows.append(
                [
                    Paragraph(f"<b>{cat}</b><br/>\"{phrase}\"", body_style),
                    Paragraph(contrib_label, body_style),
                    Paragraph(f"{explanation}<br/><i>Excerpt: \"{excerpt}\"</i>", small_style),
                ]
            )
        ind_table = Table(ind_rows, colWidths=[48 * mm, 26 * mm, 100 * mm], repeatRows=1)
        ind_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EFF6FF")),
                    ("GRID", (0, 0), (-1, -1), 0.5, border),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.append(ind_table)
    else:
        story.append(
            Paragraph(
                "No major suspicious phrases were detected in this transcript by the pattern engine.",
                body_style,
            )
        )

    # Safety Recommendations
    story.append(Paragraph("Recommended Precautions", section_style))
    precautions = record.get("precautions", [])
    if precautions:
        for idx, item in enumerate(precautions, start=1):
            story.append(Paragraph(f"{idx}. {html.escape(str(item))}", body_style))
            story.append(Spacer(1, 2))
    else:
        story.append(Paragraph("Continue standard caution with unsolicited requests.", body_style))

    # Disclaimer
    story.append(Spacer(1, 8))
    disc_table = Table(
        [[Paragraph(html.escape(DISCLAIMER_TEXT), small_style)]],
        colWidths=[174 * mm],
    )
    disc_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F1F5F9")),
                ("LINEBEFORE", (0, 0), (0, 0), 3, blue),
                ("BOX", (0, 0), (-1, -1), 0.4, border),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(disc_table)

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes

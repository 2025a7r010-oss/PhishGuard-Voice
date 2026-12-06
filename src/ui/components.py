"""Reusable UI components: header, sidebar, badges, gauges, tables, and analysis results."""

from __future__ import annotations

import html
from typing import Any

import plotly.graph_objects as go
import streamlit as st

from src.config import (
    APP_NAME,
    APP_SHORT_NAME,
    DISCLAIMER_TEXT,
    NAV_ITEMS,
    PRIVACY_LIMITATIONS_TEXT,
)
from src.database import set_setting
from src.detector import render_highlighted_transcript_html
from src.icons import brand_shield_svg, svg_icon
from src.report_generator import generate_pdf_report
from src.risk_engine import format_timestamp_label, summarize_assessment
from src.theme import risk_colors


def navigate_to(page: str, doc_subpage: str | None = None) -> None:
    """Update active page state and reset/set Project Documentation subpage cleanly."""
    st.session_state["current_page"] = page
    st.session_state["doc_subpage"] = doc_subpage if page == "documentation" else None


def require_authentication(page_label: str = "this page") -> dict[str, Any]:
    """Ensure an authenticated user exists in session state; otherwise redirect to Login."""
    user = st.session_state.get("auth_user")
    if not user:
        st.session_state["auth_notice"] = f"Authentication required: please log in to access {page_label}."
        st.session_state["current_page"] = "login"
        st.rerun()
    return user


def toggle_theme() -> None:
    """Toggle between light and dark themes and persist in SQLite settings."""
    current = st.session_state.get("theme", "light")
    nxt = "dark" if current == "light" else "light"
    st.session_state["theme"] = nxt
    set_setting("theme", nxt)


def render_top_header(theme: dict[str, str], show_brand: bool = True, show_login: bool = False) -> None:
    """Render top header bar with optional brand identity, optional Login button, and icon-only theme toggle."""
    if show_login:
        col_brand, col_login, col_theme = st.columns([7.0, 2.2, 0.8], vertical_alignment="center")
    else:
        col_brand, col_theme = st.columns([9.2, 0.8], vertical_alignment="center")
        col_login = None

    with col_brand:
        if show_brand:
            logo_svg = brand_shield_svg(38, accent=theme["accent"], accent2=theme["accent_cyan"])
            st.markdown(
                f"""
                <div style="display:flex;align-items:center;gap:0.75rem;padding:0.35rem 0;min-height:48px;">
                    {logo_svg}
                    <div>
                        <div style="font-size:1.02rem;font-weight:700;color:{theme['text_primary']};line-height:1.25;">
                            {html.escape(APP_NAME)}
                        </div>
                        <div style="font-size:0.78rem;color:{theme['text_muted']};line-height:1.3;">
                            Privacy-Conscious Recorded Call Risk Assessment Platform
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    if show_login and col_login is not None:
        with col_login:
            user = st.session_state.get("auth_user")
            if user:
                label = f"Account: {user['username']}"
                if st.button(label, key="hdr_account_btn", use_container_width=True, help="Manage account or log out"):
                    navigate_to("login")
                    st.rerun()
            else:
                if st.button("Login", key="hdr_login_btn", use_container_width=True, help="Open Login page"):
                    st.session_state["auth_notice"] = None
                    navigate_to("login")
                    st.rerun()

    with col_theme:
        mode = st.session_state.get("theme", "light")
        theme_icon = ":material/dark_mode:" if mode == "light" else ":material/light_mode:"
        theme_help = "Switch to Dark Mode" if mode == "light" else "Switch to Light Mode"
        if st.button("", icon=theme_icon, key="hdr_theme_toggle", help=theme_help):
            toggle_theme()
            st.rerun()

    st.markdown(
        f'<hr style="margin:0.6rem 0 1.25rem 0;border:none;border-top:1px solid {theme["border"]};">',
        unsafe_allow_html=True,
    )


def render_sidebar(theme: dict[str, str]) -> None:
    """Render the theme-adaptive sidebar navigation in the required order."""
    with st.sidebar:
        logo_svg = brand_shield_svg(32, accent=theme["accent"], accent2=theme["accent_cyan"])
        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:0.65rem;padding:0.25rem 0.25rem 0.85rem 0.25rem;
                        border-bottom:1px solid {theme['sidebar_border']};margin-bottom:0.85rem;">
                {logo_svg}
                <div>
                    <div style="font-size:0.96rem;font-weight:700;color:{theme['sidebar_text']};line-height:1.2;">
                        {html.escape(APP_SHORT_NAME)}
                    </div>
                    <div style="font-size:0.72rem;color:{theme['sidebar_muted']};">Call Risk Analyzer</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f'<div style="font-size:0.7rem;text-transform:uppercase;letter-spacing:0.08em;'
            f'color:{theme["sidebar_muted"]};font-weight:700;padding:0 0.4rem 0.4rem 0.4rem;">Navigation</div>',
            unsafe_allow_html=True,
        )

        for key, label in NAV_ITEMS:
            if st.button(label, key=f"nav_{key}", use_container_width=True):
                st.session_state["allow_homepage_call_analysis"] = False
                navigate_to(key, doc_subpage=None)
                st.rerun()

        st.markdown(
            f'<div style="margin-top:1.1rem;padding-top:0.85rem;border-top:1px solid {theme["sidebar_border"]};">',
            unsafe_allow_html=True,
        )
        user = st.session_state.get("auth_user")
        if user:
            status_text = f"Signed in: {user['full_name']}"
        elif st.session_state.get("guest_mode"):
            status_text = "Guest Access (History Restricted)"
        else:
            status_text = "Signed out (Login for History)"
        mode_text = "Dark Mode" if theme["name"] == "dark" else "Light Mode"
        st.markdown(
            f"""
            <div style="background:{theme['sidebar_surface']};border:1px solid {theme['sidebar_border']};
                        border-radius:10px;padding:0.65rem 0.75rem;font-size:0.78rem;color:{theme['sidebar_text']};">
                <div style="font-weight:600;color:{theme['sidebar_text']};">{html.escape(status_text)}</div>
                <div style="color:{theme['sidebar_muted']};margin-top:0.18rem;">Theme: {mode_text}</div>
            </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_themed_table(rows: list[dict[str, Any]], theme: dict[str, str]) -> None:
    """Render a responsive HTML table that adapts cleanly to Light and Dark Mode."""
    if not rows:
        return
    headers = list(rows[0].keys())
    head_html = "".join(f"<th>{html.escape(str(h))}</th>" for h in headers)
    body_rows = []
    for row in rows:
        cells = "".join(f"<td>{html.escape(str(row.get(h, '')))}</td>" for h in headers)
        body_rows.append(f"<tr>{cells}</tr>")
    st.markdown(
        f"""
        <div class="pg-table-wrap">
            <table class="pg-table">
                <thead><tr>{head_html}</tr></thead>
                <tbody>{"".join(body_rows)}</tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_risk_badge(classification: str, theme: dict[str, str]) -> str:
    """Return an HTML risk badge with icon + label (not relying on color alone)."""
    bg, fg, border = risk_colors(classification, theme)
    lower = (classification or "").lower()
    if "high" in lower:
        icon = svg_icon("alert_triangle", size=14, color=fg)
        level_tag = "HIGH RISK"
    elif "medium" in lower:
        icon = svg_icon("info", size=14, color=fg)
        level_tag = "MEDIUM RISK"
    else:
        icon = svg_icon("check_circle", size=14, color=fg)
        level_tag = "LOW RISK"

    return (
        f'<span class="pg-badge" style="background:{bg};color:{fg};border:1px solid {border};">'
        f'{icon}<span>{html.escape(level_tag)}</span></span>'
    )


def render_risk_gauge(score: int, classification: str, theme: dict[str, str]) -> go.Figure:
    """Create a themed Plotly risk gauge from 0 to 100."""
    _, fg, _ = risk_colors(classification, theme)
    if theme["name"] == "dark":
        zone_low = "rgba(16, 185, 129, 0.25)"
        zone_med = "rgba(245, 158, 11, 0.25)"
        zone_high = "rgba(239, 68, 68, 0.25)"
        bar_bg = "#162442"
    else:
        zone_low = "#D1FAE5"
        zone_med = "#FEF3C7"
        zone_high = "#FEE2E2"
        bar_bg = "#E2E8F0"

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": " / 100", "font": {"size": 28, "color": theme["text_primary"]}},
            title={"text": f"Assessed Risk Score ({classification})", "font": {"size": 14, "color": theme["text_secondary"]}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": theme["text_muted"]},
                "bar": {"color": fg, "thickness": 0.28},
                "bgcolor": bar_bg,
                "borderwidth": 1,
                "bordercolor": theme["border"],
                "steps": [
                    {"range": [0, 30], "color": zone_low},
                    {"range": [30, 60], "color": zone_med},
                    {"range": [60, 100], "color": zone_high},
                ],
                "threshold": {
                    "line": {"color": fg, "width": 3},
                    "thickness": 0.78,
                    "value": score,
                },
            },
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=255,
        margin=dict(l=22, r=22, t=46, b=16),
        font=dict(family="Inter, sans-serif", color=theme["text_primary"]),
    )
    return fig


def render_page_title(title: str, subtitle: str, icon_name: str, theme: dict[str, str]) -> None:
    """Render a consistent section page header."""
    icon_html = svg_icon(icon_name, size=24, color=theme["accent"])
    st.markdown(
        f"""
        <div style="display:flex;align-items:flex-start;gap:0.75rem;margin-bottom:1.1rem;">
            <div style="width:42px;height:42px;border-radius:11px;background:{theme['accent_soft']};
                        border:1px solid {theme['border']};display:flex;align-items:center;
                        justify-content:center;flex-shrink:0;">
                {icon_html}
            </div>
            <div>
                <h2 style="margin:0;font-size:1.45rem;font-weight:700;color:{theme['text_primary']};">
                    {html.escape(title)}
                </h2>
                <p style="margin:0.2rem 0 0 0;font-size:0.92rem;color:{theme['text_muted']};">
                    {html.escape(subtitle)}
                </p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_privacy_shield_status(record: dict[str, Any], theme: dict[str, str]) -> None:
    """Render Privacy Shield protection summary without displaying any raw PII."""
    priv = record.get("privacy_summary") or {}
    enabled = bool(priv.get("enabled", True))
    status_label = str(priv.get("status", "Active — Protected Transcript Analyzed"))
    detected_cnt = int(priv.get("items_detected", 0))
    redacted_cnt = int(priv.get("items_redacted", 0))
    protected_types = priv.get("protected_types") or []
    types_str = ", ".join(protected_types) if protected_types else "No personal identifiers detected"
    used_redacted = "Yes (Protected Transcript)" if priv.get("used_redacted_transcript", True) else "No"
    limitation = str(priv.get("limitations_note", PRIVACY_LIMITATIONS_TEXT))

    badge_bg = theme["low_bg"] if enabled else theme["med_bg"]
    badge_fg = theme["low_fg"] if enabled else theme["med_fg"]
    badge_border = theme["low_border"] if enabled else theme["med_border"]

    st.markdown(
        f"""
        <div class="pg-card" style="border-left:4px solid {badge_fg};margin-bottom:1rem;">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;">
                <div style="display:flex;align-items:center;gap:0.55rem;font-weight:700;color:{theme['text_primary']};">
                    {svg_icon("lock", size=18, color=badge_fg)}
                    <span>PRIVACY SHIELD – Personal Information Protection</span>
                </div>
                <span class="pg-badge" style="background:{badge_bg};color:{badge_fg};border:1px solid {badge_border};font-size:0.75rem;">
                    {html.escape(status_label)}
                </span>
            </div>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:0.75rem;margin-top:0.85rem;">
                <div style="background:{theme['surface_alt']};border:1px solid {theme['border']};border-radius:10px;padding:0.65rem 0.8rem;">
                    <div style="font-size:0.72rem;color:{theme['text_muted']};font-weight:600;text-transform:uppercase;">PII Items Detected</div>
                    <div style="font-size:0.95rem;font-weight:700;color:{theme['text_primary']};margin-top:0.15rem;">{detected_cnt}</div>
                </div>
                <div style="background:{theme['surface_alt']};border:1px solid {theme['border']};border-radius:10px;padding:0.65rem 0.8rem;">
                    <div style="font-size:0.72rem;color:{theme['text_muted']};font-weight:600;text-transform:uppercase;">Items Redacted</div>
                    <div style="font-size:0.95rem;font-weight:700;color:{theme['text_primary']};margin-top:0.15rem;">{redacted_cnt}</div>
                </div>
                <div style="background:{theme['surface_alt']};border:1px solid {theme['border']};border-radius:10px;padding:0.65rem 0.8rem;">
                    <div style="font-size:0.72rem;color:{theme['text_muted']};font-weight:600;text-transform:uppercase;">Redacted Transcript Used</div>
                    <div style="font-size:0.9rem;font-weight:700;color:{theme['text_primary']};margin-top:0.15rem;">{html.escape(used_redacted)}</div>
                </div>
                <div style="background:{theme['surface_alt']};border:1px solid {theme['border']};border-radius:10px;padding:0.65rem 0.8rem;">
                    <div style="font-size:0.72rem;color:{theme['text_muted']};font-weight:600;text-transform:uppercase;">Types Protected</div>
                    <div style="font-size:0.86rem;font-weight:600;color:{theme['text_primary']};margin-top:0.15rem;">{html.escape(types_str)}</div>
                </div>
            </div>
            <div style="margin-top:0.65rem;font-size:0.8rem;color:{theme['text_muted']};line-height:1.5;">
                <strong>Privacy Limitation Notice:</strong> {html.escape(limitation)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_analysis_result_view(
    record: dict[str, Any],
    theme: dict[str, str],
    key_prefix: str = "res",
) -> None:
    """Display risk assessment, Privacy Shield status, highlighted transcript, precautions, and PDF export."""
    score = int(record.get("risk_score", 0))
    classification = str(record.get("risk_classification", "Low Risk"))
    indicators = record.get("indicators", [])
    precautions = record.get("precautions", [])
    call_type = str(record.get("call_type", "Unknown or General"))
    call_type_reason = str(record.get("call_type_reason", ""))
    scoring_reasoning = str(record.get("scoring_reasoning", ""))
    summary_text = record.get("assessment_summary") or summarize_assessment(classification, len(indicators))
    badge_html = render_risk_badge(classification, theme)

    # Privacy Shield Status Section
    render_privacy_shield_status(record, theme)

    # Top Summary Grid: Gauge + Score & Call-Type Cards
    col_gauge, col_summary = st.columns([1.05, 1.35], gap="large")
    with col_gauge:
        st.markdown('<div class="pg-card">', unsafe_allow_html=True)
        st.plotly_chart(
            render_risk_gauge(score, classification, theme),
            use_container_width=True,
            key=f"{key_prefix}_gauge_{record.get('id', 'cur')}",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col_summary:
        created_label = format_timestamp_label(str(record.get("created_at", "")))
        reasoning_block = (
            f'<div style="margin-top:0.45rem;font-size:0.83rem;color:{theme["text_muted"]};">'
            f'<strong>Risk Scoring Basis:</strong> {html.escape(scoring_reasoning)}</div>'
            if scoring_reasoning
            else ""
        )
        st.markdown(
            f"""
            <div class="pg-card">
                <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:0.5rem;">
                    <div style="font-size:0.82rem;font-weight:600;color:{theme['text_muted']};">
                        Analysis ID: <span style="color:{theme['text_primary']};">{html.escape(str(record.get('id', 'N/A')))}</span>
                    </div>
                    {badge_html}
                </div>
                <div style="margin-top:0.85rem;font-size:0.95rem;color:{theme['text_secondary']};line-height:1.6;">
                    {html.escape(summary_text)}
                </div>
                <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:0.75rem;margin-top:1rem;">
                    <div style="background:{theme['surface_alt']};border:1px solid {theme['border']};border-radius:10px;padding:0.7rem 0.85rem;">
                        <div style="font-size:0.74rem;color:{theme['text_muted']};font-weight:600;text-transform:uppercase;">Call Type</div>
                        <div style="font-size:0.94rem;font-weight:700;color:{theme['text_primary']};margin-top:0.2rem;">{html.escape(call_type)}</div>
                    </div>
                    <div style="background:{theme['surface_alt']};border:1px solid {theme['border']};border-radius:10px;padding:0.7rem 0.85rem;">
                        <div style="font-size:0.74rem;color:{theme['text_muted']};font-weight:600;text-transform:uppercase;">Indicators Detected</div>
                        <div style="font-size:0.94rem;font-weight:700;color:{theme['text_primary']};margin-top:0.2rem;">{len(indicators)} Unique Rule(s)</div>
                    </div>
                    <div style="background:{theme['surface_alt']};border:1px solid {theme['border']};border-radius:10px;padding:0.7rem 0.85rem;">
                        <div style="font-size:0.74rem;color:{theme['text_muted']};font-weight:600;text-transform:uppercase;">Analyzed At</div>
                        <div style="font-size:0.86rem;font-weight:600;color:{theme['text_primary']};margin-top:0.2rem;">{html.escape(created_label or 'Just now')}</div>
                    </div>
                </div>
                <div style="margin-top:0.75rem;font-size:0.83rem;color:{theme['text_muted']};">
                    <strong>Call-Type Basis:</strong> {html.escape(call_type_reason)}
                </div>
                {reasoning_block}
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.9rem;'></div>", unsafe_allow_html=True)

    # Highlighted Protected Transcript & PDF Download
    col_t_head, col_pdf = st.columns([3.2, 1.2], vertical_alignment="center")
    with col_t_head:
        st.markdown("### Privacy-Protected Call Transcription")
    with col_pdf:
        pdf_bytes = generate_pdf_report(record)
        st.download_button(
            label="Download PDF Report",
            data=pdf_bytes,
            file_name=f"phishguard_report_{record.get('id', 'analysis')}.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True,
            key=f"{key_prefix}_pdf_{record.get('id', 'cur')}",
        )

    highlighted_html = render_highlighted_transcript_html(
        str(record.get("transcript", "")),
        indicators,
    )
    st.markdown(f'<div class="pg-transcript-box">{highlighted_html}</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:1.1rem;'></div>", unsafe_allow_html=True)

    # Suspicious Indicators + Recommended Precautions
    col_ind, col_prec = st.columns([1.35, 1.0], gap="large")
    with col_ind:
        st.markdown("### Suspicious Phrases & Contributions")
        if indicators:
            for ind in indicators:
                sev = str(ind.get("severity", "Low"))
                sev_bg, sev_fg, sev_border = risk_colors(f"{sev} Risk", theme)
                occ = int(ind.get("occurrence_count", 1))
                contrib = float(ind.get("contribution_pct", 0.0))
                contrib_str = f" · {contrib:.0f}% share" if contrib else ""
                occ_note = f" · {occ} occurrences (counted once)" if occ > 1 else ""
                st.markdown(
                    f"""
                    <div class="pg-card" style="margin-bottom:0.75rem;padding:1rem 1.1rem;">
                        <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;flex-wrap:wrap;">
                            <span style="font-size:0.82rem;font-weight:700;color:{theme['accent']};">
                                {html.escape(str(ind.get('category', '')))}
                            </span>
                            <span class="pg-badge" style="background:{sev_bg};color:{sev_fg};border:1px solid {sev_border};font-size:0.74rem;">
                                +{int(ind.get('weight', 0))} pts{contrib_str} · {html.escape(sev)}
                            </span>
                        </div>
                        <div style="margin-top:0.45rem;font-size:0.96rem;font-weight:700;color:{theme['text_primary']};">
                            Flagged phrase: "{html.escape(str(ind.get('matched_phrase', '')))}"
                            <span style="font-size:0.78rem;font-weight:500;color:{theme['text_muted']};">{occ_note}</span>
                        </div>
                        <div style="margin-top:0.35rem;font-size:0.88rem;color:{theme['text_secondary']};line-height:1.55;">
                            {html.escape(str(ind.get('explanation', '')))}
                        </div>
                        <div style="margin-top:0.5rem;padding:0.5rem 0.7rem;border-radius:8px;background:{theme['surface_alt']};
                                    border:1px solid {theme['border']};font-size:0.82rem;color:{theme['text_muted']};">
                            <strong>Transcript excerpt:</strong> "{html.escape(str(ind.get('excerpt', '')))}"
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                f"""
                <div class="pg-card">
                    <div style="display:flex;align-items:center;gap:0.6rem;color:{theme['low_fg']};font-weight:700;">
                        {svg_icon("check_circle", size=18, color=theme['low_fg'])}
                        <span>No major suspicious phrases detected</span>
                    </div>
                    <p style="margin:0.45rem 0 0 0;font-size:0.88rem;color:{theme['text_secondary']};">
                        None of the weighted phishing indicator patterns matched in non-advisory context.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_prec:
        st.markdown("### Recommended Precautions")
        items_html = "".join(
            f'<li style="margin-bottom:0.55rem;color:{theme["text_secondary"]};font-size:0.9rem;line-height:1.55;">'
            f'{html.escape(str(p))}</li>'
            for p in precautions
        )
        st.markdown(
            f"""
            <div class="pg-card">
                <div style="display:flex;align-items:center;gap:0.55rem;margin-bottom:0.65rem;font-weight:700;color:{theme['text_primary']};">
                    {svg_icon("shield_logo", size=18, color=theme['accent'])}
                    <span>Verification &amp; Safety Guidance</span>
                </div>
                <ul style="padding-left:1.15rem;margin:0;">{items_html}</ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        f'<div class="pg-disclaimer">{html.escape(DISCLAIMER_TEXT)}</div>',
        unsafe_allow_html=True,
    )

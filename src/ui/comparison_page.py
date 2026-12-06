"""Multi-Call Comparison page: side-by-side comparison of saved call analyses."""

from __future__ import annotations

import html

import plotly.graph_objects as go
import streamlit as st

from src.database import list_analyses
from src.icons import svg_icon
from src.risk_engine import format_timestamp_label, summarize_assessment
from src.theme import risk_colors, style_plotly_figure
from src.ui.components import (
    render_page_title,
    render_risk_badge,
    render_themed_table,
    render_top_header,
)
from src.ui.dashboard import render_empty_analytics_state


def render_comparison_page(theme: dict[str, str]) -> None:
    """Allow users to select two or more saved analyses and compare their risk profiles."""
    user = st.session_state.get("auth_user")
    render_top_header(theme, show_brand=True)
    render_page_title(
        "Multi-Call Comparison",
        "Compare risk scores, classifications, indicator categories, call types, and summaries side-by-side.",
        "comparison",
        theme,
    )

    records = list_analyses(sort_by="newest", username=user["username"] if user else None)
    if len(records) < 2:
        render_empty_analytics_state(
            theme,
            "At Least 2 Analyzed Calls Required",
            "Analyze at least two call recordings to compare their risk scores, indicator categories, "
            "and classifications side-by-side.",
            key_prefix="cmp",
        )
        return

    option_map = {
        f"{r['id']} · {r['filename']} ({r['risk_score']}/100)": r for r in records
    }
    labels = list(option_map.keys())
    default_selection = labels[: min(3, len(labels))]

    selected_labels = st.multiselect(
        "Select 2 or more analyzed calls to compare",
        options=labels,
        default=default_selection,
        key="cmp_multiselect",
    )

    if len(selected_labels) < 2:
        st.info("Select at least 2 calls above to display comparison cards, table, and chart.")
        return

    selected_records = [option_map[lbl] for lbl in selected_labels]
    highest_record = max(selected_records, key=lambda r: (int(r["risk_score"]), int(r["indicator_count"])))

    st.markdown(
        f"""
        <div class="pg-card" style="border-left:4px solid {theme['high_fg']};margin-bottom:1rem;">
            <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:0.6rem;">
                <div style="display:flex;align-items:center;gap:0.6rem;">
                    {svg_icon("alert_triangle", size=20, color=theme["high_fg"])}
                    <div>
                        <div style="font-size:0.78rem;text-transform:uppercase;font-weight:700;color:{theme['text_muted']};">
                            Highest Assessed Risk Among Selected Calls
                        </div>
                        <div style="font-size:1.05rem;font-weight:700;color:{theme['text_primary']};">
                            {html.escape(highest_record['filename'])} ({html.escape(highest_record['id'])}) —
                            Score {highest_record['risk_score']} / 100
                        </div>
                    </div>
                </div>
                {render_risk_badge(highest_record['risk_classification'], theme)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    card_cols = st.columns(min(len(selected_records), 3), gap="medium")
    for idx, rec in enumerate(selected_records):
        col = card_cols[idx % len(card_cols)]
        _, fg, _ = risk_colors(rec["risk_classification"], theme)
        is_highest = rec["id"] == highest_record["id"]
        border_style = f"2px solid {theme['high_fg']}" if is_highest else f"1px solid {theme['border']}"
        cats = sorted({ind.get("category", "") for ind in rec.get("indicators", []) if ind.get("category")})
        cats_str = ", ".join(cats) if cats else "None"
        summary = summarize_assessment(rec["risk_classification"], int(rec["indicator_count"]))
        with col:
            st.markdown(
                f"""
                <div class="pg-card" style="border:{border_style};margin-bottom:0.9rem;">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:0.4rem;">
                        <span style="font-size:0.76rem;font-weight:700;color:{theme['text_muted']};">{html.escape(rec['id'])}</span>
                        {render_risk_badge(rec['risk_classification'], theme)}
                    </div>
                    <div style="font-size:0.98rem;font-weight:700;color:{theme['text_primary']};margin-top:0.55rem;word-break:break-all;">
                        {html.escape(rec['filename'])}
                    </div>
                    <div style="font-size:1.75rem;font-weight:800;color:{fg};margin:0.45rem 0 0.25rem 0;">
                        {rec['risk_score']} <span style="font-size:0.9rem;color:{theme['text_muted']};font-weight:600;">/ 100</span>
                    </div>
                    <div style="font-size:0.83rem;color:{theme['text_secondary']};line-height:1.55;">
                        <strong>Call Type:</strong> {html.escape(rec['call_type'])}<br/>
                        <strong>Categories:</strong> {html.escape(cats_str)}<br/>
                        <strong>Analyzed:</strong> {html.escape(format_timestamp_label(rec['created_at']))}
                    </div>
                    <div style="margin-top:0.5rem;font-size:0.8rem;color:{theme['text_muted']};line-height:1.45;">
                        {html.escape(summary)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Risk Score (0–100)",
            x=[f"{r['filename']} ({r['id'][-6:]})" for r in selected_records],
            y=[r["risk_score"] for r in selected_records],
            marker_color=theme["accent"],
            text=[r["risk_score"] for r in selected_records],
            textposition="auto",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Suspicious Indicators (×10 scale)",
            x=[f"{r['filename']} ({r['id'][-6:]})" for r in selected_records],
            y=[r["indicator_count"] * 10 for r in selected_records],
            marker_color=theme["accent_cyan"],
            text=[f"{r['indicator_count']} ind." for r in selected_records],
            textposition="auto",
        )
    )
    fig.update_layout(
        barmode="group",
        title="Side-by-Side Risk Score & Indicator Comparison",
        xaxis_title="Selected Calls",
        yaxis_title="Score / Scaled Indicator Count",
        yaxis=dict(range=[0, 110]),
    )
    style_plotly_figure(fig, theme, height=350)
    st.plotly_chart(fig, use_container_width=True, key="cmp_chart")

    st.markdown("### Comparison Table")
    cmp_rows = [
        {
            "Analysis ID": r["id"],
            "File / Identifier": r["filename"],
            "Risk Score": f"{r['risk_score']} / 100",
            "Classification": r["risk_classification"],
            "Call Type": r["call_type"],
            "Indicator Categories": ", ".join(
                sorted({ind.get("category", "") for ind in r.get("indicators", []) if ind.get("category")})
            ) or "None",
            "Analysis Summary": summarize_assessment(r["risk_classification"], int(r["indicator_count"])),
        }
        for r in selected_records
    ]
    render_themed_table(cmp_rows, theme)

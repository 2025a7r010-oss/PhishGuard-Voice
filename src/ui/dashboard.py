"""Dashboard page: live KPIs, risk distribution, timeline, recent activity with View Result, and quick CTA."""

from __future__ import annotations

import html

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analytics import build_records_dataframe, compute_dashboard_metrics
from src.database import list_analyses
from src.icons import svg_icon
from src.risk_engine import format_timestamp_label
from src.theme import style_plotly_figure
from src.ui.components import (
    navigate_to,
    render_page_title,
    render_themed_table,
    render_top_header,
)


def render_empty_analytics_state(theme: dict[str, str], title: str, message: str, key_prefix: str = "empty") -> None:
    """Render a clean empty state guiding the user to perform the first analysis."""
    icon_html = svg_icon("call_analysis", size=34, color=theme["accent"])
    st.markdown(
        f"""
        <div class="pg-empty-state">
            <div style="width:62px;height:62px;margin:0 auto 1rem auto;border-radius:16px;
                        background:{theme['accent_soft']};border:1px solid {theme['border']};
                        display:flex;align-items:center;justify-content:center;">
                {icon_html}
            </div>
            <h3 style="margin:0 0 0.45rem 0;color:{theme['text_primary']};font-size:1.18rem;">
                {html.escape(title)}
            </h3>
            <p style="max-width:520px;margin:0 auto;color:{theme['text_secondary']};font-size:0.92rem;line-height:1.6;">
                {html.escape(message)}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:0.9rem;'></div>", unsafe_allow_html=True)
    _, col_btn, _ = st.columns([2, 1.5, 2])
    with col_btn:
        if st.button("Analyze a Call", key=f"{key_prefix}_first_call_btn", type="primary", use_container_width=True):
            navigate_to("call_analysis")
            st.rerun()


def render_dashboard_page(theme: dict[str, str]) -> None:
    """Render the operational Dashboard from saved SQLite analysis records."""
    user = st.session_state.get("auth_user")
    render_top_header(theme, show_brand=True)

    col_title, col_cta = st.columns([3.6, 1.2], vertical_alignment="center")
    with col_title:
        render_page_title(
            "Security Dashboard",
            "Overview of analyzed calls, risk trends, phishing indicators, and recent assessment activity.",
            "dashboard",
            theme,
        )
    with col_cta:
        if st.button("Analyze a Call", key="dash_quick_analyze_btn", type="primary", use_container_width=True):
            navigate_to("call_analysis")
            st.rerun()

    records = list_analyses(sort_by="newest", username=user["username"] if user else None)
    if not records:
        render_empty_analytics_state(
            theme,
            "No calls analyzed yet. Upload your first recorded call to begin.",
            "Upload a recorded WAV, MP3, or M4A call in Call Analysis to run local transcription, "
            "Privacy Shield redaction, and phishing risk scoring.",
            key_prefix="dash",
        )
        return

    metrics = compute_dashboard_metrics(records)
    df = build_records_dataframe(records)

    kpis = [
        ("Total Calls Analyzed", str(metrics["total_calls"]), "Saved in SQLite", theme["text_primary"]),
        ("Low-Risk Calls", str(metrics["low_risk_count"]), "Score 0–30", theme["low_fg"]),
        ("Medium-Risk Calls", str(metrics["medium_risk_count"]), "Score 31–60", theme["med_fg"]),
        ("High-Risk Calls", str(metrics["high_risk_count"]), "Score 61–100", theme["high_fg"]),
        ("Average Risk Score", f"{metrics['avg_risk_score']:.1f}", "Out of 100", theme["accent"]),
    ]
    kpi_cols = st.columns(5, gap="medium")
    for col, (label, val, sub, val_color) in zip(kpi_cols, kpis):
        with col:
            st.markdown(
                f"""
                <div class="pg-kpi">
                    <div class="pg-kpi-label">{label}</div>
                    <div class="pg-kpi-value" style="color:{val_color};">{val}</div>
                    <div class="pg-kpi-sub">{sub}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:1.1rem;'></div>", unsafe_allow_html=True)

    c1, c2 = st.columns(2, gap="large")
    color_map = {
        "Low Risk": theme["low_fg"],
        "Medium Risk": theme["med_fg"],
        "High Risk": theme["high_fg"],
    }

    with c1:
        dist = metrics["risk_distribution"]
        fig_pie = go.Figure(
            data=[
                go.Pie(
                    labels=list(dist.keys()),
                    values=list(dist.values()),
                    hole=0.56,
                    marker=dict(colors=[color_map[k] for k in dist.keys()]),
                    textinfo="label+value",
                )
            ]
        )
        fig_pie.update_layout(title="Risk Distribution")
        style_plotly_figure(fig_pie, theme, height=330)
        st.plotly_chart(fig_pie, use_container_width=True, key="dash_risk_pie")

    with c2:
        cat_labels = ["Low Risk", "Medium Risk", "High Risk"]
        cat_counts = [metrics["risk_distribution"][lbl] for lbl in cat_labels]
        fig_bar = go.Figure(
            data=[
                go.Bar(
                    x=cat_labels,
                    y=cat_counts,
                    marker_color=[color_map[lbl] for lbl in cat_labels],
                    text=cat_counts,
                    textposition="auto",
                )
            ]
        )
        fig_bar.update_layout(
            title="Risk Classification Breakdown",
            xaxis_title="Risk Category",
            yaxis_title="Number of Calls",
        )
        style_plotly_figure(fig_bar, theme, height=330)
        st.plotly_chart(fig_bar, use_container_width=True, key="dash_risk_bar")

    daily = (
        df.groupby("date", as_index=False)
        .agg(calls=("id", "count"), avg_score=("risk_score", "mean"))
        .sort_values("date")
    )
    fig_time = px.bar(
        daily,
        x="date",
        y="calls",
        text="calls",
        title="Call-Analysis Activity Over Time",
        labels={"date": "Analysis Date", "calls": "Calls Analyzed"},
    )
    fig_time.update_traces(marker_color=theme["accent"], textposition="outside")
    style_plotly_figure(fig_time, theme, height=300)
    st.plotly_chart(fig_time, use_container_width=True, key="dash_timeline")

    # Combined Analytics Insights: Risk Trends, Call-Type Distribution & Common Phishing Indicators
    a1, a2 = st.columns([1.3, 1.0], gap="large")
    with a1:
        if len(df) < 2:
            st.info("Analyze at least 2 calls to observe multi-call risk trends over time.")
        fig_trend = go.Figure()
        fig_trend.add_trace(
            go.Scatter(
                x=df["created_at"].str.slice(0, 19).str.replace("T", " "),
                y=df["risk_score"],
                mode="lines+markers",
                name="Risk Score",
                line=dict(color=theme["accent"], width=2.5),
                marker=dict(
                    size=9,
                    color=[color_map.get(c, theme["accent"]) for c in df["risk_classification"]],
                ),
                text=df["filename"],
                hovertemplate="<b>%{text}</b><br>Score: %{y}/100<br>Time: %{x}<extra></extra>",
            )
        )
        fig_trend.add_hline(y=30, line_dash="dot", line_color=theme["low_fg"], annotation_text="Low/Med (30)")
        fig_trend.add_hline(y=60, line_dash="dot", line_color=theme["high_fg"], annotation_text="Med/High (60)")
        fig_trend.update_layout(
            title="Risk Trends Over Time",
            xaxis_title="Analysis Timestamp",
            yaxis_title="Risk Score (0–100)",
            yaxis=dict(range=[0, 105]),
        )
        style_plotly_figure(fig_trend, theme, height=320)
        st.plotly_chart(fig_trend, use_container_width=True, key="dash_risk_trend")

    with a2:
        ct_dist = metrics["call_type_distribution"]
        fig_ct = px.pie(
            names=list(ct_dist.keys()),
            values=list(ct_dist.values()),
            hole=0.45,
            title="Call-Type Distribution",
        )
        style_plotly_figure(fig_ct, theme, height=320)
        st.plotly_chart(fig_ct, use_container_width=True, key="dash_call_types")

    cat_dist = metrics["category_distribution"]
    if cat_dist:
        fig_cat = go.Figure(
            data=[
                go.Bar(
                    x=list(cat_dist.values()),
                    y=list(cat_dist.keys()),
                    orientation="h",
                    marker_color=theme["accent_cyan"],
                    text=list(cat_dist.values()),
                    textposition="auto",
                )
            ]
        )
        fig_cat.update_layout(
            title="Common Phishing Indicators",
            xaxis_title="Detection Count",
            yaxis_title="",
            yaxis=dict(autorange="reversed"),
        )
        style_plotly_figure(fig_cat, theme, height=300)
        st.plotly_chart(fig_cat, use_container_width=True, key="dash_common_indicators")
    else:
        st.info("No phishing indicators have been flagged in the saved calls yet.")

    # Recent Analysis Activity + View Result Action
    st.markdown("### Recent Analysis Activity")
    recent_slice = records[:6]
    recent_rows = [
        {
            "Analysis ID": r["id"],
            "File / Identifier": r["filename"],
            "Analysis Date": format_timestamp_label(r["created_at"]),
            "Risk Score": f"{r['risk_score']} / 100",
            "Classification": r["risk_classification"],
            "Call Type": r["call_type"],
        }
        for r in recent_slice
    ]
    render_themed_table(recent_rows, theme)

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
    col_pick, col_view = st.columns([3.4, 1.2], vertical_alignment="bottom")
    recent_map = {f"{r['id']} — {r['filename']} ({r['risk_classification']})": r["id"] for r in recent_slice}
    with col_pick:
        picked = st.selectbox("Open Recent Result", options=list(recent_map.keys()), key="dash_recent_select")
    with col_view:
        if st.button("View Result", key="dash_view_result_btn", type="primary", use_container_width=True):
            st.session_state["hist_target_id"] = recent_map[picked]
            navigate_to("history")
            st.rerun()

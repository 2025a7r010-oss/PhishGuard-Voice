"""Application Home page: PhishGuard Voice overview, Analyze a Call CTA, and pipeline visual."""

from __future__ import annotations

import streamlit as st

from src.icons import svg_icon, waveform_banner_svg
from src.ui.components import navigate_to, toggle_theme


def render_home_page(theme: dict[str, str]) -> None:
    """Render the existing internal application Home page (separate from Public Landing Page)."""
    # Top-right Login/Account button and compact circular theme icon control
    _, col_login, col_theme_icon = st.columns([7.2, 2.0, 0.8], vertical_alignment="center")
    with col_login:
        user = st.session_state.get("auth_user")
        if user:
            if st.button(
                f"Account: {user['username']}",
                key="home_account_btn",
                use_container_width=True,
                help="Manage account or log out",
            ):
                navigate_to("login")
                st.rerun()
        else:
            if st.button("Login", key="home_login_btn", use_container_width=True, help="Open Login page"):
                st.session_state["auth_notice"] = None
                navigate_to("login")
                st.rerun()
    with col_theme_icon:
        next_mode_label = "Switch to Light Mode" if theme["name"] == "dark" else "Switch to Dark Mode"
        icon_token = ":material/light_mode:" if theme["name"] == "dark" else ":material/dark_mode:"
        if st.button("", icon=icon_token, key="home_app_theme_icon", help=next_mode_label):
            toggle_theme()
            st.rerun()

    waveform_svg = waveform_banner_svg(accent=theme["accent"], secondary=theme["accent_cyan"], height=122)
    arrow_svg = svg_icon("arrow_right", size=14, color=theme["accent"])

    st.markdown(
        f"""
        <div class="pg-hero">
            <div class="pg-hero-grid">
                <div>
                    <h1 class="pg-hero-title">PhishGuard Voice</h1>
                    <p class="pg-hero-desc">
                        Analyze recorded telephone conversations, protect personal information with Privacy Shield,
                        identify potential phishing indicators, and review transparent 0–100 risk assessments locally.
                    </p>
                    <div class="pg-hero-pills">
                        <div style="background:{theme['surface']};border:1px solid {theme['border']};border-radius:12px;padding:0.75rem 0.9rem;">
                            <div style="font-size:0.73rem;color:{theme['text_muted']};font-weight:600;text-transform:uppercase;">Detection Scope</div>
                            <div style="font-size:0.95rem;font-weight:700;color:{theme['text_primary']};margin-top:0.15rem;">7 Threat Categories</div>
                        </div>
                        <div style="background:{theme['surface']};border:1px solid {theme['border']};border-radius:12px;padding:0.75rem 0.9rem;">
                            <div style="font-size:0.73rem;color:{theme['text_muted']};font-weight:600;text-transform:uppercase;">Execution</div>
                            <div style="font-size:0.95rem;font-weight:700;color:{theme['text_primary']};margin-top:0.15rem;">Local &amp; Private</div>
                        </div>
                        <div style="background:{theme['surface']};border:1px solid {theme['border']};border-radius:12px;padding:0.75rem 0.9rem;">
                            <div style="font-size:0.73rem;color:{theme['text_muted']};font-weight:600;text-transform:uppercase;">Output</div>
                            <div style="font-size:0.95rem;font-weight:700;color:{theme['text_primary']};margin-top:0.15rem;">PDF &amp; Analytics</div>
                        </div>
                    </div>
                </div>
                <div style="background:{theme['surface']};border:1px solid {theme['border']};border-radius:18px;
                            padding:1.7rem;box-shadow:{theme['shadow_md']};">
                    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:1rem;">
                        <span style="font-size:0.86rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;
                                     color:{theme['accent']};">Local Audio &amp; Privacy Pipeline</span>
                        <span style="font-size:0.82rem;color:{theme['text_muted']};font-weight:600;">WAV · MP3 · M4A</span>
                    </div>
                    <div style="background:{theme['surface_alt']};border:1px solid {theme['border']};
                                border-radius:14px;padding:1.15rem 1.25rem;margin-bottom:1.05rem;">
                        {waveform_svg}
                    </div>
                    <div style="display:flex;align-items:center;justify-content:space-between;gap:0.45rem;
                                background:{theme['surface_alt']};border:1px solid {theme['border']};
                                border-radius:12px;padding:0.7rem 0.95rem;margin-bottom:1rem;flex-wrap:wrap;">
                        <span style="font-size:0.83rem;font-weight:700;color:{theme['text_primary']};">1. Speech-to-Text</span>
                        {arrow_svg}
                        <span style="font-size:0.83rem;font-weight:700;color:{theme['low_fg']};">2. Privacy Shield</span>
                        {arrow_svg}
                        <span style="font-size:0.83rem;font-weight:700;color:{theme['accent']};">3. Risk Score</span>
                    </div>
                    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:0.75rem;">
                        <div style="background:{theme['surface_alt']};border:1px solid {theme['border']};
                                    border-radius:12px;padding:0.85rem 0.9rem;">
                            <div style="font-size:0.76rem;color:{theme['text_muted']};font-weight:600;">Speech Engine</div>
                            <div style="font-size:0.98rem;font-weight:700;color:{theme['text_primary']};margin-top:0.2rem;">Local Whisper</div>
                        </div>
                        <div style="background:{theme['surface_alt']};border:1px solid {theme['border']};
                                    border-radius:12px;padding:0.85rem 0.9rem;">
                            <div style="font-size:0.76rem;color:{theme['text_muted']};font-weight:600;">Privacy Shield</div>
                            <div style="font-size:0.98rem;font-weight:700;color:{theme['low_fg']};margin-top:0.2rem;">PII Redacted</div>
                        </div>
                        <div style="background:{theme['surface_alt']};border:1px solid {theme['border']};
                                    border-radius:12px;padding:0.85rem 0.9rem;">
                            <div style="font-size:0.76rem;color:{theme['text_muted']};font-weight:600;">Risk Scale</div>
                            <div style="font-size:0.98rem;font-weight:700;color:{theme['text_primary']};margin-top:0.2rem;">0–100 Scored</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta_col1, _ = st.columns([1.8, 4.2])
    with cta_col1:
        if st.button("Analyze a Call", key="hero_analyze_btn", type="primary", use_container_width=True):
            st.session_state["allow_homepage_call_analysis"] = True
            navigate_to("call_analysis")
            st.rerun()

    st.markdown("<div style='height:1.0rem;'></div>", unsafe_allow_html=True)

    cards = [
        (
            "call_analysis",
            "Recorded Audio & Speech-to-Text",
            "Upload recorded WAV, MP3, or M4A calls. Local Faster Whisper converts spoken audio into text without transmitting recordings externally.",
        ),
        (
            "lock",
            "Privacy Shield PII Redaction",
            "Automatically detects and masks names, phone numbers, emails, addresses, card/bank accounts, and government IDs while preserving phishing cues.",
        ),
        (
            "file_text",
            "Explainable Risk & PDF Reports",
            "Evaluates 7 social-engineering categories, computes a transparent 0–100 risk score, saves SQLite history, and exports privacy-safe PDF reports.",
        ),
    ]
    cols = st.columns(3, gap="large")
    for col, (icon_name, title, desc) in zip(cols, cards):
        with col:
            icon_html = svg_icon(icon_name, size=24, color=theme["accent"])
            st.markdown(
                f"""
                <div class="pg-card">
                    <div style="width:48px;height:48px;border-radius:12px;background:{theme['accent_soft']};
                                border:1px solid {theme['border']};display:flex;align-items:center;
                                justify-content:center;margin-bottom:1rem;">
                        {icon_html}
                    </div>
                    <div style="font-size:1.1rem;font-weight:700;color:{theme['text_primary']};margin-bottom:0.5rem;">
                        {title}
                    </div>
                    <div style="font-size:0.94rem;color:{theme['text_secondary']};line-height:1.62;">
                        {desc}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

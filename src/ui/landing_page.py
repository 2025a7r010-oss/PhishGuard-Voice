"""Public Landing Page: entry screen before entering the PhishGuard Voice application."""

from __future__ import annotations

import streamlit as st

from src.icons import (
    hero_center_emblem_svg,
    hero_wave_horizon_svg,
    phishguard_mic_shield_svg,
    privacy_lock_shield_svg,
    shield_check_badge_svg,
    suspicious_caller_svg,
)
from src.ui.components import navigate_to, toggle_theme


def render_landing_page(theme: dict[str, str]) -> None:
    """Render the standalone public entry landing page (separate from application Home)."""
    is_dark = theme["name"] == "dark"

    # Landing Header: Top-left PhishGuard logo & name | Top-right icon-only Light/Dark toggle
    col_brand, _, col_toggle = st.columns([4.0, 5.2, 0.8], vertical_alignment="center")
    with col_brand:
        logo_svg = phishguard_mic_shield_svg(size=36)
        brand_fg = "#FFFFFF" if is_dark else "#0F172A"
        brand_cyan = "#38BDF8" if is_dark else "#0284C7"
        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:0.65rem;padding:0;">
                {logo_svg}
                <span style="font-size:1.35rem;font-weight:800;letter-spacing:-0.02em;color:{brand_fg};">
                    Phish<span style="color:{brand_cyan};">Guard</span>
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_toggle:
        theme_icon = ":material/light_mode:" if is_dark else ":material/dark_mode:"
        theme_help = "Switch to Light Mode" if is_dark else "Switch to Dark Mode"
        if st.button("", icon=theme_icon, key="landing_theme_toggle", help=theme_help):
            toggle_theme()
            st.rerun()

    # Central Cybersecurity Hero Illustration & Typography
    center_svg = hero_center_emblem_svg(is_dark=is_dark)
    caller_svg = suspicious_caller_svg(is_dark=is_dark)
    lock_svg = privacy_lock_shield_svg(is_dark=is_dark)
    wave_svg = hero_wave_horizon_svg(is_dark=is_dark)

    st.markdown(
        f"""
        <div class="pg-landing-shell">
            {center_svg}
            <div class="pg-landing-stage">
                <div class="pg-landing-side">{caller_svg}</div>
                <div>
                    <h1 class="pg-landing-title">
                        PhishGuard <span class="pg-landing-title-accent">Voice</span>
                    </h1>
                    <p class="pg-landing-tagline">Your Voice. Your Security.</p>
                    <p class="pg-landing-sub">AI-Based Phishing Call Detection and Risk Analysis.</p>
                </div>
                <div class="pg-landing-side">{lock_svg}</div>
            </div>
            {wave_svg}
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Entry Action Buttons:
    # 1. Create a New Account (largest, primary)
    _, col_reg, _ = st.columns([1.25, 2.5, 1.25])
    with col_reg:
        if st.button(
            "Create a New Account  >",
            key="landing_register_btn",
            type="primary",
            use_container_width=True,
        ):
            st.session_state["auth_notice"] = None
            navigate_to("register")
            st.rerun()

    st.markdown("<div style='height:0.15rem;'></div>", unsafe_allow_html=True)

    # 2. Login (left) & 3. Continue as Guest (right)
    _, col_login, col_guest, _ = st.columns([1.25, 1.22, 1.28, 1.25], gap="medium")
    with col_login:
        if st.button("Login", key="landing_login_btn", use_container_width=True):
            st.session_state["auth_notice"] = None
            navigate_to("login")
            st.rerun()
    with col_guest:
        if st.button("Continue as Guest", key="landing_guest_btn", use_container_width=True):
            st.session_state["guest_mode"] = True
            st.session_state["auth_notice"] = None
            navigate_to("home")
            st.rerun()

    # Bottom Feature Indicators: Privacy Shield | Local Processing | Risk Assessment
    badge_color = "#38BDF8" if is_dark else "#1D4ED8"
    check_svg = shield_check_badge_svg(color=badge_color, size=18)
    st.markdown(
        f"""
        <div class="pg-landing-features">
            <div class="pg-landing-feat-item">{check_svg}<span>Privacy Shield</span></div>
            <div class="pg-landing-feat-sep"></div>
            <div class="pg-landing-feat-item">{check_svg}<span>Local Processing</span></div>
            <div class="pg-landing-feat-sep"></div>
            <div class="pg-landing-feat-item">{check_svg}<span>Risk Assessment</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

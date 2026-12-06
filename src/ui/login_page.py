"""Dedicated Login and Registration pages with PBKDF2-backed SQLite authentication."""

from __future__ import annotations

import html

import streamlit as st

from src.auth import authenticate_user, register_user
from src.icons import svg_icon
from src.ui.components import navigate_to, render_page_title, render_top_header


def _render_security_notes_card(theme: dict[str, str]) -> None:
    st.markdown(
        f"""
        <div class="pg-card">
            <div style="display:flex;align-items:center;gap:0.55rem;font-weight:700;color:{theme['text_primary']};margin-bottom:0.6rem;">
                {svg_icon("shield_logo", size=18, color=theme["accent"])}
                <span>Authentication Security &amp; Scope</span>
            </div>
            <ul style="padding-left:1.1rem;margin:0;color:{theme['text_secondary']};font-size:0.88rem;line-height:1.6;">
                <li style="margin-bottom:0.45rem;">No hardcoded passwords or credentials exist in source code.</li>
                <li style="margin-bottom:0.45rem;">Passwords are salted with 16 random bytes and hashed using 120,000-iteration PBKDF2-HMAC-SHA256 before SQLite storage; plaintext passwords are never stored or logged.</li>
                <li style="margin-bottom:0.45rem;">Authentication is mandatory for Call Analysis, Dashboard, Analytics, Analysis History, Multi-Call Comparison, and Settings.</li>
                <li><strong>Academic Scope Limitation:</strong> This local SQLite session authentication is suited for single-machine academic demonstration and does not provide enterprise OAuth/SSO, multi-tenant isolation, TLS termination, or rate limiting.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_authenticated_account_card(user: dict, theme: dict[str, str]) -> None:
    st.markdown(
        f"""
        <div class="pg-card" style="max-width:580px;">
            <div style="display:flex;align-items:center;gap:0.75rem;margin-bottom:0.8rem;">
                <div style="width:42px;height:42px;border-radius:50%;background:{theme['accent_soft']};
                            border:1px solid {theme['border']};display:flex;align-items:center;justify-content:center;">
                    {svg_icon("user", size=20, color=theme["accent"])}
                </div>
                <div>
                    <div style="font-size:1.05rem;font-weight:700;color:{theme['text_primary']};">
                        {html.escape(user['full_name'])}
                    </div>
                    <div style="font-size:0.84rem;color:{theme['text_muted']};">
                        Signed in as: {html.escape(user['username'])}
                    </div>
                </div>
            </div>
            <p style="font-size:0.88rem;color:{theme['text_secondary']};margin:0;">
                Your session is active. Call Analysis, Dashboard, Analytics, Analysis History, Comparison, and Settings are unlocked for your account.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:0.85rem;'></div>", unsafe_allow_html=True)
    c1, c2, c3, _ = st.columns([1.2, 1.45, 1.35, 1.9])
    with c1:
        if st.button("Logout", key="logout_btn", type="primary", use_container_width=True):
            st.session_state["auth_user"] = None
            st.session_state["guest_mode"] = False
            st.session_state["auth_notice"] = None
            st.session_state["last_analysis_record"] = None
            st.session_state["hist_target_id"] = None
            st.session_state["allow_homepage_call_analysis"] = False
            navigate_to("landing")
            st.rerun()
    with c2:
        if st.button("Go to Dashboard", key="login_dash_btn", use_container_width=True):
            navigate_to("dashboard")
            st.rerun()
    with c3:
        if st.button("Back to Home", key="login_home_btn", use_container_width=True):
            navigate_to("home")
            st.rerun()


def render_login_page(theme: dict[str, str]) -> None:
    """Render the dedicated Login page (separate from Public Landing and Application Home)."""
    has_entered = bool(st.session_state.get("auth_user") or st.session_state.get("guest_mode"))
    if has_entered:
        render_top_header(theme, show_brand=True)
    else:
        if st.button("← Back to Landing Page", key="login_back_landing_btn"):
            navigate_to("landing")
            st.rerun()
    render_page_title(
        "Login to PhishGuard Voice",
        "Sign in with your email or username and password to access Call Analysis and your personal records.",
        "lock",
        theme,
    )

    user = st.session_state.get("auth_user")
    if user:
        _render_authenticated_account_card(user, theme)
        return

    notice = st.session_state.get("auth_notice")
    if notice:
        st.info(notice)

    col_form, col_info = st.columns([1.2, 1.0], gap="large")
    with col_form:
        with st.form("login_form", clear_on_submit=False):
            identifier = st.text_input(
                "Email or Username",
                placeholder="e.g., student@college.edu or student_sec",
                key="login_identifier_input",
            )
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                key="login_password_input",
            )
            submitted = st.form_submit_button("Login", type="primary", use_container_width=True)

        if submitted:
            ok, user_info, msg = authenticate_user(identifier, password)
            if ok and user_info:
                st.session_state["auth_user"] = user_info
                st.session_state["guest_mode"] = False
                st.session_state["auth_notice"] = None
                navigate_to("home")
                st.rerun()
            else:
                st.error(msg)

        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
        c_reg_text, c_reg_btn = st.columns([1.9, 1.3], vertical_alignment="center")
        with c_reg_text:
            st.markdown(
                f'<div style="font-size:0.9rem;color:{theme["text_secondary"]};font-weight:500;">'
                f'New user? Create an account to get started.</div>',
                unsafe_allow_html=True,
            )
        with c_reg_btn:
            if st.button("Register New Account", key="goto_register_btn", use_container_width=True):
                st.session_state["auth_notice"] = None
                navigate_to("register")
                st.rerun()

    with col_info:
        _render_security_notes_card(theme)


def render_register_page(theme: dict[str, str]) -> None:
    """Render the dedicated Registration page for new users."""
    has_entered = bool(st.session_state.get("auth_user") or st.session_state.get("guest_mode"))
    if has_entered:
        render_top_header(theme, show_brand=True)
    else:
        if st.button("← Back to Landing Page", key="reg_back_landing_btn"):
            navigate_to("landing")
            st.rerun()
    render_page_title(
        "Create Account (Registration)",
        "Register a local account to run Call Analysis and securely store your analysis history.",
        "user",
        theme,
    )

    user = st.session_state.get("auth_user")
    if user:
        _render_authenticated_account_card(user, theme)
        return

    col_form, col_info = st.columns([1.2, 1.0], gap="large")
    with col_form:
        with st.form("register_form", clear_on_submit=False):
            full_name = st.text_input(
                "Full Name",
                placeholder="e.g., Aarav Sharma",
                key="reg_fullname_input",
            )
            new_identifier = st.text_input(
                "Email or Username",
                placeholder="e.g., student@college.edu or student_sec",
                key="reg_identifier_input",
            )
            new_password = st.text_input(
                "Password",
                type="password",
                placeholder="Minimum 6 characters",
                key="reg_password_input",
            )
            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Re-enter password",
                key="reg_confirm_input",
            )
            reg_submitted = st.form_submit_button("Create Account", type="primary", use_container_width=True)

        if reg_submitted:
            if new_password != confirm_password:
                st.error("Passwords do not match. Please verify and try again.")
            else:
                ok, msg = register_user(new_identifier, full_name, new_password)
                if ok:
                    auth_ok, user_info, _ = authenticate_user(new_identifier, new_password)
                    if auth_ok and user_info:
                        st.session_state["auth_user"] = user_info
                        st.session_state["guest_mode"] = False
                        st.session_state["auth_notice"] = None
                        navigate_to("home")
                        st.rerun()
                    st.success(msg)
                else:
                    st.error(msg)

        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
        c_log_text, c_log_btn = st.columns([1.9, 1.3], vertical_alignment="center")
        with c_log_text:
            st.markdown(
                f'<div style="font-size:0.9rem;color:{theme["text_secondary"]};font-weight:500;">'
                f'Already have an account?</div>',
                unsafe_allow_html=True,
            )
        with c_log_btn:
            if st.button("Back to Login", key="goto_login_btn", use_container_width=True):
                navigate_to("login")
                st.rerun()

    with col_info:
        _render_security_notes_card(theme)

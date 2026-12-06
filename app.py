"""Main Streamlit application entrypoint for PhishGuard Voice."""

from __future__ import annotations

import streamlit as st

from src.config import (
    APP_NAME,
    DEFAULT_LANGUAGE,
    DEFAULT_WHISPER_MODEL,
    PROTECTED_PAGES,
    PUBLIC_PAGES,
)
from src.database import get_setting, init_db
from src.theme import build_global_css, get_theme
from src.ui.call_analysis import render_call_analysis_page
from src.ui.comparison_page import render_comparison_page
from src.ui.components import render_sidebar
from src.ui.dashboard import render_dashboard_page
from src.ui.history_page import render_history_page
from src.ui.home import render_home_page
from src.ui.landing_page import render_landing_page
from src.ui.login_page import render_login_page, render_register_page
from src.ui.project_documentation import render_project_documentation_page
from src.ui.settings_page import render_settings_page

st.set_page_config(
    page_title=APP_NAME,
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_session_state() -> None:
    """Initialize database and required Streamlit session state defaults once."""
    if not st.session_state.get("db_initialized"):
        init_db()
        st.session_state["db_initialized"] = True

    if "theme" not in st.session_state:
        saved_theme = get_setting("theme", "light")
        st.session_state["theme"] = saved_theme if saved_theme in ("light", "dark") else "light"

    if "whisper_model" not in st.session_state:
        st.session_state["whisper_model"] = get_setting("whisper_model", DEFAULT_WHISPER_MODEL)

    if "whisper_language" not in st.session_state:
        st.session_state["whisper_language"] = get_setting("language", DEFAULT_LANGUAGE)

    if "privacy_shield_enabled" not in st.session_state:
        st.session_state["privacy_shield_enabled"] = (
            get_setting("privacy_shield_enabled", "true").lower() == "true"
        )

    if "mask_filenames" not in st.session_state:
        st.session_state["mask_filenames"] = (
            get_setting("mask_filenames", "false").lower() == "true"
        )

    # Start on the Public Landing Page before entering the application
    st.session_state.setdefault("current_page", "landing")
    st.session_state.setdefault("doc_subpage", None)
    st.session_state.setdefault("auth_user", None)
    st.session_state.setdefault("guest_mode", False)
    st.session_state.setdefault("auth_notice", None)
    st.session_state.setdefault("last_analysis_record", None)
    st.session_state.setdefault("uploader_nonce", 0)
    st.session_state.setdefault("allow_homepage_call_analysis", False)


def _resolve_requested_page() -> str:
    """Resolve current page while blocking direct URL/query bypass of protected routes."""
    query_page = st.query_params.get("page")
    if query_page:
        candidate = str(query_page).strip().lower()
        st.query_params.clear()
        st.session_state["allow_homepage_call_analysis"] = False
        if candidate in PROTECTED_PAGES and not st.session_state.get("auth_user"):
            st.session_state["auth_notice"] = (
                "Authentication required: direct access to protected pages is blocked when logged out."
            )
            st.session_state["current_page"] = "login"
            return "login"
        if candidate in PUBLIC_PAGES or candidate in PROTECTED_PAGES:
            st.session_state["current_page"] = candidate
            return candidate

    requested = st.session_state.get("current_page", "landing")
    if requested in PROTECTED_PAGES and not st.session_state.get("auth_user"):
        st.session_state["auth_notice"] = (
            "Authentication required: please log in to access Analysis History and personal saved records."
        )
        return "login"

    if requested not in PUBLIC_PAGES and requested not in PROTECTED_PAGES:
        return "landing"
    return requested


def main() -> None:
    _init_session_state()
    active_page = _resolve_requested_page()
    theme = get_theme(st.session_state.get("theme", "light"))

    # Hide sidebar on the standalone Public Landing Page (and pre-entry auth screens)
    has_entered_app = bool(st.session_state.get("auth_user") or st.session_state.get("guest_mode"))
    hide_sidebar = active_page == "landing" or (active_page in ("login", "register") and not has_entered_app)

    st.markdown(build_global_css(theme, active_page, hide_sidebar=hide_sidebar), unsafe_allow_html=True)

    if not hide_sidebar:
        render_sidebar(theme)

    routes = {
        "landing": render_landing_page,
        "home": render_home_page,
        "dashboard": render_dashboard_page,
        "call_analysis": render_call_analysis_page,
        "history": render_history_page,
        "comparison": render_comparison_page,
        "settings": render_settings_page,
        "documentation": render_project_documentation_page,
        "login": render_login_page,
        "register": render_register_page,
    }
    page_fn = routes.get(active_page, render_landing_page)
    page_fn(theme)


if __name__ == "__main__":
    main()

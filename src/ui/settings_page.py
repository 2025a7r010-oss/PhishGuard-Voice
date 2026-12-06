"""Settings page: theme, Privacy Shield, audio retention, Whisper prefs, data controls, and CIA triad info."""

from __future__ import annotations

import html
import json

import streamlit as st

from src.config import (
    APP_NAME,
    APP_VERSION,
    CIA_TRIAD_NOTES,
    DEFAULT_LANGUAGE,
    DEFAULT_WHISPER_MODEL,
    LANGUAGE_OPTIONS,
    PRIVACY_LIMITATIONS_TEXT,
    WHISPER_MODELS,
)
from src.database import clear_all_analyses, get_setting, list_analyses, set_setting
from src.icons import svg_icon
from src.ui.components import render_page_title, render_top_header


def render_settings_page(theme: dict[str, str]) -> None:
    """Render application settings, privacy controls, data deletion, and security docs."""
    user = st.session_state.get("auth_user")
    render_top_header(theme, show_brand=True)
    render_page_title(
        "Settings & Privacy Controls",
        "Configure Light/Dark mode, Privacy Shield behavior, audio preferences, data retention, and project details.",
        "settings",
        theme,
    )

    col_left, col_right = st.columns(2, gap="large")

    # Left Column: Theme, Privacy Preferences, Audio Retention & Whisper Settings
    with col_left:
        st.markdown(
            f"""
            <div class="pg-card" style="margin-bottom:0.85rem;">
                <div style="display:flex;align-items:center;gap:0.55rem;font-weight:700;color:{theme['text_primary']};margin-bottom:0.3rem;">
                    {svg_icon("sun" if theme["name"] == "light" else "moon", size=18, color=theme["accent"])}
                    <span>Appearance &amp; Theme Preference</span>
                </div>
                <p style="margin:0;font-size:0.85rem;color:{theme['text_secondary']};">
                    Persisted in SQLite across navigation and restarts.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        current_theme = st.session_state.get("theme", "light")
        selected_theme = st.radio(
            "Interface Theme",
            options=["light", "dark"],
            index=0 if current_theme == "light" else 1,
            format_func=lambda m: "Light Mode" if m == "light" else "Dark Mode",
            horizontal=True,
            key="settings_theme_radio",
        )
        if selected_theme != current_theme:
            st.session_state["theme"] = selected_theme
            set_setting("theme", selected_theme)
            st.rerun()

        st.markdown("<div style='height:0.9rem;'></div>", unsafe_allow_html=True)

        st.markdown(
            f"""
            <div class="pg-card" style="margin-bottom:0.85rem;">
                <div style="display:flex;align-items:center;gap:0.55rem;font-weight:700;color:{theme['text_primary']};margin-bottom:0.3rem;">
                    {svg_icon("lock", size=18, color=theme["low_fg"])}
                    <span>Privacy Shield &amp; Audio Retention</span>
                </div>
                <p style="margin:0;font-size:0.85rem;color:{theme['text_secondary']};line-height:1.55;">
                    <strong>Raw Audio Retention:</strong> Uploaded recordings are written only to an isolated
                    temporary file during transcription and deleted immediately afterward (0 permanent raw audio stored).<br/>
                    <strong>External Data Sharing:</strong> Disabled. Transcription and PII redaction execute locally.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        priv_on = st.checkbox(
            "Enable Privacy Shield PII redaction before analysis, SQLite storage & PDF export (Recommended)",
            value=st.session_state.get("privacy_shield_enabled", True),
            key="settings_privacy_checkbox",
        )
        mask_names = st.checkbox(
            "Use privacy-safe generated file identifiers (e.g., call_a1b2c3.wav) instead of original filenames",
            value=st.session_state.get("mask_filenames", False),
            key="settings_mask_filenames_checkbox",
        )
        if st.button("Save Privacy Preferences", key="save_privacy_prefs_btn"):
            st.session_state["privacy_shield_enabled"] = priv_on
            st.session_state["mask_filenames"] = mask_names
            set_setting("privacy_shield_enabled", "true" if priv_on else "false")
            set_setting("mask_filenames", "true" if mask_names else "false")
            st.success("Privacy preferences saved.")

        st.markdown("<div style='height:0.9rem;'></div>", unsafe_allow_html=True)

        current_model = st.session_state.get("whisper_model") or get_setting("whisper_model", DEFAULT_WHISPER_MODEL)
        current_lang = st.session_state.get("whisper_language") or get_setting("language", DEFAULT_LANGUAGE)
        model_choice = st.selectbox(
            "Local Whisper Model Size",
            options=list(WHISPER_MODELS),
            index=list(WHISPER_MODELS).index(current_model) if current_model in WHISPER_MODELS else 1,
            key="settings_whisper_model",
        )
        lang_choice = st.selectbox(
            "Transcription Language",
            options=list(LANGUAGE_OPTIONS),
            index=list(LANGUAGE_OPTIONS).index(current_lang) if current_lang in LANGUAGE_OPTIONS else 0,
            format_func=lambda l: "Auto-Detect Language" if l == "auto" else "English (en)",
            key="settings_whisper_lang",
        )
        if st.button("Save Audio Preferences", key="save_audio_prefs_btn", type="primary"):
            st.session_state["whisper_model"] = model_choice
            st.session_state["whisper_language"] = lang_choice
            set_setting("whisper_model", model_choice)
            set_setting("language", lang_choice)
            st.success(f"Saved audio preferences (Model: {model_choice}, Language: {lang_choice}).")

    # Right Column: Data Management, CIA Triad & Application Information
    with col_right:
        records = list_analyses(username=user["username"] if user else None)
        st.markdown(
            f"""
            <div class="pg-card" style="margin-bottom:0.85rem;">
                <div style="display:flex;align-items:center;gap:0.55rem;font-weight:700;color:{theme['text_primary']};margin-bottom:0.35rem;">
                    {svg_icon("file_text", size=18, color=theme["accent"])}
                    <span>History &amp; Data Retention Management</span>
                </div>
                <p style="margin:0;font-size:0.86rem;color:{theme['text_secondary']};line-height:1.55;">
                    Storing <strong>{len(records)}</strong> privacy-protected analysis record(s) in local SQLite
                    (<code>data/phishing_analyzer.db</code>). Retained fields include analysis ID, timestamp,
                    file identifier, redacted transcript, risk score, detected indicators, and precautions.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        c_exp, c_clr = st.columns(2, gap="medium")
        is_authed = bool(user)
        with c_exp:
            export_json = json.dumps(records, indent=2) if is_authed else "[]"
            st.download_button(
                "Export History (JSON)",
                data=export_json.encode("utf-8"),
                file_name="phishguard_analysis_history.json",
                mime="application/json",
                use_container_width=True,
                disabled=(not is_authed) or len(records) == 0,
                key="settings_export_json_btn",
            )
        with c_clr:
            if st.button(
                "Clear All History",
                key="settings_clear_btn",
                use_container_width=True,
                disabled=(not is_authed) or len(records) == 0,
            ):
                st.session_state["confirm_clear_all"] = True
        if not is_authed:
            st.caption("Sign in with an account to export or clear saved SQLite analysis history.")

        if st.session_state.get("confirm_clear_all"):
            st.warning("Confirm permanent deletion of ALL saved analysis records in SQLite?")
            cc1, cc2 = st.columns(2)
            with cc1:
                if st.button("Confirm Clear All", key="settings_confirm_clear_btn", type="primary", use_container_width=True):
                    deleted = clear_all_analyses(username=user["username"] if user else None)
                    st.session_state["confirm_clear_all"] = False
                    st.session_state["last_analysis_record"] = None
                    st.success(f"Cleared {deleted} analysis record(s).")
                    st.rerun()
            with cc2:
                if st.button("Cancel", key="settings_cancel_clear_btn", use_container_width=True):
                    st.session_state["confirm_clear_all"] = False
                    st.rerun()

        st.markdown("<div style='height:0.9rem;'></div>", unsafe_allow_html=True)

        cia_html = "".join(
            f'<li style="margin-bottom:0.4rem;"><strong>{html.escape(k)}:</strong> {html.escape(v)}</li>'
            for k, v in CIA_TRIAD_NOTES.items()
        )
        st.markdown(
            f"""
            <div class="pg-card">
                <div style="display:flex;align-items:center;gap:0.55rem;font-weight:700;color:{theme['text_primary']};margin-bottom:0.55rem;">
                    {svg_icon("info", size=18, color=theme["accent"])}
                    <span>About &amp; Security Architecture (CIA Triad)</span>
                </div>
                <div style="font-size:0.86rem;color:{theme['text_secondary']};line-height:1.58;margin-bottom:0.65rem;">
                    <strong>Application:</strong> {html.escape(APP_NAME)} (v{APP_VERSION})<br/>
                    <strong>Engine Transparency:</strong> Uses a transparent weighted linguistic rule &amp; context-analysis engine
                    (not a trained ML model) paired with local <em>faster-whisper</em> transcription.<br/>
                    <strong>Privacy Note:</strong> {html.escape(PRIVACY_LIMITATIONS_TEXT)}
                </div>
                <ul style="padding-left:1.1rem;margin:0;font-size:0.83rem;color:{theme['text_secondary']};line-height:1.55;">
                    {cia_html}
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

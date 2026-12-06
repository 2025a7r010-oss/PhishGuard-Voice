"""Project Documentation hub and five dedicated academic documentation views."""

from __future__ import annotations

import html

import streamlit as st

from src.icons import svg_icon
from src.ui.components import navigate_to, render_page_title, render_top_header

_DOC_CARDS: list[tuple[str, str, str, str]] = [
    (
        "problem_statement",
        "Problem Statement",
        "alert_triangle",
        "Understand voice-phishing social engineering tactics, privacy concerns, and limits of manual call review.",
    ),
    (
        "proposed_solution",
        "Proposed Solution",
        "cpu",
        "Review the local audio-to-Privacy-Shield-to-risk workflow from recording upload to safety guidance.",
    ),
    (
        "project_objectives",
        "Project Objectives",
        "target",
        "Review the 11 core cybersecurity, privacy, and usability objectives guiding PhishGuard Voice.",
    ),
    (
        "architecture_design",
        "Architecture Design",
        "layers",
        "Inspect the implemented module pipeline across UI, Faster Whisper, Privacy Shield, SQLite, and ReportLab.",
    ),
    (
        "next_milestone",
        "Next Milestone",
        "milestone",
        "Distinguish implemented v2.0 capabilities from planned future enhancements and dataset evaluation.",
    ),
]


def _render_back_bar(theme: dict[str, str]) -> None:
    col_back, _ = st.columns([1.8, 4.2])
    with col_back:
        if st.button("← Back to Project Documentation", key="doc_back_btn", use_container_width=True):
            navigate_to("documentation", doc_subpage=None)
            st.rerun()
    st.markdown("<div style='height:0.55rem;'></div>", unsafe_allow_html=True)


def _render_problem_statement(theme: dict[str, str]) -> None:
    _render_back_bar(theme)
    render_page_title(
        "Problem Statement",
        "Addressing telephone-based phishing, personal data exposure concerns, and limits of manual review.",
        "alert_triangle",
        theme,
    )

    blocks = [
        (
            "The Core Problem",
            "Telephone-based phishing (vishing) and voice social engineering rely on deceptive communication, "
            "false authority or impersonation, artificial urgency, account-suspension threats, and requests for "
            "confidential credentials such as OTPs, banking PINs, or remote access.",
        ),
        (
            "Why Identifying Suspicious Indicators Matters",
            "During stressful calls, targets frequently overlook manipulation cues. Converting recorded calls into "
            "structured text and highlighting specific indicators helps users review what was asked and why it "
            "raises risk before acting.",
        ),
        (
            "Privacy Concern in Call Analysis",
            "Recorded telephone calls often contain sensitive personal details—names, phone numbers, card or bank "
            "accounts, and government IDs. Sending raw audio to third-party cloud APIs or storing unredacted PII "
            "creates unnecessary privacy exposure.",
        ),
        (
            "Need for PhishGuard Voice",
            "A local-first application that validates and transcribes recorded audio on-device, automatically "
            "redacts personal identifiers via Privacy Shield before risk scoring and storage, and produces "
            "explainable 0–100 assessments and PDF reports solves both awareness and privacy challenges.",
        ),
    ]

    cols = st.columns(2, gap="large")
    for idx, (heading, body) in enumerate(blocks):
        with cols[idx % 2]:
            st.markdown(
                f"""
                <div class="pg-card" style="margin-bottom:1rem;">
                    <h3 style="margin:0 0 0.5rem 0;font-size:1.05rem;color:{theme['accent']};">{heading}</h3>
                    <p style="margin:0;font-size:0.92rem;color:{theme['text_secondary']};line-height:1.65;">{body}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def _render_proposed_solution(theme: dict[str, str]) -> None:
    _render_back_bar(theme)
    render_page_title(
        "Proposed Solution",
        "Privacy-conscious recorded call analysis combining local Whisper, Privacy Shield, and explainable scoring.",
        "cpu",
        theme,
    )

    steps = [
        ("01", "Upload Recorded Call", "Accepts WAV, MP3, or M4A recordings with size, format, and playable stream validation."),
        ("02", "Local Speech-to-Text", "Transcribes spoken audio locally via faster-whisper without external API calls."),
        ("03", "Privacy Shield Redaction", "Detects and masks names, phones, emails, addresses, card/bank accounts, and IDs while keeping phishing phrases."),
        ("04", "Indicator Detection", "Scans protected text across 7 phishing categories with context guards and rule deduplication."),
        ("05", "Risk Scoring & Call Type", "Calculates a transparent 0–100 score (Low/Medium/High) and evidence-based call type."),
        ("06", "History & PDF Report", "Saves user-scoped privacy-protected records in SQLite and exports formatted A4 PDF reports."),
    ]

    cols = st.columns(3, gap="medium")
    for idx, (num, title, desc) in enumerate(steps):
        with cols[idx % 3]:
            st.markdown(
                f"""
                <div class="pg-card" style="margin-bottom:1rem;">
                    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:0.55rem;">
                        <span style="font-size:0.78rem;font-weight:800;padding:0.22rem 0.6rem;border-radius:999px;
                                     background:{theme['accent_soft']};color:{theme['accent']};">STEP {num}</span>
                        {svg_icon("arrow_right", size=16, color=theme["text_muted"])}
                    </div>
                    <div style="font-size:1rem;font-weight:700;color:{theme['text_primary']};margin-bottom:0.35rem;">{title}</div>
                    <div style="font-size:0.88rem;color:{theme['text_secondary']};line-height:1.58;">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def _render_project_objectives(theme: dict[str, str]) -> None:
    _render_back_bar(theme)
    render_page_title(
        "Project Objectives",
        "Eleven core engineering, privacy, and usability objectives implemented in PhishGuard Voice.",
        "target",
        theme,
    )

    objectives = [
        "Accept and validate recorded telephone conversations (.wav, .mp3, .m4a).",
        "Convert recorded speech into readable text locally using faster-whisper.",
        "Protect personal information through Privacy Shield PII detection and redaction.",
        "Detect suspicious phrases and communication patterns across 7 social-engineering categories.",
        "Calculate a transparent, non-exaggerated 0–100 risk score with contribution breakdowns.",
        "Classify calls consistently into Low (0–30), Medium (31–60), and High (61–100) risk.",
        "Explain why detected indicators may be suspicious without claiming 100% certainty.",
        "Provide actionable safety recommendations grounded in detected categories.",
        "Maintain authenticated, user-scoped analysis history in SQLite with search, filter, and deletion.",
        "Generate formatted downloadable PDF reports containing redacted transcripts and Privacy Shield summaries.",
        "Deliver dynamic Dashboard analytics, Multi-Call Comparison, and consistent Light/Dark modes.",
    ]

    cols = st.columns(2, gap="medium")
    for idx, text in enumerate(objectives, start=1):
        with cols[(idx - 1) % 2]:
            st.markdown(
                f"""
                <div class="pg-card" style="margin-bottom:0.85rem;padding:1rem 1.15rem;display:flex;gap:0.85rem;align-items:flex-start;">
                    <div style="min-width:30px;height:30px;border-radius:8px;background:{theme['accent_soft']};
                                color:{theme['accent']};font-weight:800;font-size:0.85rem;
                                display:flex;align-items:center;justify-content:center;">{idx}</div>
                    <div style="font-size:0.92rem;color:{theme['text_secondary']};line-height:1.55;font-weight:500;">
                        {html.escape(text)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def _render_architecture_design(theme: dict[str, str]) -> None:
    _render_back_bar(theme)
    render_page_title(
        "Architecture Design",
        "Exact implemented processing flow and module architecture in the codebase.",
        "layers",
        theme,
    )

    pipeline_nodes = [
        ("Recorded Audio", "Authenticated user uploads WAV / MP3 / M4A recording via Call Analysis"),
        ("Audio Validation and Preprocessing", "src/audio_processor.py (extension, size, PyAV stream & waveform extraction, temp file cleanup)"),
        ("Speech-to-Text Transcription", "src/transcriber.py (local faster-whisper CPU int8 transcription)"),
        ("Personal Information Detection and Redaction", "src/privacy_shield.py (Privacy Shield: names, phones, emails, addresses, cards, accounts, Gov IDs)"),
        ("Suspicious Phrase Detection", "src/detector.py (7 weighted categories, advisory-context guard, rule deduplication)"),
        ("Risk Scoring", "src/risk_engine.py (0–100 weighted score, synergy adjustment, contribution shares)"),
        ("Risk Classification", "src/risk_engine.py (Low 0–30 / Medium 31–60 / High 61–100 + evidence-based call type)"),
        ("Analysis Results", "src/ui/components.py (Privacy Shield status, Plotly gauge, indicator cards, highlighted transcript)"),
        ("Database and PDF Report", "src/database.py (user-scoped SQLite persistence) + src/report_generator.py (ReportLab A4 PDF)"),
    ]

    col_flow, col_modules = st.columns([1.15, 1.0], gap="large")
    with col_flow:
        st.markdown("### Implemented Processing Flow")
        for idx, (node_title, node_detail) in enumerate(pipeline_nodes):
            st.markdown(
                f"""
                <div class="pg-card" style="padding:0.72rem 1rem;margin-bottom:0.2rem;">
                    <div style="font-size:0.92rem;font-weight:700;color:{theme['text_primary']};">{html.escape(node_title)}</div>
                    <div style="font-size:0.81rem;color:{theme['text_muted']};margin-top:0.15rem;">{html.escape(node_detail)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if idx < len(pipeline_nodes) - 1:
                st.markdown(
                    f'<div style="text-align:center;font-weight:800;color:{theme["accent"]};font-size:1rem;line-height:1.1;margin:0.12rem 0;">↓</div>',
                    unsafe_allow_html=True,
                )

    with col_modules:
        st.markdown("### Implemented Module Breakdown")
        modules = [
            ("Frontend & Theme Layer", "app.py, src/ui/*, src/theme.py, src/icons.py", "Streamlit multi-page interface, centralized Light/Dark CSS tokens, responsive HTML tables, and SVG icon library."),
            ("Privacy & Security Layer", "src/privacy_shield.py, src/auth.py", "Automated PII redaction before analysis/storage and PBKDF2-HMAC-SHA256 local authentication protecting Call Analysis and records."),
            ("Audio & Speech Layer", "src/audio_processor.py, src/transcriber.py", "Validates WAV/MP3/M4A files, extracts amplitude waveforms with PyAV, transcribes locally with faster-whisper, and removes temporary audio."),
            ("Detection & Risk Engine", "src/text_preprocessor.py, src/detector.py, src/risk_engine.py", "7 weighted indicator categories, protective-context guard, 0–100 scoring, call-type inference, and non-absolute summaries."),
            ("Persistence & Analytics", "src/database.py, src/analytics.py", "User-scoped SQLite storage of redacted records and dynamic KPI/trend aggregations for Dashboard, History, Analytics, and Comparison."),
            ("PDF Reporting Module", "src/report_generator.py", "ReportLab A4 report builder including vector shield logo, Privacy Shield summary, redacted transcript, contributions, and disclaimer."),
        ]
        for mod_name, mod_files, mod_desc in modules:
            st.markdown(
                f"""
                <div class="pg-card" style="margin-bottom:0.8rem;padding:0.95rem 1.1rem;">
                    <div style="font-size:0.95rem;font-weight:700;color:{theme['accent']};">{html.escape(mod_name)}</div>
                    <div style="font-size:0.78rem;font-family:monospace;color:{theme['text_muted']};margin:0.2rem 0 0.35rem 0;">
                        {html.escape(mod_files)}
                    </div>
                    <div style="font-size:0.85rem;color:{theme['text_secondary']};line-height:1.55;">
                        {html.escape(mod_desc)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def _render_next_milestone(theme: dict[str, str]) -> None:
    _render_back_bar(theme)
    render_page_title(
        "Next Milestone & Project Roadmap",
        "Clear distinction between implemented v2.0 features and planned future improvements.",
        "milestone",
        theme,
    )

    implemented = [
        ("Privacy Shield PII Protection", "Detects and redacts names, phone numbers, emails, addresses, card/bank accounts, Gov IDs, UPI IDs, and DOBs before storage/PDF export."),
        ("Mandatory Authentication & User Scoping", "Salted PBKDF2-HMAC-SHA256 login and registration protecting Call Analysis, Dashboard, Analytics, History, Comparison, and Settings."),
        ("Local Whisper Transcription & 7-Category Engine", "WAV/MP3/M4A validation, PyAV waveform extraction, local faster-whisper speech-to-text, context guards, and contribution shares."),
        ("Dashboard, History, Comparison & PDF", "Dynamic SQLite analytics, View Result shortcuts, Multi-Call Comparison, ReportLab PDF export, and fixed Light/Dark themes."),
    ]

    planned = [
        ("ML/Transformer Classifier Evaluation", "Benchmark lightweight fine-tuned text classifiers on labeled vishing transcripts alongside transparent rule explanations."),
        ("Speaker Diarization & Noise Filtering", "Separate caller vs. recipient turns and apply spectral denoising before transcription."),
        ("Multilingual & Regional PII/Phishing Packs", "Extend Privacy Shield and phrase rules for Hindi/regional transliterated social-engineering phrases."),
        ("Precision/Recall Benchmark Suite", "Evaluate false-positive and false-negative rates across real-world benign and phishing call corpora."),
    ]

    col_done, col_plan = st.columns(2, gap="large")
    with col_done:
        st.markdown("### Implemented in Current Release (v2.0)")
        for title, desc in implemented:
            st.markdown(
                f"""
                <div class="pg-card" style="margin-bottom:0.8rem;border-left:4px solid {theme['low_fg']};">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;">
                        <span style="font-weight:700;color:{theme['text_primary']};">{html.escape(title)}</span>
                        <span class="pg-badge" style="background:{theme['low_bg']};color:{theme['low_fg']};border:1px solid {theme['low_border']};font-size:0.72rem;">
                            IMPLEMENTED
                        </span>
                    </div>
                    <p style="margin:0.4rem 0 0 0;font-size:0.87rem;color:{theme['text_secondary']};line-height:1.55;">
                        {html.escape(desc)}
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_plan:
        st.markdown("### Planned Future Milestones")
        for title, desc in planned:
            st.markdown(
                f"""
                <div class="pg-card" style="margin-bottom:0.8rem;border-left:4px solid {theme['accent']};">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;">
                        <span style="font-weight:700;color:{theme['text_primary']};">{html.escape(title)}</span>
                        <span class="pg-badge" style="background:{theme['accent_soft']};color:{theme['accent']};border:1px solid {theme['border']};font-size:0.72rem;">
                            PLANNED
                        </span>
                    </div>
                    <p style="margin:0.4rem 0 0 0;font-size:0.87rem;color:{theme['text_secondary']};line-height:1.55;">
                        {html.escape(desc)}
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_project_documentation_page(theme: dict[str, str]) -> None:
    """Render either the 5-card Project Documentation hub or one of its 5 dedicated sub-pages."""
    render_top_header(theme, show_brand=True)
    subpage = st.session_state.get("doc_subpage")

    sub_dispatch = {
        "problem_statement": _render_problem_statement,
        "proposed_solution": _render_proposed_solution,
        "project_objectives": _render_project_objectives,
        "architecture_design": _render_architecture_design,
        "next_milestone": _render_next_milestone,
    }
    if subpage in sub_dispatch:
        sub_dispatch[subpage](theme)
        return

    render_page_title(
        "Project Documentation",
        "Review the problem statement, proposed solution, project objectives, architecture design, and next milestone.",
        "documentation",
        theme,
    )

    row1 = _DOC_CARDS[:3]
    row2 = _DOC_CARDS[3:]

    for row in (row1, row2):
        cols = st.columns(3, gap="large")
        for col, (sub_key, title, icon_name, desc) in zip(cols, row):
            with col:
                icon_html = svg_icon(icon_name, size=22, color=theme["accent"])
                arrow_html = svg_icon("arrow_right", size=15, color=theme["accent"])
                st.markdown(
                    f"""
                    <div class="pg-card" style="min-height:195px;display:flex;flex-direction:column;justify-content:space-between;">
                        <div>
                            <div style="width:42px;height:42px;border-radius:11px;background:{theme['accent_soft']};
                                        border:1px solid {theme['border']};display:flex;align-items:center;
                                        justify-content:center;margin-bottom:0.85rem;">
                                {icon_html}
                            </div>
                            <div style="font-size:1.05rem;font-weight:700;color:{theme['text_primary']};margin-bottom:0.4rem;">
                                {html.escape(title)}
                            </div>
                            <div style="font-size:0.88rem;color:{theme['text_secondary']};line-height:1.58;">
                                {html.escape(desc)}
                            </div>
                        </div>
                        <div style="margin-top:0.9rem;display:flex;align-items:center;gap:0.35rem;font-size:0.82rem;font-weight:700;color:{theme['accent']};">
                            <span>View Section</span>{arrow_html}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown("<div style='height:0.45rem;'></div>", unsafe_allow_html=True)
                if st.button(f"Open {title}", key=f"doc_card_{sub_key}", use_container_width=True):
                    navigate_to("documentation", doc_subpage=sub_key)
                    st.rerun()

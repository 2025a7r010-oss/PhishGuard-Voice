"""Call Analysis page: audio upload, validation, Whisper transcription, Privacy Shield, and risk assessment."""

from __future__ import annotations

import html

import plotly.graph_objects as go
import streamlit as st

from src.audio_processor import (
    AudioValidationError,
    process_audio_bytes,
    temporary_audio_file,
)
from src.config import DEFAULT_LANGUAGE, DEFAULT_WHISPER_MODEL, MAX_AUDIO_SIZE_MB
from src.database import generate_analysis_id, get_analysis_by_id, get_setting, save_analysis
from src.icons import svg_icon, waveform_banner_svg
from src.privacy_shield import redact_personal_info
from src.risk_engine import analyze_transcript, indicator_dicts
from src.transcriber import TranscriptionError, transcribe_audio_file
from src.ui.components import (
    render_analysis_result_view,
    render_page_title,
    render_top_header,
    require_authentication,
)


def _format_file_size(size_bytes: int) -> str:
    if size_bytes >= 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.2f} MB"
    return f"{max(1.0, size_bytes / 1024.0):.1f} KB"


def _build_waveform_figure(peaks: list[float], theme: dict[str, str], filename: str) -> go.Figure:
    """Render extracted audio waveform amplitude envelope as a clean Plotly chart."""
    x_vals = list(range(len(peaks)))
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=x_vals,
            y=peaks,
            marker_color=theme["accent"],
            opacity=0.85,
            name="Normalized Amplitude",
            hovertemplate="Segment %{x}<br>Amplitude: %{y:.2f}<extra></extra>",
        )
    )
    fig.update_layout(
        template=theme["plotly_template"],
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=170,
        margin=dict(l=16, r=16, t=30, b=16),
        title=dict(text=f"Extracted Audio Waveform — {filename}", font=dict(size=12.5, color=theme["text_secondary"])),
        xaxis=dict(showticklabels=False, showgrid=False, title=""),
        yaxis=dict(range=[0, 1.05], showticklabels=False, gridcolor=theme["chart_grid"], title=""),
        bargap=0.22,
    )
    return fig


def render_call_analysis_page(theme: dict[str, str]) -> None:
    """Render the 9-step Call Analysis workflow with Privacy Shield."""
    user = st.session_state.get("auth_user")
    render_top_header(theme, show_brand=True)
    render_page_title(
        "Call Analysis",
        "Upload a recorded call to transcribe speech locally, redact personal information via Privacy Shield, and assess risk.",
        "call_analysis",
        theme,
    )

    whisper_model = st.session_state.get("whisper_model") or get_setting("whisper_model", DEFAULT_WHISPER_MODEL)
    language = st.session_state.get("whisper_language") or get_setting("language", DEFAULT_LANGUAGE)
    privacy_enabled = st.session_state.get(
        "privacy_shield_enabled",
        get_setting("privacy_shield_enabled", "true").lower() == "true",
    )
    mask_filenames = st.session_state.get(
        "mask_filenames",
        get_setting("mask_filenames", "false").lower() == "true",
    )

    col_upload, col_guide = st.columns([1.45, 1.0], gap="large")
    with col_upload:
        waveform_svg = waveform_banner_svg(accent=theme["accent"], secondary=theme["accent_cyan"])
        st.markdown(
            f"""
            <div class="pg-card" style="margin-bottom:0.85rem;">
                <div style="display:flex;align-items:center;gap:0.6rem;margin-bottom:0.55rem;">
                    {svg_icon("upload", size=19, color=theme["accent"])}
                    <span style="font-size:1rem;font-weight:700;color:{theme['text_primary']};">Upload Recorded Call Audio</span>
                </div>
                <div style="background:{theme['surface_alt']};border:1px solid {theme['border']};
                            border-radius:10px;padding:0.55rem 0.75rem;margin-bottom:0.55rem;">
                    {waveform_svg}
                </div>
                <div style="font-size:0.84rem;color:{theme['text_secondary']};">
                    Drag and drop or browse a recorded audio file. Supported formats:
                    <strong>WAV</strong>, <strong>MP3</strong>, and <strong>M4A</strong> (up to {MAX_AUDIO_SIZE_MB} MB).
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        nonce = st.session_state.get("uploader_nonce", 0)
        uploaded = st.file_uploader(
            "Select call recording (.wav, .mp3, .m4a)",
            type=["wav", "mp3", "m4a"],
            accept_multiple_files=False,
            key=f"call_audio_uploader_{nonce}",
        )

    with col_guide:
        priv_label = "Active (Redacts PII before storage/analysis)" if privacy_enabled else "Disabled in Settings"
        st.markdown(
            f"""
            <div class="pg-card">
                <div style="display:flex;align-items:center;gap:0.55rem;font-weight:700;color:{theme['text_primary']};margin-bottom:0.55rem;">
                    {svg_icon("lock", size=18, color=theme["accent"])}
                    <span>Local Processing &amp; Privacy Shield</span>
                </div>
                <ol style="padding-left:1.15rem;margin:0;color:{theme['text_secondary']};font-size:0.85rem;line-height:1.58;">
                    <li>Audio file validation &amp; waveform preprocessing</li>
                    <li>Local speech-to-text (Whisper: <strong>{html.escape(whisper_model)}</strong>)</li>
                    <li><strong>Privacy Shield</strong> PII detection &amp; redaction</li>
                    <li>Phishing indicator detection (7 categories)</li>
                    <li>0–100 risk scoring, SQLite save &amp; PDF export</li>
                </ol>
                <div style="margin-top:0.75rem;padding:0.55rem 0.75rem;border-radius:8px;background:{theme['surface_alt']};
                            border:1px solid {theme['border']};font-size:0.8rem;color:{theme['text_muted']};">
                    <strong>Privacy Shield:</strong> {html.escape(priv_label)}. No audio or transcripts are transmitted to external APIs; uploaded audio is deleted right after transcription.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if uploaded is not None:
        audio_bytes = uploaded.getvalue()
        try:
            meta = process_audio_bytes(uploaded.name, audio_bytes)
        except AudioValidationError as err:
            st.session_state["last_analysis_record"] = None
            st.error(f"Audio validation failed: {err}")
            return

        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="pg-card" style="padding:1rem 1.2rem;margin-bottom:0.85rem;">
                <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:0.8rem;">
                    <div>
                        <div style="font-size:0.72rem;color:{theme['text_muted']};font-weight:600;text-transform:uppercase;">Selected File</div>
                        <div style="font-size:0.9rem;font-weight:700;color:{theme['text_primary']};word-break:break-all;">{html.escape(meta.filename)}</div>
                    </div>
                    <div>
                        <div style="font-size:0.72rem;color:{theme['text_muted']};font-weight:600;text-transform:uppercase;">File Size</div>
                        <div style="font-size:0.9rem;font-weight:700;color:{theme['text_primary']};">{_format_file_size(meta.size_bytes)}</div>
                    </div>
                    <div>
                        <div style="font-size:0.72rem;color:{theme['text_muted']};font-weight:600;text-transform:uppercase;">Format / Duration</div>
                        <div style="font-size:0.9rem;font-weight:700;color:{theme['text_primary']};">{meta.file_format.upper()} · {meta.duration_sec:.2f} s</div>
                    </div>
                    <div>
                        <div style="font-size:0.72rem;color:{theme['text_muted']};font-weight:600;text-transform:uppercase;">Sample Rate / Ch</div>
                        <div style="font-size:0.9rem;font-weight:700;color:{theme['text_primary']};">{meta.sample_rate} Hz · {meta.channels} ch</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.audio(audio_bytes, format=f"audio/{meta.file_format}")
        st.plotly_chart(
            _build_waveform_figure(meta.waveform_peaks, theme, meta.filename),
            use_container_width=True,
            key="uploaded_waveform_chart",
        )

        col_btn, col_clr, _ = st.columns([1.7, 1.3, 2.4])
        with col_btn:
            run_clicked = st.button(
                "Transcribe & Analyze Call",
                key="run_call_analysis_btn",
                type="primary",
                use_container_width=True,
            )
        with col_clr:
            if st.button("Clear Uploaded File", key="clear_uploaded_file_btn", use_container_width=True):
                st.session_state["uploader_nonce"] = nonce + 1
                st.session_state["last_analysis_record"] = None
                st.rerun()

        if run_clicked:
            try:
                with st.status("Running audio transcription, Privacy Shield redaction, and risk analysis...", expanded=True) as status:
                    st.write(f"1/4 Transcribing speech locally with Whisper (`{whisper_model}`)...")
                    with temporary_audio_file(audio_bytes, meta.file_format) as tmp_path:
                        tx = transcribe_audio_file(tmp_path, model_size=whisper_model, language=language)

                    st.write(
                        f"Detected language: `{tx.language}` (confidence {tx.language_probability:.0%}). "
                        "2/4 Applying Privacy Shield PII detection & redaction..."
                    )
                    priv_result = redact_personal_info(tx.text, enabled=privacy_enabled)

                    st.write("3/4 Analyzing privacy-protected transcript for phishing indicators...")
                    assessment = analyze_transcript(priv_result.protected_transcript)

                    st.write("4/4 Finalizing Privacy Shield assessment...")
                    from datetime import datetime, timezone

                    analysis_id = generate_analysis_id()
                    stored_filename = (
                        f"call_{analysis_id.split('-')[-1].lower()}.{meta.file_format}"
                        if mask_filenames
                        else meta.filename
                    )
                    record_payload = {
                        "id": analysis_id,
                        "created_at": datetime.now(timezone.utc).isoformat(),
                        "filename": stored_filename,
                        "file_format": meta.file_format,
                        "duration_sec": meta.duration_sec,
                        "transcript": assessment.normalized_transcript,
                        "risk_score": assessment.risk_score,
                        "risk_classification": assessment.risk_classification,
                        "assessment_summary": assessment.assessment_summary,
                        "scoring_reasoning": assessment.scoring_reasoning,
                        "call_type": assessment.call_type,
                        "call_type_reason": assessment.call_type_reason,
                        "indicator_count": len(assessment.indicators),
                        "indicators": indicator_dicts(assessment.indicators),
                        "precautions": assessment.precautions,
                        "whisper_model": tx.model_name,
                        "privacy_summary": priv_result.to_summary_dict(),
                        "analysis_status": "Completed (Privacy Shield)" if privacy_enabled else "Completed",
                    }
                    if user:
                        record_payload["username"] = user["username"]
                        save_analysis(record_payload)
                        saved_record = get_analysis_by_id(analysis_id, username=user["username"]) or record_payload
                    elif st.session_state.get("guest_mode"):
                        record_payload["saved_to_history"] = False
                        saved_record = record_payload
                    else:
                        record_payload["username"] = "local"
                        save_analysis(record_payload)
                        saved_record = get_analysis_by_id(analysis_id, username="local") or record_payload

                    saved_record["assessment_summary"] = assessment.assessment_summary
                    saved_record["detected_language"] = f"{tx.language} ({tx.language_probability:.0%})"
                    st.session_state["last_analysis_record"] = saved_record
                    status.update(label=f"Analysis completed ({analysis_id})", state="complete", expanded=False)

            except TranscriptionError as err:
                st.session_state["last_analysis_record"] = None
                st.error(f"Transcription failed: {err}")
                st.info("You can adjust Whisper model settings or click 'Transcribe & Analyze Call' to retry.")
                return
            except Exception:
                st.session_state["last_analysis_record"] = None
                st.error("Analysis failed due to an unexpected processing error. No partial or fake results were saved.")
                return

    last_record = st.session_state.get("last_analysis_record")
    if last_record:
        st.markdown(f'<hr style="margin:1.3rem 0;border:none;border-top:1px solid {theme["border"]};">', unsafe_allow_html=True)
        lang_note = last_record.get("detected_language")
        if lang_note:
            st.caption(f"Transcription language detected: {lang_note}")
        if last_record.get("saved_to_history") is False:
            st.info("Assessment complete. Log in to save future analyses to your personal Analysis History.")
        st.markdown("## Assessment Results")
        render_analysis_result_view(last_record, theme, key_prefix="active_call")

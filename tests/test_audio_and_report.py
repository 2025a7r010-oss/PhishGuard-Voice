"""Tests for audio validation, waveform extraction, and privacy-protected PDF report generation."""

import io
import wave

import numpy as np
import pytest

from src.audio_processor import AudioValidationError, process_audio_bytes
from src.privacy_shield import redact_personal_info
from src.report_generator import generate_pdf_report
from src.risk_engine import analyze_transcript, indicator_dicts


def _make_wav_bytes(duration_sec: float = 0.5, sample_rate: int = 16000) -> bytes:
    t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
    tone = (np.sin(2 * np.pi * 440 * t) * 16000).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(tone.tobytes())
    return buf.getvalue()


def test_audio_validation_and_waveform_extraction():
    wav_bytes = _make_wav_bytes(0.6)
    meta = process_audio_bytes("sample_call.wav", wav_bytes)
    assert meta.file_format == "wav"
    assert meta.duration_sec >= 0.5
    assert meta.sample_rate == 16000
    assert len(meta.waveform_peaks) == 160
    assert max(meta.waveform_peaks) > 0.0


def test_audio_validation_rejects_bad_format_and_empty():
    with pytest.raises(AudioValidationError):
        process_audio_bytes("notes.txt", b"hello")
    with pytest.raises(AudioValidationError):
        process_audio_bytes("empty.wav", b"")


def test_pdf_report_generation_uses_redacted_transcript_and_produces_valid_pdf():
    raw = (
        "Hello Rahul, your phone number is 9876543210. "
        "This is the fraud department calling from your bank. "
        "Your account will be suspended unless you share your OTP immediately."
    )
    priv = redact_personal_info(raw)
    assessment = analyze_transcript(priv.protected_transcript)
    record = {
        "id": "ANL-20261207-TEST01",
        "created_at": "2026-12-07T00:00:00+00:00",
        "filename": "test_call.wav",
        "file_format": "wav",
        "duration_sec": 14.2,
        "transcript": assessment.normalized_transcript,
        "risk_score": assessment.risk_score,
        "risk_classification": assessment.risk_classification,
        "scoring_reasoning": assessment.scoring_reasoning,
        "call_type": assessment.call_type,
        "call_type_reason": assessment.call_type_reason,
        "indicator_count": len(assessment.indicators),
        "indicators": indicator_dicts(assessment.indicators),
        "precautions": assessment.precautions,
        "privacy_summary": priv.to_summary_dict(),
        "analysis_status": "Completed (Privacy Shield)",
    }
    pdf_bytes = generate_pdf_report(record)
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 2000
    assert b"Rahul" not in pdf_bytes
    assert b"9876543210" not in pdf_bytes

"""Local speech-to-text transcription powered by faster-whisper."""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from src.config import DEFAULT_LANGUAGE, DEFAULT_WHISPER_MODEL, WHISPER_MODELS


@dataclass
class TranscriptSegment:
    """Single timed segment returned by Whisper transcription."""

    start: float
    end: float
    text: str


@dataclass
class TranscriptionResult:
    """Result container from speech-to-text transcription."""

    text: str
    language: str
    language_probability: float
    duration_sec: float
    model_name: str
    segments: list[TranscriptSegment] = field(default_factory=list)


class TranscriptionError(RuntimeError):
    """Raised when local speech-to-text transcription fails."""


@lru_cache(maxsize=3)
def _load_whisper_model(model_size: str):
    """Load and cache a faster-whisper CPU model instance."""
    from faster_whisper import WhisperModel  # type: ignore

    return WhisperModel(model_size, device="cpu", compute_type="int8")


def transcribe_audio_file(
    audio_path: Path,
    model_size: str = DEFAULT_WHISPER_MODEL,
    language: str = DEFAULT_LANGUAGE,
) -> TranscriptionResult:
    """Transcribe an audio file using local faster-whisper.

    Raises TranscriptionError with a user-friendly message on any failure.
    """
    if model_size not in WHISPER_MODELS:
        model_size = DEFAULT_WHISPER_MODEL

    try:
        model = _load_whisper_model(model_size)
    except ImportError as exc:
        raise TranscriptionError(
            "faster-whisper is not installed. Run `pip install faster-whisper` to enable transcription."
        ) from exc
    except Exception as exc:
        raise TranscriptionError(
            f"Could not load Whisper '{model_size}' model. If running offline for the first time, "
            f"an internet connection is required once to cache the model weights. Details: {exc}"
        ) from exc

    lang_arg = None if language in ("", "auto", None) else language
    try:
        segments_iter, info = model.transcribe(
            str(audio_path),
            language=lang_arg,
            beam_size=5,
            vad_filter=True,
        )
        segments: list[TranscriptSegment] = []
        parts: list[str] = []
        for seg in segments_iter:
            cleaned = seg.text.strip()
            if cleaned:
                segments.append(
                    TranscriptSegment(
                        start=round(float(seg.start), 2),
                        end=round(float(seg.end), 2),
                        text=cleaned,
                    )
                )
                parts.append(cleaned)
    except Exception as exc:
        raise TranscriptionError(
            f"Audio transcription failed while decoding speech: {exc}"
        ) from exc

    full_text = " ".join(parts).strip()
    if not full_text:
        raise TranscriptionError(
            "No intelligible speech could be transcribed from this recording. "
            "Check that the audio contains clear spoken dialogue and retry."
        )

    return TranscriptionResult(
        text=full_text,
        language=getattr(info, "language", "unknown") or "unknown",
        language_probability=round(float(getattr(info, "language_probability", 0.0)), 3),
        duration_sec=round(float(getattr(info, "duration", 0.0)), 2),
        model_name=model_size,
        segments=segments,
    )

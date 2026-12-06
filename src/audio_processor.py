"""Audio validation, metadata extraction, and waveform preprocessing."""

from __future__ import annotations

import tempfile
import wave
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

import numpy as np

from src.config import MAX_AUDIO_DURATION_SEC, MAX_AUDIO_SIZE_MB, SUPPORTED_AUDIO_FORMATS


@dataclass
class AudioMetadata:
    """Validated metadata and downsampled waveform for an uploaded call recording."""

    filename: str
    file_format: str
    size_bytes: int
    duration_sec: float
    sample_rate: int
    channels: int
    waveform_peaks: list[float]


class AudioValidationError(ValueError):
    """Raised when an uploaded audio file fails format, size, or stream validation."""


def validate_audio_filename(filename: str, size_bytes: int) -> str:
    """Validate extension and file size, returning normalized lowercase extension."""
    if not filename or "." not in filename:
        raise AudioValidationError("Invalid filename. Please upload a WAV, MP3, or M4A audio file.")

    ext = Path(filename).suffix.lower().lstrip(".")
    if ext not in SUPPORTED_AUDIO_FORMATS:
        supported = ", ".join(f".{fmt.upper()}" for fmt in SUPPORTED_AUDIO_FORMATS)
        raise AudioValidationError(
            f"Unsupported audio format '.{ext}'. Supported formats are: {supported}."
        )

    if size_bytes <= 0:
        raise AudioValidationError("The uploaded audio file is empty (0 bytes).")

    max_bytes = MAX_AUDIO_SIZE_MB * 1024 * 1024
    if size_bytes > max_bytes:
        raise AudioValidationError(
            f"File size exceeds the {MAX_AUDIO_SIZE_MB} MB limit. Please upload a smaller recording."
        )
    return ext


@contextmanager
def temporary_audio_file(audio_bytes: bytes, file_format: str) -> Iterator[Path]:
    """Write audio bytes to a temporary file and always delete it on exit."""
    tmp = tempfile.NamedTemporaryFile(suffix=f".{file_format}", delete=False)
    tmp_path = Path(tmp.name)
    try:
        tmp.write(audio_bytes)
        tmp.flush()
        tmp.close()
        yield tmp_path
    finally:
        tmp_path.unlink(missing_ok=True)


def _compute_peaks(samples: np.ndarray, num_points: int = 160) -> list[float]:
    """Downsample mono float audio samples into normalized amplitude peaks [0, 1]."""
    if samples.size == 0:
        return [0.0] * num_points
    abs_samples = np.abs(samples.astype(np.float32))
    max_val = float(np.max(abs_samples))
    if max_val > 0:
        abs_samples = abs_samples / max_val
    chunks = np.array_split(abs_samples, min(num_points, abs_samples.size))
    peaks = [round(float(np.max(c)), 4) if c.size else 0.0 for c in chunks]
    if len(peaks) < num_points:
        peaks.extend([0.0] * (num_points - len(peaks)))
    return peaks


def _inspect_with_pyav(path: Path, filename: str, file_format: str, size_bytes: int) -> AudioMetadata:
    import av  # type: ignore

    samples_list: list[np.ndarray] = []
    sample_rate = 16000
    channels = 1
    duration_sec = 0.0

    with av.open(str(path)) as container:
        audio_streams = [s for s in container.streams if s.type == "audio"]
        if not audio_streams:
            raise AudioValidationError("No audio stream was found inside the uploaded file.")
        stream = audio_streams[0]
        sample_rate = int(stream.rate or 16000)
        channels = int(stream.channels or 1)
        if stream.duration and stream.time_base:
            duration_sec = float(stream.duration * stream.time_base)
        elif container.duration:
            duration_sec = float(container.duration / av.time_base)

        resampler = av.AudioResampler(format="flt", layout="mono", rate=8000)
        total_resampled = 0
        for frame in container.decode(stream):
            for resampled in resampler.resample(frame):
                arr = resampled.to_ndarray().flatten()
                if arr.size:
                    samples_list.append(arr)
                    total_resampled += arr.size

        if duration_sec <= 0.0 and total_resampled > 0:
            duration_sec = total_resampled / 8000.0

    if duration_sec <= 0.05:
        raise AudioValidationError("The audio recording appears to have no playable audio duration.")
    if duration_sec > MAX_AUDIO_DURATION_SEC:
        raise AudioValidationError(
            f"Recording duration ({duration_sec:.0f}s) exceeds the {MAX_AUDIO_DURATION_SEC // 60}-minute limit."
        )

    merged = np.concatenate(samples_list) if samples_list else np.array([], dtype=np.float32)
    return AudioMetadata(
        filename=filename,
        file_format=file_format,
        size_bytes=size_bytes,
        duration_sec=round(duration_sec, 2),
        sample_rate=sample_rate,
        channels=channels,
        waveform_peaks=_compute_peaks(merged),
    )


def _inspect_wav_fallback(path: Path, filename: str, file_format: str, size_bytes: int) -> AudioMetadata:
    with wave.open(str(path), "rb") as wf:
        channels = wf.getnchannels()
        sample_rate = wf.getframerate()
        sampwidth = wf.getsampwidth()
        nframes = wf.getnframes()
        duration_sec = nframes / float(sample_rate) if sample_rate else 0.0
        raw = wf.readframes(min(nframes, sample_rate * 120))

    if duration_sec <= 0.05:
        raise AudioValidationError("The WAV file has no playable audio duration.")

    dtype_map = {1: np.int8, 2: np.int16, 4: np.int32}
    dtype = dtype_map.get(sampwidth)
    if dtype is not None and raw:
        arr = np.frombuffer(raw, dtype=dtype).astype(np.float32)
        if channels > 1:
            arr = arr[::channels]
    else:
        arr = np.array([], dtype=np.float32)

    return AudioMetadata(
        filename=filename,
        file_format=file_format,
        size_bytes=size_bytes,
        duration_sec=round(duration_sec, 2),
        sample_rate=sample_rate,
        channels=channels,
        waveform_peaks=_compute_peaks(arr),
    )


def process_audio_bytes(filename: str, audio_bytes: bytes) -> AudioMetadata:
    """Validate uploaded audio bytes and extract duration, stream info, and waveform peaks."""
    ext = validate_audio_filename(filename, len(audio_bytes))
    with temporary_audio_file(audio_bytes, ext) as tmp_path:
        try:
            return _inspect_with_pyav(tmp_path, filename, ext, len(audio_bytes))
        except ImportError:
            if ext == "wav":
                return _inspect_wav_fallback(tmp_path, filename, ext, len(audio_bytes))
            raise AudioValidationError(
                "PyAV ('av') is required to process MP3 and M4A audio files."
            )
        except AudioValidationError:
            raise
        except Exception as exc:
            if ext == "wav":
                try:
                    return _inspect_wav_fallback(tmp_path, filename, ext, len(audio_bytes))
                except Exception:
                    pass
            raise AudioValidationError(
                f"Unable to decode '{filename}'. Ensure the file is a valid, uncorrupted {ext.upper()} recording. ({exc})"
            ) from exc

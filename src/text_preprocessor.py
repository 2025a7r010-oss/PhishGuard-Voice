"""Transcript preprocessing and sentence segmentation utilities."""

from __future__ import annotations

import re

_WHITESPACE_RE = re.compile(r"\s+")
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


def normalize_transcript(text: str) -> str:
    """Normalize irregular whitespace while preserving punctuation and casing."""
    if not text:
        return ""
    return _WHITESPACE_RE.sub(" ", text).strip()


def split_sentences(text: str) -> list[str]:
    """Split normalized transcript into sentences for context-aware inspection."""
    cleaned = normalize_transcript(text)
    if not cleaned:
        return []
    parts = [s.strip() for s in _SENTENCE_SPLIT_RE.split(cleaned) if s.strip()]
    return parts if parts else [cleaned]


def extract_context_excerpt(text: str, start_idx: int, end_idx: int, window: int = 65) -> str:
    """Extract a readable surrounding transcript excerpt around a matched span."""
    left = max(0, start_idx - window)
    right = min(len(text), end_idx + window)

    # Expand slightly to avoid cutting words in half
    if left > 0:
        space = text.rfind(" ", 0, left)
        if space != -1 and left - space < 16:
            left = space + 1
    if right < len(text):
        space = text.find(" ", right)
        if space != -1 and space - right < 16:
            right = space

    excerpt = text[left:right].strip()
    prefix = "..." if left > 0 else ""
    suffix = "..." if right < len(text) else ""
    return f"{prefix}{excerpt}{suffix}"

"""Central configuration constants for the Phishing Call Detector application."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "phishing_analyzer.db"

APP_NAME = "PhishGuard Voice – AI-Based Phishing Call Detection and Risk Analyzer"
APP_SHORT_NAME = "PhishGuard Voice"
APP_VERSION = "2.0.0"

PUBLIC_PAGES = frozenset(
    {
        "landing",
        "home",
        "dashboard",
        "call_analysis",
        "comparison",
        "settings",
        "documentation",
        "login",
        "register",
    }
)
PROTECTED_PAGES = frozenset({"history"})

PRIVACY_LIMITATIONS_TEXT = (
    "Privacy Shield runs automated detection and redaction locally before storage and reporting, "
    "but anonymization is not 100% guaranteed. Spoken colloquial names, partial identifiers, or "
    "unusual formats may not always be caught automatically."
)

CIA_TRIAD_NOTES = {
    "Confidentiality": (
        "Privacy Shield redacts detected personal identifiers before persisting transcripts or "
        "exporting PDF reports; raw uploaded audio is processed in temporary storage and deleted "
        "immediately; user passwords are salted and hashed with PBKDF2-HMAC-SHA256; and all "
        "transcription and analysis run locally without silent external API sharing."
    ),
    "Integrity": (
        "Audio uploads are validated for extension, size, and playable stream structure; "
        "database writes use parameterized SQLite transactions with rollback on errors; "
        "unique analysis IDs prevent collisions; and risk scoring deduplicates rules and checks context."
    ),
    "Availability": (
        "SQLite persistence retains records safely across application restarts; clear empty states "
        "and error messages allow retrying failed transcriptions without crashing the interface."
    ),
}

SUPPORTED_AUDIO_FORMATS = ("wav", "mp3", "m4a")
MAX_AUDIO_SIZE_MB = 50
MAX_AUDIO_DURATION_SEC = 1800  # 30 minutes

WHISPER_MODELS = ("tiny", "base", "small")
DEFAULT_WHISPER_MODEL = "base"
LANGUAGE_OPTIONS = ("auto", "en")
DEFAULT_LANGUAGE = "auto"

# Consistent Risk Classification Thresholds
RISK_THRESHOLDS = {
    "Low Risk": (0, 30),
    "Medium Risk": (31, 60),
    "High Risk": (61, 100),
}

DISCLAIMER_TEXT = (
    "Disclaimer: This result is an automated indicator-based risk assessment intended for "
    "decision support and awareness. It is not definitive proof that a call is fraudulent "
    "or legitimate, and it does not guarantee 100% accuracy. Always verify sensitive requests "
    "through official, independently obtained contact channels."
)

NAV_ITEMS = [
    ("home", "Home"),
    ("call_analysis", "Call Analysis"),
    ("dashboard", "Dashboard"),
    ("history", "Analysis History"),
    ("comparison", "Multi-Call Comparison"),
    ("settings", "Settings"),
    ("documentation", "Project Documentation"),
]

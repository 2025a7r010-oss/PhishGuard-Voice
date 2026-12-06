"""Privacy Shield: automated personal information detection and redaction.

Identifies sensitive personal information (names, phone numbers, emails, addresses,
bank account numbers, debit/credit card numbers, government IDs, UPI IDs, and DOBs)
and replaces them with typed placeholders before risk analysis, history storage,
and PDF export—while preserving phishing indicators intact.

Limitations: Automated PII detection combines contextual cues, Luhn/format validation,
and pattern matching; it is not infallible and may miss unusual or colloquial spoken PII.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

# Phishing / cybersecurity / generic capitalized words that must NEVER be redacted as person names
_NON_NAME_WORDS: frozenset[str] = frozenset(
    {
        "hello", "hi", "hey", "dear", "sir", "madam", "mr", "mrs", "ms", "dr", "prof",
        "good", "morning", "afternoon", "evening", "please", "thank", "thanks", "sorry",
        "yes", "no", "okay", "ok", "well", "sure", "urgent", "immediately", "warning",
        "alert", "notice", "attention", "important", "final", "today", "tomorrow", "now",
        "bank", "banking", "account", "card", "debit", "credit", "atm", "upi", "pin",
        "cvv", "otp", "kyc", "password", "passcode", "code", "verification", "verify",
        "fraud", "security", "department", "customer", "support", "service", "services",
        "help", "desk", "helpdesk", "technical", "team", "officer", "manager", "agent",
        "representative", "reserve", "federal", "central", "national", "state", "government",
        "police", "cyber", "crime", "cell", "tax", "income", "customs", "telecom", "irs",
        "rbi", "trai", "sbi", "hdfc", "icici", "axis", "microsoft", "amazon", "apple",
        "google", "anydesk", "teamviewer", "quicksupport", "rustdesk", "whatsapp", "sms",
        "email", "phone", "mobile", "number", "address", "aadhaar", "aadhar", "pan",
        "ssn", "passport", "sunday", "monday", "tuesday", "wednesday", "thursday",
        "friday", "saturday", "january", "february", "march", "april", "may", "june",
        "july", "august", "september", "october", "november", "december", "india",
        "united", "states", "english", "general", "unknown", "phishguard", "voice",
        "your", "you", "our", "we", "this", "that", "the", "from", "calling", "speaking",
        "suspended", "blocked", "frozen", "deactivated", "closed", "unauthorized",
        "transaction", "transfer", "payment", "refund", "escrow", "bitcoin", "crypto",
    }
)


@dataclass
class PrivacyShieldResult:
    """Outcome of Privacy Shield redaction without exposing raw PII values."""

    protected_transcript: str
    items_detected: int
    items_redacted: int
    protected_types: list[str] = field(default_factory=list)
    used_redacted_transcript: bool = True
    enabled: bool = True
    limitations_note: str = (
        "Automated PII detection reduces exposure of personal identifiers but is not 100% "
        "infallible; unusual spoken names, partial numbers, or regional formats may not be redacted."
    )

    def to_summary_dict(self) -> dict[str, Any]:
        """Return privacy-safe summary metadata containing zero original PII."""
        return {
            "enabled": self.enabled,
            "status": "Active — Protected Transcript Analyzed" if self.enabled else "Bypassed by User Setting",
            "items_detected": self.items_detected,
            "items_redacted": self.items_redacted,
            "protected_types": list(self.protected_types),
            "used_redacted_transcript": self.used_redacted_transcript,
            "limitations_note": self.limitations_note,
        }


def _luhn_is_valid(digits: str) -> bool:
    """Validate candidate card numbers with the Luhn checksum."""
    if not digits.isdigit() or not (13 <= len(digits) <= 19):
        return False
    total = 0
    reverse_digits = digits[::-1]
    for idx, ch in enumerate(reverse_digits):
        n = int(ch)
        if idx % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


# Ordered from highest specificity to broader patterns
_EMAIL_RE = re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b")
_UPI_RE = re.compile(r"\b[a-zA-Z0-9._-]{2,}@[a-zA-Z]{2,20}\b")
_PAN_RE = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")
_SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_AADHAAR_RE = re.compile(
    r"(?:(?<=\baadhaar\s)|(?<=\baadhaar\snumber\s)|(?<=\baadhaar\sis\s)|"
    r"(?<=\baadhaar\snumber\sis\s)|(?<=\baadhar\s)|(?<=\bid\snumber\sis\s))?"
    r"\b\d{4}[\s-]\d{4}[\s-]\d{4}\b",
    re.IGNORECASE,
)
_GOV_ID_CTX_RE = re.compile(
    r"\b(?:aadhaar|aadhar|pan\s+card|pan\s+number|ssn|social\s+security(?:\s+number)?|"
    r"passport(?:\s+number)?)\s*(?:number\s*)?(?:is|:)?\s*([A-Z0-9][A-Z0-9\s-]{5,18}[A-Z0-9])\b",
    re.IGNORECASE,
)
_CARD_CANDIDATE_RE = re.compile(r"\b(?:\d{4}[\s-]?){3}\d{1,7}\b")
_BANK_ACCT_CTX_RE = re.compile(
    r"\b(?:account\s*(?:number|no\.?|#)|a/c\s*(?:no\.?)?|ifsc(?:\s*code)?)\s*(?:is|:)?\s*"
    r"([A-Z]{4}0[A-Z0-9]{6}|\d{9,18})\b",
    re.IGNORECASE,
)
_PHONE_RE = re.compile(
    r"(?:(?:\+?\d{1,3}[\s.-]?)?(?:\(\d{2,4}\)[\s.-]?)?\b\d{3,5}[\s.-]?\d{3,5}[\s.-]?\d{2,5}\b)"
)
_DOB_CTX_RE = re.compile(
    r"\b(?:date\s+of\s+birth|dob|born\s+on)\s*(?:is|:)?\s*"
    r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{2,4})\b",
    re.IGNORECASE,
)
_ADDRESS_RE = re.compile(
    r"\b(?:flat|house|apt|apartment|plot|sector|block|street|st\.?|road|rd\.?|lane|avenue|ave\.?)\s+"
    r"(?:no\.?\s*)?[a-zA-Z0-9#/-]{1,12}(?:[\s,]+[a-zA-Z0-9#./-]{1,20}){1,6}"
    r"(?:[\s,]+(?:pin|zip)?\s*\d{5,6})?\b",
    re.IGNORECASE,
)

# Multi-signal name detection: case-insensitive greeting/title/intro + capitalized proper-noun name
_NAME_GREETING_RE = re.compile(
    r"(?i:\b(?:hello|hi|hey|dear|mr\.?|mrs\.?|ms\.?|dr\.?|my\s+name\s+is|"
    r"this\s+is|speaking\s+(?:with|to)|am\s+i\s+speaking\s+(?:with|to)|caller\s+name\s+is)[,:]?\s+)"
    r"([A-Z][a-z]{1,20}(?:\s+[A-Z][a-z]{1,20}){0,2})\b"
)


def _is_valid_person_name_candidate(candidate: str) -> bool:
    tokens = [t.strip(".,!?;:") for t in candidate.split() if t.strip(".,!?;:")]
    if not tokens or len(tokens) > 3:
        return False
    for tok in tokens:
        if tok.lower() in _NON_NAME_WORDS or len(tok) < 2:
            return False
    return True


def _is_valid_phone_candidate(raw: str) -> bool:
    digits = re.sub(r"\D", "", raw)
    # Typical telephone numbers are 10 to 13 digits; avoid short numbers like "15 minutes" or "6 digit"
    return 10 <= len(digits) <= 13


def redact_personal_info(transcript: str, enabled: bool = True) -> PrivacyShieldResult:
    """Detect and redact PII spans from a transcript while preserving phishing cues."""
    if not transcript or not transcript.strip():
        return PrivacyShieldResult(
            protected_transcript=transcript or "",
            items_detected=0,
            items_redacted=0,
            protected_types=[],
            used_redacted_transcript=enabled,
            enabled=enabled,
        )

    if not enabled:
        return PrivacyShieldResult(
            protected_transcript=transcript,
            items_detected=0,
            items_redacted=0,
            protected_types=[],
            used_redacted_transcript=False,
            enabled=False,
        )

    # Collect (start, end, placeholder, human_type_label)
    spans: list[tuple[int, int, str, str]] = []

    for m in _EMAIL_RE.finditer(transcript):
        spans.append((m.start(), m.end(), "[EMAIL ADDRESS]", "Email Address"))

    for m in _UPI_RE.finditer(transcript):
        # Skip if already matched as an email (has a dot TLD after @)
        if "." not in m.group(0).split("@", 1)[1]:
            spans.append((m.start(), m.end(), "[UPI ID]", "UPI Identifier"))

    for m in _PAN_RE.finditer(transcript):
        spans.append((m.start(), m.end(), "[GOV ID]", "Government ID"))

    for m in _SSN_RE.finditer(transcript):
        spans.append((m.start(), m.end(), "[GOV ID]", "Government ID"))

    for m in _AADHAAR_RE.finditer(transcript):
        spans.append((m.start(), m.end(), "[GOV ID]", "Government ID"))

    for m in _GOV_ID_CTX_RE.finditer(transcript):
        spans.append((m.start(1), m.end(1), "[GOV ID]", "Government ID"))

    for m in _DOB_CTX_RE.finditer(transcript):
        spans.append((m.start(1), m.end(1), "[DOB]", "Date of Birth"))

    for m in _BANK_ACCT_CTX_RE.finditer(transcript):
        spans.append((m.start(1), m.end(1), "[BANK ACCOUNT]", "Bank Account Number"))

    for m in _CARD_CANDIDATE_RE.finditer(transcript):
        digits = re.sub(r"\D", "", m.group(0))
        ctx_window = transcript[max(0, m.start() - 35) : min(len(transcript), m.end() + 20)].lower()
        if _luhn_is_valid(digits) or ("card" in ctx_window and len(digits) >= 13):
            spans.append((m.start(), m.end(), "[CARD NUMBER]", "Payment Card Number"))

    for m in _PHONE_RE.finditer(transcript):
        if _is_valid_phone_candidate(m.group(0)):
            spans.append((m.start(), m.end(), "[PHONE NUMBER]", "Phone Number"))

    for m in _ADDRESS_RE.finditer(transcript):
        spans.append((m.start(), m.end(), "[ADDRESS]", "Home Address"))

    for m in _NAME_GREETING_RE.finditer(transcript):
        candidate = m.group(1)
        if _is_valid_person_name_candidate(candidate):
            spans.append((m.start(1), m.end(1), "[NAME]", "Person Name"))

    if not spans:
        return PrivacyShieldResult(
            protected_transcript=transcript,
            items_detected=0,
            items_redacted=0,
            protected_types=[],
            used_redacted_transcript=True,
            enabled=True,
        )

    # Resolve overlaps cleanly: prioritize earlier start, then longer span
    spans.sort(key=lambda item: (item[0], -(item[1] - item[0])))
    non_overlapping: list[tuple[int, int, str, str]] = []
    for s, e, placeholder, label in spans:
        if not non_overlapping or s >= non_overlapping[-1][1]:
            non_overlapping.append((s, e, placeholder, label))

    parts: list[str] = []
    cursor = 0
    protected_types: list[str] = []
    for s, e, placeholder, label in non_overlapping:
        if s > cursor:
            parts.append(transcript[cursor:s])
        parts.append(placeholder)
        if label not in protected_types:
            protected_types.append(label)
        cursor = e

    if cursor < len(transcript):
        parts.append(transcript[cursor:])

    redacted_text = "".join(parts)
    count = len(non_overlapping)
    return PrivacyShieldResult(
        protected_transcript=redacted_text,
        items_detected=count,
        items_redacted=count,
        protected_types=protected_types,
        used_redacted_transcript=True,
        enabled=True,
    )

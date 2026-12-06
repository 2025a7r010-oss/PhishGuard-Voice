"""Transparent, context-aware phishing indicator detection engine.

Evaluates privacy-protected transcripts across 7 social-engineering categories using
weighted pattern rules, advisory-context filtering, and rule-level deduplication.
This is an explainable rule-based engine (NOT a trained machine-learning classifier).
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from typing import Any

from src.text_preprocessor import extract_context_excerpt, normalize_transcript


@dataclass(frozen=True)
class IndicatorRule:
    """Definition of a single weighted phishing indicator pattern."""

    rule_id: str
    category: str
    pattern: re.Pattern[str]
    weight: int
    explanation: str


@dataclass
class DetectedIndicator:
    """A suspicious phrase detected inside a call transcript."""

    rule_id: str
    category: str
    matched_phrase: str
    weight: int
    severity: str
    explanation: str
    excerpt: str
    occurrence_count: int = 1
    contribution_pct: float = 0.0
    spans: list[tuple[int, int]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "category": self.category,
            "matched_phrase": self.matched_phrase,
            "weight": self.weight,
            "severity": self.severity,
            "explanation": self.explanation,
            "excerpt": self.excerpt,
            "occurrence_count": self.occurrence_count,
            "contribution_pct": self.contribution_pct,
            "spans": [list(s) for s in self.spans],
        }


# Context guard: skip matches inside clearly protective/educational statements
_PROTECTIVE_CONTEXT_RE = re.compile(
    r"\b(never\s+share|do\s+not\s+share|don'?t\s+share|never\s+disclose|"
    r"never\s+ask\s+(?:you\s+)?for|will\s+never\s+request|avoid\s+sharing|"
    r"beware\s+of|do\s+not\s+give|don'?t\s+give|never\s+reveal)\b",
    re.IGNORECASE,
)

# Weighted multi-word / intent-specific indicator rules across 7 core categories
# Supports both raw terminology and Privacy Shield placeholders like [BANK ACCOUNT], [CARD NUMBER], [GOV ID], [UPI ID]
INDICATOR_RULES: tuple[IndicatorRule, ...] = (
    # 1. OTP and verification requests
    IndicatorRule(
        rule_id="otp_share_request",
        category="OTP & Verification Requests",
        pattern=re.compile(
            r"\b(?:share|tell\s+me|give\s+me|read(?:\s+out)?|provide|send|confirm|enter|dictate)\s+"
            r"(?:me\s+)?(?:the\s+|your\s+)?(?:otp|one[\s-]time\s+password|verification\s+code|"
            r"security\s+code|6[\s-]digit\s+code|four[\s-]digit\s+code|passcode)\b",
            re.IGNORECASE,
        ),
        weight=26,
        explanation=(
            "Requests the caller's one-time password (OTP) or verification code. Legitimate "
            "institutions rarely ask callers to read back authentication codes over voice calls."
        ),
    ),
    IndicatorRule(
        rule_id="otp_receive_prompt",
        category="OTP & Verification Requests",
        pattern=re.compile(
            r"\b(?:you\s+(?:will|just)\s+receive[d]?|sent\s+you)\s+(?:an?\s+)?"
            r"(?:otp|verification\s+code|security\s+code)\b",
            re.IGNORECASE,
        ),
        weight=16,
        explanation=(
            "References triggering or sending a verification code during the call, which is "
            "commonly used in account-takeover or unauthorized login attempts."
        ),
    ),
    IndicatorRule(
        rule_id="suspicious_account_verification",
        category="OTP & Verification Requests",
        pattern=re.compile(
            r"\b(?:verify\s+your\s+(?:account|identity|kyc|card)\s+(?:immediately|urgently|right\s+now|"
            r"on\s+this\s+call|over\s+the\s+phone)|complete\s+(?:your\s+)?kyc\s+(?:immediately|now|today))\b",
            re.IGNORECASE,
        ),
        weight=18,
        explanation=(
            "Pressures the user to complete urgent KYC or account verification directly over an "
            "unsolicited phone call."
        ),
    ),
    # 2. Banking and financial information requests
    IndicatorRule(
        rule_id="banking_credentials_request",
        category="Banking & Financial Information Requests",
        pattern=re.compile(
            r"(?:\b(?:share|provide|confirm|tell\s+me|give\s+me|enter)\s+(?:your\s+)?"
            r"(?:cvv|card\s+number|debit\s+card\s+(?:number|pin|details)|credit\s+card\s+(?:number|pin|details)|"
            r"bank\s+account\s+(?:number|details)|account\s+details|atm\s+pin|upi\s+pin|"
            r"net\s*banking\s+(?:password|id)|bank\s+password|expiry\s+date)\b|"
            r"\b(?:share|provide|confirm|tell\s+me|give\s+me|enter)\s+(?:your\s+)?\[(?:CARD NUMBER|BANK ACCOUNT)\])",
            re.IGNORECASE,
        ),
        weight=28,
        explanation=(
            "Asks for sensitive banking credentials or account/card details such as CVV, PIN, "
            "or account numbers, which legitimate banks do not ask you to disclose on unsolicited calls."
        ),
    ),
    IndicatorRule(
        rule_id="unauthorized_transaction_claim",
        category="Banking & Financial Information Requests",
        pattern=re.compile(
            r"\b(?:unauthorized|suspicious|fraudulent)\s+(?:transaction|charge|debit|withdrawal|"
            r"transfer)\s+(?:of|on|from)\s+(?:your\s+)?(?:account|card)\b",
            re.IGNORECASE,
        ),
        weight=16,
        explanation=(
            "Claims an unauthorized transaction has occurred to create alarm and steer the recipient "
            "into disclosing financial credentials."
        ),
    ),
    # 3. Urgency and threatening language
    IndicatorRule(
        rule_id="account_suspension_threat",
        category="Urgency & Threatening Language",
        pattern=re.compile(
            r"\b(?:your\s+)?(?:bank\s+)?(?:account|card|sim|service|upi)\s+(?:will\s+be|is\s+going\s+to\s+be|"
            r"has\s+been)\s+(?:blocked|suspended|frozen|deactivated|closed|terminated)\b",
            re.IGNORECASE,
        ),
        weight=20,
        explanation=(
            "Uses threats of imminent account, card, or service suspension to pressure the listener "
            "into complying before verifying independently."
        ),
    ),
    IndicatorRule(
        rule_id="immediate_action_pressure",
        category="Urgency & Threatening Language",
        pattern=re.compile(
            r"\b(?:act\s+immediately|within\s+(?:the\s+next\s+)?\d+\s+(?:minutes?|hours?)|"
            r"before\s+(?:midnight|today\s+ends|the\s+deadline)|right\s+away\s+or\s+(?:lose|face)|"
            r"legal\s+action\s+(?:will\s+be\s+taken|against\s+you)|arrest\s+warrant)\b",
            re.IGNORECASE,
        ),
        weight=20,
        explanation=(
            "Applies artificial time pressure or legal/punitive threats designed to bypass careful "
            "verification."
        ),
    ),
    # 4. Impersonation of banks, government officials or customer support
    IndicatorRule(
        rule_id="bank_impersonation",
        category="Impersonation Claims",
        pattern=re.compile(
            r"\b(?:calling\s+from|speaking\s+from|this\s+is\s+(?:the\s+)?|represent(?:ing)?)\s+"
            r"(?:your\s+bank|the\s+(?:bank|fraud\s+department|security\s+department|card\s+services|"
            r"reserve\s+bank|rbi))\b",
            re.IGNORECASE,
        ),
        weight=18,
        explanation=(
            "Asserts affiliation with a bank or banking fraud/security department. Caller ID and "
            "verbal claims can be spoofed."
        ),
    ),
    IndicatorRule(
        rule_id="government_impersonation",
        category="Impersonation Claims",
        pattern=re.compile(
            r"\b(?:calling\s+from|speaking\s+from|officer\s+(?:from|with)|represent(?:ing)?)\s+"
            r"(?:the\s+)?(?:cyber\s*(?:crime|cell)|police|tax\s+department|income\s+tax|irs|"
            r"customs|telecom\s+authority|trai|government\s+department)\b",
            re.IGNORECASE,
        ),
        weight=22,
        explanation=(
            "Claims authority from law enforcement, tax, telecom, or government agencies—a frequent "
            "social-engineering tactic to induce compliance."
        ),
    ),
    IndicatorRule(
        rule_id="support_impersonation",
        category="Impersonation Claims",
        pattern=re.compile(
            r"\b(?:calling\s+from|this\s+is)\s+(?:the\s+)?(?:technical\s+support|customer\s+(?:care|support)|"
            r"help\s*desk|microsoft\s+support|amazon\s+support)\b",
            re.IGNORECASE,
        ),
        weight=15,
        explanation=(
            "Claims to be customer or technical support initiating an unsolicited outbound verification "
            "or troubleshooting call."
        ),
    ),
    # 5. Suspicious links and instructions
    IndicatorRule(
        rule_id="suspicious_link_instruction",
        category="Suspicious Links & Instructions",
        pattern=re.compile(
            r"\b(?:click\s+(?:on\s+)?(?:the|this)\s+link|open\s+(?:the|this)\s+(?:link|url|sms\s+link)|"
            r"visit\s+(?:the\s+)?link\s+(?:i\s+)?sent)\b",
            re.IGNORECASE,
        ),
        weight=20,
        explanation=(
            "Directs the call recipient to open an unverified link sent via SMS, email, or messaging "
            "apps, which may lead to credential-harvesting pages."
        ),
    ),
    IndicatorRule(
        rule_id="remote_access_app_request",
        category="Suspicious Links & Instructions",
        pattern=re.compile(
            r"\b(?:download|install|open)\s+(?:the\s+)?(?:anydesk|teamviewer|quicksupport|rustdesk|"
            r"screen[\s-]sharing\s+app|remote\s+(?:access|support)\s+app)\b",
            re.IGNORECASE,
        ),
        weight=28,
        explanation=(
            "Asks the user to install or open remote-access or screen-sharing software, which can "
            "grant an attacker direct control over the device or banking apps."
        ),
    ),
    # 6. Requests for personal information
    IndicatorRule(
        rule_id="personal_id_request",
        category="Personal Information Requests",
        pattern=re.compile(
            r"(?:\b(?:share|provide|confirm|tell\s+me|give\s+me)\s+(?:your\s+)?"
            r"(?:aadhaar(?:\s+number)?|pan(?:\s+card|\s+number)?|social\s+security(?:\s+number)?|"
            r"ssn|passport\s+number|date\s+of\s+birth|mother'?s\s+maiden\s+name|home\s+address|email\s+address)\b|"
            r"\b(?:share|provide|confirm|tell\s+me|give\s+me)\s+(?:your\s+)?\[(?:GOV ID|DOB|ADDRESS|EMAIL ADDRESS|PHONE NUMBER)\])",
            re.IGNORECASE,
        ),
        weight=22,
        explanation=(
            "Requests sensitive personally identifiable information (such as national ID, tax ID, "
            "SSN, address, or date of birth) over an unverified call."
        ),
    ),
    # 7. Suspicious payment demands
    IndicatorRule(
        rule_id="suspicious_payment_demand",
        category="Suspicious Payment Demands",
        pattern=re.compile(
            r"(?:\b(?:transfer\s+(?:the\s+)?(?:money|funds|amount)\s+(?:to|into)\s+(?:a\s+)?(?:safe|secure|"
            r"verification|escrow|new)\s+account|pay\s+(?:via|using)\s+(?:gift\s+cards?|crypto|bitcoin|"
            r"wire\s+transfer)|approve\s+(?:the\s+)?(?:upi|payment)\s+request|"
            r"send\s+(?:money|funds|payment)\s+(?:immediately|now|to))\b|"
            r"\b(?:transfer|send)\s+(?:the\s+)?(?:money|funds|amount|payment)\s+(?:to|into)\s+\[(?:BANK ACCOUNT|UPI ID)\])",
            re.IGNORECASE,
        ),
        weight=26,
        explanation=(
            "Demands urgent fund transfers, payment approvals, or hard-to-reverse payment methods "
            "(such as gift cards, cryptocurrency, or external escrow accounts)."
        ),
    ),
)


def _severity_for_weight(weight: int) -> str:
    if weight >= 24:
        return "High"
    if weight >= 18:
        return "Medium"
    return "Low"


def _is_protective_sentence(transcript: str, start_idx: int, end_idx: int) -> bool:
    """Check whether the surrounding sentence is advising AGAINST sharing sensitive info."""
    left_dot = max(
        transcript.rfind(".", 0, start_idx),
        transcript.rfind("!", 0, start_idx),
        transcript.rfind("?", 0, start_idx),
    )
    sent_start = left_dot + 1 if left_dot != -1 else 0
    right_candidates = [
        idx
        for idx in (
            transcript.find(".", end_idx),
            transcript.find("!", end_idx),
            transcript.find("?", end_idx),
        )
        if idx != -1
    ]
    sent_end = min(right_candidates) if right_candidates else len(transcript)
    sentence = transcript[sent_start:sent_end]
    return bool(_PROTECTIVE_CONTEXT_RE.search(sentence))


def detect_indicators(transcript: str) -> list[DetectedIndicator]:
    """Scan normalized/redacted transcript for suspicious phishing indicators.

    Each indicator rule is counted at most once to avoid double counting, while all
    non-protective occurrences are recorded as highlight spans.
    """
    cleaned = normalize_transcript(transcript)
    if not cleaned:
        return []

    detected: list[DetectedIndicator] = []
    for rule in INDICATOR_RULES:
        valid_matches: list[re.Match[str]] = []
        for match in rule.pattern.finditer(cleaned):
            if _is_protective_sentence(cleaned, match.start(), match.end()):
                continue
            valid_matches.append(match)

        if not valid_matches:
            continue

        first = valid_matches[0]
        spans = [(m.start(), m.end()) for m in valid_matches]
        detected.append(
            DetectedIndicator(
                rule_id=rule.rule_id,
                category=rule.category,
                matched_phrase=first.group(0),
                weight=rule.weight,
                severity=_severity_for_weight(rule.weight),
                explanation=rule.explanation,
                excerpt=extract_context_excerpt(cleaned, first.start(), first.end()),
                occurrence_count=len(valid_matches),
                spans=spans,
            )
        )

    detected.sort(key=lambda item: item.weight, reverse=True)
    return detected


def render_highlighted_transcript_html(
    transcript: str,
    indicators: list[dict[str, Any]] | list[DetectedIndicator],
) -> str:
    """Render privacy-protected transcript with suspicious spans safely highlighted in HTML."""
    cleaned = normalize_transcript(transcript)
    if not cleaned:
        return ""

    raw_spans: list[tuple[int, int, str]] = []
    for ind in indicators:
        if isinstance(ind, DetectedIndicator):
            spans = ind.spans
            label = f"{ind.category}: {ind.matched_phrase}"
        else:
            spans = [tuple(s) for s in ind.get("spans", [])]  # type: ignore[misc]
            label = f"{ind.get('category', 'Indicator')}: {ind.get('matched_phrase', '')}"
        for start, end in spans:
            if 0 <= start < end <= len(cleaned):
                raw_spans.append((start, end, label))

    if not raw_spans:
        return html.escape(cleaned)

    raw_spans.sort(key=lambda x: (x[0], -(x[1] - x[0])))
    merged: list[tuple[int, int, str]] = []
    for start, end, label in raw_spans:
        if not merged or start >= merged[-1][1]:
            merged.append((start, end, label))
        else:
            prev_s, prev_e, prev_l = merged[-1]
            if end > prev_e:
                merged[-1] = (prev_s, end, f"{prev_l} | {label}")

    chunks: list[str] = []
    cursor = 0
    for start, end, label in merged:
        if start > cursor:
            chunks.append(html.escape(cleaned[cursor:start]))
        safe_title = html.escape(label, quote=True)
        safe_segment = html.escape(cleaned[start:end])
        chunks.append(f'<mark class="pg-highlight" title="{safe_title}">{safe_segment}</mark>')
        cursor = end

    if cursor < len(cleaned):
        chunks.append(html.escape(cleaned[cursor:]))

    return "".join(chunks)

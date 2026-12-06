"""Weighted risk scoring, Low/Medium/High classification, call-type inference, and precautions."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from src.detector import DetectedIndicator, detect_indicators
from src.text_preprocessor import normalize_transcript


@dataclass
class AnalysisAssessment:
    """Complete risk assessment produced from a privacy-protected call transcript."""

    normalized_transcript: str
    risk_score: int
    risk_classification: str
    assessment_summary: str
    scoring_reasoning: str
    call_type: str
    call_type_reason: str
    indicators: list[DetectedIndicator]
    precautions: list[str]


_CALL_TYPE_PATTERNS: dict[str, tuple[re.Pattern[str], str]] = {
    "Banking-related": (
        re.compile(
            r"\b(?:bank|debit\s+card|credit\s+card|atm\s+pin|cvv|net\s*banking|"
            r"savings\s+account|fraud\s+department|reserve\s+bank|rbi|bank\s+account)\b",
            re.IGNORECASE,
        ),
        "banking, card, or bank account terminology",
    ),
    "Verification-related": (
        re.compile(
            r"\b(?:otp|one[\s-]time\s+password|verification\s+code|security\s+code|"
            r"verify\s+your\s+(?:account|identity|kyc)|kyc|passcode|6[\s-]digit\s+code)\b",
            re.IGNORECASE,
        ),
        "identity, KYC, or one-time verification code prompts",
    ),
    "Customer support": (
        re.compile(
            r"\b(?:customer\s+(?:care|support)|technical\s+support|help\s*desk|"
            r"anydesk|teamviewer|quicksupport|remote\s+(?:access|support)|service\s+ticket)\b",
            re.IGNORECASE,
        ),
        "customer/technical support or remote troubleshooting references",
    ),
    "Financial transaction": (
        re.compile(
            r"\b(?:upi|payment|wire\s+transfer|refund|loan|tax\s+department|income\s+tax|"
            r"irs|gift\s+card|escrow|transaction|funds|transfer\s+the\s+money)\b",
            re.IGNORECASE,
        ),
        "payment, transfer, tax, or financial transaction references",
    ),
    "Personal information request": (
        re.compile(
            r"(?:\b(?:aadhaar|aadhar|pan\s+card|pan\s+number|social\s+security|ssn|"
            r"passport\s+number|date\s+of\s+birth|mother'?s\s+maiden\s+name|home\s+address)\b|"
            r"\[(?:GOV ID|DOB|ADDRESS)\])",
            re.IGNORECASE,
        ),
        "requests or references involving personal identity information",
    ),
}


def calculate_risk_details(indicators: list[DetectedIndicator]) -> tuple[int, str]:
    """Compute a transparent 0-100 risk score and return (score, reasoning)."""
    if not indicators:
        return (
            0,
            "Score 0/100: No weighted phishing indicator patterns matched in non-advisory context.",
        )

    base_score = sum(ind.weight for ind in indicators)
    unique_categories = {ind.category for ind in indicators}

    synergy_bonus = 0
    if len(unique_categories) == 2:
        synergy_bonus = 6
    elif len(unique_categories) >= 3:
        synergy_bonus = 12

    total_score = min(100, max(0, base_score + synergy_bonus))

    # Populate each indicator's relative share of the total weight contribution
    if base_score > 0:
        for ind in indicators:
            ind.contribution_pct = round((ind.weight / base_score) * 100.0, 1)

    parts = [f"Base indicator weight sum: {base_score} pts across {len(indicators)} unique rule(s)"]
    if synergy_bonus > 0:
        parts.append(
            f"multi-category social-engineering synergy (+{synergy_bonus} pts across {len(unique_categories)} categories)"
        )
    if base_score + synergy_bonus > 100:
        parts.append("capped at maximum scale (100)")
    reasoning = "; ".join(parts) + f" → Final assessed score: {total_score}/100."
    return total_score, reasoning


def calculate_risk_score(indicators: list[DetectedIndicator]) -> int:
    """Compute a transparent 0-100 risk score from unique detected indicators."""
    score, _ = calculate_risk_details(indicators)
    return score


def classify_risk(score: int) -> str:
    """Classify numeric risk score (0-100) into Low, Medium, or High Risk."""
    if score <= 30:
        return "Low Risk"
    if score <= 60:
        return "Medium Risk"
    return "High Risk"


def summarize_assessment(classification: str, indicator_count: int) -> str:
    """Return carefully worded, non-absolute assessment summary text."""
    if classification == "High Risk":
        return (
            f"Potential phishing indicators detected (Elevated / High Risk): {indicator_count} distinct "
            "suspicious indicator(s) were identified in the transcript. This reflects strong patterns "
            "often seen in social-engineering calls, though it is an automated risk signal rather than "
            "definitive proof of fraud."
        )
    if classification == "Medium Risk":
        return (
            f"Potential phishing indicators detected (Medium Risk): {indicator_count} suspicious indicator(s) "
            "were found. Review the flagged statements and verify the caller independently."
        )
    if indicator_count > 0:
        return (
            "Low overall risk, though a single minor indicator was noted. Automated detection carries "
            "uncertainty—verify context before sharing any sensitive information."
        )
    return (
        "No major suspicious indicators detected in the analyzed transcript. Still exercise routine "
        "caution with unsolicited calls, as automated detection does not guarantee 100% safety."
    )


def classify_call_type(
    transcript: str,
    indicators: list[DetectedIndicator],
) -> tuple[str, str]:
    """Infer call type strictly from transcript evidence, defaulting to Unknown or General."""
    cleaned = normalize_transcript(transcript)
    if not cleaned:
        return "Unknown or General", "Transcript is empty; insufficient evidence to classify call type."

    scores: dict[str, tuple[int, list[str]]] = {}
    for call_type, (pattern, _) in _CALL_TYPE_PATTERNS.items():
        matches = list({m.group(0).lower() for m in pattern.finditer(cleaned)})
        if matches:
            scores[call_type] = (len(matches), matches[:4])

    ind_categories = {ind.category for ind in indicators}
    if "OTP & Verification Requests" in ind_categories and "Verification-related" in scores:
        cnt, terms = scores["Verification-related"]
        scores["Verification-related"] = (cnt + 1, terms)
    if "Banking & Financial Information Requests" in ind_categories and "Banking-related" in scores:
        cnt, terms = scores["Banking-related"]
        scores["Banking-related"] = (cnt + 1, terms)
    if "Suspicious Links & Instructions" in ind_categories and "Customer support" in scores:
        cnt, terms = scores["Customer support"]
        scores["Customer support"] = (cnt + 1, terms)
    if "Suspicious Payment Demands" in ind_categories and "Financial transaction" in scores:
        cnt, terms = scores["Financial transaction"]
        scores["Financial transaction"] = (cnt + 1, terms)
    if "Personal Information Requests" in ind_categories and "Personal information request" in scores:
        cnt, terms = scores["Personal information request"]
        scores["Personal information request"] = (cnt + 1, terms)

    if not scores:
        return (
            "Unknown or General",
            "Insufficient domain-specific evidence in the transcript to assign a specialized call category.",
        )

    best_type, (best_count, matched_terms) = max(scores.items(), key=lambda item: item[1][0])
    if best_count < 2 and not indicators:
        return (
            "Unknown or General",
            "Only a single ambiguous keyword was found; classified as Unknown or General to avoid guessing.",
        )

    reason_desc = _CALL_TYPE_PATTERNS[best_type][1]
    terms_str = ", ".join(f"'{t}'" for t in matched_terms)
    return (
        best_type,
        f"Classified based on {reason_desc} observed in the transcript ({terms_str}).",
    )


def generate_precautions(
    classification: str,
    indicators: list[DetectedIndicator],
    call_type: str,
) -> list[str]:
    """Generate practical, category-grounded precautions for the user."""
    categories = {ind.category for ind in indicators}
    precautions: list[str] = []

    if "OTP & Verification Requests" in categories:
        precautions.append(
            "Do not share one-time passwords (OTPs), verification codes, or passcodes with any caller."
        )
    if (
        "Banking & Financial Information Requests" in categories
        or "Suspicious Payment Demands" in categories
        or call_type in ("Banking-related", "Financial transaction")
    ):
        precautions.append(
            "Never disclose card numbers, CVV, ATM/UPI PINs, or online banking passwords, and do not approve unexpected payment or transfer requests."
        )
    if "Urgency & Threatening Language" in categories or "Impersonation Claims" in categories:
        precautions.append(
            "Hang up and independently verify claims by dialing the official number printed on your bank card, statement, or government website."
        )
    if "Suspicious Links & Instructions" in categories:
        precautions.append(
            "Avoid clicking unverified SMS/email links or installing screen-sharing and remote-access apps during an unsolicited call."
        )
    if "Personal Information Requests" in categories or call_type == "Personal information request":
        precautions.append(
            "Avoid sharing government ID numbers, tax identifiers, or date of birth unless you initiated the call through a trusted channel."
        )

    if not precautions:
        if classification == "Low Risk":
            precautions.append(
                "No major phishing indicators were flagged; continue standard vigilance with unsolicited callers asking for sensitive data."
            )
        else:
            precautions.append(
                "Pause before acting on unexpected requests and confirm through an official, independently verified channel."
            )

    return precautions


def analyze_transcript(transcript: str) -> AnalysisAssessment:
    """Run preprocessing, indicator detection, scoring, and classification on a transcript."""
    cleaned = normalize_transcript(transcript)
    indicators = detect_indicators(cleaned)
    score, reasoning = calculate_risk_details(indicators)
    classification = classify_risk(score)
    summary = summarize_assessment(classification, len(indicators))
    call_type, call_type_reason = classify_call_type(cleaned, indicators)
    precautions = generate_precautions(classification, indicators, call_type)

    return AnalysisAssessment(
        normalized_transcript=cleaned,
        risk_score=score,
        risk_classification=classification,
        assessment_summary=summary,
        scoring_reasoning=reasoning,
        call_type=call_type,
        call_type_reason=call_type_reason,
        indicators=indicators,
        precautions=precautions,
    )


def format_timestamp_label(iso_str: str) -> str:
    """Format an ISO timestamp string for UI and PDF display."""
    return iso_str.replace("T", " ")[:19] + " UTC" if iso_str else ""


def indicator_dicts(indicators: list[DetectedIndicator] | list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Convert DetectedIndicator objects or dicts uniformly into dicts."""
    return [ind.to_dict() if isinstance(ind, DetectedIndicator) else ind for ind in indicators]

"""Unit tests for text preprocessing, 7-category indicator detection, risk scoring, and call-type classification."""

from src.detector import detect_indicators, render_highlighted_transcript_html
from src.risk_engine import analyze_transcript, classify_risk


def test_benign_call_scores_low_and_avoids_single_keyword_false_positive():
    transcript = (
        "Hello, I am calling to confirm our team meeting tomorrow at 10 AM regarding "
        "the bank holiday schedule and project presentation slides."
    )
    res = analyze_transcript(transcript)
    assert res.risk_score <= 30
    assert res.risk_classification == "Low Risk"
    assert res.indicators == []
    assert res.call_type == "Unknown or General"


def test_protective_advisory_context_is_not_flagged_as_attack():
    transcript = (
        "Remember that our bank will never ask for your OTP or CVV over the phone. "
        "Please never share your OTP or verification code with anyone."
    )
    indicators = detect_indicators(transcript)
    assert indicators == []


def test_single_otp_occurrence_does_not_produce_high_risk():
    res = analyze_transcript("Please share your OTP to complete this step.")
    assert res.risk_score <= 30
    assert res.risk_classification == "Low Risk"


def test_multi_tactic_phishing_call_scores_high_risk_with_contributions():
    transcript = (
        "Hello, I am calling from the fraud department of your bank. There is an unauthorized "
        "transaction on your account and your bank account will be suspended within 15 minutes. "
        "Please share your OTP, confirm your CVV immediately, transfer the money to a safe account, "
        "or download AnyDesk so we can verify."
    )
    res = analyze_transcript(transcript)
    assert res.risk_score >= 61
    assert res.risk_classification == "High Risk"
    assert len(res.indicators) >= 5
    assert res.call_type in ("Banking-related", "Verification-related")
    assert any(ind.category == "Suspicious Payment Demands" for ind in res.indicators)
    assert round(sum(ind.contribution_pct for ind in res.indicators), 0) in (99, 100, 101)
    assert "Base indicator weight sum" in res.scoring_reasoning

    highlighted = render_highlighted_transcript_html(res.normalized_transcript, res.indicators)
    assert '<mark class="pg-highlight"' in highlighted


def test_duplicate_phrases_are_not_double_counted_in_score():
    single = analyze_transcript("Please share your OTP right now.")
    repeated = analyze_transcript(
        "Please share your OTP right now. Again, share your OTP and give me your OTP."
    )
    assert single.risk_score == repeated.risk_score
    assert len(repeated.indicators) == 1
    assert repeated.indicators[0].occurrence_count == 3


def test_risk_threshold_boundaries():
    assert classify_risk(0) == "Low Risk"
    assert classify_risk(30) == "Low Risk"
    assert classify_risk(31) == "Medium Risk"
    assert classify_risk(60) == "Medium Risk"
    assert classify_risk(61) == "High Risk"
    assert classify_risk(100) == "High Risk"

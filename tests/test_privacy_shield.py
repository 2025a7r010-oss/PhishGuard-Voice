"""Unit tests for Privacy Shield PII detection, redaction, and phishing indicator preservation."""

from src.privacy_shield import redact_personal_info
from src.risk_engine import analyze_transcript


def test_privacy_shield_example_redacts_name_and_phone_while_preserving_phishing_request():
    original = (
        "Hello Rahul, your phone number is 9876543210. "
        "Please share your bank account details immediately."
    )
    priv = redact_personal_info(original)

    assert priv.protected_transcript == (
        "Hello [NAME], your phone number is [PHONE NUMBER]. "
        "Please share your bank account details immediately."
    )
    assert priv.items_detected == 2
    assert priv.items_redacted == 2
    assert "Person Name" in priv.protected_types
    assert "Phone Number" in priv.protected_types

    # Summary metadata must never expose original PII
    summary_str = str(priv.to_summary_dict())
    assert "Rahul" not in summary_str
    assert "9876543210" not in summary_str

    # Phishing indicators must still be detected on the redacted transcript
    assessment = analyze_transcript(priv.protected_transcript)
    assert len(assessment.indicators) >= 1
    assert any(
        ind.category == "Banking & Financial Information Requests"
        for ind in assessment.indicators
    )


def test_privacy_shield_redacts_email_gov_id_bank_card_and_preserves_risk_cues():
    original = (
        "Dear Priya Sharma, calling from the fraud department of your bank. "
        "Email us at alert@fakebank.example or confirm your Aadhaar 1234 5678 9012, "
        "account number 123456789012, and transfer the money to priya@okaxis immediately. "
        "Please share your OTP now."
    )
    priv = redact_personal_info(original)

    assert "Priya Sharma" not in priv.protected_transcript
    assert "alert@fakebank.example" not in priv.protected_transcript
    assert "1234 5678 9012" not in priv.protected_transcript
    assert "123456789012" not in priv.protected_transcript
    assert "priya@okaxis" not in priv.protected_transcript

    assert "[NAME]" in priv.protected_transcript
    assert "[EMAIL ADDRESS]" in priv.protected_transcript
    assert "[GOV ID]" in priv.protected_transcript
    assert "[BANK ACCOUNT]" in priv.protected_transcript
    assert "[UPI ID]" in priv.protected_transcript

    assessment = analyze_transcript(priv.protected_transcript)
    assert assessment.risk_score >= 61
    assert assessment.risk_classification == "High Risk"


def test_privacy_shield_does_not_misclassify_phishing_terms_as_person_names():
    original = "Hello Fraud Department calling from Reserve Bank regarding your Account."
    priv = redact_personal_info(original)
    assert "[NAME]" not in priv.protected_transcript
    assert "Fraud Department" in priv.protected_transcript

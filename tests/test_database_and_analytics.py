"""Integration tests for SQLite persistence and dynamic analytics aggregations."""

from src.analytics import build_records_dataframe, compute_dashboard_metrics
from src.database import (
    clear_all_analyses,
    delete_analysis,
    get_analysis_by_id,
    get_setting,
    init_db,
    list_analyses,
    save_analysis,
    set_setting,
)
from src.risk_engine import analyze_transcript, indicator_dicts


def test_database_crud_and_analytics(tmp_path):
    db_file = tmp_path / "test_analyzer.db"
    init_db(db_file)

    assert compute_dashboard_metrics([])["total_calls"] == 0

    high_res = analyze_transcript(
        "Calling from the fraud department. Your bank account will be blocked. "
        "Please share your OTP and tell me your ATM PIN."
    )
    low_res = analyze_transcript("Hi, just checking if we are still meeting for lunch at noon.")

    id1 = save_analysis(
        {
            "filename": "suspicious_call.wav",
            "file_format": "wav",
            "duration_sec": 12.4,
            "transcript": high_res.normalized_transcript,
            "risk_score": high_res.risk_score,
            "risk_classification": high_res.risk_classification,
            "call_type": high_res.call_type,
            "call_type_reason": high_res.call_type_reason,
            "indicator_count": len(high_res.indicators),
            "indicators": indicator_dicts(high_res.indicators),
            "precautions": high_res.precautions,
            "username": "analyst1",
        },
        db_path=db_file,
    )
    id2 = save_analysis(
        {
            "filename": "normal_call.mp3",
            "file_format": "mp3",
            "duration_sec": 8.0,
            "transcript": low_res.normalized_transcript,
            "risk_score": low_res.risk_score,
            "risk_classification": low_res.risk_classification,
            "call_type": low_res.call_type,
            "call_type_reason": low_res.call_type_reason,
            "indicator_count": len(low_res.indicators),
            "indicators": indicator_dicts(low_res.indicators),
            "precautions": low_res.precautions,
            "username": "analyst1",
        },
        db_path=db_file,
    )

    fetched = get_analysis_by_id(id1, username="analyst1", db_path=db_file)
    assert fetched is not None
    assert fetched["filename"] == "suspicious_call.wav"
    assert fetched["risk_classification"] == "High Risk"

    # Cross-user access must return None
    assert get_analysis_by_id(id1, username="other_user", db_path=db_file) is None

    filtered_high = list_analyses(risk_filter="High Risk", username="analyst1", db_path=db_file)
    assert len(filtered_high) == 1
    assert filtered_high[0]["id"] == id1

    searched = list_analyses(search_query="normal_call", username="analyst1", db_path=db_file)
    assert len(searched) == 1
    assert searched[0]["id"] == id2

    all_records = list_analyses(username="analyst1", db_path=db_file)
    metrics = compute_dashboard_metrics(all_records)
    assert metrics["total_calls"] == 2
    assert metrics["high_risk_count"] == 1
    assert metrics["low_risk_count"] == 1

    df = build_records_dataframe(all_records)
    assert len(df) == 2

    set_setting("theme", "dark", db_path=db_file)
    assert get_setting("theme", db_path=db_file) == "dark"

    assert delete_analysis(id2, username="analyst1", db_path=db_file) is True
    assert len(list_analyses(username="analyst1", db_path=db_file)) == 1

    assert clear_all_analyses(username="analyst1", db_path=db_file) == 1
    assert list_analyses(username="analyst1", db_path=db_file) == []

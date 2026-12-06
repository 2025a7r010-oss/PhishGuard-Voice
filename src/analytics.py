"""Dynamic analytics and aggregation helpers backed by SQLite analysis records."""

from __future__ import annotations

from collections import Counter
from typing import Any

import pandas as pd


def compute_dashboard_metrics(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute real KPI metrics and breakdowns from saved analysis records."""
    total = len(records)
    if total == 0:
        return {
            "total_calls": 0,
            "low_risk_count": 0,
            "medium_risk_count": 0,
            "high_risk_count": 0,
            "avg_risk_score": 0.0,
            "max_risk_score": 0,
            "total_indicators": 0,
            "risk_distribution": {"Low Risk": 0, "Medium Risk": 0, "High Risk": 0},
            "call_type_distribution": {},
            "category_distribution": {},
        }

    risk_counts = Counter(r.get("risk_classification", "Low Risk") for r in records)
    call_type_counts = Counter(r.get("call_type", "Unknown / General") for r in records)
    cat_counts: Counter[str] = Counter()
    total_indicators = 0
    scores: list[int] = []

    for rec in records:
        scores.append(int(rec.get("risk_score", 0)))
        indicators = rec.get("indicators", [])
        total_indicators += len(indicators)
        for ind in indicators:
            cat_counts[ind.get("category", "Other")] += 1

    return {
        "total_calls": total,
        "low_risk_count": risk_counts.get("Low Risk", 0),
        "medium_risk_count": risk_counts.get("Medium Risk", 0),
        "high_risk_count": risk_counts.get("High Risk", 0),
        "avg_risk_score": round(sum(scores) / total, 1),
        "max_risk_score": max(scores),
        "total_indicators": total_indicators,
        "risk_distribution": {
            "Low Risk": risk_counts.get("Low Risk", 0),
            "Medium Risk": risk_counts.get("Medium Risk", 0),
            "High Risk": risk_counts.get("High Risk", 0),
        },
        "call_type_distribution": dict(call_type_counts.most_common()),
        "category_distribution": dict(cat_counts.most_common()),
    }


def build_records_dataframe(records: list[dict[str, Any]]) -> pd.DataFrame:
    """Convert saved analysis records into a clean, chronologically ordered DataFrame."""
    if not records:
        return pd.DataFrame(
            columns=[
                "id",
                "created_at",
                "date",
                "filename",
                "file_format",
                "duration_sec",
                "risk_score",
                "risk_classification",
                "call_type",
                "indicator_count",
            ]
        )

    rows = []
    for r in records:
        created = str(r.get("created_at", ""))
        rows.append(
            {
                "id": r.get("id", ""),
                "created_at": created,
                "date": created[:10],
                "filename": r.get("filename", ""),
                "file_format": str(r.get("file_format", "")).upper(),
                "duration_sec": float(r.get("duration_sec", 0.0)),
                "risk_score": int(r.get("risk_score", 0)),
                "risk_classification": r.get("risk_classification", "Low Risk"),
                "call_type": r.get("call_type", "Unknown / General"),
                "indicator_count": int(r.get("indicator_count", len(r.get("indicators", [])))),
            }
        )

    df = pd.DataFrame(rows)
    df["created_dt"] = pd.to_datetime(df["created_at"], errors="coerce")
    df = df.sort_values("created_dt", ascending=True).reset_index(drop=True)
    return df

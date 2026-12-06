"""SQLite persistence layer for call analyses, users, and application settings."""

from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from src.config import DB_PATH, DEFAULT_LANGUAGE, DEFAULT_WHISPER_MODEL


def _resolve_db_path(db_path: Path | None = None) -> Path:
    return Path(DB_PATH if db_path is None else db_path)


@contextmanager
def get_connection(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection with row_factory enabled."""
    resolved = _resolve_db_path(db_path)
    resolved.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(resolved), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path | None = None) -> None:
    """Create database tables and default settings if they do not exist."""
    with get_connection(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                filename TEXT NOT NULL,
                file_format TEXT NOT NULL,
                duration_sec REAL NOT NULL DEFAULT 0.0,
                transcript TEXT NOT NULL,
                risk_score INTEGER NOT NULL,
                risk_classification TEXT NOT NULL,
                call_type TEXT NOT NULL,
                call_type_reason TEXT NOT NULL,
                indicator_count INTEGER NOT NULL DEFAULT 0,
                indicators_json TEXT NOT NULL,
                precautions_json TEXT NOT NULL,
                whisper_model TEXT NOT NULL DEFAULT 'base',
                username TEXT NOT NULL DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS app_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
        defaults = {
            "theme": "light",
            "whisper_model": DEFAULT_WHISPER_MODEL,
            "language": DEFAULT_LANGUAGE,
            "privacy_shield_enabled": "true",
            "mask_filenames": "false",
        }
        for k, v in defaults.items():
            conn.execute(
                "INSERT OR IGNORE INTO app_settings (key, value) VALUES (?, ?)",
                (k, v),
            )

        # Safe additive schema migrations for existing SQLite databases
        existing_cols = {
            row["name"] for row in conn.execute("PRAGMA table_info(analyses)").fetchall()
        }
        migrations = [
            ("privacy_summary_json", "TEXT NOT NULL DEFAULT '{}'"),
            ("analysis_status", "TEXT NOT NULL DEFAULT 'Completed'"),
            ("scoring_reasoning", "TEXT NOT NULL DEFAULT ''"),
        ]
        for col_name, col_def in migrations:
            if col_name not in existing_cols:
                conn.execute(f"ALTER TABLE analyses ADD COLUMN {col_name} {col_def}")


def get_setting(key: str, default: str = "", db_path: Path | None = None) -> str:
    """Read a persisted application setting."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT value FROM app_settings WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else default


def set_setting(key: str, value: str, db_path: Path | None = None) -> None:
    """Persist an application setting."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        conn.execute(
            "INSERT INTO app_settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )


def generate_analysis_id() -> str:
    """Generate a compact readable analysis ID (e.g., ANL-20261207-A1B2C3)."""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    suffix = uuid.uuid4().hex[:6].upper()
    return f"ANL-{stamp}-{suffix}"


def _row_to_analysis(row: sqlite3.Row) -> dict[str, Any]:
    data = dict(row)
    data["indicators"] = json.loads(data.pop("indicators_json", "[]") or "[]")
    data["precautions"] = json.loads(data.pop("precautions_json", "[]") or "[]")
    data["privacy_summary"] = json.loads(data.pop("privacy_summary_json", "{}") or "{}")
    data.setdefault("analysis_status", "Completed")
    data.setdefault("scoring_reasoning", "")
    return data


def save_analysis(record: dict[str, Any], db_path: Path | None = None) -> str:
    """Validate and insert a completed call analysis record, returning its unique analysis ID."""
    init_db(db_path)
    filename = str(record.get("filename", "")).strip()
    if not filename:
        raise ValueError("Analysis record requires a non-empty filename.")

    username = str(record.get("username", "")).strip()
    if not username:
        raise ValueError("Analysis record requires an authenticated username.")

    risk_score = max(0, min(100, int(record.get("risk_score", 0))))
    analysis_id = str(record.get("id") or generate_analysis_id())
    created_at = str(record.get("created_at") or datetime.now(timezone.utc).isoformat())
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO analyses (
                id, created_at, filename, file_format, duration_sec,
                transcript, risk_score, risk_classification, call_type,
                call_type_reason, indicator_count, indicators_json,
                precautions_json, whisper_model, username,
                privacy_summary_json, analysis_status, scoring_reasoning
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                analysis_id,
                created_at,
                filename,
                str(record.get("file_format", "wav")).lower(),
                float(record.get("duration_sec", 0.0)),
                str(record.get("transcript", "")),
                risk_score,
                str(record.get("risk_classification", "Low Risk")),
                str(record.get("call_type", "Unknown or General")),
                str(record.get("call_type_reason", "")),
                int(record.get("indicator_count", len(record.get("indicators", [])))),
                json.dumps(record.get("indicators", [])),
                json.dumps(record.get("precautions", [])),
                str(record.get("whisper_model", DEFAULT_WHISPER_MODEL)),
                username,
                json.dumps(record.get("privacy_summary", {})),
                str(record.get("analysis_status", "Completed")),
                str(record.get("scoring_reasoning", "")),
            ),
        )
    return analysis_id


def get_analysis_by_id(
    analysis_id: str,
    username: str | None = None,
    db_path: Path | None = None,
) -> dict[str, Any] | None:
    """Fetch a single analysis record by ID, optionally scoped to username."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        if username is not None:
            row = conn.execute(
                "SELECT * FROM analyses WHERE id = ? AND username = ?",
                (analysis_id, username),
            ).fetchone()
        else:
            row = conn.execute("SELECT * FROM analyses WHERE id = ?", (analysis_id,)).fetchone()
        return _row_to_analysis(row) if row else None


def list_analyses(
    search_query: str = "",
    risk_filter: str = "All",
    sort_by: str = "newest",
    username: str | None = None,
    db_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Query saved analyses with optional user scoping, search, risk filter, and sorting."""
    init_db(db_path)
    clauses: list[str] = []
    params: list[Any] = []

    if username is not None:
        clauses.append("username = ?")
        params.append(username)

    if search_query.strip():
        like = f"%{search_query.strip()}%"
        clauses.append("(id LIKE ? OR filename LIKE ? OR transcript LIKE ? OR call_type LIKE ?)")
        params.extend([like, like, like, like])

    if risk_filter and risk_filter != "All":
        clauses.append("risk_classification = ?")
        params.append(risk_filter)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    order_map = {
        "newest": "created_at DESC",
        "oldest": "created_at ASC",
        "highest_risk": "risk_score DESC, created_at DESC",
        "lowest_risk": "risk_score ASC, created_at DESC",
    }
    order_sql = order_map.get(sort_by, "created_at DESC")

    with get_connection(db_path) as conn:
        rows = conn.execute(
            f"SELECT * FROM analyses {where_sql} ORDER BY {order_sql}",
            params,
        ).fetchall()
        return [_row_to_analysis(r) for r in rows]


def delete_analysis(
    analysis_id: str,
    username: str | None = None,
    db_path: Path | None = None,
) -> bool:
    """Delete a single analysis record by ID (optionally scoped to username)."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        if username is not None:
            cur = conn.execute(
                "DELETE FROM analyses WHERE id = ? AND username = ?",
                (analysis_id, username),
            )
        else:
            cur = conn.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
        return cur.rowcount > 0


def clear_all_analyses(
    username: str | None = None,
    db_path: Path | None = None,
) -> int:
    """Delete saved analysis records (scoped to username if provided)."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        if username is not None:
            cur = conn.execute("DELETE FROM analyses WHERE username = ?", (username,))
        else:
            cur = conn.execute("DELETE FROM analyses")
        return cur.rowcount

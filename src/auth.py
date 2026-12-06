"""Local SQLite authentication with salted PBKDF2-HMAC-SHA256 password hashing."""

from __future__ import annotations

import hashlib
import hmac
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import DB_PATH
from src.database import get_connection, init_db

_USERNAME_RE = re.compile(r"^[a-zA-Z0-9_.-]{3,32}$")
_EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
_PBKDF2_ITERATIONS = 120_000


def _is_valid_login_identifier(identifier: str) -> bool:
    if "@" in identifier:
        return len(identifier) <= 64 and bool(_EMAIL_RE.match(identifier))
    return bool(_USERNAME_RE.match(identifier))


def hash_password(password: str, salt_hex: str | None = None) -> tuple[str, str]:
    """Hash a password with a per-user random salt using PBKDF2-HMAC-SHA256."""
    if salt_hex is None:
        salt = os.urandom(16)
        salt_hex = salt.hex()
    else:
        salt = bytes.fromhex(salt_hex)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _PBKDF2_ITERATIONS)
    return digest.hex(), salt_hex


def verify_password(password: str, stored_hash: str, salt_hex: str) -> bool:
    """Constant-time verification of a password against stored hash and salt."""
    candidate_hash, _ = hash_password(password, salt_hex=salt_hex)
    return hmac.compare_digest(candidate_hash, stored_hash)


def register_user(
    username: str,
    full_name: str,
    password: str,
    db_path: Path | None = None,
) -> tuple[bool, str]:
    """Validate and register a new local account. Returns (success, message)."""
    resolved = DB_PATH if db_path is None else db_path
    init_db(resolved)
    clean_user = username.strip().lower()
    clean_name = full_name.strip()

    if not _is_valid_login_identifier(clean_user):
        return False, "Enter a valid email address or username (3–32 chars: letters, numbers, _, ., -)."
    if len(clean_name) < 2:
        return False, "Please enter your full name (at least 2 characters)."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."

    pwd_hash, salt_hex = hash_password(password)
    created_at = datetime.now(timezone.utc).isoformat()

    with get_connection(resolved) as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE username = ?", (clean_user,)
        ).fetchone()
        if existing:
            return False, f"Username '{clean_user}' is already registered."

        conn.execute(
            """
            INSERT INTO users (username, full_name, password_hash, password_salt, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (clean_user, clean_name, pwd_hash, salt_hex, created_at),
        )
    return True, "Account created successfully. You can now sign in."


def authenticate_user(
    username: str,
    password: str,
    db_path: Path | None = None,
) -> tuple[bool, dict[str, Any] | None, str]:
    """Authenticate credentials against SQLite. Returns (ok, user_dict, message)."""
    resolved = DB_PATH if db_path is None else db_path
    init_db(resolved)
    clean_user = username.strip().lower()
    if not clean_user or not password:
        return False, None, "Email/username and password are required."

    with get_connection(resolved) as conn:
        row = conn.execute(
            "SELECT id, username, full_name, password_hash, password_salt, created_at "
            "FROM users WHERE username = ?",
            (clean_user,),
        ).fetchone()

    if not row or not verify_password(password, row["password_hash"], row["password_salt"]):
        return False, None, "Invalid email/username or password."

    user_info = {
        "id": row["id"],
        "username": row["username"],
        "full_name": row["full_name"],
        "created_at": row["created_at"],
    }
    return True, user_info, f"Signed in as {row['full_name']}."

"""Unit tests for salted PBKDF2 password hashing and SQLite user authentication."""

from src.auth import authenticate_user, hash_password, register_user, verify_password
from src.database import get_connection


def test_password_hashing_and_user_auth_flow(tmp_path):
    db_file = tmp_path / "auth_test.db"

    pwd_hash, salt = hash_password("SecurePass!123")
    assert pwd_hash != "SecurePass!123"
    assert verify_password("SecurePass!123", pwd_hash, salt) is True
    assert verify_password("WrongPass", pwd_hash, salt) is False

    ok, msg = register_user("cyber_student", "Cyber Student", "Pass1234", db_path=db_file)
    assert ok is True
    assert "created" in msg.lower()

    # Duplicate username rejected
    ok_dup, _ = register_user("cyber_student", "Other", "Pass1234", db_path=db_file)
    assert ok_dup is False

    # Plaintext password must never exist in SQLite
    with get_connection(db_file) as conn:
        row = conn.execute("SELECT password_hash, password_salt FROM users WHERE username = 'cyber_student'").fetchone()
        assert row["password_hash"] != "Pass1234"
        assert len(row["password_salt"]) == 32

    auth_ok, user, _ = authenticate_user("cyber_student", "Pass1234", db_path=db_file)
    assert auth_ok is True
    assert user is not None
    assert user["username"] == "cyber_student"

    auth_bad, user_bad, _ = authenticate_user("cyber_student", "badpassword", db_path=db_file)
    assert auth_bad is False
    assert user_bad is None

    # Email identifier login/registration also supported
    ok_email, _ = register_user("student@college.edu", "College Student", "EmailPass123", db_path=db_file)
    assert ok_email is True
    auth_email_ok, email_user, _ = authenticate_user("student@college.edu", "EmailPass123", db_path=db_file)
    assert auth_email_ok is True
    assert email_user["username"] == "student@college.edu"

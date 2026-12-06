"""End-to-end Streamlit UI tests verifying separate Public Landing Page and existing Application Home + routes."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

import src.auth as auth_mod
import src.database as db_mod
from src.config import NAV_ITEMS
from src.privacy_shield import redact_personal_info
from src.risk_engine import analyze_transcript, indicator_dicts
from src.theme import build_global_css, get_theme

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def test_sidebar_order_and_single_active_highlight_css():
    expected_labels = [
        "Home",
        "Call Analysis",
        "Dashboard",
        "Analysis History",
        "Multi-Call Comparison",
        "Settings",
        "Project Documentation",
    ]
    assert [label for _, label in NAV_ITEMS] == expected_labels

    for mode in ("light", "dark"):
        theme = get_theme(mode)
        home_css = build_global_css(theme, "home", hide_sidebar=False)
        assert ".st-key-nav_home button {" in home_css
        assert ".st-key-nav_documentation button {" not in home_css
        assert "display: none !important;" not in home_css

        landing_css = build_global_css(theme, "landing", hide_sidebar=True)
        assert "display: none !important;" in landing_css


def test_public_landing_vs_application_home_and_auth_flows(tmp_path, monkeypatch):
    test_db = tmp_path / "ui_test.db"
    monkeypatch.setattr(db_mod, "DB_PATH", test_db)
    monkeypatch.setattr(auth_mod, "DB_PATH", test_db)

    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()
    assert not at.exception

    # 1. Website opens on Public Landing Page (NOT the Application Home page)
    assert at.session_state["current_page"] == "landing"
    assert at.button(key="landing_theme_toggle").label == ""
    assert at.button(key="landing_theme_toggle").help == "Switch to Dark Mode"
    assert "Create a New Account" in at.button(key="landing_register_btn").label
    assert at.button(key="landing_login_btn").label == "Login"
    assert at.button(key="landing_guest_btn").label == "Continue as Guest"
    landing_md = "\n".join(m.value for m in at.main.markdown)
    assert "Your Voice. Your Security." in landing_md
    assert "Privacy Shield" in landing_md
    assert "Local Processing" in landing_md
    assert "Risk Assessment" in landing_md

    # Light <-> Dark Mode toggle on Public Landing Page
    at.button(key="landing_theme_toggle").click().run()
    assert at.session_state["theme"] == "dark"
    at.button(key="landing_theme_toggle").click().run()
    assert at.session_state["theme"] == "light"

    # 2. Create a New Account -> Registration Page -> Existing Application Home Page
    at.button(key="landing_register_btn").click().run()
    assert not at.exception
    assert at.session_state["current_page"] == "register"

    at.text_input(key="reg_fullname_input").set_value("Cyber Student")
    at.text_input(key="reg_identifier_input").set_value("student@college.edu")
    at.text_input(key="reg_password_input").set_value("SecurePass123")
    at.text_input(key="reg_confirm_input").set_value("SecurePass123")
    reg_submits = [b for b in at.button if b.label == "Create Account"]
    reg_submits[0].click().run()
    assert not at.exception
    assert at.session_state["auth_user"]["username"] == "student@college.edu"
    assert at.session_state["current_page"] == "home"

    # Inside existing application Home page: Analyze a Call, Account button when signed in, small theme icon
    assert at.button(key="hero_analyze_btn").label == "Analyze a Call"
    assert at.button(key="home_account_btn").label == "Account: student@college.edu"
    assert at.button(key="home_app_theme_icon").label == ""
    assert at.button(key="home_app_theme_icon").help in ("Switch to Dark Mode", "Switch to Light Mode")
    assert at.session_state["theme"] == "light"
    at.button(key="home_app_theme_icon").click().run()
    assert at.session_state["theme"] == "dark"
    at.button(key="home_app_theme_icon").click().run()
    assert at.session_state["theme"] == "light"
    home_md = "\n".join(m.value for m in at.main.markdown)
    assert "Local Audio &amp; Privacy Pipeline" in home_md
    assert at.sidebar.button(key="nav_history").label == "Analysis History"

    # Authenticated user can access Analysis History
    at.sidebar.button(key="nav_history").click().run()
    assert not at.exception
    assert at.session_state["current_page"] == "history"

    # Logout via Home Account button returns to Public Landing Page
    at.sidebar.button(key="nav_home").click().run()
    at.button(key="home_account_btn").click().run()
    at.button(key="logout_btn").click().run()
    assert at.session_state["auth_user"] is None
    assert at.session_state["current_page"] == "landing"

    # 3. Login -> Existing Login Page -> Existing Application Home Page
    at.button(key="landing_login_btn").click().run()
    assert not at.exception
    assert at.session_state["current_page"] == "login"

    at.text_input(key="login_identifier_input").set_value("student@college.edu")
    at.text_input(key="login_password_input").set_value("SecurePass123")
    login_submits = [b for b in at.button if b.label == "Login" and b.key != "hdr_login_btn"]
    login_submits[0].click().run()
    assert not at.exception
    assert at.session_state["auth_user"]["username"] == "student@college.edu"
    assert at.session_state["current_page"] == "home"

    # Logout again from Home -> test Guest flow
    at.button(key="home_account_btn").click().run()
    at.button(key="logout_btn").click().run()
    assert at.session_state["current_page"] == "landing"

    # 4. Continue as Guest -> Existing Application Home Page with Login button and permitted guest access
    at.button(key="landing_guest_btn").click().run()
    assert not at.exception
    assert at.session_state["guest_mode"] is True
    assert at.session_state["auth_user"] is None
    assert at.session_state["current_page"] == "home"
    assert at.button(key="hero_analyze_btn").label == "Analyze a Call"
    assert at.button(key="home_login_btn").label == "Login"

    # Analyze a Call from Application Home opens Call Analysis directly (with NO Login button)
    at.button(key="hero_analyze_btn").click().run()
    assert not at.exception
    assert at.session_state["current_page"] == "call_analysis"

    # Permitted sidebar pages work for Guests without Login redirect and have NO Login button
    for permitted_key in ["dashboard", "call_analysis", "comparison", "settings", "documentation"]:
        at.sidebar.button(key=f"nav_{permitted_key}").click().run()
        assert not at.exception
        assert at.session_state["current_page"] == permitted_key
        assert not any(b.key == "hdr_login_btn" or b.label == "Login" for b in at.main.button)
        assert at.button(key="hdr_theme_toggle").label == ""

    # Account-specific Analysis History restricts Guests cleanly to Login
    at.sidebar.button(key="nav_history").click().run()
    assert not at.exception
    assert at.session_state["auth_user"] is None
    assert any(b.key == "goto_register_btn" for b in at.button)


def test_populated_views_and_dark_mode(tmp_path, monkeypatch):
    test_db = tmp_path / "ui_populated.db"
    monkeypatch.setattr(db_mod, "DB_PATH", test_db)
    monkeypatch.setattr(auth_mod, "DB_PATH", test_db)
    db_mod.init_db(test_db)

    p1 = redact_personal_info(
        "Hello Rahul, your phone number is 9876543210. Calling from the fraud department of your bank. "
        "Your account will be suspended. Please share your OTP and confirm your CVV immediately."
    )
    r1 = analyze_transcript(p1.protected_transcript)

    p2 = redact_personal_info("Hello, just following up on our scheduled meeting tomorrow morning.")
    r2 = analyze_transcript(p2.protected_transcript)

    for fname, res, priv in [("phish_sample.wav", r1, p1), ("benign_sample.mp3", r2, p2)]:
        db_mod.save_analysis(
            {
                "filename": fname,
                "file_format": fname.split(".")[-1],
                "duration_sec": 15.0,
                "transcript": res.normalized_transcript,
                "risk_score": res.risk_score,
                "risk_classification": res.risk_classification,
                "scoring_reasoning": res.scoring_reasoning,
                "call_type": res.call_type,
                "call_type_reason": res.call_type_reason,
                "indicator_count": len(res.indicators),
                "indicators": indicator_dicts(res.indicators),
                "precautions": res.precautions,
                "username": "local",
                "privacy_summary": priv.to_summary_dict(),
                "analysis_status": "Completed (Privacy Shield)",
            },
            db_path=test_db,
        )

    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()

    at.button(key="landing_theme_toggle").click().run()
    assert at.session_state["theme"] == "dark"

    at.button(key="landing_guest_btn").click().run()
    assert at.session_state["current_page"] == "home"

    for nav_key in ["home", "dashboard", "call_analysis", "comparison", "settings", "documentation"]:
        at.sidebar.button(key=f"nav_{nav_key}").click().run()
        assert not at.exception
        if nav_key == "dashboard":
            dash_md = "\n".join(m.value for m in at.main.markdown)
            assert "Total Calls Analyzed" in dash_md
            assert "Recent Analysis Activity" in dash_md
        assert at.session_state["current_page"] == nav_key

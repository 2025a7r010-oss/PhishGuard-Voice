# PhishGuard Voice – AI-Based Phishing Call Detection and Risk Analyzer

A full-stack Python + Streamlit cybersecurity web application built as a B.Tech CSE (Cyber Security) academic mini-project. **PhishGuard Voice** analyzes **uploaded recorded telephone calls** (`.wav`, `.mp3`, `.m4a`) locally—not live phone monitoring—to transcribe speech, redact sensitive personal information via **Privacy Shield**, evaluate suspicious social-engineering indicators, compute a transparent `0–100` risk score, store privacy-protected history in SQLite, compare calls, and export formatted PDF reports.

---

## Objectives

1. **Local Speech-to-Text Analysis**: Transcribe recorded call audio locally using `faster-whisper` without transmitting raw audio to external cloud APIs.
2. **Privacy-First Redaction (Privacy Shield)**: Automatically detect and mask sensitive personal identifiers (names, phone numbers, email addresses, home addresses, bank/card numbers, government IDs, UPI IDs, and DOBs) before persistence and PDF export.
3. **Explainable Phishing Risk Scoring**: Identify social-engineering tactics across 7 weighted categories with context-aware false-positive guards and a transparent `0–100` score.
4. **Operational Visibility & Reporting**: Provide an integrated Security Dashboard, Multi-Call Comparison, protected Analysis History, and downloadable PDF assessment reports.

---

## Key Features

- **Separate Public Landing Page & Application Home**:
  - Public entry screen with *Create a New Account*, *Login*, and *Continue as Guest* entry options.
  - Internal Application Home page with quick navigation to **Analyze a Call** and pipeline overview.
- **Privacy Shield – Personal Information Protection**:
  - Redacts detected PII before risk scoring, SQLite storage, and PDF generation while preserving phishing cues (`OTP`, urgency, impersonation, payment demands).
- **Explainable 7-Category Phishing Detection**:
  - Evaluates *OTP/Verification Requests*, *Banking & Financial Information Requests*, *Urgency & Threatening Language*, *Impersonation Claims*, *Suspicious Links & Instructions*, *Personal Information Requests*, and *Suspicious Payment Demands*.
  - Risk Classification thresholds: `0–30` **Low Risk**, `31–60` **Medium Risk**, `61–100` **High Risk**.
- **Combined Security Dashboard & Insights**:
  - Live KPIs, Risk Distribution donut, Risk Classification breakdown, Risk Trends Over Time, Call-Type Distribution, Common Phishing Indicators, and Recent Analysis Activity.
- **Multi-Call Comparison & PDF Report Export**:
  - Side-by-side comparison of analyzed calls and formatted ReportLab PDF export containing redacted transcripts, risk breakdown, and safety recommendations.
- **Authentication & Guest Access**:
  - Salted `PBKDF2-HMAC-SHA256` (`120,000` iterations) local SQLite user authentication.
  - Guest users can explore `Home`, `Call Analysis`, `Dashboard`, `Multi-Call Comparison`, `Settings`, and `Project Documentation`; `Analysis History` requires login.
- **Light & Dark Themes**:
  - Centralized theme system in `src/theme.py` with compact icon-only theme switching across all pages.

---

## Implemented Pipeline

```text
Recorded Audio (.wav / .mp3 / .m4a)
↓
Audio Validation and Preprocessing (src/audio_processor.py, PyAV)
↓
Speech-to-Text Transcription (src/transcriber.py, local faster-whisper)
↓
Personal Information Detection and Redaction (src/privacy_shield.py – Privacy Shield)
↓
Suspicious Phrase Detection (src/detector.py – 7 weighted categories + context guard)
↓
Risk Scoring & Classification (src/risk_engine.py – 0–100 Low/Medium/High + call type)
↓
Analysis Results & Dashboard Insights (src/ui/components.py, src/ui/dashboard.py)
↓
SQLite Persistence & PDF Report (src/database.py, src/report_generator.py)
```

---

## Technologies Used

- **Language**: Python 3.11+
- **Web Framework**: Streamlit (`>=1.40.0`)
- **Speech-to-Text**: `faster-whisper` (`>=1.1.0`), PyAV (`av>=11.0.0`)
- **Data & Visualization**: Plotly (`>=5.24.0`), Pandas (`>=2.2.0`), NumPy (`>=1.26.0`)
- **PDF Generation**: ReportLab (`>=4.2.0`)
- **Database**: SQLite 3 (Python `sqlite3`)
- **Testing**: `pytest` (`>=8.0.0`) + Streamlit `AppTest`

---

## Installation Instructions

1. **Clone the repository**:
   ```bash
   git clone https://github.com/2025a7r010-oss/PhishGuard-Voice.git
   cd PhishGuard-Voice
   ```

2. **Create and activate a virtual environment** (recommended):
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## Execution Steps

1. **Start the Streamlit application**:
   ```bash
   streamlit run app.py
   ```
   Open the local URL shown in your terminal (typically `http://localhost:8501`).

2. **Run the automated test suite**:
   ```bash
   pytest -v
   ```

---

## Security & Limitations

- **Confidentiality**: Privacy Shield redacts detected PII before SQLite persistence and PDF export; uploaded audio is processed via temporary files and deleted immediately after transcription; user passwords are salted and PBKDF2-hashed.
- **Limitations**: Automated PII redaction and rule-based indicator detection are intended for decision support and awareness—they are not 100% infallible and do not guarantee fraud detection accuracy. Local SQLite authentication is designed for single-machine academic demonstration rather than enterprise multi-tenant deployment.

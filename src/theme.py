"""Centralized Light and Dark theme tokens, CSS injection, and Plotly styling."""

from src.icons import svg_data_uri

THEMES: dict[str, dict[str, str]] = {
    "light": {
        "name": "light",
        "bg": "#FFFFFF",
        "bg_secondary": "#F8FAFC",
        "surface": "#FFFFFF",
        "surface_alt": "#F8FAFC",
        "surface_hover": "#EFF6FF",
        "border": "#E2E8F0",
        "border_strong": "#CBD5E1",
        "text_primary": "#0F172A",
        "text_secondary": "#334155",
        "text_muted": "#64748B",
        "accent": "#1D4ED8",
        "accent_hover": "#1E40AF",
        "accent_soft": "#DBEAFE",
        "accent_cyan": "#0284C7",
        "sidebar_bg": "#F8FAFC",
        "sidebar_bg_end": "#F1F5F9",
        "sidebar_surface": "#FFFFFF",
        "sidebar_border": "#E2E8F0",
        "sidebar_text": "#0F172A",
        "sidebar_muted": "#475569",
        "sidebar_active_bg": "#DBEAFE",
        "sidebar_active_text": "#1E40AF",
        "sidebar_active_border": "#2563EB",
        "sidebar_icon": "#334155",
        "sidebar_active_icon": "#1D4ED8",
        "hero_gradient": "linear-gradient(135deg, #FFFFFF 0%, #F8FAFC 100%)",
        "shadow_sm": "0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04)",
        "shadow_md": "0 8px 24px rgba(15, 23, 42, 0.07)",
        "low_bg": "#ECFDF5",
        "low_fg": "#047857",
        "low_border": "#A7F3D0",
        "med_bg": "#FFFBEB",
        "med_fg": "#B45309",
        "med_border": "#FDE68A",
        "high_bg": "#FEF2F2",
        "high_fg": "#B91C1C",
        "high_border": "#FECACA",
        "highlight_bg": "#FEF3C7",
        "highlight_fg": "#78350F",
        "highlight_border": "#F59E0B",
        "plotly_template": "plotly_white",
        "chart_grid": "#E2E8F0",
        "input_bg": "#FFFFFF",
        "table_head_bg": "#EFF6FF",
        "table_row_hover": "#F8FAFC",
    },
    "dark": {
        "name": "dark",
        "bg": "#060D1A",
        "bg_secondary": "#0B1528",
        "surface": "#0F1B33",
        "surface_alt": "#162442",
        "surface_hover": "#1B2D52",
        "border": "#1E3256",
        "border_strong": "#2C4573",
        "text_primary": "#F1F5F9",
        "text_secondary": "#CBD5E1",
        "text_muted": "#94A3B8",
        "accent": "#3B82F6",
        "accent_hover": "#2563EB",
        "accent_soft": "rgba(59, 130, 246, 0.18)",
        "accent_cyan": "#38BDF8",
        "sidebar_bg": "#040914",
        "sidebar_bg_end": "#091326",
        "sidebar_surface": "#0C172E",
        "sidebar_border": "#162647",
        "sidebar_text": "#E2E8F0",
        "sidebar_muted": "#94A3B8",
        "sidebar_active_bg": "rgba(59, 130, 246, 0.26)",
        "sidebar_active_text": "#FFFFFF",
        "sidebar_active_border": "#60A5FA",
        "sidebar_icon": "#CBD5E1",
        "sidebar_active_icon": "#60A5FA",
        "hero_gradient": "linear-gradient(135deg, #0D1B35 0%, #0F172A 55%, #0A2038 100%)",
        "shadow_sm": "0 1px 3px rgba(0, 0, 0, 0.35)",
        "shadow_md": "0 10px 28px rgba(0, 0, 0, 0.45)",
        "low_bg": "rgba(16, 185, 129, 0.15)",
        "low_fg": "#6EE7B7",
        "low_border": "rgba(16, 185, 129, 0.40)",
        "med_bg": "rgba(245, 158, 11, 0.16)",
        "med_fg": "#FCD34D",
        "med_border": "rgba(245, 158, 11, 0.42)",
        "high_bg": "rgba(239, 68, 68, 0.16)",
        "high_fg": "#FCA5A5",
        "high_border": "rgba(239, 68, 68, 0.45)",
        "highlight_bg": "rgba(245, 158, 11, 0.26)",
        "highlight_fg": "#FEF3C7",
        "highlight_border": "#FBBF24",
        "plotly_template": "plotly_dark",
        "chart_grid": "#1E3256",
        "input_bg": "#111F3B",
        "table_head_bg": "#162442",
        "table_row_hover": "#15233F",
    },
}


def get_theme(mode: str = "light") -> dict[str, str]:
    """Return theme token dictionary for 'light' or 'dark'."""
    return THEMES.get(mode, THEMES["light"])


def risk_colors(classification: str, theme: dict[str, str]) -> tuple[str, str, str]:
    """Return (bg, fg, border) colors for Low/Medium/High Risk."""
    label = (classification or "").lower()
    if "high" in label:
        return theme["high_bg"], theme["high_fg"], theme["high_border"]
    if "medium" in label:
        return theme["med_bg"], theme["med_fg"], theme["med_border"]
    return theme["low_bg"], theme["low_fg"], theme["low_border"]


def _sidebar_nav_icon_css(theme: dict[str, str], active_page: str) -> str:
    """Generate CSS rules adding theme-adaptive SVG icons to sidebar navigation buttons."""
    nav_icons = [
        ("home", "home"),
        ("call_analysis", "call_analysis"),
        ("dashboard", "dashboard"),
        ("history", "history"),
        ("comparison", "comparison"),
        ("settings", "settings"),
        ("documentation", "documentation"),
    ]
    rules = []
    for key, icon_name in nav_icons:
        is_active = key == active_page
        icon_color = theme["sidebar_active_icon"] if is_active else theme["sidebar_icon"]

        uri = svg_data_uri(icon_name, color=icon_color, size=18)
        rules.append(
            f"""
            [data-testid="stSidebar"] .st-key-nav_{key} button::before {{
                content: "";
                display: inline-block;
                width: 18px;
                height: 18px;
                min-width: 18px;
                margin-right: 10px;
                background-image: url("{uri}");
                background-repeat: no-repeat;
                background-position: center;
                background-size: contain;
            }}
            """
        )
        if is_active:
            rules.append(
                f"""
                [data-testid="stSidebar"] .st-key-nav_{key} button {{
                    background: var(--pg-sidebar-active-bg) !important;
                    border: 1px solid var(--pg-sidebar-active-border) !important;
                    color: {theme['sidebar_active_text']} !important;
                    font-weight: 700 !important;
                    box-shadow: 0 2px 10px rgba(37, 99, 235, 0.16) !important;
                }}
                """
            )
    return "\n".join(rules)


def build_global_css(theme: dict[str, str], active_page: str, hide_sidebar: bool = False) -> str:
    """Build complete centralized CSS for Light/Dark mode and responsive layout."""
    nav_css = _sidebar_nav_icon_css(theme, active_page)
    top_padding = "0.75rem" if active_page == "landing" else "1.85rem"
    sidebar_hide_css = (
        """
        [data-testid="stSidebar"],
        [data-testid="collapsedControl"],
        [data-testid="stSidebarCollapsedControl"] {
            display: none !important;
        }
        """
        if hide_sidebar
        else ""
    )
    return f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {{
        color-scheme: {theme['name']};
        --background-color: {theme['bg']};
        --secondary-background-color: {theme['surface']};
        --text-color: {theme['text_primary']};
        --pg-bg: {theme['bg']};
        --pg-bg-secondary: {theme['bg_secondary']};
        --pg-surface: {theme['surface']};
        --pg-surface-alt: {theme['surface_alt']};
        --pg-surface-hover: {theme['surface_hover']};
        --pg-border: {theme['border']};
        --pg-border-strong: {theme['border_strong']};
        --pg-text: {theme['text_primary']};
        --pg-text-secondary: {theme['text_secondary']};
        --pg-text-muted: {theme['text_muted']};
        --pg-accent: {theme['accent']};
        --pg-accent-hover: {theme['accent_hover']};
        --pg-accent-soft: {theme['accent_soft']};
        --pg-sidebar-bg: {theme['sidebar_bg']};
        --pg-sidebar-surface: {theme['sidebar_surface']};
        --pg-sidebar-border: {theme['sidebar_border']};
        --pg-sidebar-text: {theme['sidebar_text']};
        --pg-sidebar-muted: {theme['sidebar_muted']};
        --pg-sidebar-active-bg: {theme['sidebar_active_bg']};
        --pg-sidebar-active-border: {theme['sidebar_active_border']};
        --pg-shadow-sm: {theme['shadow_sm']};
        --pg-shadow-md: {theme['shadow_md']};
    }}

    /* Global App Canvas & Typography */
    html, body, [data-testid="stAppViewContainer"], .stApp, [data-testid="stMain"] {{
        background-color: var(--pg-bg) !important;
        color: var(--pg-text) !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
    }}

    [data-testid="stHeader"] {{
        background-color: transparent !important;
        height: 3.1rem !important;
        pointer-events: none !important;
    }}
    [data-testid="stHeader"] button,
    [data-testid="stToolbar"],
    [data-testid="stToolbar"] * {{
        pointer-events: auto !important;
        color: var(--pg-text) !important;
    }}

    [data-testid="stAppViewBlockContainer"], .block-container {{
        padding-top: {top_padding} !important;
        padding-left: 1.85rem !important;
        padding-right: 1.85rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1460px !important;
        overflow: visible !important;
    }}

    /* Small, neat circular icon-only theme toggle across Landing and App pages */
    .stMainBlockContainer .st-key-home_app_theme_icon,
    .stMainBlockContainer .st-key-landing_theme_toggle,
    .stMainBlockContainer .st-key-hdr_theme_toggle {{
        display: flex !important;
        justify-content: flex-end !important;
        width: 100% !important;
    }}
    .stMainBlockContainer .st-key-home_app_theme_icon button,
    .stMainBlockContainer .st-key-landing_theme_toggle button,
    .stMainBlockContainer .st-key-hdr_theme_toggle button {{
        width: 38px !important;
        min-width: 38px !important;
        max-width: 38px !important;
        height: 38px !important;
        min-height: 38px !important;
        padding: 0 !important;
        border-radius: 50% !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        background-color: var(--pg-surface) !important;
        border: 1px solid var(--pg-border-strong) !important;
        box-shadow: var(--pg-shadow-sm) !important;
        color: var(--pg-text) !important;
    }}
    .stMainBlockContainer .st-key-home_app_theme_icon button span,
    .stMainBlockContainer .st-key-home_app_theme_icon button svg,
    .stMainBlockContainer .st-key-landing_theme_toggle button span,
    .stMainBlockContainer .st-key-landing_theme_toggle button svg,
    .stMainBlockContainer .st-key-hdr_theme_toggle button span,
    .stMainBlockContainer .st-key-hdr_theme_toggle button svg {{
        margin: 0 !important;
        color: var(--pg-text) !important;
        fill: currentColor !important;
    }}
    .stMainBlockContainer .st-key-home_app_theme_icon button:hover,
    .stMainBlockContainer .st-key-landing_theme_toggle button:hover,
    .stMainBlockContainer .st-key-hdr_theme_toggle button:hover {{
        border-color: var(--pg-accent) !important;
        background-color: var(--pg-surface-hover) !important;
        color: var(--pg-accent) !important;
    }}

    /* Ensure Top Header Login / Account buttons never clip or wrap */
    .st-key-hdr_login_btn button,
    .st-key-hdr_account_btn button,
    .st-key-home_login_btn button,
    .st-key-home_account_btn button {{
        white-space: nowrap !important;
        min-height: 38px !important;
        padding: 0.4rem 0.95rem !important;
        line-height: 1.2 !important;
        overflow: visible !important;
    }}

    h1, h2, h3, h4, h5, h6, p, li, span, label, div {{
        color: inherit;
    }}

    .stMarkdown p, .stMarkdown li {{
        color: var(--pg-text-secondary);
        line-height: 1.6;
    }}

    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {{
        color: var(--pg-text) !important;
        letter-spacing: -0.02em;
    }}

    /* Sidebar Styling — adapts cleanly to both Light and Dark Mode */
    [data-testid="stSidebar"], [data-testid="stSidebar"] > div {{
        background: linear-gradient(180deg, {theme['sidebar_bg']} 0%, {theme['sidebar_bg_end']} 100%) !important;
        border-right: 1px solid var(--pg-sidebar-border) !important;
    }}

    [data-testid="stSidebar"] * {{
        color: var(--pg-sidebar-text);
    }}

    [data-testid="stSidebar"] .stButton button {{
        width: 100% !important;
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        text-align: left !important;
        background: transparent !important;
        border: 1px solid transparent !important;
        border-radius: 10px !important;
        padding: 0.62rem 0.85rem !important;
        margin-bottom: 0.15rem !important;
        font-size: 0.92rem !important;
        font-weight: 500 !important;
        color: var(--pg-sidebar-text) !important;
        transition: all 0.16s ease !important;
        box-shadow: none !important;
    }}

    [data-testid="stSidebar"] .stButton button:hover {{
        background: var(--pg-sidebar-surface) !important;
        border-color: var(--pg-sidebar-border) !important;
        color: var(--pg-accent) !important;
        transform: translateX(2px);
    }}

    {nav_css}
    {sidebar_hide_css}

    /* Collapse sidebar button visibility */
    [data-testid="stSidebarCollapseButton"] svg,
    [data-testid="collapsedControl"] svg {{
        fill: var(--pg-text) !important;
        color: var(--pg-text) !important;
    }}
    [data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] svg {{
        fill: var(--pg-sidebar-text) !important;
        color: var(--pg-sidebar-text) !important;
    }}

    /* Standard Main-Area Buttons */
    .stMainBlockContainer .stButton button,
    [data-testid="stDownloadButton"] button,
    [data-testid="stFormSubmitButton"] button {{
        background-color: var(--pg-surface) !important;
        color: var(--pg-text) !important;
        border: 1px solid var(--pg-border-strong) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 0.52rem 1.05rem !important;
        transition: all 0.16s ease !important;
        box-shadow: var(--pg-shadow-sm) !important;
    }}

    .stMainBlockContainer .stButton button:hover,
    [data-testid="stDownloadButton"] button:hover,
    [data-testid="stFormSubmitButton"] button:hover {{
        background-color: var(--pg-surface-hover) !important;
        border-color: var(--pg-accent) !important;
        color: var(--pg-accent) !important;
    }}

    .stMainBlockContainer .stButton button[kind="primary"],
    .stMainBlockContainer [data-testid="baseButton-primary"],
    [data-testid="stDownloadButton"] button[kind="primary"],
    [data-testid="stFormSubmitButton"] button[kind="primary"] {{
        background: linear-gradient(135deg, {theme['accent']} 0%, {theme['accent_cyan']} 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid transparent !important;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.28) !important;
    }}

    .stMainBlockContainer .stButton button[kind="primary"]:hover,
    .stMainBlockContainer [data-testid="baseButton-primary"]:hover,
    [data-testid="stFormSubmitButton"] button[kind="primary"]:hover {{
        filter: brightness(1.06);
        color: #FFFFFF !important;
        transform: translateY(-1px);
    }}

    /* Form Inputs, Text Inputs, Selectboxes, Multiselect, Popovers */
    [data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {{
        background-color: {theme['input_bg']} !important;
        border: 1px solid var(--pg-border-strong) !important;
        border-radius: 10px !important;
        color: var(--pg-text) !important;
    }}

    input, textarea {{
        color: var(--pg-text) !important;
        -webkit-text-fill-color: var(--pg-text) !important;
    }}

    [data-baseweb="select"] span, [data-baseweb="select"] div, [data-baseweb="select"] svg {{
        color: var(--pg-text) !important;
        fill: var(--pg-text) !important;
    }}

    [data-baseweb="tag"] {{
        background-color: var(--pg-accent-soft) !important;
        color: var(--pg-accent) !important;
        border: 1px solid var(--pg-border) !important;
    }}
    [data-baseweb="tag"] span, [data-baseweb="tag"] svg {{
        color: var(--pg-accent) !important;
        fill: var(--pg-accent) !important;
    }}

    [data-baseweb="popover"], [data-baseweb="popover"] > div, [data-baseweb="popover"] ul, [data-baseweb="menu"] {{
        background-color: var(--pg-surface) !important;
        border: 1px solid var(--pg-border) !important;
        color: var(--pg-text) !important;
    }}

    [data-baseweb="menu"] li {{
        color: var(--pg-text) !important;
        background-color: var(--pg-surface) !important;
    }}
    [data-baseweb="menu"] li:hover {{
        background-color: var(--pg-surface-hover) !important;
    }}

    .stTextInput label, .stSelectbox label, .stMultiSelect label,
    .stRadio label, .stCheckbox label, .stFileUploader label,
    .stRadio div[role="radiogroup"] label span {{
        color: var(--pg-text-secondary) !important;
        font-weight: 500 !important;
    }}

    /* Alerts, Notifications & Status Boxes */
    [data-testid="stAlert"], [data-testid="stNotification"] {{
        background-color: var(--pg-surface) !important;
        color: var(--pg-text) !important;
        border: 1px solid var(--pg-border-strong) !important;
        border-radius: 12px !important;
    }}
    [data-testid="stAlert"] p, [data-testid="stAlert"] div {{
        color: var(--pg-text) !important;
    }}

    [data-testid="stStatusWidget"] {{
        background-color: var(--pg-surface) !important;
        border: 1px solid var(--pg-border-strong) !important;
        border-radius: 12px !important;
        color: var(--pg-text) !important;
    }}
    [data-testid="stStatusWidget"] * {{
        color: var(--pg-text) !important;
    }}

    /* File Uploader */
    [data-testid="stFileUploaderDropzone"] {{
        background-color: var(--pg-surface) !important;
        border: 2px dashed var(--pg-border-strong) !important;
        border-radius: 14px !important;
        padding: 1.5rem !important;
        color: var(--pg-text) !important;
        transition: border-color 0.2s ease, background-color 0.2s ease;
    }}
    [data-testid="stFileUploaderDropzone"]:hover {{
        border-color: var(--pg-accent) !important;
        background-color: var(--pg-surface-hover) !important;
    }}
    [data-testid="stFileUploaderDropzone"] small,
    [data-testid="stFileUploaderDropzone"] span {{
        color: var(--pg-text-secondary) !important;
    }}
    [data-testid="stFileUploaderDropzone"] button {{
        background-color: var(--pg-accent-soft) !important;
        color: var(--pg-accent) !important;
        border: 1px solid var(--pg-accent) !important;
    }}

    /* Tabs */
    [data-baseweb="tab-list"] {{
        gap: 0.4rem;
        border-bottom: 1px solid var(--pg-border) !important;
    }}
    [data-baseweb="tab"] {{
        background-color: transparent !important;
        color: var(--pg-text-muted) !important;
        border-radius: 8px 8px 0 0 !important;
        font-weight: 600 !important;
    }}
    [data-baseweb="tab"][aria-selected="true"] {{
        color: var(--pg-accent) !important;
        background-color: var(--pg-accent-soft) !important;
    }}

    /* Expanders & Forms */
    [data-testid="stExpander"], [data-testid="stForm"] {{
        background-color: var(--pg-surface) !important;
        border: 1px solid var(--pg-border) !important;
        border-radius: 12px !important;
    }}
    [data-testid="stExpander"] summary {{
        color: var(--pg-text) !important;
        font-weight: 600 !important;
    }}

    /* Theme-Adaptive Tables */
    .pg-table-wrap {{
        width: 100%;
        overflow-x: auto;
        background-color: var(--pg-surface);
        border: 1px solid var(--pg-border);
        border-radius: 12px;
        box-shadow: var(--pg-shadow-sm);
    }}
    .pg-table {{
        width: 100%;
        border-collapse: collapse;
        font-size: 0.88rem;
        text-align: left;
    }}
    .pg-table thead tr {{
        background-color: {theme['table_head_bg']};
        border-bottom: 1px solid var(--pg-border-strong);
    }}
    .pg-table th {{
        padding: 0.72rem 0.9rem;
        font-weight: 700;
        color: var(--pg-text);
        white-space: nowrap;
    }}
    .pg-table td {{
        padding: 0.68rem 0.9rem;
        color: var(--pg-text-secondary);
        border-bottom: 1px solid var(--pg-border);
        vertical-align: middle;
    }}
    .pg-table tbody tr:last-child td {{
        border-bottom: none;
    }}
    .pg-table tbody tr:hover {{
        background-color: {theme['table_row_hover']};
    }}

    /* Application Home Analyze CTA */
    .stMainBlockContainer .st-key-hero_analyze_btn button {{
        min-height: 50px !important;
        font-size: 1.02rem !important;
        padding: 0.72rem 1.5rem !important;
        border-radius: 12px !important;
    }}

    /* Public Landing Action Buttons (Reference Layout) */
    .stMainBlockContainer .st-key-landing_register_btn button {{
        min-height: 56px !important;
        font-size: 1.08rem !important;
        font-weight: 700 !important;
        border-radius: 999px !important;
        background: linear-gradient(90deg, #0EA5E9 0%, #2563EB 55%, #1D4ED8 100%) !important;
        color: #FFFFFF !important;
        border: 1.5px solid rgba(125, 211, 252, 0.65) !important;
        box-shadow: 0 8px 26px rgba(14, 165, 233, 0.35) !important;
    }}
    .stMainBlockContainer .st-key-landing_register_btn button:hover {{
        filter: brightness(1.08);
        transform: translateY(-1px);
        color: #FFFFFF !important;
    }}

    .stMainBlockContainer .st-key-landing_login_btn button {{
        min-height: 46px !important;
        font-size: 0.96rem !important;
        font-weight: 600 !important;
        border-radius: 999px !important;
        background: { 'rgba(15, 27, 51, 0.82)' if theme['name'] == 'dark' else '#FFFFFF' } !important;
        color: { '#F8FAFC' if theme['name'] == 'dark' else '#0F172A' } !important;
        border: 1.5px solid { '#38BDF8' if theme['name'] == 'dark' else '#2563EB' } !important;
    }}
    .stMainBlockContainer .st-key-landing_login_btn button:hover {{
        background: { 'rgba(37, 99, 235, 0.25)' if theme['name'] == 'dark' else '#EFF6FF' } !important;
        border-color: { '#7DD3FC' if theme['name'] == 'dark' else '#1D4ED8' } !important;
    }}

    .stMainBlockContainer .st-key-landing_guest_btn button {{
        min-height: 46px !important;
        font-size: 0.96rem !important;
        font-weight: 600 !important;
        border-radius: 999px !important;
        background: { 'rgba(15, 27, 51, 0.82)' if theme['name'] == 'dark' else '#FFFFFF' } !important;
        color: { '#F8FAFC' if theme['name'] == 'dark' else '#0F172A' } !important;
        border: 1.5px solid { '#818CF8' if theme['name'] == 'dark' else '#6366F1' } !important;
    }}
    .stMainBlockContainer .st-key-landing_guest_btn button:hover {{
        background: { 'rgba(99, 102, 241, 0.24)' if theme['name'] == 'dark' else '#EEF2FF' } !important;
        border-color: { '#A5B4FC' if theme['name'] == 'dark' else '#4F46E5' } !important;
    }}

    /* Redesigned Landing Hero Shell */
    .pg-landing-shell {{
        background: { 'radial-gradient(circle at 50% 18%, rgba(37, 99, 235, 0.28), transparent 52%), linear-gradient(180deg, #061026 0%, #050C1D 62%, #071738 100%)' if theme['name'] == 'dark' else 'radial-gradient(circle at 50% 18%, rgba(56, 189, 248, 0.20), transparent 55%), linear-gradient(180deg, #EFF6FF 0%, #FFFFFF 60%, #E0F2FE 100%)' };
        border: 1px solid { '#1D3B72' if theme['name'] == 'dark' else '#BFDBFE' };
        border-radius: 22px;
        padding: 0.75rem 1.5rem 0 1.5rem;
        box-shadow: var(--pg-shadow-md);
        overflow: hidden;
        margin-bottom: 0.75rem;
    }}
    .pg-landing-stage {{
        display: grid;
        grid-template-columns: minmax(150px, 0.9fr) minmax(280px, 2.2fr) minmax(150px, 0.9fr);
        gap: 1rem;
        align-items: center;
        margin-top: 0;
    }}
    .pg-landing-stage > div {{
        min-width: 0;
    }}
    .pg-landing-title {{
        text-align: center;
        font-size: clamp(2.35rem, 4.6vw, 3.85rem);
        font-weight: 800;
        line-height: 1.06;
        letter-spacing: -0.03em;
        margin: 0.25rem 0 0.55rem 0;
        color: { '#FFFFFF' if theme['name'] == 'dark' else '#0F172A' };
    }}
    .pg-landing-title-accent {{
        color: { '#22D3EE' if theme['name'] == 'dark' else '#0284C7' };
    }}
    .pg-landing-tagline {{
        text-align: center;
        font-size: clamp(1.1rem, 1.8vw, 1.45rem);
        font-weight: 700;
        color: { '#F1F5F9' if theme['name'] == 'dark' else '#1E293B' };
        margin: 0 0 0.35rem 0;
    }}
    .pg-landing-sub {{
        text-align: center;
        font-size: 1rem;
        color: { '#CBD5E1' if theme['name'] == 'dark' else '#475569' };
        margin: 0 0 0.6rem 0;
    }}
    .pg-landing-features {{
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 1.8rem;
        flex-wrap: wrap;
        padding: 0.75rem 1rem;
        margin-top: 0.75rem;
        border-top: 1px solid var(--pg-border);
    }}
    .pg-landing-feat-item {{
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        font-size: 0.96rem;
        font-weight: 600;
        color: var(--pg-text-secondary);
    }}
    .pg-landing-feat-sep {{
        width: 1px;
        height: 18px;
        background-color: var(--pg-border-strong);
    }}

    /* Custom Design System Components */
    .pg-hero {{
        background: {theme['hero_gradient']};
        border: 1px solid var(--pg-border);
        border-radius: 20px;
        padding: 2.2rem 2.25rem;
        box-shadow: var(--pg-shadow-sm);
        margin-bottom: 1.15rem;
    }}
    .pg-hero-grid {{
        display: grid;
        grid-template-columns: minmax(0, 0.92fr) minmax(0, 1.28fr);
        gap: 2.4rem;
        align-items: center;
    }}
    .pg-hero-grid > div {{
        min-width: 0;
    }}
    .pg-hero-pills {{
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 0.75rem;
        margin-top: 0.5rem;
    }}
    .pg-hero-title {{
        font-size: clamp(2.4rem, 4.4vw, 3.6rem);
        font-weight: 800;
        color: var(--pg-text);
        line-height: 1.08;
        margin: 0 0 1.05rem 0;
        letter-spacing: -0.03em;
    }}
    .pg-hero-desc {{
        font-size: 1.12rem;
        color: var(--pg-text-secondary);
        line-height: 1.7;
        max-width: 600px;
        margin-bottom: 1.15rem;
    }}

    .pg-card {{
        background-color: var(--pg-surface);
        border: 1px solid var(--pg-border);
        border-radius: 16px;
        padding: 1.5rem 1.55rem;
        box-shadow: var(--pg-shadow-sm);
        transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
        height: 100%;
    }}
    .pg-card:hover {{
        border-color: var(--pg-accent);
        box-shadow: var(--pg-shadow-md);
        transform: translateY(-2px);
    }}

    .pg-kpi {{
        background-color: var(--pg-surface);
        border: 1px solid var(--pg-border);
        border-radius: 14px;
        padding: 1.1rem 1.2rem;
        box-shadow: var(--pg-shadow-sm);
    }}
    .pg-kpi-label {{
        font-size: 0.78rem;
        font-weight: 600;
        color: var(--pg-text-muted);
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }}
    .pg-kpi-value {{
        font-size: 1.85rem;
        font-weight: 800;
        color: var(--pg-text);
        margin-top: 0.25rem;
        line-height: 1.15;
    }}
    .pg-kpi-sub {{
        font-size: 0.8rem;
        color: var(--pg-text-muted);
        margin-top: 0.25rem;
    }}

    .pg-badge {{
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.28rem 0.72rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 0.01em;
    }}

    .pg-transcript-box {{
        background-color: var(--pg-surface-alt);
        border: 1px solid var(--pg-border);
        border-radius: 12px;
        padding: 1.15rem 1.25rem;
        color: var(--pg-text);
        line-height: 1.75;
        font-size: 0.96rem;
        white-space: pre-wrap;
        word-break: break-word;
    }}
    .pg-highlight {{
        background-color: {theme['highlight_bg']};
        color: {theme['highlight_fg']};
        border-bottom: 2px solid {theme['highlight_border']};
        padding: 0.08rem 0.28rem;
        border-radius: 4px;
        font-weight: 600;
    }}

    .pg-disclaimer {{
        background-color: var(--pg-surface-alt);
        border-left: 4px solid var(--pg-accent);
        border-top: 1px solid var(--pg-border);
        border-right: 1px solid var(--pg-border);
        border-bottom: 1px solid var(--pg-border);
        border-radius: 10px;
        padding: 0.9rem 1.1rem;
        color: var(--pg-text-secondary);
        font-size: 0.86rem;
        line-height: 1.55;
        margin-top: 1rem;
    }}

    .pg-empty-state {{
        background-color: var(--pg-surface);
        border: 1px dashed var(--pg-border-strong);
        border-radius: 16px;
        padding: 2.5rem 1.5rem;
        text-align: center;
        color: var(--pg-text-secondary);
    }}

    /* Responsive adjustments */
    @media (max-width: 960px) {{
        .pg-hero-grid,
        .pg-landing-stage {{
            grid-template-columns: 1fr;
            gap: 1.25rem;
        }}
        .pg-landing-side {{
            display: none;
        }}
        .pg-hero-pills {{
            grid-template-columns: 1fr;
        }}
        .pg-landing-feat-sep {{
            display: none;
        }}
    }}
    @media (max-width: 768px) {{
        [data-testid="stAppViewBlockContainer"], .block-container {{
            padding-top: {top_padding} !important;
            padding-left: 0.9rem !important;
            padding-right: 0.9rem !important;
        }}
        .pg-hero {{
            padding: 1.65rem 1.25rem;
        }}
        .pg-card, .pg-kpi {{
            padding: 1.1rem;
        }}
    }}
    </style>
    """


def style_plotly_figure(fig, theme: dict[str, str], height: int = 340):
    """Apply centralized theme styling to any Plotly figure."""
    fig.update_layout(
        template=theme["plotly_template"],
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=theme["text_primary"], size=12),
        title_font=dict(color=theme["text_primary"], size=15),
        height=height,
        margin=dict(l=28, r=24, t=48, b=36),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=theme["text_secondary"]),
        ),
    )
    fig.update_xaxes(gridcolor=theme["chart_grid"], zerolinecolor=theme["chart_grid"])
    fig.update_yaxes(gridcolor=theme["chart_grid"], zerolinecolor=theme["chart_grid"])
    return fig

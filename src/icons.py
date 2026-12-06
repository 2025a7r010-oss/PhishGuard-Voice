"""Crisp Lucide-style outline SVG icons and cybersecurity brand visuals."""

from urllib.parse import quote

# Raw SVG inner paths keyed by icon name (24x24 viewBox, stroke-based outline icons)
_ICON_PATHS: dict[str, str] = {
    "shield_logo": (
        '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'
        '<path d="M9 12l2 2 4-4"/>'
    ),
    "home": (
        '<path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>'
        '<polyline points="9 22 9 12 15 12 15 22"/>'
    ),
    "dashboard": (
        '<rect x="3" y="3" width="7" height="9" rx="1"/>'
        '<rect x="14" y="3" width="7" height="5" rx="1"/>'
        '<rect x="14" y="12" width="7" height="9" rx="1"/>'
        '<rect x="3" y="16" width="7" height="5" rx="1"/>'
    ),
    "call_analysis": (
        '<path d="M2 12h2"/><path d="M6 8v8"/><path d="M10 4v16"/>'
        '<path d="M14 7v10"/><path d="M18 9v6"/><path d="M22 12h-2"/>'
    ),
    "analytics": (
        '<line x1="18" y1="20" x2="18" y2="10"/>'
        '<line x1="12" y1="20" x2="12" y2="4"/>'
        '<line x1="6" y1="20" x2="6" y2="14"/>'
    ),
    "history": (
        '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/>'
        '<path d="M3 3v5h5"/>'
        '<path d="M12 7v5l4 2"/>'
    ),
    "comparison": (
        '<path d="M16 3h5v5"/><path d="M8 3H3v5"/>'
        '<path d="M12 22v-8.3a4 4 0 0 0-1.172-2.872L3 3"/>'
        '<path d="m15 9 6-6"/>'
    ),
    "documentation": (
        '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/>'
        '<line x1="8" y1="7" x2="16" y2="7"/><line x1="8" y1="11" x2="14" y2="11"/>'
    ),
    "settings": (
        '<circle cx="12" cy="12" r="3"/>'
        '<path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06'
        'a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09'
        'A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06'
        'a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09'
        'A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06'
        'a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09'
        'a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06'
        'a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09'
        'a1.65 1.65 0 0 0-1.51 1z"/>'
    ),
    "alert_triangle": (
        '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/>'
        '<line x1="12" y1="9" x2="12" y2="13"/>'
        '<line x1="12" y1="17" x2="12.01" y2="17"/>'
    ),
    "check_circle": (
        '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>'
        '<polyline points="22 4 12 14.01 9 11.01"/>'
    ),
    "info": (
        '<circle cx="12" cy="12" r="10"/>'
        '<line x1="12" y1="16" x2="12" y2="12"/>'
        '<line x1="12" y1="8" x2="12.01" y2="8"/>'
    ),
    "target": (
        '<circle cx="12" cy="12" r="10"/>'
        '<circle cx="12" cy="12" r="6"/>'
        '<circle cx="12" cy="12" r="2"/>'
    ),
    "layers": (
        '<polygon points="12 2 2 7 12 12 22 7 12 2"/>'
        '<polyline points="2 17 12 22 22 17"/>'
        '<polyline points="2 12 12 17 22 12"/>'
    ),
    "milestone": (
        '<path d="M18 6H5a2 2 0 0 0-2 2v3a2 2 0 0 0 2 2h13l4-3.5L18 6Z"/>'
        '<path d="M12 13v8"/><path d="M12 3v3"/>'
    ),
    "cpu": (
        '<rect x="4" y="4" width="16" height="16" rx="2"/>'
        '<rect x="9" y="9" width="6" height="6"/>'
        '<path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/>'
        '<path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/>'
    ),
    "file_text": (
        '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>'
        '<polyline points="14 2 14 8 20 8"/>'
        '<line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/>'
        '<polyline points="10 9 9 9 8 9"/>'
    ),
    "upload": (
        '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>'
        '<polyline points="17 8 12 3 7 8"/>'
        '<line x1="12" y1="3" x2="12" y2="15"/>'
    ),
    "lock": (
        '<rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>'
        '<path d="M7 11V7a5 5 0 0 1 10 0v4"/>'
    ),
    "sun": (
        '<circle cx="12" cy="12" r="4"/>'
        '<path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/>'
        '<path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/>'
        '<path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>'
    ),
    "moon": (
        '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>'
    ),
    "user": (
        '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>'
        '<circle cx="12" cy="7" r="4"/>'
    ),
    "phone_call": (
        '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 '
        '19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 '
        '12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27'
        'a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>'
    ),
    "arrow_right": (
        '<line x1="5" y1="12" x2="19" y2="12"/>'
        '<polyline points="12 5 19 12 12 19"/>'
    ),
}


def svg_icon(name: str, size: int = 20, color: str = "currentColor", stroke_width: float = 1.9) -> str:
    """Return an inline SVG element for the requested icon name."""
    inner = _ICON_PATHS.get(name, _ICON_PATHS["shield_logo"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" '
        f'stroke-width="{stroke_width}" stroke-linecap="round" stroke-linejoin="round" '
        f'style="flex-shrink:0;vertical-align:middle;">{inner}</svg>'
    )


def svg_data_uri(name: str, color: str = "#CBD5E1", size: int = 18) -> str:
    """Return a URL-encoded SVG data URI suitable for CSS background-image."""
    svg = svg_icon(name, size=size, color=color, stroke_width=2.0)
    return f"data:image/svg+xml;utf8,{quote(svg)}"


def brand_shield_svg(size: int = 38, accent: str = "#2563EB", accent2: str = "#38BDF8") -> str:
    """Return the primary cybersecurity shield logo SVG."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 40 40" fill="none">'
        '<defs><linearGradient id="pgShieldGrad" x1="4" y1="2" x2="36" y2="38" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0%" stop-color="{accent}"/><stop offset="100%" stop-color="{accent2}"/>'
        '</linearGradient></defs>'
        '<path d="M20 3L6 8.5V19.2C6 28.1 12 35.6 20 38C28 35.6 34 28.1 34 19.2V8.5L20 3Z" '
        'fill="url(#pgShieldGrad)" fill-opacity="0.18" stroke="url(#pgShieldGrad)" stroke-width="2.2" '
        'stroke-linejoin="round"/>'
        f'<path d="M13 20H15.5L17.5 14.5L20 25.5L22.5 16.5L24.5 22L26 20H27.5" '
        f'stroke="{accent2}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'
        '</svg>'
    )


def waveform_banner_svg(
    accent: str = "#2563EB",
    secondary: str = "#0EA5E9",
    height: int = 56,
) -> str:
    """Return a clean technical audio-waveform SVG visual for upload/hero sections."""
    bars = [
        (8, 22), (20, 38), (32, 18), (44, 48), (56, 30), (68, 58), (80, 34),
        (92, 68), (104, 42), (116, 26), (128, 76), (140, 48), (152, 86), (164, 36),
        (176, 70), (188, 92), (200, 44), (212, 78), (224, 52), (236, 84), (248, 32),
        (260, 66), (272, 42), (284, 56), (296, 28), (308, 46), (320, 22), (332, 34),
    ]
    vh = 104
    cy = vh // 2
    rects = "".join(
        f'<rect x="{x}" y="{(vh - h) // 2}" width="6" height="{h}" rx="3" '
        f'fill="{accent if i % 2 == 0 else secondary}" opacity="{0.65 if i % 3 else 0.96}"/>'
        for i, (x, h) in enumerate(bars)
    )
    baseline = f'<line x1="4" y1="{cy}" x2="342" y2="{cy}" stroke="{secondary}" stroke-opacity="0.22" stroke-width="1.5"/>'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 346 {vh}" width="100%" height="{height}" '
        f'preserveAspectRatio="xMidYMid meet">{baseline}{rects}</svg>'
    )


def phishguard_mic_shield_svg(size: int = 38) -> str:
    """Shield with microphone logo matching the PhishGuard Voice brand mark."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 48 48" fill="none">'
        '<defs>'
        '<linearGradient id="pgMicShieldBg" x1="6" y1="4" x2="42" y2="44" gradientUnits="userSpaceOnUse">'
        '<stop offset="0%" stop-color="#38BDF8"/><stop offset="100%" stop-color="#1D4ED8"/>'
        '</linearGradient>'
        '</defs>'
        '<path d="M24 4L8 10.5V22.5C8 32.8 14.8 41.2 24 44C33.2 41.2 40 32.8 40 22.5V10.5L24 4Z" '
        'fill="url(#pgMicShieldBg)" fill-opacity="0.24" stroke="#38BDF8" stroke-width="2.2" stroke-linejoin="round"/>'
        '<rect x="20" y="13" width="8" height="13" rx="4" fill="#FFFFFF"/>'
        '<path d="M16.5 22.5C16.5 26.64 19.86 30 24 30C28.14 30 31.5 26.64 31.5 22.5" '
        'stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round"/>'
        '<line x1="24" y1="30" x2="24" y2="34.5" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round"/>'
        '<line x1="20" y1="34.5" x2="28" y2="34.5" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round"/>'
        '</svg>'
    )


def hero_center_emblem_svg(is_dark: bool = True) -> str:
    """Central glowing shield+microphone flanked by digital audio waveforms and circuit traces."""
    wave_color_a = "#38BDF8" if is_dark else "#0284C7"
    wave_color_b = "#3B82F6" if is_dark else "#1D4ED8"
    mic_fill = "#FFFFFF"
    shield_stroke = "#60A5FA" if is_dark else "#2563EB"
    circuit_stroke = "rgba(56, 189, 248, 0.32)" if is_dark else "rgba(37, 99, 235, 0.25)"

    left_heights = [10, 18, 28, 16, 38, 52, 26, 62, 40, 22, 48, 30, 14]
    left_bars = "".join(
        f'<rect x="{255 - i * 14}" y="{70 - h // 2}" width="6" height="{h}" rx="3" '
        f'fill="{wave_color_a if i % 2 == 0 else wave_color_b}" opacity="{0.92 - i * 0.04:.2f}"/>'
        for i, h in enumerate(left_heights)
    )
    right_bars = "".join(
        f'<rect x="{405 + i * 14}" y="{70 - h // 2}" width="6" height="{h}" rx="3" '
        f'fill="{wave_color_a if i % 2 == 0 else wave_color_b}" opacity="{0.92 - i * 0.04:.2f}"/>'
        for i, h in enumerate(left_heights)
    )

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 666 142" width="100%" '
        'style="max-width:680px;display:block;margin:0 auto;" preserveAspectRatio="xMidYMid meet">'
        '<defs>'
        '<radialGradient id="pgCenterGlow" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#38BDF8" stop-opacity="0.45"/>'
        '<stop offset="100%" stop-color="#1D4ED8" stop-opacity="0"/>'
        '</radialGradient>'
        '<linearGradient id="pgHeroShield" x1="283" y1="12" x2="383" y2="128" gradientUnits="userSpaceOnUse">'
        '<stop offset="0%" stop-color="#38BDF8"/><stop offset="100%" stop-color="#1D4ED8"/>'
        '</linearGradient>'
        '</defs>'
        f'<circle cx="333" cy="70" r="68" fill="url(#pgCenterGlow)"/>'
        f'<line x1="20" y1="70" x2="265" y2="70" stroke="{circuit_stroke}" stroke-width="1.5"/>'
        f'<line x1="401" y1="70" x2="646" y2="70" stroke="{circuit_stroke}" stroke-width="1.5"/>'
        f'<circle cx="24" cy="70" r="3" fill="{wave_color_a}"/>'
        f'<circle cx="642" cy="70" r="3" fill="{wave_color_a}"/>'
        f'{left_bars}{right_bars}'
        f'<ellipse cx="333" cy="72" rx="64" ry="22" transform="rotate(-18 333 72)" '
        f'stroke="{wave_color_a}" stroke-opacity="0.55" stroke-width="1.6" fill="none"/>'
        '<path d="M333 14L285 32V68C285 98 306 122 333 130C360 122 381 98 381 68V32L333 14Z" '
        f'fill="url(#pgHeroShield)" fill-opacity="0.86" stroke="{shield_stroke}" stroke-width="3" stroke-linejoin="round"/>'
        '<path d="M333 23L293 38V68C293 93 310 113 333 120C356 113 373 93 373 68V38L333 23Z" '
        'fill="#0B1B3B" fill-opacity="0.45"/>'
        f'<rect x="323" y="42" width="20" height="32" rx="10" fill="{mic_fill}"/>'
        f'<path d="M314 66C314 76.5 322.5 85 333 85C343.5 85 352 76.5 352 66" '
        f'stroke="{mic_fill}" stroke-width="3.4" stroke-linecap="round"/>'
        f'<line x1="333" y1="85" x2="333" y2="96" stroke="{mic_fill}" stroke-width="3.4" stroke-linecap="round"/>'
        f'<line x1="322" y1="96" x2="344" y2="96" stroke="{mic_fill}" stroke-width="3.4" stroke-linecap="round"/>'
        '</svg>'
    )


def suspicious_caller_svg(is_dark: bool = True) -> str:
    """Left-side cybersecurity illustration: hooded suspicious caller with red warning alert."""
    hood_outer = "#0E1E3F" if is_dark else "#1E3A5F"
    hood_inner = "#050B18" if is_dark else "#0F172A"
    rim_glow = "#38BDF8" if is_dark else "#2563EB"
    phone_body = "#1E3A8A"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 250" width="100%" '
        'style="max-width:225px;display:block;margin:0 auto;" preserveAspectRatio="xMidYMid meet">'
        '<defs>'
        '<radialGradient id="pgCallerAlertGlow" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#EF4444" stop-opacity="0.35"/>'
        '<stop offset="100%" stop-color="#EF4444" stop-opacity="0"/>'
        '</radialGradient>'
        '<linearGradient id="pgHoodGrad" x1="120" y1="18" x2="120" y2="230" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0%" stop-color="{rim_glow}" stop-opacity="0.45"/>'
        f'<stop offset="45%" stop-color="{hood_outer}"/>'
        f'<stop offset="100%" stop-color="{hood_inner}" stop-opacity="0.95"/>'
        '</linearGradient>'
        '</defs>'
        '<path d="M35 232C38 176 66 144 120 144C174 144 202 176 205 232Z" '
        f'fill="url(#pgHoodGrad)" stroke="{rim_glow}" stroke-opacity="0.45" stroke-width="1.8"/>'
        '<path d="M72 138C64 92 78 36 120 30C162 36 176 92 168 138C152 152 88 152 72 138Z" '
        f'fill="{hood_outer}" stroke="{rim_glow}" stroke-width="2"/>'
        f'<ellipse cx="120" cy="96" rx="34" ry="42" fill="{hood_inner}"/>'
        '<path d="M98 90L114 94L100 98Z" fill="#38BDF8"/>'
        '<path d="M142 90L126 94L140 98Z" fill="#38BDF8"/>'
        f'<rect x="64" y="88" width="19" height="36" rx="4" transform="rotate(-14 64 88)" '
        f'fill="{phone_body}" stroke="#60A5FA" stroke-width="1.8"/>'
        '<circle cx="120" cy="186" r="42" fill="url(#pgCallerAlertGlow)"/>'
        '<path d="M120 156L93 204H147L120 156Z" fill="rgba(127, 29, 29, 0.55)" '
        'stroke="#F87171" stroke-width="2.6" stroke-linejoin="round"/>'
        '<line x1="120" y1="173" x2="120" y2="188" stroke="#FCA5A5" stroke-width="3" stroke-linecap="round"/>'
        '<circle cx="120" cy="195" r="2.2" fill="#FCA5A5"/>'
        '<path d="M154 170C162 178 162 192 154 200" stroke="#F87171" stroke-width="2.2" stroke-linecap="round" opacity="0.8"/>'
        '<path d="M163 163C174 175 174 195 163 207" stroke="#F87171" stroke-width="2" stroke-linecap="round" opacity="0.5"/>'
        '</svg>'
    )


def privacy_lock_shield_svg(is_dark: bool = True) -> str:
    """Right-side cybersecurity illustration: glowing padlock shield with orbital ring and network nodes."""
    ring_color = "#38BDF8" if is_dark else "#2563EB"
    node_color = "#60A5FA" if is_dark else "#1D4ED8"
    lock_fill = "#E0F2FE" if is_dark else "#FFFFFF"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" width="100%" '
        'style="max-width:215px;display:block;margin:0 auto;" preserveAspectRatio="xMidYMid meet">'
        '<defs>'
        '<radialGradient id="pgLockGlow" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#3B82F6" stop-opacity="0.38"/>'
        '<stop offset="100%" stop-color="#3B82F6" stop-opacity="0"/>'
        '</radialGradient>'
        '<linearGradient id="pgLockShieldGrad" x1="65" y1="36" x2="175" y2="202" gradientUnits="userSpaceOnUse">'
        '<stop offset="0%" stop-color="#38BDF8" stop-opacity="0.85"/>'
        '<stop offset="100%" stop-color="#1D4ED8" stop-opacity="0.9"/>'
        '</linearGradient>'
        '</defs>'
        '<circle cx="120" cy="120" r="88" fill="url(#pgLockGlow)"/>'
        f'<line x1="36" y1="74" x2="72" y2="96" stroke="{node_color}" stroke-opacity="0.45" stroke-width="1.4"/>'
        f'<line x1="204" y1="68" x2="168" y2="92" stroke="{node_color}" stroke-opacity="0.45" stroke-width="1.4"/>'
        f'<line x1="42" y1="176" x2="80" y2="152" stroke="{node_color}" stroke-opacity="0.45" stroke-width="1.4"/>'
        f'<line x1="196" y1="174" x2="160" y2="152" stroke="{node_color}" stroke-opacity="0.45" stroke-width="1.4"/>'
        f'<circle cx="36" cy="74" r="3.5" fill="{node_color}"/>'
        f'<circle cx="204" cy="68" r="3.5" fill="{node_color}"/>'
        f'<circle cx="42" cy="176" r="3" fill="{node_color}"/>'
        f'<circle cx="196" cy="174" r="3" fill="{node_color}"/>'
        f'<ellipse cx="120" cy="128" rx="86" ry="28" transform="rotate(-16 120 128)" '
        f'stroke="{ring_color}" stroke-opacity="0.6" stroke-width="1.8" fill="none"/>'
        '<path d="M120 38L62 60V108C62 148 86 180 120 192C154 180 178 148 178 108V60L120 38Z" '
        f'fill="url(#pgLockShieldGrad)" fill-opacity="0.72" stroke="{ring_color}" stroke-width="3" stroke-linejoin="round"/>'
        '<path d="M120 50L73 68V108C73 141 93 168 120 178C147 168 167 141 167 108V68L120 50Z" '
        'fill="#071329" fill-opacity="0.48"/>'
        f'<path d="M104 106V95C104 86.2 111.2 79 120 79C128.8 79 136 86.2 136 95V106" '
        f'stroke="{lock_fill}" stroke-width="4.5" stroke-linecap="round" fill="none"/>'
        f'<rect x="97" y="106" width="46" height="36" rx="7" fill="{lock_fill}"/>'
        '<circle cx="120" cy="121" r="4" fill="#1D4ED8"/>'
        '<rect x="118.3" y="123" width="3.4" height="9" rx="1.5" fill="#1D4ED8"/>'
        '</svg>'
    )


def hero_wave_horizon_svg(is_dark: bool = True) -> str:
    """Bottom glowing electric-blue wave horizon SVG."""
    c1 = "#38BDF8" if is_dark else "#2563EB"
    c2 = "#3B82F6" if is_dark else "#0284C7"
    op = "0.55" if is_dark else "0.28"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 90" width="100%" height="56" '
        'preserveAspectRatio="none" style="display:block;">'
        f'<path d="M0 58 Q 220 10 460 52 T 920 44 T 1200 54 L 1200 90 L 0 90 Z" '
        f'fill="{c2}" fill-opacity="0.12"/>'
        f'<path d="M0 58 Q 220 10 460 52 T 920 44 T 1200 54" '
        f'stroke="{c1}" stroke-opacity="{op}" stroke-width="2.2" fill="none"/>'
        f'<path d="M0 70 Q 280 28 560 66 T 1040 56 T 1200 68" '
        f'stroke="{c2}" stroke-opacity="{op}" stroke-width="1.5" stroke-dasharray="4 6" fill="none"/>'
        '</svg>'
    )


def shield_check_badge_svg(color: str = "#38BDF8", size: int = 18) -> str:
    """Small blue shield-with-checkmark icon for bottom feature indicators."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none">'
        f'<path d="M12 2L4 5.5V11.5C4 16.8 7.4 21.4 12 22.8C16.6 21.4 20 16.8 20 11.5V5.5L12 2Z" '
        f'fill="{color}" fill-opacity="0.2" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<path d="M9 12.2L11 14.2L15.2 9.8" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        '</svg>'
    )

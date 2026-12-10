GREEN_THEME = {
    "bg_dark": "#07130E",
    "bg_card_dark": "#0E2219",
    "bg_card_light": "#F4FBF7",
    "accent": "#16A34A",
    "accent_bright": "#22C55E",
    "accent_soft": "rgba(34, 197, 94, 0.14)",
    "border_subtle": "rgba(34, 197, 94, 0.22)",
    "text_light": "#F0FDF4",
    "text_dark": "#0B1F15",
    "text_muted": "#86A896",
    "warning_bg": "#2A2108",
    "warning_border": "#EAB308",
    "warning_text": "#FEF08A",
}


def apply_custom_css() -> str:
    """Devuelve los estilos CSS en tema verde para Streamlit."""
    return f"""
    <style>
        .stApp {{
            background-color: {GREEN_THEME["bg_dark"]};
            color: {GREEN_THEME["text_light"]};
        }}
        section[data-testid="stSidebar"] {{
            background-color: #050E0A;
            border-right: 1px solid {GREEN_THEME["border_subtle"]};
        }}
        .wn-hero {{
            background: linear-gradient(120deg, #0D291E 0%, #14532D 65%, #166534 100%);
            border: 1px solid {GREEN_THEME["border_subtle"]};
            border-radius: 18px;
            padding: 24px 28px;
            margin-bottom: 18px;
        }}
        .wn-hero h1 {{
            color: #FFFFFF;
            margin: 0 0 6px 0;
            font-size: 2rem;
        }}
        .wn-hero span.green-highlight {{
            color: {GREEN_THEME["accent_bright"]};
        }}
        .wn-card-light {{
            background-color: {GREEN_THEME["bg_card_light"]};
            color: {GREEN_THEME["text_dark"]};
            border-radius: 16px;
            padding: 20px;
            border: 1px solid #D1FAE5;
        }}
        .wn-card-dark {{
            background-color: {GREEN_THEME["bg_card_dark"]};
            color: {GREEN_THEME["text_light"]};
            border-radius: 16px;
            padding: 18px;
            border: 1px solid {GREEN_THEME["border_subtle"]};
        }}
        .wn-kpi-value {{
            font-size: 1.8rem;
            font-weight: 700;
            color: {GREEN_THEME["accent_bright"]};
            margin: 4px 0;
        }}
        .wn-alert {{
            background-color: {GREEN_THEME["warning_bg"]};
            color: {GREEN_THEME["warning_text"]};
            border-left: 4px solid {GREEN_THEME["warning_border"]};
            border-radius: 10px;
            padding: 12px 16px;
            margin: 12px 0;
        }}
        .wn-nav-link {{
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 11px 14px;
            border-radius: 12px;
            margin-bottom: 6px;
            text-decoration: none !important;
            font-weight: 600;
            font-size: 0.96rem;
            background-color: transparent;
            color: #C4B5FD;
            transition: background-color 0.15s ease, color 0.15s ease;
        }}
        .wn-nav-link:hover {{
            background-color: {GREEN_THEME["accent_soft"]};
            color: {GREEN_THEME["text_light"]};
        }}
        .wn-nav-link.active {{
            background-color: {GREEN_THEME["accent"]};
            color: #FFFFFF !important;
            box-shadow: 0 4px 14px rgba(22, 163, 74, 0.28);
        }}
        .wn-nav-icon {{
            display: flex;
            align-items: center;
            justify-content: center;
            width: 20px;
            height: 20px;
            flex-shrink: 0;
        }}
        .wn-nav-label {{
            line-height: 1.2;
        }}
        .wn-sidebar-footer {{
            text-align: center;
            margin-top: 24px;
            padding-top: 14px;
            border-top: 1px solid {GREEN_THEME["border_subtle"]};
            color: #A7F3D0;
            font-size: 0.85rem;
        }}
        div.stButton > button[kind="primary"] {{
            background-color: {GREEN_THEME["accent"]} !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
        }}
        div.stButton > button[kind="primary"]:hover {{
            background-color: {GREEN_THEME["accent_bright"]} !important;
            color: #052E16 !important;
        }}
        header[data-testid="stHeader"] {{
            background: transparent !important;
        }}
        div[data-testid="stDecoration"] {{
            display: none !important;
        }}
        div[data-testid="stMainBlockContainer"],
        .block-container {{
            padding-top: 1.2rem !important;
        }}
        .st-key-card_analiza {{
            background-color: {GREEN_THEME["bg_card_dark"]} !important;
            border: 1px solid {GREEN_THEME["border_subtle"]} !important;
            border-radius: 16px !important;
            padding: 20px !important;
        }}
        div[data-testid="stTextInput"] input {{
            background-color: #07130E !important;
            color: {GREEN_THEME["text_light"]} !important;
            border: 1px solid {GREEN_THEME["border_subtle"]} !important;
            border-radius: 10px !important;
        }}
        div[data-testid="stTextInput"] input::placeholder {{
            color: {GREEN_THEME["text_muted"]} !important;
        }}
        div[data-testid="stSlider"] label p {{
            color: {GREEN_THEME["text_light"]} !important;
            font-weight: 600 !important;
            font-size: 0.9rem !important;
        }}
    </style>
    """
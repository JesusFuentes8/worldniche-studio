import streamlit as st
from config.theme import apply_custom_css
from ui.assets_loader import ICON_FILES, img_data_uri, img_tag
from ui.page_inicio import render_inicio
from ui.page_nichos import render_analisis_nichos
from ui.page_videos import render_videos_clasificacion
from ui.page_reportes import render_reportes


st.set_page_config(
    page_title="WorldNiche Studio",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGES = [
    ("nav_inicio", "Inicio"),
    ("nav_nichos", "Análisis de nichos"),
    ("nav_videos", "Videos y clasificación"),
    ("nav_reportes", "Reportes"),
]

if "page" not in st.session_state:
    st.session_state.page = "Inicio"
if "channel_url" not in st.session_state:
    st.session_state.channel_url = ""
if "sample_size" not in st.session_state:
    st.session_state.sample_size = 30
if "current_analysis" not in st.session_state:
    st.session_state.current_analysis = None


def set_page(page_name: str) -> None:
    st.session_state.page = page_name


@st.cache_data(show_spinner=False)
def _sidebar_branding_html() -> tuple[str, str]:
    logo_html = img_tag(
        "logo.png",
        style="width:145px;border-radius:14px;display:block;margin:0 auto 16px auto;",
        alt="WorldNiche Studio",
    )
    claqueta_html = img_tag(
        "claqueta.png",
        style="width:120px;border-radius:12px;display:block;margin:0 auto 8px auto;",
        alt="Claqueta WorldNiche",
    )
    return logo_html, claqueta_html


@st.cache_data(show_spinner=False)
def _sidebar_nav_css() -> str:
    icon_rules = []
    for key, label in PAGES:
        uri = img_data_uri(ICON_FILES[label])
        if uri:
            icon_rules.append(
                f"""
                section[data-testid="stSidebar"] .st-key-{key} button {{
                    background-image: url("{uri}") !important;
                }}
                """
            )
    return f"""
    <style>
        section[data-testid="stSidebar"] div.stButton > button {{
            display: flex !important;
            justify-content: flex-start !important;
            text-align: left !important;
            padding: 10px 14px 10px 44px !important;
            border-radius: 12px !important;
            font-weight: 600 !important;
            font-size: 0.95rem !important;
            background-repeat: no-repeat !important;
            background-position: 14px center !important;
            background-size: 18px 18px !important;
            border: none !important;
            transition: background-color 0.15s ease, color 0.15s ease !important;
        }}
        section[data-testid="stSidebar"] div.stButton > button > div {{
            width: 100% !important;
            text-align: left !important;
            justify-content: flex-start !important;
        }}
        section[data-testid="stSidebar"] div.stButton > button p {{
            text-align: left !important;
            margin: 0 !important;
        }}
        section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] {{
            background-color: transparent !important;
            color: #A7F3D0 !important;
            box-shadow: none !important;
        }}
        section[data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover {{
            background-color: rgba(34, 197, 94, 0.12) !important;
            color: #FFFFFF !important;
        }}
        section[data-testid="stSidebar"] div.stButton > button[kind="primary"] {{
            background-color: #16A34A !important;
            color: #FFFFFF !important;
            box-shadow: 0 4px 14px rgba(22, 163, 74, 0.28) !important;
        }}
        {"".join(icon_rules)}
    </style>
    """


st.markdown(apply_custom_css(), unsafe_allow_html=True)
st.markdown(_sidebar_nav_css(), unsafe_allow_html=True)

page = st.session_state.page
logo_html, claqueta_html = _sidebar_branding_html()

with st.sidebar:
    # 1. Logo superior
    if logo_html:
        st.markdown(logo_html, unsafe_allow_html=True)
    else:
        st.markdown("### WorldNiche Studio")

    # 2. Menú nativo (sin recarga de página, con ícono adentro)
    for key, page_label in PAGES:
        is_active = page == page_label
        st.button(
            page_label,
            key=key,
            use_container_width=True,
            type="primary" if is_active else "secondary",
            on_click=set_page,
            args=(page_label,),
        )

    # 3. Ilustración inferior de la claqueta + lema
    st.markdown(
        f"""
        <div class="wn-sidebar-footer">
            {claqueta_html}
            <div>Analiza. Descubre. Planifica.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

if page == "Inicio":
    render_inicio()
elif page == "Análisis de nichos":
    render_analisis_nichos()
elif page == "Videos y clasificación":
    render_videos_clasificacion()
elif page == "Reportes":
    render_reportes()
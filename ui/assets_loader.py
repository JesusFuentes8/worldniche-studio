import base64
from io import BytesIO
from pathlib import Path
from PIL import Image
import streamlit as st


ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

ICON_FILES = {
    "Inicio": "icon_inicio.png",
    "Análisis de nichos": "icon_nichos.png",
    "Videos y clasificación": "icon_videos.png",
    "Reportes": "icon_reportes.png",
}

MAX_SIZES = {
    "icon_inicio.png": 48,
    "icon_nichos.png": 48,
    "icon_videos.png": 48,
    "icon_reportes.png": 48,
    "logo.png": 300,
    "claqueta.png": 260,
    "robot.png": 320,
    "hero_banner.png": 1400,
}


@st.cache_data(show_spinner=False)
def _encoded_file(filename: str) -> tuple[str, str] | None:
    path = ASSETS_DIR / filename
    if not path.exists():
        return None

    max_px = MAX_SIZES.get(filename, 500)
    with Image.open(path) as img:
        if filename == "hero_banner.png":
            # Elimina automáticamente las franjas negras superior e inferior
            gray = img.convert("L")
            bbox = gray.point(lambda x: 255 if x > 12 else 0).getbbox()
            if bbox:
                img = img.crop(bbox)

        img.thumbnail((max_px, max_px), Image.Resampling.LANCZOS)
        buffer = BytesIO()
        img.save(buffer, format="PNG", optimize=True)
        encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")

    return "image/png", encoded


def img_data_uri(filename: str) -> str:
    data = _encoded_file(filename)
    if not data:
        return ""
    mime, encoded = data
    return f"data:{mime};base64,{encoded}"


def img_tag(filename: str, style: str = "", alt: str = "") -> str:
    uri = img_data_uri(filename)
    if not uri:
        return ""
    return f'<img src="{uri}" style="{style}" alt="{alt}" />'
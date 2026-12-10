import json
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


def _get_gemini_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Falta GEMINI_API_KEY en el archivo .env")
    return genai.Client(api_key=api_key)


def clasificar_videos_por_nicho(videos: list[dict], nombre_canal: str) -> list[dict]:
    """
    Agente 2 (Clasificador):
    Clasifica cada video en un nicho temático consistente usando Gemini.
    """
    if not videos:
        return videos

    client = _get_gemini_client()

    resumen_videos = [
        {
            "video_id": v["video_id"],
            "titulo": v["titulo"],
            "tags": v.get("tags", [])[:6],
        }
        for v in videos
    ]

    prompt = f"""
    Eres un analista experto en estrategia de canales de YouTube.
    Analiza la siguiente lista de videos del canal "{nombre_canal}" y clasifica CADA video en un nicho temático claro.

    Reglas estrictas:
    1. Crea entre 2 y 6 nichos máximo en español, con nombres cortos y claros (ej. "Exploración Urbana", "Podcast", "Vlogs", "Tutoriales").
    2. No inventes sinónimos para el mismo tema (agrupa videos similares bajo exactamente el mismo nombre de nicho).
    3. Devuelve ÚNICAMENTE un JSON válido con esta estructura exacta:
       {{
         "clasificaciones": [
           {{"video_id": "ID_DEL_VIDEO", "nicho": "Nombre del nicho"}}
         ]
       }}

    Videos a clasificar:
    {json.dumps(resumen_videos, ensure_ascii=False)}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2,
        ),
    )

    data = json.loads(response.text)
    mapa_nichos = {
        item["video_id"]: item["nicho"].strip()
        for item in data.get("clasificaciones", [])
        if "video_id" in item and "nicho" in item
    }

    for v in videos:
        v["nicho_ia"] = mapa_nichos.get(v["video_id"], "General")

    return videos
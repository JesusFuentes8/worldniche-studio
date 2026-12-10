import json
import os
import statistics
from collections import defaultdict
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


def _get_gemini_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Falta GEMINI_API_KEY en el archivo .env")
    return genai.Client(api_key=api_key)


def generar_estrategia_canal(canal_info: dict, videos: list[dict]) -> dict:
    """
    Agente 3 (Estratega):
    Calcula métricas estadísticas reales y genera diagnóstico, recomendaciones y alertas con Gemini.
    """
    vistas_totales = [v["vistas"] for v in videos]
    mediana_canal = int(statistics.median(vistas_totales)) if vistas_totales else 0
    interaccion_promedio = (
        round(sum(v["interaccion"] for v in videos) / len(videos), 2)
        if videos
        else 0.0
    )

    grupos = defaultdict(list)
    for v in videos:
        grupos[v["nicho_ia"]].append(v)

    resumen_nichos = []
    for nicho, lista in grupos.items():
        vistas_n = [x["vistas"] for x in lista]
        mediana_n = int(statistics.median(vistas_n))
        sobre_mediana = sum(1 for x in vistas_n if x >= mediana_canal)
        consistencia = round((sobre_mediana / len(lista)) * 100, 1)
        inter_n = round(sum(x["interaccion"] for x in lista) / len(lista), 2)

        resumen_nichos.append(
            {
                "nicho": nicho,
                "videos": len(lista),
                "mediana_vistas": mediana_n,
                "consistencia_pct": consistencia,
                "interaccion_promedio": inter_n,
            }
        )

    resumen_nichos.sort(key=lambda x: x["mediana_vistas"], reverse=True)
    nicho_ganador = resumen_nichos[0]["nicho"] if resumen_nichos else "Sin definir"

    client = _get_gemini_client()
    prompt = f"""
    Eres un estratega senior de crecimiento en YouTube.
    Con base en los siguientes datos reales del canal "{canal_info['titulo']}", redacta un diagnóstico claro y accionable en español.

    Datos del canal:
    - Muestra analizada: {len(videos)} videos
    - Mediana general del canal: {mediana_canal:,} vistas
    - Interacción promedio: {interaccion_promedio}%
    - Nicho líder por mediana: {nicho_ganador}
    - Rendimiento por nicho:
    {json.dumps(resumen_nichos, ensure_ascii=False)}

    Devuelve ÚNICAMENTE un JSON válido con esta estructura exacta:
    {{
      "diagnostico": "Párrafo conciso de 2 a 3 líneas explicando qué nicho lidera y por qué.",
      "recomendaciones": [
        "Recomendación práctica 1",
        "Recomendación práctica 2",
        "Recomendación práctica 3"
      ],
      "alertas": [
        "Alerta 1 (ej. nichos con muestra pequeña o caída de interacción)",
        "Alerta 2"
      ]
    }}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.3,
        ),
    )

    estrategia = json.loads(response.text)

    return {
        "mediana_vistas": mediana_canal,
        "interaccion_promedio": interaccion_promedio,
        "nicho_ganador": nicho_ganador,
        "resumen_nichos": resumen_nichos,
        "diagnostico": estrategia.get("diagnostico", "Sin diagnóstico disponible."),
        "recomendaciones": estrategia.get("recomendaciones", []),
        "alertas": estrategia.get("alertas", []),
    }
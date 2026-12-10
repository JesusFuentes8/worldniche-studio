from datetime import datetime
import uuid
from agents.collector import recolectar_videos_canal
from agents.classifier import clasificar_videos_por_nicho
from agents.strategist import generar_estrategia_canal


def ejecutar_analisis_completo(entrada_canal: str, max_videos: int = 30, on_step=None) -> dict:
    """
    Ejecuta el flujo multiagente completo:
    1. Recolector (YouTube Data API)
    2. Clasificador (Gemini)
    3. Estratega (Métricas + Gemini)
    """
    if on_step:
        on_step("1/3 Recolectando videos y métricas desde YouTube...")
    datos = recolectar_videos_canal(entrada_canal, max_videos=max_videos)
    canal_info = datos["canal_info"]
    videos = datos["videos"]

    if on_step:
        on_step(f"2/3 Clasificando {len(videos)} videos por nicho con Gemini...")
    videos = clasificar_videos_por_nicho(videos, canal_info["titulo"])

    if on_step:
        on_step("3/3 Calculando mediana, consistencia y generando reporte estratégico...")
    estrategia = generar_estrategia_canal(canal_info, videos)

    return {
        "id": str(uuid.uuid4())[:8],
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "canal": canal_info["titulo"],
        "handle": canal_info["handle"],
        "suscriptores": canal_info["suscriptores"],
        "muestra": len(videos),
        "mediana_vistas": estrategia["mediana_vistas"],
        "interaccion_promedio": estrategia["interaccion_promedio"],
        "nicho_ganador": estrategia["nicho_ganador"],
        "resumen_nichos": estrategia["resumen_nichos"],
        "diagnostico": estrategia["diagnostico"],
        "recomendaciones": estrategia["recomendaciones"],
        "alertas": estrategia["alertas"],
        "videos": videos,
    }
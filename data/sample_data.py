def get_sample_analysis(channel_url: str = "https://www.youtube.com/@WorldChucho", sample_size: int = 30) -> dict:
    videos = [
        {"video_id": "v01", "titulo": "Explorando el edificio abandonado de madrugada", "vistas": 5200, "likes": 340, "comentarios": 48, "nicho_ia": "Exploración Urbana", "confianza": "Alta"},
        {"video_id": "v02", "titulo": "Recorrido por pasillos antiguos sin luz", "vistas": 4850, "likes": 310, "comentarios": 39, "nicho_ia": "Exploración Urbana", "confianza": "Alta"},
        {"video_id": "v03", "titulo": "Vlog del fin de semana en la costa", "vistas": 6400, "likes": 450, "comentarios": 61, "nicho_ia": "Vlog", "confianza": "Alta"},
        {"video_id": "v04", "titulo": "Charla de huapango y café de olla", "vistas": 4100, "likes": 295, "comentarios": 44, "nicho_ia": "Podcast", "confianza": "Media"},
        {"video_id": "v05", "titulo": "Partida intensa y cierre inesperado", "vistas": 2900, "likes": 140, "comentarios": 19, "nicho_ia": "Gameplay", "confianza": "Alta"},
        {"video_id": "v06", "titulo": "Lo que nadie vio detrás de cámaras", "vistas": 3700, "likes": 210, "comentarios": 25, "nicho_ia": "Vlog", "confianza": "Baja"},
    ]
    return {
        "id": "run_sample_01",
        "fecha": "2026-12-07 03:50",
        "canal": channel_url or "https://www.youtube.com/@WorldChucho",
        "muestra": sample_size,
        "mediana_vistas": 4475,
        "interaccion_promedio": 6.8,
        "nicho_ganador": "Vlog",
        "videos": videos,
        "diagnostico": "Vlog lidera el alcance relativo del canal con 5,050 vistas de mediana frente a 4,475 del canal general, mientras que Podcast cuenta con muestra reducida (n=1) y requiere mayor volumen para confirmarse.",
        "recomendaciones": [
            "Priorizar piezas de Vlog con buena narrativa visual y publicar con regularidad.",
            "Reunir al menos 5 episodios de Podcast antes de tomar decisiones estratégicas sobre ese formato.",
            "Revisar miniaturas y retención inicial en videos con menor interacción relativa."
        ],
        "alertas": [
            "Muestra pequeña en 'Podcast' (1 video): resultado sujeto a validación adicional.",
            "Revisa videos con confianza 'Baja' o 'Media' en la pestaña Videos y clasificación."
        ],
    }
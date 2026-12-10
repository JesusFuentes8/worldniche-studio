import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any


STORE_PATH = Path(__file__).resolve().parent / "worldniche_store.json"


def _default_store() -> dict[str, Any]:
    return {
        "historial_analisis": [],
        "correcciones_manuales": {},
        "canales_cache": {},
    }


def load_store() -> dict[str, Any]:
    if not STORE_PATH.exists():
        data = _default_store()
        save_store(data)
        return data
    with STORE_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)
    for key, default_val in _default_store().items():
        data.setdefault(key, default_val)
    return data


def save_store(data: dict[str, Any]) -> None:
    STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with STORE_PATH.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def guardar_analisis(registro_resumen: dict[str, Any], canal_key: str, videos: list[dict[str, Any]]) -> None:
    store = load_store()
    # Guardamos el registro completo (incluyendo videos y resumen_nichos) para poder restaurarlo al instante
    registro_completo = {**registro_resumen, "videos": videos}
    store["historial_analisis"].insert(0, registro_completo)
    store["canales_cache"][canal_key] = {
        "ultima_actualizacion": registro_resumen.get("fecha", ""),
        "videos": videos,
    }
    save_store(store)


def guardar_correccion_nicho(video_id: str, nuevo_nicho: str) -> None:
    store = load_store()
    store["correcciones_manuales"][video_id] = nuevo_nicho
    save_store(store)


def reconstruir_analisis_desde_historial(item: dict[str, Any], store: dict[str, Any]) -> dict[str, Any]:
    """
    Reconstruye el diccionario completo compatible con st.session_state.current_analysis,
    tanto para análisis nuevos como para registros anteriores guardados en canales_cache.
    """
    canal = item.get("canal", "Canal")
    videos = item.get("videos")
    if not videos:
        cache_canal = store.get("canales_cache", {}).get(canal, {})
        videos = cache_canal.get("videos", [])

    # Aplicar correcciones manuales si existen
    correcciones = store.get("correcciones_manuales", {})
    videos_actualizados = []
    for v in videos:
        v_copy = dict(v)
        if v_copy.get("video_id") in correcciones:
            v_copy["nicho_ia"] = correcciones[v_copy["video_id"]]
        videos_actualizados.append(v_copy)

    vistas_totales = [v.get("vistas", 0) for v in videos_actualizados]
    mediana_canal = item.get("mediana_vistas") or (
        int(statistics.median(vistas_totales)) if vistas_totales else 0
    )

    interaccion_promedio = item.get("interaccion_promedio")
    if interaccion_promedio is None:
        interaccion_promedio = (
            round(sum(v.get("interaccion", 0.0) for v in videos_actualizados) / len(videos_actualizados), 2)
            if videos_actualizados
            else 0.0
        )

    resumen_nichos = item.get("resumen_nichos")
    if not resumen_nichos and videos_actualizados:
        grupos = defaultdict(list)
        for v in videos_actualizados:
            grupos[v.get("nicho_ia", "General")].append(v)

        resumen_nichos = []
        for nicho, lista in grupos.items():
            vistas_n = [x.get("vistas", 0) for x in lista]
            mediana_n = int(statistics.median(vistas_n))
            sobre_mediana = sum(1 for x in vistas_n if x >= mediana_canal)
            consistencia = round((sobre_mediana / len(lista)) * 100, 1)
            inter_n = round(sum(x.get("interaccion", 0.0) for x in lista) / len(lista), 2)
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

    return {
        "id": item.get("id", ""),
        "fecha": item.get("fecha", ""),
        "canal": canal,
        "handle": item.get("handle", canal if str(canal).startswith("@") else ""),
        "suscriptores": item.get("suscriptores", 0),
        "muestra": item.get("muestra", len(videos_actualizados)),
        "mediana_vistas": mediana_canal,
        "interaccion_promedio": interaccion_promedio,
        "nicho_ganador": item.get("nicho_ganador", resumen_nichos[0]["nicho"] if resumen_nichos else "Sin definir"),
        "resumen_nichos": resumen_nichos or [],
        "diagnostico": item.get("diagnostico", "Sin diagnóstico disponible."),
        "recomendaciones": item.get("recomendaciones", []),
        "alertas": item.get("alertas", []),
        "videos": videos_actualizados,
    }
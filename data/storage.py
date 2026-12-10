import json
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
    store["historial_analisis"].insert(0, registro_resumen)
    store["canales_cache"][canal_key] = {
        "ultima_actualizacion": registro_resumen.get("fecha", ""),
        "videos": videos,
    }
    save_store(store)


def guardar_correccion_nicho(video_id: str, nuevo_nicho: str) -> None:
    store = load_store()
    store["correcciones_manuales"][video_id] = nuevo_nicho
    save_store(store)
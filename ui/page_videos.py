import pandas as pd
import streamlit as st
from data.storage import guardar_correccion_nicho, load_store


NICHOS_DISPONIBLES = [
    "Exploración Urbana",
    "Vlog",
    "Gameplay",
    "Podcast",
    "Tutorial / Guía",
    "Charla / Opinión",
    "Otro",
]


def render_videos_clasificacion() -> None:
    st.markdown("### 🎬 Videos y clasificación")
    actual = st.session_state.get("current_analysis")
    if not actual:
        st.info("Aún no hay un análisis activo. Ve a **Inicio** y haz clic en **Iniciar análisis**.")
        return

    store = load_store()
    correcciones = store.get("correcciones_manuales", {})
    videos = actual.get("videos", [])

    filas = []
    for v in videos:
        vid_id = v.get("video_id", "")
        nicho_ia = v.get("nicho_ia", "Otro")
        nicho_actual = correcciones.get(vid_id, v.get("nicho_final", nicho_ia))
        v["nicho_final"] = nicho_actual
        filas.append(
            {
                "ID": vid_id,
                "Título": v.get("titulo", ""),
                "Vistas": int(v.get("vistas", 0)),
                "Likes": int(v.get("likes", 0)),
                "Comentarios": int(v.get("comentarios", 0)),
                "Nicho Gemini": nicho_ia,
                "Confianza": v.get("confianza", "Media"),
                "Nicho asignado": nicho_actual,
            }
        )

    df = pd.DataFrame(filas)

    st.caption("Puedes ajustar el **Nicho asignado** directamente en la tabla y luego guardar los cambios.")
    editado = st.data_editor(
        df,
        use_container_width=True,
        hide_index=True,
        disabled=["ID", "Título", "Vistas", "Likes", "Comentarios", "Nicho Gemini", "Confianza"],
        column_config={
            "Nicho asignado": st.column_config.SelectboxColumn(
                "Nicho asignado",
                options=NICHOS_DISPONIBLES,
                required=True,
            )
        },
    )

    if st.button("Guardar correcciones manuales", type="primary"):
        mapa_actualizado = {}
        for _, row in editado.iterrows():
            vid_id = row["ID"]
            nuevo_nicho = row["Nicho asignado"]
            guardar_correccion_nicho(vid_id, nuevo_nicho)
            mapa_actualizado[vid_id] = nuevo_nicho

        for v in actual["videos"]:
            if v.get("video_id") in mapa_actualizado:
                v["nicho_final"] = mapa_actualizado[v["video_id"]]

        st.success("Correcciones guardadas en el archivo JSON.")
        st.rerun()
from io import BytesIO
import pandas as pd
from openpyxl import Workbook
import streamlit as st
from data.storage import load_store
from ui.components import render_alert


def _generar_excel_bytes(actual: dict) -> bytes:
    wb = Workbook()
    ws_resumen = wb.active
    ws_resumen.title = "Resumen por Nicho"

    videos = actual.get("videos", [])
    df = pd.DataFrame(videos)
    if not df.empty:
        df["nicho_final"] = df.get("nicho_final", df["nicho_ia"])
        resumen = (
            df.groupby("nicho_final", as_index=False)
            .agg(
                videos=("video_id", "count"),
                mediana_vistas=("vistas", "median"),
                likes_totales=("likes", "sum"),
                comentarios_totales=("comentarios", "sum"),
            )
        )
        ws_resumen.append(list(resumen.columns))
        for r in resumen.itertuples(index=False):
            ws_resumen.append(list(r))

    ws_detalle = wb.create_sheet("Detalle de Videos")
    if not df.empty:
        cols = [c for c in ["video_id", "titulo", "vistas", "likes", "comentarios", "nicho_ia", "nicho_final", "confianza"] if c in df.columns]
        ws_detalle.append(cols)
        for r in df[cols].itertuples(index=False):
            ws_detalle.append(list(r))

    ws_diag = wb.create_sheet("Diagnostico Estrategico")
    ws_diag.append(["Sección", "Contenido"])
    ws_diag.append(["Diagnóstico", actual.get("diagnostico", "")])
    for idx, rec in enumerate(actual.get("recomendaciones", []), start=1):
        ws_diag.append([f"Recomendación {idx}", rec])
    for idx, al in enumerate(actual.get("alertas", []), start=1):
        ws_diag.append([f"Alerta {idx}", al])

    buffer = BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


def render_reportes() -> None:
    st.markdown("### 📑 Reportes")
    actual = st.session_state.get("current_analysis")

    if actual:
        st.markdown('<div class="wn-card-dark">', unsafe_allow_html=True)
        st.markdown("#### 🧠 Diagnóstico del agente estratega")
        st.write(actual.get("diagnostico", "Sin diagnóstico disponible."))
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("#### ⚠️ Alertas (muestras pequeñas o atípicos)")
        alertas = actual.get("alertas", [])
        if alertas:
            for alerta in alertas:
                render_alert(alerta)
        else:
            st.success("Sin alertas críticas en este análisis.")

        excel_bytes = _generar_excel_bytes(actual)
        st.download_button(
            label="📥 Descargar reporte_nichos.xlsx",
            data=excel_bytes,
            file_name="reporte_nichos.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
        )

        with st.expander("💡 Ver recomendaciones de contenido"):
            for rec in actual.get("recomendaciones", []):
                st.markdown(f"- {rec}")
    else:
        st.info("Ejecuta un análisis desde **Inicio** para generar y descargar un reporte actual.")

    st.markdown("### 📚 Historial de reportes anteriores")
    store = load_store()
    historial = store.get("historial_analisis", [])
    if not historial:
        st.caption("Todavía no hay reportes guardados en el historial.")
    else:
        for item in historial:
            st.markdown(
                f"""
                <div class="wn-card-dark" style="margin-bottom:10px;">
                    <b>{item.get("canal")}</b> · <span style="color:#86A896;">{item.get("fecha")}</span><br>
                    Muestra: <b>{item.get("muestra")}</b> videos · Nicho líder: <b style="color:#22C55E;">{item.get("nicho_ganador")}</b><br>
                    <span style="color:#DCFCE7;">{item.get("diagnostico", "")}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
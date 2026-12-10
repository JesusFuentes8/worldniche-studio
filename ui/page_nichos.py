import pandas as pd
import plotly.express as px
import streamlit as st
from ui.components import render_kpi_row


def _construir_resumen_nichos(videos: list[dict], mediana_canal: float) -> pd.DataFrame:
    df = pd.DataFrame(videos)
    if df.empty:
        return pd.DataFrame()

    df["nicho_final"] = df.get("nicho_final", df["nicho_ia"])
    df["interaccion_pct"] = ((df["likes"] + df["comentarios"]) / df["vistas"].replace(0, 1)) * 100

    filas = []
    for nicho, grupo in df.groupby("nicho_final"):
        mediana_nicho = float(grupo["vistas"].median())
        interaccion_med = float(grupo["interaccion_pct"].median())
        rendimiento_rel = round(mediana_nicho / mediana_canal, 2) if mediana_canal > 0 else 0.0
        filas.append(
            {
                "Nicho": nicho,
                "Videos (n)": int(len(grupo)),
                "Mediana de vistas": int(round(mediana_nicho)),
                "Interacción (%)": round(interaccion_med, 2),
                "Rendimiento relativo": rendimiento_rel,
                "Vistas totales": int(grupo["vistas"].sum()),
            }
        )

    resumen = pd.DataFrame(filas).sort_values(by="Rendimiento relativo", ascending=False)
    return resumen


def render_analisis_nichos() -> None:
    st.markdown("### 📊 Análisis de nichos")
    actual = st.session_state.get("current_analysis")
    if not actual:
        st.info("Aún no hay un análisis activo. Ve a **Inicio** y haz clic en **Iniciar análisis**.")
        return

    videos = actual.get("videos", [])
    mediana_canal = float(actual.get("mediana_vistas", 0) or 1)
    resumen = _construir_resumen_nichos(videos, mediana_canal)

    if resumen.empty:
        st.warning("No hay videos suficientes para calcular métricas por nicho.")
        return

    ganador = resumen.iloc[0]

    # Resultado principal primero (sin saturar de entrada)
    st.markdown(
        f"""
        <div class="wn-hero">
            <div style="color:#86EFAC;font-size:0.9rem;font-weight:600;">NICHO GANADOR ACTUAL</div>
            <h1 style="margin-top:4px;">🏆 {ganador["Nicho"]} <span class="green-highlight">({ganador["Rendimiento relativo"]}x vs. canal)</span></h1>
            <p style="color:#DCFCE7;margin:0;">
                Mediana de <b>{ganador["Mediana de vistas"]:,}</b> vistas · Interacción de <b>{ganador["Interacción (%)"]}%</b> · Muestra de <b>{ganador["Videos (n)"]}</b> videos.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_kpi_row(
        [
            ("Mediana del canal", f"{int(mediana_canal):,}", "Referencia base"),
            ("Mediana nicho líder", f"{int(ganador['Mediana de vistas']):,}", str(ganador["Nicho"])),
            ("Interacción líder", f"{ganador['Interacción (%)']}%", "(Likes + comentarios) / vistas"),
        ]
    )

    st.markdown("#### Comparación de vistas por temática")
    fig = px.bar(
        resumen,
        x="Nicho",
        y="Mediana de vistas",
        color="Rendimiento relativo",
        text="Mediana de vistas",
        color_continuous_scale=["#14532D", "#22C55E", "#86EFAC"],
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(14,34,25,0.6)",
        font_color="#F0FDF4",
        margin=dict(t=20, b=20, l=10, r=10),
    )
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("🔍 Ver métricas detalladas por nicho"):
        st.dataframe(resumen, use_container_width=True, hide_index=True)
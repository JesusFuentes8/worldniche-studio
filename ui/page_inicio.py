import re
import streamlit as st
from agents.orchestrator import ejecutar_analisis_completo
from data.storage import guardar_analisis, load_store, reconstruir_analisis_desde_historial
from ui.components import render_kpi_row
from ui.assets_loader import img_tag


def _es_canal_valido(texto: str) -> bool:
    texto = texto.strip()
    if not texto:
        return False

    patron_handle = r"^@[A-Za-z0-9._-]{3,30}$"
    patron_url = (
        r"^(https?://)?(www\.|m\.)?youtube\.com/"
        r"(@[A-Za-z0-9._-]{3,30}|channel/UC[A-Za-z0-9_-]{20,}|c/[A-Za-z0-9._-]+|user/[A-Za-z0-9._-]+)"
        r"(/.*)?$"
    )
    return bool(re.match(patron_handle, texto) or re.match(patron_url, texto, re.IGNORECASE))


def render_inicio() -> None:
    # Estilos para integrar las tarjetas del historial con el botón verde intenso dentro de la misma caja
    st.markdown(
        """
        <style>
        div[class*="st-key-hist_card_"] {
            background: rgba(13, 35, 24, 0.88) !important;
            border: 1px solid rgba(34, 197, 94, 0.25) !important;
            border-radius: 16px !important;
            padding: 14px 18px !important;
            margin-bottom: 10px !important;
        }
        div[class*="st-key-hist_card_active_"] {
            border: 1.5px solid #22C55E !important;
            box-shadow: 0 0 14px rgba(34, 197, 94, 0.16) !important;
        }
        div[class*="st-key-hist_card_"] button[kind="primary"] {
            background: linear-gradient(135deg, #16A34A 0%, #15803D 100%) !important;
            border: 1px solid #22C55E !important;
            color: #FFFFFF !important;
            font-weight: 700 !important;
            border-radius: 12px !important;
            box-shadow: 0 4px 12px rgba(22, 163, 74, 0.35) !important;
            transition: all 0.2s ease !important;
        }
        div[class*="st-key-hist_card_"] button[kind="primary"]:hover {
            background: linear-gradient(135deg, #22C55E 0%, #16A34A 100%) !important;
            box-shadow: 0 6px 16px rgba(34, 197, 94, 0.48) !important;
        }
        div[class*="st-key-hist_card_"] button:disabled {
            background: rgba(22, 163, 74, 0.20) !important;
            border: 1px solid rgba(34, 197, 94, 0.55) !important;
            color: #4ADE80 !important;
            font-weight: 700 !important;
            opacity: 1 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    hero_html = img_tag(
        "hero_banner.png",
        style="width:100%;height:auto;display:block;border-radius:18px;margin-bottom:18px;",
        alt="Bienvenido a WorldNiche Studio",
    )
    st.markdown(hero_html, unsafe_allow_html=True)

    col_main, col_side = st.columns([2.2, 1])

    with col_main:
        with st.container(border=True, key="card_analiza"):
            st.markdown(
                """
                <h4 style="margin:0 0 4px 0;color:#22C55E;">Analiza tu canal</h4>
                <p style="margin:0 0 12px 0;color:#86A896;font-size:0.9rem;">
                    Pega la URL o @handle de tu canal de YouTube y selecciona cuántos videos analizar.
                </p>
                """,
                unsafe_allow_html=True,
            )

            url_input = st.text_input(
                "URL o @handle del canal de YouTube",
                value=st.session_state.channel_url,
                placeholder="https://www.youtube.com/@TuCanal",
                label_visibility="collapsed",
            )

            col_slider, col_btn = st.columns([1.6, 1], vertical_alignment="bottom")

            with col_slider:
                default_n = st.session_state.sample_size
                if not (5 <= default_n <= 100):
                    default_n = 30
                selected_n = st.slider(
                    "Cantidad de videos recientes a analizar:",
                    min_value=5,
                    max_value=100,
                    value=int(default_n),
                    step=1,
                )

            with col_btn:
                iniciar = st.button(
                    "Iniciar análisis →",
                    type="primary",
                    use_container_width=True,
                )

            if iniciar:
                canal_limpio = url_input.strip()
                if not _es_canal_valido(canal_limpio):
                    st.error(
                        "Debes ingresar una URL de canal de YouTube o un @handle válido "
                        "(ejemplo: https://www.youtube.com/@TuCanal o @TuCanal)."
                    )
                else:
                    st.session_state.channel_url = canal_limpio
                    st.session_state.sample_size = int(selected_n)

                    try:
                        with st.status("Ejecutando análisis multiagente...", expanded=True) as status:
                            resultado = ejecutar_analisis_completo(
                                st.session_state.channel_url,
                                max_videos=st.session_state.sample_size,
                                on_step=lambda msg: status.write(msg),
                            )
                            st.session_state.current_analysis = resultado
                            canal_key = resultado["canal"]
                            guardar_analisis(
                                {
                                    "id": resultado["id"],
                                    "fecha": resultado["fecha"],
                                    "canal": resultado["canal"],
                                    "handle": resultado.get("handle", ""),
                                    "suscriptores": resultado.get("suscriptores", 0),
                                    "muestra": resultado["muestra"],
                                    "mediana_vistas": resultado["mediana_vistas"],
                                    "interaccion_promedio": resultado["interaccion_promedio"],
                                    "nicho_ganador": resultado["nicho_ganador"],
                                    "resumen_nichos": resultado["resumen_nichos"],
                                    "diagnostico": resultado["diagnostico"],
                                    "recomendaciones": resultado["recomendaciones"],
                                    "alertas": resultado["alertas"],
                                },
                                canal_key,
                                resultado["videos"],
                            )
                            status.update(
                                label="¡Análisis completado y guardado en JSON!",
                                state="complete",
                                expanded=False,
                            )
                    except Exception as e:
                        st.error(f"No se pudo completar el análisis: {e}")

    with col_side:
        robot_html = img_tag(
            "robot.png",
            style="width:125px;height:auto;display:block;object-fit:contain;margin-bottom:-18px;margin-right:-10px;",
            alt="Asistente IA",
        )
        st.markdown(
            f"""
            <div class="wn-card-dark" style="position:relative;overflow:hidden;padding-bottom:18px;">
                <h4 style="margin:0 0 14px 0;color:#22C55E;display:flex;align-items:center;gap:8px;">
                    <span>✦</span> ¿Cómo funciona?
                </h4>
                <div style="display:flex;align-items:flex-end;justify-content:space-between;gap:8px;">
                    <div style="display:flex;flex-direction:column;gap:14px;position:relative;z-index:2;flex:1;">
                        <div style="display:flex;align-items:flex-start;gap:10px;">
                            <span style="min-width:24px;height:24px;border-radius:50%;background:#16A34A;color:#FFFFFF;font-weight:700;font-size:0.82rem;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 3px rgba(34,197,94,0.18);">1</span>
                            <span style="font-size:0.88rem;line-height:1.35;color:#E2F8EA;">Recolectamos tus últimos videos del canal.</span>
                        </div>
                        <div style="display:flex;align-items:flex-start;gap:10px;">
                            <span style="min-width:24px;height:24px;border-radius:50%;background:#16A34A;color:#FFFFFF;font-weight:700;font-size:0.82rem;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 3px rgba(34,197,94,0.18);">2</span>
                            <span style="font-size:0.88rem;line-height:1.35;color:#E2F8EA;">Clasificamos cada video por nicho con Gemini.</span>
                        </div>
                        <div style="display:flex;align-items:flex-start;gap:10px;">
                            <span style="min-width:24px;height:24px;border-radius:50%;background:#16A34A;color:#FFFFFF;font-weight:700;font-size:0.82rem;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 3px rgba(34,197,94,0.18);">3</span>
                            <span style="font-size:0.88rem;line-height:1.35;color:#E2F8EA;">Comparamos rendimiento y generamos tu reporte.</span>
                        </div>
                    </div>
                    <div style="flex-shrink:0;z-index:1;">
                        {robot_html}
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    actual = st.session_state.current_analysis
    mediana = f"{actual['mediana_vistas']:,}" if actual else "0"
    nichos_cnt = str(len({v["nicho_ia"] for v in actual["videos"]})) if actual else "0"
    interaccion = f"{actual['interaccion_promedio']}%" if actual else "0%"

    st.markdown("### Resumen rápido")
    render_kpi_row(
        [
            ("Mediana del canal", mediana, "Vistas por video"),
            ("Nichos detectados", nichos_cnt, "Temáticas activas"),
            ("Interacción promedio", interaccion, "(Likes + comentarios) / vistas"),
        ]
    )

    store = load_store()
    historial = store.get("historial_analisis", [])
    st.markdown("### Resumen de análisis anteriores")
    if not historial:
        st.info("Aún no hay análisis guardados en JSON. Ejecuta uno arriba para comenzar.")
    else:
        id_activo = actual.get("id") if actual else None
        for idx, item in enumerate(historial[:3]):
            es_activo = bool(id_activo and item.get("id") == id_activo)
            etiqueta_activa = (
                ' · <span style="color:#22C55E;font-weight:600;">● Cargado actualmente</span>'
                if es_activo
                else ""
            )
            card_key = f"hist_card_active_{idx}" if es_activo else f"hist_card_{idx}"

            with st.container(border=True, key=card_key):
                col_info, col_btn = st.columns([4.2, 1.3], vertical_alignment="center")
                with col_info:
                    st.markdown(
                        f"""
                        <div style="line-height:1.55;">
                            <b style="color:#F0FDF4;">{item.get("canal")}</b> · <span style="color:#86A896;">{item.get("fecha")}</span>{etiqueta_activa}<br>
                            <span style="color:#D1FAE5;">Muestra: <b>{item.get("muestra")}</b> videos · Nicho líder: <b style="color:#22C55E;">{item.get("nicho_ganador")}</b> · Mediana: <b>{item.get("mediana_vistas", 0):,}</b></span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                with col_btn:
                    btn_label = "✓ Activo" if es_activo else "Cargar datos →"
                    if st.button(
                        btn_label,
                        key=f"cargar_hist_{idx}_{item.get('id', idx)}",
                        type="primary",
                        use_container_width=True,
                        disabled=es_activo,
                    ):
                        analisis_restaurado = reconstruir_analisis_desde_historial(item, store)
                        st.session_state.current_analysis = analisis_restaurado
                        if analisis_restaurado.get("handle"):
                            st.session_state.channel_url = analisis_restaurado["handle"]
                        if analisis_restaurado.get("muestra"):
                            st.session_state.sample_size = int(analisis_restaurado["muestra"])
                        st.rerun()
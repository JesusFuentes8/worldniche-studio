import streamlit as st


def render_kpi_row(items: list[tuple[str, str, str]]) -> None:
    cols = st.columns(len(items))
    for col, (label, value, sub) in zip(cols, items):
        with col:
            st.markdown(
                f"""
                <div class="wn-card-dark">
                    <div style="color:#86A896;font-size:0.85rem;">{label}</div>
                    <div class="wn-kpi-value">{value}</div>
                    <div style="color:#D1FAE5;font-size:0.8rem;">{sub}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_alert(message: str) -> None:
    st.markdown(f'<div class="wn-alert">⚠️ {message}</div>', unsafe_allow_html=True)
"""Web para probar el clasificador (Streamlit).

Uso:
    python -m streamlit run app.py
"""
import pandas as pd
import streamlit as st

from datetime import datetime

import historial
from clasificador import cargar_modelo, clasificar, explicar, prioridad

st.set_page_config(page_title="Clasificador de tickets", page_icon="🎫")
st.title("Clasificador de tickets de soporte")
st.write("Escribe el problema y el modelo propone la categoría y la prioridad.")
st.caption("Modelo entrenado con tickets simulados.")


@st.cache_resource
def modelos():
    return cargar_modelo()


if "mis_tickets" not in st.session_state:
    st.session_state["mis_tickets"] = []  # historial solo de esta visita (cada visitante ve los suyos)

texto = st.text_area("Describe el problema", placeholder="Ej: No puedo imprimir desde mi laptop")
if st.button("Clasificar") and texto.strip():
    categoria, confianza = clasificar(modelos(), texto)
    nivel, _ = prioridad(modelos(), texto)
    historial.guardar(texto, categoria, confianza, nivel)
    st.session_state["mis_tickets"].insert(0, (datetime.now().strftime("%H:%M:%S"), texto, categoria, nivel, confianza))
    st.success(f"Categoría: {categoria}")
    st.info(f"Prioridad sugerida: {nivel}")
    st.progress(confianza, text=f"Confianza en la categoría: {confianza:.0%}")
    if confianza < 0.5:
        st.warning("Confianza baja: conviene que una persona revise este ticket.")
    with st.expander("¿Por qué esta respuesta?"):
        for titulo, objetivo in (("Palabras que más pesaron en la categoría", "categoria"),
                                 ("Palabras que más pesaron en la prioridad", "prioridad")):
            palabras = explicar(modelos(), texto, objetivo)
            st.markdown(f"**{titulo}**")
            if palabras:
                st.bar_chart(pd.DataFrame(palabras, columns=["Palabra", "Peso"]).set_index("Palabra"))
            else:
                st.caption("El modelo no reconoció palabras que haya visto al entrenar.")

st.subheader("Tickets clasificados en esta sesión")
filas = st.session_state["mis_tickets"]
if filas:
    st.dataframe(pd.DataFrame(filas, columns=["Hora", "Ticket", "Categoría", "Prioridad", "Confianza"]),
                 hide_index=True, width="stretch")
else:
    st.caption("Todavía no clasificaste ningún ticket en esta sesión.")
st.caption("Cada clasificación también se guarda en historial.db en el servidor; esta tabla muestra solo la tuya.")

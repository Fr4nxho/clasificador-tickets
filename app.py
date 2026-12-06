"""Web para probar el clasificador (Streamlit).

Uso:
    python -m streamlit run app.py
"""
import pandas as pd
import streamlit as st

import historial
from clasificador import cargar_modelo, clasificar, prioridad

st.set_page_config(page_title="Clasificador de tickets", page_icon="🎫")
st.title("Clasificador de tickets de soporte")
st.write("Escribe el problema y el modelo propone la categoría y la prioridad.")
st.caption("Modelo entrenado con tickets simulados.")


@st.cache_resource
def modelos():
    return cargar_modelo()


texto = st.text_area("Describe el problema", placeholder="Ej: No puedo imprimir desde mi laptop")
if st.button("Clasificar") and texto.strip():
    categoria, confianza = clasificar(modelos(), texto)
    nivel, _ = prioridad(modelos(), texto)
    historial.guardar(texto, categoria, confianza, nivel)
    st.success(f"Categoría: {categoria}")
    st.info(f"Prioridad sugerida: {nivel}")
    st.progress(confianza, text=f"Confianza en la categoría: {confianza:.0%}")
    if confianza < 0.5:
        st.warning("Confianza baja: conviene que una persona revise este ticket.")

st.subheader("Últimos tickets clasificados")
filas = historial.listar()
if filas:
    st.dataframe(pd.DataFrame(filas, columns=["Fecha", "Ticket", "Categoría", "Prioridad", "Confianza"]),
                 hide_index=True, width="stretch")
else:
    st.caption("Todavía no hay tickets en el historial.")

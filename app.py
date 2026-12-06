"""Web para probar el clasificador (Streamlit).

Uso:
    python -m streamlit run app.py
"""
import pandas as pd
import streamlit as st

import historial
from clasificador import cargar_modelo, clasificar

st.set_page_config(page_title="Clasificador de tickets", page_icon="🎫")
st.title("Clasificador de tickets de soporte")
st.write("Escribe el problema y el modelo te dice a qué categoría pertenece.")


@st.cache_resource
def modelo():
    return cargar_modelo()


texto = st.text_area("Describe el problema", placeholder="Ej: No puedo imprimir desde mi laptop")
if st.button("Clasificar") and texto.strip():
    categoria, confianza = clasificar(modelo(), texto)
    historial.guardar(texto, categoria, confianza)
    st.success(f"Categoría: {categoria}")
    st.progress(confianza, text=f"Confianza: {confianza:.0%}")
    if confianza < 0.5:
        st.warning("Confianza baja: conviene que una persona revise este ticket.")

st.subheader("Últimos tickets clasificados")
filas = historial.listar()
if filas:
    st.dataframe(pd.DataFrame(filas, columns=["Fecha", "Ticket", "Categoría", "Confianza"]),
                 hide_index=True, use_container_width=True)
else:
    st.caption("Todavía no hay tickets en el historial.")

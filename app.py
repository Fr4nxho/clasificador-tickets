"""Pequeña web para probar el clasificador (opcional).

Uso:
    streamlit run app.py
"""
import joblib
import streamlit as st

st.title("Clasificador de tickets de soporte")
st.write("Escribe el problema y el modelo te dice a qué categoría pertenece.")

try:
    modelo = joblib.load("modelo.joblib")
except FileNotFoundError:
    st.error("Falta el modelo. Ejecuta primero: python entrenar.py")
    st.stop()

texto = st.text_area("Describe el problema", placeholder="Ej: No puedo imprimir desde mi laptop")
if st.button("Clasificar") and texto.strip():
    categoria = modelo.predict([texto])[0]
    confianza = modelo.predict_proba([texto]).max()
    st.success(f"Categoría: {categoria}")
    st.caption(f"Confianza: {confianza:.0%}")

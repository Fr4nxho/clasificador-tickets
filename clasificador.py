"""Función única para clasificar un ticket (la usan la terminal y la web)."""
import joblib

from comun import RUTA_MODELO


def cargar_modelo(ruta=RUTA_MODELO):
    try:
        return joblib.load(ruta)
    except FileNotFoundError:
        raise SystemExit("No existe modelo.joblib. Primero ejecuta: python entrenar.py")


def clasificar(modelo, texto):
    """Devuelve (categoria, confianza) para un texto."""
    probabilidades = modelo.predict_proba([texto])[0]
    mejor = probabilidades.argmax()
    return modelo.classes_[mejor], float(probabilidades[mejor])

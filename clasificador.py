"""Funciones para clasificar un ticket (las usan la terminal y la web)."""
import joblib

from comun import RUTA_MODELO, cargar_datos, entrenar_modelos


def cargar_modelo(ruta=RUTA_MODELO):
    """Carga los modelos guardados. Si no existen (o son de una versión vieja), los entrena.

    Entrenar tarda segundos, así la web funciona también en un servidor nuevo donde
    modelo.joblib no existe (no se sube a GitHub).
    """
    try:
        modelos = joblib.load(ruta)
        if isinstance(modelos, dict) and {"categoria", "prioridad"} <= set(modelos):
            return modelos
    except FileNotFoundError:
        pass
    modelos = entrenar_modelos(cargar_datos())
    joblib.dump(modelos, ruta)
    return modelos


def _mejor(modelo, texto):
    probabilidades = modelo.predict_proba([texto])[0]
    i = probabilidades.argmax()
    return modelo.classes_[i], float(probabilidades[i])


def clasificar(modelos, texto):
    """Devuelve (categoria, confianza)."""
    return _mejor(modelos["categoria"], texto)


def prioridad(modelos, texto):
    """Devuelve (prioridad, confianza)."""
    return _mejor(modelos["prioridad"], texto)

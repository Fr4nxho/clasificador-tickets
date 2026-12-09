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


def explicar(modelos, texto, objetivo="categoria", n=5):
    """Palabras del texto que más empujaron al modelo hacia la respuesta que dio.

    Cómo se calcula: la regresión logística le da a cada palabra un "peso" por clase
    (coeficiente). Aquí se multiplica ese peso por la importancia de la palabra en este
    texto (TF-IDF) y se muestran las que más sumaron a favor de la clase elegida.
    Devuelve [(palabra, peso)] con pesos entre 0 y 1 (su parte del total a favor).
    Si el texto no tiene ninguna palabra conocida por el modelo, devuelve [].
    """
    modelo = modelos[objetivo]
    vectorizador, regresion = modelo.steps[0][1], modelo.steps[-1][1]
    vector = vectorizador.transform([texto])
    if vector.nnz == 0:
        return []
    clase = int(regresion.predict_proba(vector)[0].argmax())
    aportes = vector.data * regresion.coef_[clase][vector.indices]
    palabras = vectorizador.get_feature_names_out()[vector.indices]
    a_favor = [(p, float(a)) for p, a in zip(palabras, aportes) if a > 0]
    total = sum(a for _, a in a_favor)
    if total == 0:
        return []
    a_favor.sort(key=lambda par: par[1], reverse=True)
    return [(p, round(a / total, 3)) for p, a in a_favor[:n]]

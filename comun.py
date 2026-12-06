"""Piezas compartidas por todos los scripts: rutas, carga de datos y modelos."""
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

RUTA_DATOS = "datos/tickets.csv"
RUTA_MODELO = "modelo.joblib"
RUTA_METRICAS = "docs/metricas.json"
RUTA_HISTORIAL = "historial.db"
CATEGORIAS = ["Acceso / Contraseña", "Hardware", "Impresora", "Red / Internet", "Software"]
PRIORIDADES = ["Alta", "Media", "Baja"]


def cargar_datos(ruta=RUTA_DATOS):
    """Lee el CSV de tickets (texto, categoria, prioridad, grupo, ...)."""
    return pd.read_csv(ruta)


def crear_modelo(balanceado=False):
    """TF-IDF (texto -> números) + regresión logística (números -> etiqueta)."""
    return make_pipeline(
        TfidfVectorizer(lowercase=True, strip_accents="unicode", ngram_range=(1, 2), sublinear_tf=True),
        LogisticRegression(max_iter=2000, C=10, class_weight="balanced" if balanceado else None),
    )


def entrenar_modelos(datos):
    """Entrena un modelo para la categoría y otro para la prioridad con todos los datos."""
    return {
        "categoria": crear_modelo().fit(datos["texto"], datos["categoria"]),
        "prioridad": crear_modelo(balanceado=True).fit(datos["texto"], datos["prioridad"]),
    }

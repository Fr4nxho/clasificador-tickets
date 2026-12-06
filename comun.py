"""Piezas compartidas por todos los scripts: rutas, carga de datos y modelo."""
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

RUTA_DATOS = "datos/tickets.csv"
RUTA_MODELO = "modelo.joblib"
RUTA_METRICAS = "docs/metricas.json"
RUTA_HISTORIAL = "historial.db"
CATEGORIAS = ["Acceso / Contraseña", "Hardware", "Impresora", "Red / Internet", "Software"]


def cargar_datos(ruta=RUTA_DATOS):
    """Lee el CSV con las columnas texto, categoria y grupo."""
    return pd.read_csv(ruta)


def crear_modelo():
    """Modelo base: TF-IDF (texto -> números) + regresión logística (números -> categoría)."""
    return make_pipeline(
        TfidfVectorizer(lowercase=True, strip_accents="unicode", ngram_range=(1, 2), sublinear_tf=True),
        LogisticRegression(max_iter=2000, C=10),
    )

"""Entrena el clasificador de tickets de soporte.

Idea: convertimos cada texto en números (TF-IDF) y un modelo simple
(regresión logística) aprende qué palabras suelen aparecer en cada categoría.
Corre en segundos y solo usa CPU.
"""
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

RUTA_DATOS = "datos/tickets.csv"
RUTA_MODELO = "modelo.joblib"

# 1. Leer los tickets de ejemplo (texto + categoría)
datos = pd.read_csv(RUTA_DATOS)

# 2. Separar: 80% para aprender y 20% para comprobar si aprendió bien
textos_train, textos_test, cat_train, cat_test = train_test_split(
    datos["texto"], datos["categoria"],
    test_size=0.2, random_state=42, stratify=datos["categoria"],
)

# 3. Armar el modelo: texto -> números -> categoría
modelo = make_pipeline(
    TfidfVectorizer(lowercase=True, ngram_range=(1, 2)),
    LogisticRegression(max_iter=1000),
)
modelo.fit(textos_train, cat_train)

# 4. Medir qué tan bien lo hace con tickets que nunca vio
prediccion = modelo.predict(textos_test)
print(f"Precisión: {accuracy_score(cat_test, prediccion):.0%}\n")
print(classification_report(cat_test, prediccion, zero_division=0))

# 5. Guardar el modelo para usarlo después sin volver a entrenar
joblib.dump(modelo, RUTA_MODELO)
print(f"Modelo guardado en {RUTA_MODELO}")

"""Compara varios modelos con la misma evaluación honesta (validación cruzada agrupada)."""
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold, cross_val_score
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

from comun import cargar_datos


def con_tfidf(clasificador):
    return make_pipeline(TfidfVectorizer(strip_accents="unicode", ngram_range=(1, 2), sublinear_tf=True), clasificador)


MODELOS = {
    "Regresión logística": con_tfidf(LogisticRegression(max_iter=2000, C=10)),
    "Naive Bayes": con_tfidf(MultinomialNB(alpha=0.3)),
    "SVM lineal": con_tfidf(LinearSVC(C=1.0)),
}

datos = cargar_datos()
validacion = GroupKFold(n_splits=5)
filas = []
for nombre, modelo in MODELOS.items():
    puntajes = cross_val_score(modelo, datos["texto"], datos["categoria"], groups=datos["grupo"], cv=validacion)
    filas.append({"Modelo": nombre, "Precisión media": f"{puntajes.mean():.1%}", "Desviación": f"{puntajes.std():.1%}"})

tabla = pd.DataFrame(filas)
print(tabla.to_string(index=False))
tabla.to_csv("docs/comparacion_modelos.csv", index=False)
print("\nGuardado en docs/comparacion_modelos.csv")

"""Entrena y evalúa los dos modelos: categoría y prioridad.

Evaluación honesta: validación cruzada AGRUPADA. Todas las variaciones de una misma
frase base van juntas al mismo lado (entrenamiento o prueba), así el modelo se prueba con
frases que NUNCA vio. Sin esto habría "fuga de datos" y la nota saldría inflada.
"""
import json

import joblib
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import GroupKFold, cross_val_predict

from comun import RUTA_METRICAS, RUTA_MODELO, cargar_datos, crear_modelo, entrenar_modelos

datos = cargar_datos()
X, grupos = datos["texto"], datos["grupo"]
validacion = GroupKFold(n_splits=5)

metricas = {"n_tickets": int(len(datos)), "n_frases_base": int(grupos.nunique())}
for objetivo, balanceado in (("categoria", False), ("prioridad", True)):
    y = datos[objetivo]
    prediccion = cross_val_predict(crear_modelo(balanceado), X, y, groups=grupos, cv=validacion)
    precision = accuracy_score(y, prediccion)
    print(f"=== {objetivo.upper()}: precisión {precision:.1%} (validación cruzada agrupada) ===\n")
    print(classification_report(y, prediccion, zero_division=0))
    reporte = classification_report(y, prediccion, zero_division=0, output_dict=True)
    metricas[objetivo] = {"precision": round(float(precision), 4),
                          "f1_por_clase": {k: round(v["f1-score"], 3) for k, v in reporte.items() if k in set(y)}}

joblib.dump(entrenar_modelos(datos), RUTA_MODELO)
print(f"Modelos guardados en {RUTA_MODELO}")

with open(RUTA_METRICAS, "w", encoding="utf-8") as f:
    json.dump(metricas, f, ensure_ascii=False, indent=2)

"""Entrena y evalúa el clasificador de tickets.

Evaluación honesta: usamos validación cruzada AGRUPADA. Todas las variaciones de
una misma frase base van juntas al mismo lado (entrenamiento o prueba). Así el
modelo se prueba con frases que NUNCA vio, no con copias casi iguales de las
que ya aprendió (a eso se le llama "fuga de datos" y infla el resultado).
"""
import json

import joblib
import numpy as np
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import GroupKFold, cross_val_predict

from comun import RUTA_METRICAS, RUTA_MODELO, cargar_datos, crear_modelo

datos = cargar_datos()
X, y, grupos = datos["texto"], datos["categoria"], datos["grupo"]

# 1. Evaluar: 5 pruebas, cada una con frases base que el modelo no vio
validacion = GroupKFold(n_splits=5)
prediccion = cross_val_predict(crear_modelo(), X, y, groups=grupos, cv=validacion)
precision = accuracy_score(y, prediccion)
print(f"Precisión (validación cruzada agrupada): {precision:.1%}\n")
print(classification_report(y, prediccion, zero_division=0))

# 2. Entrenar el modelo final con todos los datos y guardarlo
modelo = crear_modelo().fit(X, y)
joblib.dump(modelo, RUTA_MODELO)
print(f"Modelo guardado en {RUTA_MODELO}")

# 3. Guardar las métricas para el README y las pruebas
reporte = classification_report(y, prediccion, zero_division=0, output_dict=True)
with open(RUTA_METRICAS, "w", encoding="utf-8") as f:
    json.dump({"precision": round(float(precision), 4), "n_tickets": int(len(datos)),
               "n_frases_base": int(grupos.nunique()),
               "por_categoria": {k: round(v["f1-score"], 3) for k, v in reporte.items()
                                 if k in set(y)}}, f, ensure_ascii=False, indent=2)

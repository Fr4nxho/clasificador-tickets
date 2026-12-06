"""Genera docs/matriz_confusion.png: en qué categorías se confunde el modelo."""
import matplotlib

matplotlib.use("Agg")  # dibuja a un archivo, sin abrir ventanas
import matplotlib.pyplot as plt
from sklearn.metrics import ConfusionMatrixDisplay
from sklearn.model_selection import GroupKFold, cross_val_predict

from comun import CATEGORIAS, cargar_datos, crear_modelo

datos = cargar_datos()
prediccion = cross_val_predict(crear_modelo(), datos["texto"], datos["categoria"],
                               groups=datos["grupo"], cv=GroupKFold(n_splits=5))

fig, ax = plt.subplots(figsize=(7.5, 6.5))
ConfusionMatrixDisplay.from_predictions(datos["categoria"], prediccion, labels=CATEGORIAS,
                                        xticks_rotation=30, cmap="Blues", ax=ax, colorbar=False)
ax.set_title("Matriz de confusión (validación cruzada agrupada)")
ax.set_xlabel("Categoría predicha")
ax.set_ylabel("Categoría real")
fig.tight_layout()
fig.savefig("docs/matriz_confusion.png", dpi=150)
print("Guardado en docs/matriz_confusion.png")

"""Clasifica un ticket desde la terminal y lo guarda en el historial.

Uso:
    python clasificar.py "La impresora no imprime"
"""
import sys

import historial
from clasificador import cargar_modelo, clasificar, prioridad

if len(sys.argv) < 2:
    sys.exit('Uso: python clasificar.py "texto del ticket"')

texto = " ".join(sys.argv[1:])
modelos = cargar_modelo()
categoria, confianza = clasificar(modelos, texto)
nivel, _ = prioridad(modelos, texto)
historial.guardar(texto, categoria, confianza, nivel)
print(f"Categoría: {categoria} (confianza {confianza:.0%}) | Prioridad: {nivel}")

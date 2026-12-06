"""Clasifica un ticket desde la terminal.

Uso:
    python clasificar.py "La impresora no imprime"
"""
import sys

import joblib

if len(sys.argv) < 2:
    sys.exit('Uso: python clasificar.py "texto del ticket"')

try:
    modelo = joblib.load("modelo.joblib")
except FileNotFoundError:
    sys.exit("No existe modelo.joblib. Primero ejecuta: python entrenar.py")

texto = " ".join(sys.argv[1:])
categoria = modelo.predict([texto])[0]
confianza = modelo.predict_proba([texto]).max()
print(f"Categoría: {categoria} (confianza {confianza:.0%})")

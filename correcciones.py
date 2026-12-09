"""Correcciones que hacen las personas cuando el modelo se equivoca (SQLite).

Idea: el modelo NO se reentrena solo desde internet (cualquiera podría "envenenarlo" con
respuestas falsas). Las correcciones se guardan aquí, una persona las revisa y recién
entonces se usan para reentrenar (ver reentrenar.py).
"""
import os
import sqlite3
from datetime import datetime

from comun import CATEGORIAS, PRIORIDADES

LIMITE_TOTAL = 5000  # tope de correcciones guardadas, para que nadie llene el disco del servidor


def ruta_base():
    """Archivo de la base. Se puede cambiar con la variable de entorno CORRECCIONES_DB."""
    return os.environ.get("CORRECCIONES_DB", "correcciones.db")


def _conectar(ruta=None):
    con = sqlite3.connect(ruta or ruta_base())
    con.execute("""CREATE TABLE IF NOT EXISTS correcciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT NOT NULL,
        texto TEXT NOT NULL,
        categoria TEXT NOT NULL,
        prioridad TEXT NOT NULL)""")
    return con


def guardar(texto, categoria, prioridad, ruta=None):
    """Guarda una corrección. Devuelve True si es nueva y False si ya estaba igual.

    Lanza ValueError si los datos no son válidos o si se alcanzó el límite.
    """
    texto = (texto or "").strip()
    if len(texto) < 3 or len(texto) > 1000:
        raise ValueError("El texto debe tener entre 3 y 1000 caracteres")
    if categoria not in CATEGORIAS:
        raise ValueError(f"Categoría desconocida: {categoria!r}")
    if prioridad not in PRIORIDADES:
        raise ValueError(f"Prioridad desconocida: {prioridad!r}")
    with _conectar(ruta) as con:
        existe = con.execute("SELECT 1 FROM correcciones WHERE texto = ? AND categoria = ? AND prioridad = ?",
                             (texto, categoria, prioridad)).fetchone()
        if existe:
            return False
        if con.execute("SELECT COUNT(*) FROM correcciones").fetchone()[0] >= LIMITE_TOTAL:
            raise ValueError("Se alcanzó el máximo de correcciones guardadas")
        con.execute("INSERT INTO correcciones (fecha, texto, categoria, prioridad) VALUES (?, ?, ?, ?)",
                    (datetime.now().isoformat(timespec="seconds"), texto, categoria, prioridad))
    return True


def listar(ruta=None):
    """Todas las correcciones, de la más antigua a la más nueva, como lista de diccionarios."""
    with _conectar(ruta) as con:
        filas = con.execute("SELECT fecha, texto, categoria, prioridad FROM correcciones ORDER BY id").fetchall()
    return [{"fecha": f, "texto": t, "categoria": c, "prioridad": p} for f, t, c, p in filas]


def contar(ruta=None):
    with _conectar(ruta) as con:
        return con.execute("SELECT COUNT(*) FROM correcciones").fetchone()[0]

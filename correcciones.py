"""Correcciones que hacen las personas cuando el modelo se equivoca.

Dónde se guardan:
- Si existe la variable de entorno DATABASE_URL (en Render, apuntando a Neon/Postgres), se usa esa
  base externa: las correcciones sobreviven aunque el servidor se reinicie o duerma.
- Si no existe, se usa un archivo SQLite local (correcciones.db), como siempre.
- Si se pasa `ruta` o existe CORRECCIONES_DB, siempre se usa SQLite (así las pruebas no tocan la nube).

Idea: el modelo NO se reentrena solo desde internet (cualquiera podría "envenenarlo" con
respuestas falsas). Las correcciones se guardan aquí, una persona las revisa y recién
entonces se usan para reentrenar (ver reentrenar.py).
"""
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime

from comun import CATEGORIAS, PRIORIDADES

LIMITE_TOTAL = 5000  # tope de correcciones guardadas, para que nadie llene el disco del servidor


def ruta_base():
    """Archivo de la base. Se puede cambiar con la variable de entorno CORRECCIONES_DB."""
    return os.environ.get("CORRECCIONES_DB", "correcciones.db")


def _url_postgres(ruta=None):
    """Dirección de la base externa, o None si hay que usar SQLite."""
    if ruta or os.environ.get("CORRECCIONES_DB"):
        return None
    return os.environ.get("DATABASE_URL") or None


_CREAR_SQLITE = """CREATE TABLE IF NOT EXISTS correcciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha TEXT NOT NULL,
    texto TEXT NOT NULL,
    categoria TEXT NOT NULL,
    prioridad TEXT NOT NULL)"""

_CREAR_POSTGRES = """CREATE TABLE IF NOT EXISTS correcciones (
    id BIGSERIAL PRIMARY KEY,
    fecha TEXT NOT NULL,
    texto TEXT NOT NULL,
    categoria TEXT NOT NULL,
    prioridad TEXT NOT NULL)"""


@contextmanager
def _sesion(ruta=None):
    """Abre la base (Postgres o SQLite), crea la tabla si falta y entrega (conexión, marcador).

    El marcador es el símbolo que cada base usa para los datos en las consultas: ? en SQLite, %s en Postgres.
    Al salir sin errores se guardan los cambios; si hay un error se descartan.
    """
    url = _url_postgres(ruta)
    if url:
        import psycopg  # solo hace falta cuando se usa la base externa

        with psycopg.connect(url, connect_timeout=10) as con:
            con.execute(_CREAR_POSTGRES)
            yield con, "%s"
    else:
        con = sqlite3.connect(ruta or ruta_base())
        try:
            con.execute(_CREAR_SQLITE)
            with con:
                yield con, "?"
        finally:
            con.close()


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
    with _sesion(ruta) as (con, ph):
        existe = con.execute(f"SELECT 1 FROM correcciones WHERE texto = {ph} AND categoria = {ph} AND prioridad = {ph}",
                             (texto, categoria, prioridad)).fetchone()
        if existe:
            return False
        if con.execute("SELECT COUNT(*) FROM correcciones").fetchone()[0] >= LIMITE_TOTAL:
            raise ValueError("Se alcanzó el máximo de correcciones guardadas")
        con.execute(f"INSERT INTO correcciones (fecha, texto, categoria, prioridad) VALUES ({ph}, {ph}, {ph}, {ph})",
                    (datetime.now().isoformat(timespec="seconds"), texto, categoria, prioridad))
    return True


def listar(ruta=None):
    """Todas las correcciones, de la más antigua a la más nueva, como lista de diccionarios."""
    with _sesion(ruta) as (con, _):
        filas = con.execute("SELECT fecha, texto, categoria, prioridad FROM correcciones ORDER BY id").fetchall()
    return [{"fecha": f, "texto": t, "categoria": c, "prioridad": p} for f, t, c, p in filas]


def contar(ruta=None):
    with _sesion(ruta) as (con, _):
        return con.execute("SELECT COUNT(*) FROM correcciones").fetchone()[0]

"""Guarda cada ticket clasificado en una base de datos SQLite (historial.db)."""
import sqlite3
from datetime import datetime

from comun import RUTA_HISTORIAL


def _conectar(ruta):
    con = sqlite3.connect(ruta)
    con.execute("""CREATE TABLE IF NOT EXISTS historial (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT NOT NULL,
        texto TEXT NOT NULL,
        categoria TEXT NOT NULL,
        confianza REAL NOT NULL)""")
    columnas = [fila[1] for fila in con.execute("PRAGMA table_info(historial)")]
    if "prioridad" not in columnas:  # migración: bases creadas antes de agregar la prioridad
        con.execute("ALTER TABLE historial ADD COLUMN prioridad TEXT NOT NULL DEFAULT ''")
    return con


def guardar(texto, categoria, confianza, prioridad="", ruta=RUTA_HISTORIAL):
    with _conectar(ruta) as con:
        con.execute("INSERT INTO historial (fecha, texto, categoria, confianza, prioridad) VALUES (?, ?, ?, ?, ?)",
                    (datetime.now().isoformat(timespec="seconds"), texto, categoria, float(confianza), prioridad))


def listar(limite=20, ruta=RUTA_HISTORIAL):
    """Últimos tickets clasificados (fecha, texto, categoría, prioridad, confianza), del más nuevo al más antiguo."""
    with _conectar(ruta) as con:
        return con.execute("SELECT fecha, texto, categoria, prioridad, confianza FROM historial "
                           "ORDER BY id DESC LIMIT ?", (limite,)).fetchall()

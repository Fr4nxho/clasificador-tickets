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
    return con


def guardar(texto, categoria, confianza, ruta=RUTA_HISTORIAL):
    with _conectar(ruta) as con:
        con.execute("INSERT INTO historial (fecha, texto, categoria, confianza) VALUES (?, ?, ?, ?)",
                    (datetime.now().isoformat(timespec="seconds"), texto, categoria, float(confianza)))


def listar(limite=20, ruta=RUTA_HISTORIAL):
    """Devuelve los últimos tickets clasificados, del más nuevo al más antiguo."""
    with _conectar(ruta) as con:
        return con.execute("SELECT fecha, texto, categoria, confianza FROM historial ORDER BY id DESC LIMIT ?",
                           (limite,)).fetchall()

"""Pruebas automáticas. Ejecutar con:  python -m pytest"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import historial  # noqa: E402
from clasificador import clasificar  # noqa: E402
from comun import CATEGORIAS, cargar_datos, crear_modelo  # noqa: E402


def test_los_datos_tienen_las_columnas_y_categorias_esperadas():
    datos = cargar_datos()
    assert {"texto", "categoria", "grupo"} <= set(datos.columns)
    assert set(datos["categoria"]) == set(CATEGORIAS)
    assert datos["texto"].notna().all()


def test_el_modelo_clasifica_frases_claras():
    datos = cargar_datos()
    modelo = crear_modelo().fit(datos["texto"], datos["categoria"])
    assert clasificar(modelo, "la impresora no imprime")[0] == "Impresora"
    assert clasificar(modelo, "olvidé mi contraseña")[0] == "Acceso / Contraseña"
    assert clasificar(modelo, "no hay internet en la oficina")[0] == "Red / Internet"


def test_la_confianza_esta_entre_0_y_1():
    datos = cargar_datos()
    modelo = crear_modelo().fit(datos["texto"], datos["categoria"])
    _, confianza = clasificar(modelo, "algo raro pasa con mi equipo")
    assert 0.0 <= confianza <= 1.0


def test_el_historial_guarda_y_lee(tmp_path):
    ruta = str(tmp_path / "prueba.db")
    historial.guardar("la pc no enciende", "Hardware", 0.8, ruta=ruta)
    filas = historial.listar(ruta=ruta)
    assert len(filas) == 1
    assert filas[0][2] == "Hardware"

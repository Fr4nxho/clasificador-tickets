"""Pruebas automáticas. Ejecutar con:  python -m pytest"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest  # noqa: E402

import historial  # noqa: E402
from clasificador import cargar_modelo, clasificar, prioridad  # noqa: E402
from comun import CATEGORIAS, PRIORIDADES, cargar_datos, entrenar_modelos  # noqa: E402


@pytest.fixture(scope="module")
def modelos():
    return entrenar_modelos(cargar_datos())


def test_los_datos_tienen_las_columnas_y_etiquetas_esperadas():
    datos = cargar_datos()
    assert {"texto", "categoria", "prioridad", "grupo"} <= set(datos.columns)
    assert set(datos["categoria"]) == set(CATEGORIAS)
    assert set(datos["prioridad"]) == set(PRIORIDADES)
    assert datos["texto"].notna().all()


def test_el_modelo_clasifica_frases_claras(modelos):
    assert clasificar(modelos, "la impresora no imprime")[0] == "Impresora"
    assert clasificar(modelos, "olvidé mi contraseña")[0] == "Acceso / Contraseña"
    assert clasificar(modelos, "no hay internet en la oficina")[0] == "Red / Internet"


def test_la_confianza_esta_entre_0_y_1(modelos):
    _, confianza = clasificar(modelos, "algo raro pasa con mi equipo")
    assert 0.0 <= confianza <= 1.0


def test_la_prioridad_es_un_valor_valido(modelos):
    nivel, confianza = prioridad(modelos, "urgente: no enciende la pc y tengo un cliente esperando")
    assert nivel in PRIORIDADES
    assert 0.0 <= confianza <= 1.0


def test_cargar_modelo_entrena_si_no_existe(tmp_path):
    modelos = cargar_modelo(str(tmp_path / "nuevo.joblib"))
    assert {"categoria", "prioridad"} <= set(modelos)
    assert (tmp_path / "nuevo.joblib").exists()


def test_el_historial_guarda_y_lee(tmp_path):
    ruta = str(tmp_path / "prueba.db")
    historial.guardar("la pc no enciende", "Hardware", 0.8, "Alta", ruta=ruta)
    filas = historial.listar(ruta=ruta)
    assert len(filas) == 1
    assert filas[0][2] == "Hardware" and filas[0][3] == "Alta"

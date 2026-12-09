"""Pruebas de la explicación, las correcciones guardadas y el reentrenamiento."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd  # noqa: E402
import pytest  # noqa: E402

import correcciones  # noqa: E402
import reentrenar  # noqa: E402
from clasificador import explicar  # noqa: E402
from comun import cargar_datos, entrenar_modelos  # noqa: E402


@pytest.fixture(scope="module")
def modelos():
    return entrenar_modelos(cargar_datos())


# --- explicar ---------------------------------------------------------------
def test_explicar_devuelve_palabras_del_texto(modelos):
    palabras = dict(explicar(modelos, "la impresora no imprime"))
    assert "impresora" in palabras
    assert all(0 < peso <= 1 for peso in palabras.values())
    assert sum(palabras.values()) <= 1.0001


def test_explicar_viene_ordenado_de_mayor_a_menor_peso(modelos):
    pesos = [peso for _, peso in explicar(modelos, "no hay internet en recepcion", n=5)]
    assert pesos == sorted(pesos, reverse=True)


def test_explicar_respeta_el_limite_n(modelos):
    assert len(explicar(modelos, "la impresora de contabilidad no imprime nada", n=3)) <= 3


def test_explicar_la_prioridad_destaca_urgente(modelos):
    palabras = [p for p, _ in explicar(modelos, "urgente: la pc de gerencia no prende", "prioridad")]
    assert any("urgente" in p for p in palabras)


def test_explicar_sin_palabras_conocidas_devuelve_lista_vacia(modelos):
    assert explicar(modelos, "zzzz qqqq") == []


# --- correcciones guardadas ---------------------------------------------------
def test_guardar_y_listar(tmp_path):
    ruta = str(tmp_path / "c.db")
    assert correcciones.guardar("  se cae la vpn  ", "Red / Internet", "Alta", ruta=ruta) is True
    fila = correcciones.listar(ruta=ruta)[0]
    assert fila["texto"] == "se cae la vpn" and fila["categoria"] == "Red / Internet"
    assert correcciones.contar(ruta=ruta) == 1


def test_no_se_guarda_dos_veces_lo_mismo(tmp_path):
    ruta = str(tmp_path / "c.db")
    correcciones.guardar("se cae la vpn", "Red / Internet", "Alta", ruta=ruta)
    assert correcciones.guardar("se cae la vpn", "Red / Internet", "Alta", ruta=ruta) is False
    assert correcciones.contar(ruta=ruta) == 1


@pytest.mark.parametrize("args", [("ab", "Hardware", "Alta"), ("texto ok", "Otra", "Alta"), ("texto ok", "Hardware", "Urgente")])
def test_datos_invalidos_lanzan_error(tmp_path, args):
    with pytest.raises(ValueError):
        correcciones.guardar(*args, ruta=str(tmp_path / "c.db"))


def test_el_limite_total_protege_el_disco(tmp_path, monkeypatch):
    ruta = str(tmp_path / "c.db")
    monkeypatch.setattr(correcciones, "LIMITE_TOTAL", 1)
    correcciones.guardar("primera correccion", "Hardware", "Alta", ruta=ruta)
    with pytest.raises(ValueError):
        correcciones.guardar("segunda correccion", "Hardware", "Alta", ruta=ruta)


# --- reentrenar ----------------------------------------------------------------
def _datos_minimos():
    return pd.DataFrame({"id": ["TK-0001", "COR-004"], "texto": ["la impresora no imprime", "algo ya corregido"],
                         "grupo": [5, 9]})


def test_filas_nuevas_salta_lo_que_ya_esta_y_continua_la_numeracion():
    lista = [
        {"fecha": "2026-12-09T10:00:00", "texto": "LA IMPRESORA   no imprime", "categoria": "Impresora", "prioridad": "Media"},
        {"fecha": "2026-12-09T10:05:00", "texto": "se cae la vpn", "categoria": "Red / Internet", "prioridad": "Alta"},
    ]
    nuevas = reentrenar.filas_nuevas(lista, _datos_minimos())
    assert len(nuevas) == 1
    fila = nuevas.iloc[0]
    assert fila["id"] == "COR-005" and fila["grupo"] == 10 and fila["fecha"] == "2026-12-09"
    assert list(nuevas.columns) == reentrenar.COLUMNAS


def test_filas_nuevas_gana_la_ultima_correccion_de_un_mismo_texto():
    lista = [
        {"fecha": "2026-12-09", "texto": "se cae la vpn", "categoria": "Software", "prioridad": "Baja"},
        {"fecha": "2026-12-10", "texto": "se cae la vpn", "categoria": "Red / Internet", "prioridad": "Alta"},
    ]
    nuevas = reentrenar.filas_nuevas(lista, _datos_minimos())
    assert len(nuevas) == 1 and nuevas.iloc[0]["categoria"] == "Red / Internet"


def test_filas_nuevas_sin_correcciones_devuelve_tabla_vacia():
    assert reentrenar.filas_nuevas([], _datos_minimos()).empty

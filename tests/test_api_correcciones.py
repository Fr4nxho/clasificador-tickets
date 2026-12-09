"""Pruebas de la explicación y de las correcciones en la API. Se omiten solas si falta FastAPI."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest  # noqa: E402

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient  # noqa: E402

from api import app  # noqa: E402

cliente = TestClient(app)
VALIDA = {"texto": "se cae la vpn cada hora", "categoria": "Red / Internet", "prioridad": "Alta"}


@pytest.fixture(autouse=True)
def base_temporal(tmp_path, monkeypatch):
    """Cada prueba usa su propia base de correcciones, así no ensucian la real."""
    monkeypatch.setenv("CORRECCIONES_DB", str(tmp_path / "correcciones.db"))
    monkeypatch.delenv("ADMIN_TOKEN", raising=False)


def test_clasificar_incluye_la_explicacion():
    datos = cliente.post("/clasificar", json={"texto": "la impresora no imprime"}).json()
    palabras = [p["palabra"] for p in datos["explicacion"]]
    assert "impresora" in palabras
    assert all(0 <= p["peso"] <= 1 for p in datos["explicacion"])
    assert isinstance(datos["explicacion_prioridad"], list)


def test_guardar_una_correccion_valida():
    respuesta = cliente.post("/correcciones", json=VALIDA)
    assert respuesta.status_code == 201
    assert respuesta.json() == {"guardada": True, "total": 1}


def test_una_correccion_repetida_no_se_guarda_dos_veces():
    cliente.post("/correcciones", json=VALIDA)
    respuesta = cliente.post("/correcciones", json=VALIDA)
    assert respuesta.json() == {"guardada": False, "total": 1}


@pytest.mark.parametrize("cambio", [{"categoria": "Otra"}, {"prioridad": "Urgente"}, {"texto": "ab"}, {"texto": "a" * 1001}])
def test_correcciones_invalidas_se_rechazan(cambio):
    assert cliente.post("/correcciones", json={**VALIDA, **cambio}).status_code == 422


def test_el_resumen_es_publico_y_no_muestra_contenido():
    cliente.post("/correcciones", json=VALIDA)
    assert cliente.get("/correcciones/resumen").json() == {"total": 1}


def test_listar_sin_configurar_el_token_esta_desactivado():
    assert cliente.get("/correcciones", headers={"X-Token": "x"}).status_code == 503


def test_listar_exige_el_token_correcto(monkeypatch):
    monkeypatch.setenv("ADMIN_TOKEN", "secreto")
    cliente.post("/correcciones", json=VALIDA)
    assert cliente.get("/correcciones").status_code == 401
    assert cliente.get("/correcciones", headers={"X-Token": "malo"}).status_code == 401
    bien = cliente.get("/correcciones", headers={"X-Token": "secreto"})
    assert bien.status_code == 200
    assert bien.json()["correcciones"][0]["texto"] == VALIDA["texto"]

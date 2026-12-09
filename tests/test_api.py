"""Pruebas de la API. Se omiten solas si FastAPI no está instalado."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest  # noqa: E402

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient  # noqa: E402

from api import app  # noqa: E402
from comun import CATEGORIAS, PRIORIDADES  # noqa: E402

cliente = TestClient(app)


def test_salud():
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok", "modelo_listo": True}


def test_categorias():
    datos = cliente.get("/categorias").json()
    assert datos["categorias"] == CATEGORIAS
    assert datos["prioridades"] == PRIORIDADES


def test_clasificar_devuelve_el_formato_esperado():
    respuesta = cliente.post("/clasificar", json={"texto": "la impresora no imprime"})
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["categoria"] == "Impresora"
    assert datos["prioridad"] in PRIORIDADES
    assert 0 <= datos["confianza"] <= 1
    assert isinstance(datos["revisar"], bool)


def test_texto_vacio_o_muy_corto_se_rechaza():
    assert cliente.post("/clasificar", json={"texto": "   "}).status_code == 422
    assert cliente.post("/clasificar", json={"texto": "ab"}).status_code == 422


def test_texto_demasiado_largo_se_rechaza():
    assert cliente.post("/clasificar", json={"texto": "a" * 1001}).status_code == 422


def test_falta_el_campo_texto():
    assert cliente.post("/clasificar", json={}).status_code == 422


def test_cors_permite_github_pages():
    respuesta = cliente.get("/salud", headers={"Origin": "https://fr4nxho.github.io"})
    assert respuesta.headers.get("access-control-allow-origin") == "https://fr4nxho.github.io"


def test_cors_no_permite_otros_sitios():
    respuesta = cliente.get("/salud", headers={"Origin": "https://sitio-malicioso.com"})
    assert "access-control-allow-origin" not in respuesta.headers

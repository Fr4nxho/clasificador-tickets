"""API del clasificador de tickets (FastAPI).

Es la "ventanilla oficial": cualquier programa (una web, una app, otro sistema) puede
enviarle un ticket por internet y recibir la categoría y la prioridad en formato JSON.

Uso local:
    uvicorn api:app --reload
Documentación automática (la genera FastAPI):
    http://localhost:8000/docs
"""
import os
import secrets
from contextlib import asynccontextmanager
from functools import lru_cache

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

import correcciones
from clasificador import cargar_modelo, clasificar, explicar, prioridad
from comun import CATEGORIAS, PRIORIDADES

UMBRAL_REVISION = 0.5  # por debajo de esta confianza, se sugiere que una persona revise


@asynccontextmanager
async def vida(_app):
    """Al arrancar, deja el modelo listo: así el primer chequeo de salud responde al instante."""
    obtener_modelos()
    yield


app = FastAPI(
    lifespan=vida,
    title="API del clasificador de tickets",
    version="1.0.0",
    description="Clasifica tickets de soporte técnico y sugiere su prioridad. "
                "Entrenada con tickets simulados (proyecto de portafolio).",
)

# CORS: el navegador solo deja que una web consulte esta API si la API lo permite.
# Se permiten: localhost (para desarrollo) y la página publicada en GitHub Pages.
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^(http://(localhost|127\.0\.0\.1)(:\d+)?|https://fr4nxho\.github\.io)$",
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@lru_cache(maxsize=1)
def obtener_modelos():
    """Carga (o entrena, si faltan) los modelos una sola vez y los reutiliza."""
    return cargar_modelo()


class Ticket(BaseModel):
    texto: str = Field(..., max_length=1000, description="Descripción del problema escrita por el usuario",
                       examples=["La impresora de recepción no imprime"])

    @field_validator("texto")
    @classmethod
    def no_vacio(cls, valor: str) -> str:
        valor = valor.strip()
        if len(valor) < 3:
            raise ValueError("El texto debe tener al menos 3 caracteres")
        return valor


class PalabraClave(BaseModel):
    palabra: str
    peso: float = Field(..., ge=0, le=1, description="Parte de la decisión que explica esta palabra (0 a 1)")


class Correccion(BaseModel):
    texto: str = Field(..., max_length=1000, description="El ticket que el modelo clasificó mal")
    categoria: str = Field(..., description="La categoría correcta")
    prioridad: str = Field(..., description="La prioridad correcta")

    @field_validator("texto")
    @classmethod
    def texto_valido(cls, valor: str) -> str:
        valor = valor.strip()
        if len(valor) < 3:
            raise ValueError("El texto debe tener al menos 3 caracteres")
        return valor

    @field_validator("categoria")
    @classmethod
    def categoria_valida(cls, valor: str) -> str:
        if valor not in CATEGORIAS:
            raise ValueError("Categoría desconocida")
        return valor

    @field_validator("prioridad")
    @classmethod
    def prioridad_valida(cls, valor: str) -> str:
        if valor not in PRIORIDADES:
            raise ValueError("Prioridad desconocida")
        return valor


class Resultado(BaseModel):
    texto: str
    categoria: str
    confianza: float = Field(..., ge=0, le=1, description="Confianza en la categoría (0 a 1)")
    prioridad: str
    confianza_prioridad: float = Field(..., ge=0, le=1)
    revisar: bool = Field(..., description="True si la confianza es baja y conviene revisión humana")
    explicacion: list[PalabraClave] = Field(default_factory=list, description="Palabras que más pesaron en la categoría")
    explicacion_prioridad: list[PalabraClave] = Field(default_factory=list, description="Palabras que más pesaron en la prioridad")


@app.get("/salud", tags=["Estado"])
def salud():
    """Sirve para comprobar que la API está viva y el modelo listo."""
    obtener_modelos()
    return {"estado": "ok", "modelo_listo": True}


@app.get("/categorias", tags=["Estado"])
def categorias():
    """Lista las categorías y prioridades que el modelo conoce."""
    return {"categorias": CATEGORIAS, "prioridades": PRIORIDADES}


@app.post("/clasificar", response_model=Resultado, tags=["Clasificación"])
def clasificar_ticket(ticket: Ticket):
    """Recibe el texto de un ticket y devuelve su categoría y prioridad sugeridas."""
    modelos = obtener_modelos()
    categoria, confianza = clasificar(modelos, ticket.texto)
    nivel, confianza_nivel = prioridad(modelos, ticket.texto)
    return Resultado(texto=ticket.texto, categoria=categoria, confianza=round(confianza, 4),
                     prioridad=nivel, confianza_prioridad=round(confianza_nivel, 4),
                     revisar=confianza < UMBRAL_REVISION,
                     explicacion=_palabras(modelos, ticket.texto, "categoria"),
                     explicacion_prioridad=_palabras(modelos, ticket.texto, "prioridad"))


def _palabras(modelos, texto, objetivo):
    return [PalabraClave(palabra=p, peso=w) for p, w in explicar(modelos, texto, objetivo)]


@app.post("/correcciones", status_code=201, tags=["Correcciones"])
def enviar_correccion(correccion: Correccion):
    """Guarda la corrección de una persona cuando el modelo se equivocó.

    No reentrena nada: el dueño del proyecto las revisa antes de usarlas (ver reentrenar.py).
    """
    try:
        nueva = correcciones.guardar(correccion.texto, correccion.categoria, correccion.prioridad)
    except ValueError as error:
        raise HTTPException(status_code=429, detail=str(error))
    return {"guardada": nueva, "total": correcciones.contar()}


@app.get("/correcciones/resumen", tags=["Correcciones"])
def resumen_correcciones():
    """Cuántas correcciones hay guardadas (dato público, sin el contenido)."""
    return {"total": correcciones.contar()}


@app.get("/correcciones", tags=["Correcciones"])
def listar_correcciones(x_token: str | None = Header(default=None)):
    """Lista completa de correcciones. Solo para el dueño: exige el encabezado X-Token."""
    esperado = os.environ.get("ADMIN_TOKEN")
    if not esperado:
        raise HTTPException(status_code=503, detail="Consulta desactivada: el servidor no tiene ADMIN_TOKEN")
    if not x_token or not secrets.compare_digest(x_token, esperado):
        raise HTTPException(status_code=401, detail="Token inválido")
    return {"correcciones": correcciones.listar()}

# Clasificador de tickets de soporte

Proyecto de Machine Learning que lee el texto de un ticket de soporte técnico y lo
clasifica en una categoría: **Red / Internet, Impresora, Acceso / Contraseña, Software
o Hardware**, y sugiere una **prioridad** (alta, media o baja). Incluye evaluación honesta,
comparación de modelos, historial en base de datos (SQLite), una web con Streamlit y pruebas
automáticas.

[![Pruebas](https://github.com/Fr4nxho/clasificador-tickets/actions/workflows/tests.yml/badge.svg)](https://github.com/Fr4nxho/clasificador-tickets/actions/workflows/tests.yml)
[![Abrir en Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://clasificador-tickets.streamlit.app/)

**Demos en vivo**
- Web en JavaScript: [fr4nxho.github.io/clasificador-tickets](https://fr4nxho.github.io/clasificador-tickets/)
- Web en Streamlit: [clasificador-tickets.streamlit.app](https://clasificador-tickets.streamlit.app/)
- API (documentación interactiva): [clasificador-tickets-api.onrender.com/docs](https://clasificador-tickets-api.onrender.com/docs)

> La API corre en el plan gratuito de Render: si nadie la usa, se duerme y la primera
> consulta puede tardar cerca de un minuto en despertarla.

Es ligero: entrena en segundos, usa solo CPU y no necesita internet ni GPU.

> **Sobre los datos:** los 974 tickets de `datos/tickets.csv` son **simulados**. Los genera
> `generar_datos.py` a partir de 140 frases base escritas a mano, con ruido realista (sin
> tildes, errores de tipeo, frases cortas, códigos de error). No provienen de ninguna empresa.
> La prioridad también es simulada: sale de reglas por palabras clave más un 12% de ruido.

## Capturas

**En la terminal**

![Clasificación desde la terminal](docs/terminal.png)

**En la web (Streamlit)**

![Interfaz web con Streamlit](docs/web.png)

## Arquitectura

```
Navegador (web/ en JavaScript) --HTTP/JSON--> API (api.py, FastAPI) --> Modelos (scikit-learn)
                                                                          ^
Streamlit (app.py) -------------------------------------------------------+
```

El modelo vive detrás de una API. Así, cualquier cliente (la web en JavaScript, Streamlit u
otro sistema) lo usa de la misma forma.

**Ejemplo de uso de la API**

```
POST /clasificar
{"texto": "La impresora de recepción no imprime"}

200 OK
{"texto": "La impresora de recepción no imprime", "categoria": "Impresora", "confianza": 0.91,
 "prioridad": "Media", "confianza_prioridad": 0.62, "revisar": false}
```

| Método | Ruta | Para qué sirve |
|---|---|---|
| `GET` | `/salud` | Comprueba que la API y el modelo están listos |
| `GET` | `/categorias` | Lista categorías y prioridades |
| `POST` | `/clasificar` | Clasifica un ticket (3 a 1000 caracteres) |

## Resultados

Evaluación con **validación cruzada agrupada** (5 pliegues): todas las variaciones de una
misma frase base quedan del mismo lado, así que el modelo se prueba con frases que nunca vio.

| Modelo | Precisión media | Desviación |
|---|---|---|
| Regresión logística (el que se usa) | 77.7% | 6.7% |
| Naive Bayes | 75.3% | 8.2% |
| SVM lineal | 79.5% | 7.3% |

Las diferencias entre modelos están dentro del margen de variación. Se eligió la regresión
logística porque entrega **probabilidades**, que se muestran como "confianza" en la web.

![Matriz de confusión](docs/matriz_confusion.png)

La categoría **Red / Internet** es la que más se confunde con **Acceso / Contraseña**
(frases como "no puedo entrar a la intranet" caen entre las dos).

**Prioridad:** 82.8% con la misma validación. Como las etiquetas simuladas salen de reglas con
ruido, esta cifra solo demuestra que el proceso funciona; con prioridades reales sería distinta.

## Instalación (Windows, PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --no-cache-dir -r requirements-dev.txt
```

Si PowerShell bloquea la activación, ejecuta antes:
`Set-ExecutionPolicy -Scope Process Bypass`

## Uso

```powershell
python generar_datos.py        # (opcional) regenera el dataset simulado
python entrenar.py             # evalúa y guarda los modelos (categoría y prioridad)
python comparar_modelos.py     # compara 3 modelos
python matriz_confusion.py     # genera docs/matriz_confusion.png
python clasificar.py "La impresora de recepción no imprime"
python -m streamlit run app.py # versión web en Streamlit
uvicorn api:app --reload       # API en http://localhost:8000 (documentación en /docs)
python -m pytest               # pruebas (incluye las de la API)
```

**Web en JavaScript en local:** con la API encendida, en otra terminal:

```powershell
cd web
python -m http.server 5500     # abre http://localhost:5500
```

## Estructura

| Archivo | Para qué sirve |
|---|---|
| `datos/tickets.csv` | Tickets simulados (id, fecha, área, equipo, texto, categoría, prioridad) |
| `generar_datos.py` | Genera el dataset simulado |
| `comun.py` | Rutas, carga de datos y definición de los modelos |
| `entrenar.py` | Evalúa (validación cruzada agrupada) y guarda los modelos |
| `comparar_modelos.py` | Compara regresión logística, Naive Bayes y SVM |
| `matriz_confusion.py` | Dibuja la matriz de confusión |
| `clasificador.py` | Clasifica un texto (categoría, prioridad y confianza); entrena si falta el modelo |
| `historial.py` | Guarda cada clasificación en SQLite |
| `clasificar.py` | Clasifica desde la terminal |
| `app.py` | Interfaz web con Streamlit |
| `api.py` | API REST con FastAPI (validación, CORS, documentación automática) |
| `web/` | Frontend en HTML, CSS y JavaScript sin librerías |
| `tests/` | Pruebas automáticas con pytest |
| `.github/workflows/` | Pruebas automáticas (CI) y publicación de la web (GitHub Pages) |
| `render.yaml` | Configuración para publicar la API en Render |
| `requirements*.txt` | Dependencias: Streamlit, API y desarrollo (gráficos y pruebas) |

Para entender cómo funciona cada parte, lee **[COMO-FUNCIONA.md](COMO-FUNCIONA.md)**.

## Limitaciones

- Los datos son simulados: con tickets reales los resultados serán distintos.
- Solo mira el texto; no usa el área, el equipo ni la fecha.
- Una confianza baja (< 50%) debería revisarla una persona.

## Ideas para seguir

- Probar con tickets reales y anonimizados.
- Usar también el área y el equipo como datos de entrada.
- Reentrenar el modelo desde la web con las correcciones de una persona.

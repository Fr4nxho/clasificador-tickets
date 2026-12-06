# Clasificador de tickets de soporte

Proyecto de Machine Learning que lee el texto de un ticket de soporte técnico y lo
clasifica en una categoría: **Red / Internet, Impresora, Acceso / Contraseña, Software
o Hardware**. Incluye evaluación honesta, comparación de modelos, historial en base de
datos (SQLite), una web con Streamlit y pruebas automáticas.

Es ligero: entrena en segundos, usa solo CPU y no necesita internet ni GPU.

> **Sobre los datos:** los 974 tickets de `datos/tickets.csv` son **simulados**. Los genera
> `generar_datos.py` a partir de 140 frases base escritas a mano, con ruido realista (sin
> tildes, errores de tipeo, frases cortas, códigos de error). No provienen de ninguna empresa.

## Capturas

**En la terminal**

![Clasificación desde la terminal](docs/terminal.png)

**En la web (Streamlit)**

![Interfaz web con Streamlit](docs/web.png)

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

## Instalación (Windows, PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --no-cache-dir -r requirements.txt
```

Si PowerShell bloquea la activación, ejecuta antes:
`Set-ExecutionPolicy -Scope Process Bypass`

## Uso

```powershell
python generar_datos.py        # (opcional) regenera el dataset simulado
python entrenar.py             # evalúa y guarda el modelo
python comparar_modelos.py     # compara 3 modelos
python matriz_confusion.py     # genera docs/matriz_confusion.png
python clasificar.py "La impresora de recepción no imprime"
python -m streamlit run app.py # versión web
python -m pytest               # pruebas
```

## Estructura

| Archivo | Para qué sirve |
|---|---|
| `datos/tickets.csv` | Tickets simulados (id, fecha, área, equipo, texto, categoría, prioridad) |
| `generar_datos.py` | Genera el dataset simulado |
| `comun.py` | Rutas, carga de datos y definición del modelo |
| `entrenar.py` | Evalúa (validación cruzada agrupada) y guarda el modelo |
| `comparar_modelos.py` | Compara regresión logística, Naive Bayes y SVM |
| `matriz_confusion.py` | Dibuja la matriz de confusión |
| `clasificador.py` | Función que clasifica un texto y da la confianza |
| `historial.py` | Guarda cada clasificación en SQLite |
| `clasificar.py` | Clasifica desde la terminal |
| `app.py` | Interfaz web con Streamlit |
| `tests/` | Pruebas automáticas con pytest |

Para entender cómo funciona cada parte, lee **[COMO-FUNCIONA.md](COMO-FUNCIONA.md)**.

## Limitaciones

- Los datos son simulados: con tickets reales los resultados serán distintos.
- Solo mira el texto; no usa el área, el equipo ni la fecha.
- Una confianza baja (< 50%) debería revisarla una persona.

## Ideas para seguir

- Predecir la **prioridad** del ticket (ya existe la columna en los datos).
- Probar con tickets reales y anonimizados.
- Publicar la web en Streamlit Community Cloud.

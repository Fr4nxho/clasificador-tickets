# Clasificador de tickets de soporte

Mini proyecto de Machine Learning que lee el texto de un ticket de soporte técnico
y lo clasifica en una categoría: **Red / Internet, Impresora, Acceso / Contraseña,
Software o Hardware**.

Es ligero: entrena en segundos, usa solo CPU y no necesita internet ni GPU.

## Capturas

**En la terminal**

![Clasificación desde la terminal](docs/terminal.png)

**En la web (Streamlit)**

![Interfaz web con Streamlit](docs/web.png)

## Cómo funciona

1. Se leen tickets de ejemplo (`datos/tickets.csv`).
2. El texto se convierte en números con **TF-IDF** (qué palabras importan en cada ticket).
3. Una **regresión logística** aprende qué palabras indican cada categoría.
4. Se guarda el modelo y se usa para clasificar tickets nuevos.

## Instalación (Windows, PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --no-cache-dir -r requirements.txt
```

## Uso

```powershell
python entrenar.py
python clasificar.py "La impresora de recepción no imprime"
streamlit run app.py        # versión web (opcional)
```

## Estructura

| Archivo | Para qué sirve |
|---|---|
| `datos/tickets.csv` | Tickets de ejemplo con su categoría |
| `entrenar.py` | Entrena y evalúa el modelo |
| `clasificar.py` | Clasifica un ticket desde la terminal |
| `app.py` | Interfaz web con Streamlit |

## Limitaciones

Los datos de ejemplo son pocos y de estilo parecido, por eso el modelo saca una
precisión muy alta. Con tickets reales el resultado será menor. Para mejorarlo:
más datos reales, más categorías y probar otros modelos.

## Ideas para seguir

- Agregar una categoría de prioridad (alta, media, baja).
- Comparar con otros modelos (Naive Bayes, SVM).
- Guardar los tickets clasificados en una base de datos.

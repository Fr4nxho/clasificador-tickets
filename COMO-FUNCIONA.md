# Cómo funciona este proyecto

Esta guía explica el proyecto de principio a fin, con palabras simples. Sirve para
estudiarlo y para exponerlo.

## 1. El problema

En una empresa llegan tickets de soporte como "no hay internet" o "se acabó el tóner".
Alguien tiene que decidir a qué equipo va cada uno. Este proyecto automatiza esa decisión:
**lee el texto y propone la categoría**, con un porcentaje de confianza.

## 2. El recorrido de un ticket

```
Texto del ticket  ->  TF-IDF (texto a números)  ->  Regresión logística  ->  Categoría + confianza
                                                                              |
                                                                              v
                                                                       Historial (SQLite)
```

1. **TF-IDF** convierte el texto en una lista de números. Da más peso a las palabras que
   distinguen un ticket de otro (como "impresora" o "tóner") y menos a las que aparecen en
   todos ("el", "no", "mi").
2. **Regresión logística** aprende, con ejemplos, qué palabras empujan hacia cada categoría
   y calcula una probabilidad por categoría. La mayor es la respuesta.
3. **La prioridad** se predice con un segundo modelo igual al primero, entrenado con la
   columna `prioridad`.
4. **El historial** guarda cada resultado en una base de datos SQLite (`historial.db`).

## 3. Los datos

`generar_datos.py` crea 974 tickets **simulados** a partir de 140 frases base (28 por
categoría). A cada frase se le aplican variaciones: prefijos ("hola, "), cierres
("es urgente"), contexto ("ya reinicié"), códigos de error y ruido de escritura (sin tildes,
errores de tipeo). Cada ticket tiene id, fecha, área, equipo, categoría y prioridad.

Todas las variaciones de una frase comparten un número de **grupo**. Eso es clave para la
evaluación.

## 4. Evaluación honesta

Si mezclamos todo y apartamos 20% para probar, el modelo ve en la prueba copias casi
iguales de lo que ya estudió y saca notas altísimas (esto se llama **fuga de datos**).

Por eso se usa **validación cruzada agrupada** (`GroupKFold`):
- Se divide en 5 partes, pero **sin separar un mismo grupo**.
- Se entrena con 4 partes y se prueba con la quinta, y se repite 5 veces.
- Resultado: ~78%, una nota realista para frases que el modelo no vio.

### La prioridad y sus límites

En los datos simulados, la prioridad sale de reglas (palabras como "urgente" o "no enciende"
suben a Alta; "instalar" o "tóner" bajan a Baja) más un 12% de ruido. El modelo aprende ese
patrón (~83%). Esa cifra demuestra que el proceso funciona, pero **no** que sepa priorizar
como una persona. Con prioridades reales dadas por un equipo de soporte, el resultado sería otro.

## 5. Glosario

| Término | Significado |
|---|---|
| **Precisión (accuracy)** | % de tickets bien clasificados |
| **Precision / recall / f1** | Por categoría: qué tan fiable es lo que predice y cuánto encuentra |
| **TF-IDF** | Forma de convertir texto en números según qué tan distintiva es cada palabra |
| **Regresión logística** | Modelo que calcula una probabilidad por categoría |
| **Validación cruzada** | Evaluar varias veces con partes distintas de los datos |
| **Fuga de datos** | Cuando la prueba "se parece demasiado" al entrenamiento y la nota sale inflada |
| **Matriz de confusión** | Tabla de aciertos y errores: filas = real, columnas = predicho |
| **Confianza** | Probabilidad que el modelo asigna a su respuesta |

## 6. Cómo leer la matriz de confusión

La diagonal (arriba-izquierda a abajo-derecha) son los aciertos. Fuera de la diagonal están
los errores. Por ejemplo, el cruce **Red / Internet (real) → Acceso / Contraseña (predicho)**
muestra que frases como "no puedo entrar a la intranet" confunden al modelo.

## 7. Qué dirías al exponerlo (resumen de 1 minuto)

> "Hice un clasificador que lee un ticket de soporte y lo manda a su categoría. Usa TF-IDF y
> regresión logística. Como los datos son simulados, lo evalué con validación cruzada
> agrupada para no inflar la nota y obtuve cerca de 78% en categoría. Comparé tres modelos y quedaron
> parecidos. Guardo cada resultado en SQLite, hay una web en Streamlit y pruebas con pytest.
> Lo siguiente sería probarlo con tickets reales."

## 8. Preguntas que te pueden hacer

- **¿Por qué no 100%?** Porque evalúo con frases que el modelo no vio y hay categorías cercanas.
- **¿Por qué regresión logística y no una red neuronal?** Con pocos datos de texto corto, los
  modelos simples funcionan bien, entrenan en segundos y son fáciles de explicar.
- **¿Son datos reales?** No, son simulados, y está indicado en el README.
- **¿Cómo lo mejorarías?** Más datos reales, usar también el área y el equipo, y corregir el modelo con la revisión de una persona.
- **¿Por qué la web entrena el modelo si falta?** `modelo.joblib` no se sube a GitHub (se regenera), y así la web funciona en un servidor nuevo.

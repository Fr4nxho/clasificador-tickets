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

## 5. Las piezas profesionales (con analogía)

Siguiendo la analogía de la recepcionista, que aprendió a clasificar tickets:

| Pieza | Analogía | Qué es en realidad |
|---|---|---|
| **API (FastAPI)** | La **ventanilla oficial**: cualquiera deja un papel y recibe una respuesta con formato fijo | Un servidor que recibe un ticket por internet y devuelve JSON |
| **Validación** | El guardia que rechaza papeles en blanco o de 50 páginas | Pydantic revisa que el texto tenga entre 3 y 1000 caracteres |
| **CORS** | La lista de visitas autorizadas en la puerta | El navegador solo deja que una web consulte la API si la API permite ese sitio |
| **Frontend (JavaScript)** | La **fachada y el mostrador** de la tienda | HTML, CSS y JS que hablan con la API |
| **CI (GitHub Actions)** | Un **inspector** que revisa cada cambio antes de aceptarlo | Corre las pruebas solo en cada commit y muestra una insignia verde o roja |
| **Despliegue** | Abrir la tienda al público | Render sirve la API y GitHub Pages sirve la web |

Por qué separar API y frontend: el "cerebro" (modelo) queda en un solo lugar, y se pueden
cambiar o agregar fachadas (una web, una app móvil, Streamlit) sin tocarlo.

**Seguridad básica que incluye:** la web escribe los textos con `textContent` (así un ticket con
código HTML no se ejecuta), la API limita el tamaño del texto y solo acepta consultas desde
sitios autorizados.

## 6. Explicar y corregir

**Explicar una respuesta.** El modelo no es una caja negra: con TF-IDF + regresión logística
se puede ver qué palabras empujaron la decisión. Para cada palabra del ticket se multiplica
su valor TF-IDF (qué tan distintiva es) por el peso que el modelo le dio a la categoría
elegida. Las que suman a favor se muestran como barras en la web ("¿Por qué esta respuesta?").
Sirve para confiar en el modelo y para detectar errores (por ejemplo, si decide por una palabra
sin sentido).

**Corregir y reentrenar.** Cuando una persona detecta un error, envía la categoría y prioridad
correctas (`POST /correcciones`). Esas correcciones **no entran solas** al modelo:
1. Se guardan en una base de datos Postgres externa (Neon). Si no hay base externa configurada, usa SQLite (`correcciones.db`).
2. Alguien las revisa y corre `reentrenar.py` para agregarlas a `datos/tickets.csv`.
3. Se vuelve a entrenar con `entrenar.py`.

Se hace así porque, si el modelo aprendiera de cualquier cosa que le envíen, alguien podría
mandar datos falsos para dañarlo (**envenenamiento de datos**). Poner a una persona en medio
se llama *human-in-the-loop*.

La ruta para **leer** las correcciones pide un token secreto (`X-Token`, guardado como
variable de entorno `ADMIN_TOKEN`). Los secretos nunca van en el código ni en git. La dirección
de la base de datos también es un secreto: va en la variable `DATABASE_URL`, configurada en el
panel de Render.

**Por qué una base externa:** la API en Render tiene disco temporal, así que con SQLite las
correcciones se borraban si el servicio se reiniciaba. Con Neon se conservan. Lo comprobé
haciendo un deploy manual y viendo que el contador (`/correcciones/resumen`) seguía igual.
Si nadie usa la API, igual se duerme y la primera consulta tarda cerca de un minuto.

## 7. Glosario

| Término | Significado |
|---|---|
| **Precisión (accuracy)** | % de tickets bien clasificados |
| **Precision / recall / f1** | Por categoría: qué tan fiable es lo que predice y cuánto encuentra |
| **TF-IDF** | Forma de convertir texto en números según qué tan distintiva es cada palabra |
| **Regresión logística** | Modelo que calcula una probabilidad por categoría |
| **Validación cruzada** | Evaluar varias veces con partes distintas de los datos |
| **Fuga de datos** | Cuando la prueba "se parece demasiado" al entrenamiento y la nota sale inflada |
| **API** | Programa que recibe peticiones por internet y responde con datos |
| **JSON** | Formato de texto para intercambiar datos entre programas |
| **Matriz de confusión** | Tabla de aciertos y errores: filas = real, columnas = predicho |
| **Confianza** | Probabilidad que el modelo asigna a su respuesta |
| **Explicabilidad** | Mostrar qué partes de la entrada influyeron en la respuesta |
| **Human-in-the-loop** | Una persona revisa antes de que el modelo aprenda algo nuevo |
| **Envenenamiento de datos** | Meter datos falsos a propósito para dañar un modelo |

## 8. Cómo leer la matriz de confusión

La diagonal (arriba-izquierda a abajo-derecha) son los aciertos. Fuera de la diagonal están
los errores. Por ejemplo, el cruce **Red / Internet (real) → Acceso / Contraseña (predicho)**
muestra que frases como "no puedo entrar a la intranet" confunden al modelo.

## 9. Qué dirías al exponerlo (resumen de 1 minuto)

> "Hice un clasificador que lee un ticket de soporte y lo manda a su categoría. Usa TF-IDF y
> regresión logística. Como los datos son simulados, lo evalué con validación cruzada
> agrupada para no inflar la nota y obtuve cerca de 78% en categoría. Comparé tres modelos y quedaron
> parecidos. Lo expuse con una API en FastAPI, hice un frontend en JavaScript y las pruebas corren solas con GitHub Actions. Guardo cada resultado en SQLite y también hay una versión en Streamlit. La web muestra qué palabras pesaron en cada respuesta y deja corregirla; esas correcciones se revisan antes de reentrenar.
> Lo siguiente sería probarlo con tickets reales."

## 10. Preguntas que te pueden hacer

- **¿Por qué no 100%?** Porque evalúo con frases que el modelo no vio y hay categorías cercanas.
- **¿Por qué regresión logística y no una red neuronal?** Con pocos datos de texto corto, los
  modelos simples funcionan bien, entrenan en segundos y son fáciles de explicar.
- **¿Por qué una API aparte y no todo en Streamlit?** Para separar el modelo de la interfaz: la misma API sirve a varias fachadas y se puede escalar o cambiar por separado.
- **¿Qué es CI?** Integración continua: un servidor corre las pruebas en cada cambio, así un error se detecta antes de publicar.
- **¿Son datos reales?** No, son simulados, y está indicado en el README.
- **¿Cómo lo mejorarías?** Más datos reales y usar también el área y el equipo.
- **¿Cómo sabes por qué decidió eso el modelo?** Multiplico el valor TF-IDF de cada palabra por el peso que el modelo le dio a la clase elegida, y muestro las que más suman.
- **¿Por qué las correcciones no reentrenan el modelo solas?** Para evitar que alguien lo dañe con datos falsos: una persona las revisa antes.
- **¿Por qué la web entrena el modelo si falta?** `modelo.joblib` no se sube a GitHub (se regenera), y así la web funciona en un servidor nuevo.

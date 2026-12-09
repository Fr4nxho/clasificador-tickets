"""Suma las correcciones revisadas al conjunto de datos para reentrenar el modelo.

Por defecto es un SIMULACRO: solo muestra qué se agregaría. Con --aplicar escribe en
datos/tickets.csv. Después hay que entrenar, probar y subir los cambios con git.

Dónde leer las correcciones:
  - Sin opciones: de la base local correcciones.db (si corriste la API en tu PC).
  - Con --api URL: de la API publicada (pide el token de administrador, ADMIN_TOKEN).

Ejemplos:
    python reentrenar.py
    python reentrenar.py --api https://clasificador-tickets-api.onrender.com --token MI_TOKEN
    python reentrenar.py --api https://clasificador-tickets-api.onrender.com --aplicar
(el token también se puede dejar en la variable de entorno ADMIN_TOKEN)
"""
import argparse
import json
import os
import urllib.request

import pandas as pd

import correcciones
from comun import RUTA_DATOS, cargar_datos

COLUMNAS = ["id", "fecha", "area", "equipo", "texto", "categoria", "prioridad", "grupo"]


def _normal(texto):
    return " ".join(str(texto).lower().split())


def filas_nuevas(lista, datos):
    """Convierte correcciones en filas con el formato de tickets.csv.

    Se saltan los textos que ya están en los datos y los repetidos (gana la última corrección).
    """
    ya_estan = {_normal(t) for t in datos["texto"]}
    ultimas = {}
    for c in lista:
        ultimas[_normal(c["texto"])] = c
    elegidas = [c for clave, c in ultimas.items() if clave not in ya_estan]

    numeros = [int(i[4:]) for i in datos["id"].astype(str) if i.startswith("COR-") and i[4:].isdigit()]
    siguiente_id, siguiente_grupo = max(numeros, default=0) + 1, int(datos["grupo"].max()) + 1
    filas = []
    for i, c in enumerate(elegidas):
        filas.append({
            "id": f"COR-{siguiente_id + i:03d}", "fecha": str(c.get("fecha", ""))[:10],
            "area": "", "equipo": "", "texto": c["texto"].strip(),
            "categoria": c["categoria"], "prioridad": c["prioridad"],
            "grupo": siguiente_grupo + i,   # cada corrección es su propio grupo (frase base nueva)
        })
    return pd.DataFrame(filas, columns=COLUMNAS)


def leer_desde_api(url, token):
    peticion = urllib.request.Request(url.rstrip("/") + "/correcciones", headers={"X-Token": token})
    with urllib.request.urlopen(peticion, timeout=90) as respuesta:   # 90 s: la API gratis puede estar dormida
        return json.loads(respuesta.read().decode("utf-8"))["correcciones"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--api", help="URL de la API publicada, para traer sus correcciones")
    ap.add_argument("--token", default=os.environ.get("ADMIN_TOKEN"), help="token de administrador")
    ap.add_argument("--aplicar", action="store_true", help="escribe en datos/tickets.csv (sin esto es un simulacro)")
    args = ap.parse_args()

    if args.api:
        if not args.token:
            raise SystemExit("Falta el token: usa --token o la variable ADMIN_TOKEN.")
        lista = leer_desde_api(args.api, args.token)
    else:
        lista = correcciones.listar()
    print(f"Correcciones encontradas: {len(lista)}")

    nuevas = filas_nuevas(lista, cargar_datos())
    if nuevas.empty:
        print("No hay correcciones nuevas que agregar.")
        return
    print(f"\nSe agregarían {len(nuevas)} filas:\n")
    print(nuevas[["id", "texto", "categoria", "prioridad"]].to_string(index=False))

    if not args.aplicar:
        print("\n(Simulacro: no se cambió nada. Agrega --aplicar para escribirlas en datos/tickets.csv)")
        return
    # Se agregan al final del archivo, sin reescribirlo, para que git muestre solo líneas nuevas.
    nuevas.to_csv(RUTA_DATOS, mode="a", header=False, index=False, lineterminator="\r\n")
    print(f"\nListo: {len(nuevas)} filas agregadas a {RUTA_DATOS}.")
    print("Siguientes pasos:  python entrenar.py  →  python -m pytest  →  git add datos/tickets.csv  →  commit y push")


if __name__ == "__main__":
    main()

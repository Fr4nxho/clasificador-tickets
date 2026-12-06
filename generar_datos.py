"""Genera el dataset SIMULADO de tickets de soporte (datos/tickets.csv).

Los tickets NO son reales: se inventan a partir de frases base escritas a mano
y se les agrega "ruido" parecido al de una persona real escribiendo rápido
(sin tildes, sin mayúsculas, con errores, frases cortas, etc.).

Cada frase base tiene un número de grupo. Todas sus variaciones comparten ese
grupo, y así la evaluación puede separar por grupos (ver entrenar.py).

Uso:
    python generar_datos.py
"""
import csv
import random
import unicodedata

random.seed(2026)

LUGARES = ["la oficina", "el almacén", "recepción", "el segundo piso", "contabilidad",
           "la tienda", "el laboratorio", "mi casa", "sala de reuniones"]
SISTEMAS = ["el sistema de ventas", "el ERP", "el correo", "la intranet", "el sistema de caja",
            "el portal de RRHH", "la plataforma"]
PROGRAMAS = ["Office", "Zoom", "el antivirus", "Chrome", "AutoCAD", "Teams", "Excel", "Word"]

BASE = {
    "Red / Internet": [
        "no hay internet", "se cayó el internet", "el wifi no conecta", "el wifi está muy lento",
        "no puedo conectarme a la red", "la vpn no me deja conectar", "no abre ninguna página web",
        "se corta la conexión a cada rato", "el router tiene la luz roja", "no tengo señal de wifi en {lugar}",
        "no me llega internet en {lugar}", "la red está caída", "todo va lento por la red, el ping es alto",
        "no puedo entrar a la intranet desde {lugar}", "sin conexión a internet desde esta mañana",
        "no resuelve las páginas, creo que es el DNS", "la conexión remota se desconecta sola",
        "el cable de red está suelto", "no me asigna dirección ip", "la videollamada se corta por la conexión",
        "no puedo subir archivos a la nube, el internet no avanza", "el switch de {lugar} no responde",
        "se cayó la red en toda {lugar}", "el internet va y viene", "no hay conexión con el servidor de archivos",
        "no puedo navegar pero el wifi sí aparece conectado", "la red de invitados no funciona",
        "mi laptop no detecta ninguna red wifi",
    ],
    "Impresora": [
        "la impresora no imprime", "se atascó el papel en la impresora", "la impresora saca las hojas en blanco",
        "salen rayas negras al imprimir", "no encuentro la impresora de {lugar}", "se acabó el tóner",
        "se acabó la tinta de la impresora", "la impresora aparece sin conexión", "el escáner no funciona",
        "no puedo escanear documentos", "la impresora hace ruido y no jala el papel", "imprime muy lento",
        "la cola de impresión está trabada", "necesito instalar la impresora en mi pc", "sale un error en la impresora",
        "la fotocopiadora de {lugar} no funciona", "la impresión sale borrosa", "la impresora de {lugar} no responde",
        "no imprime a doble cara", "la impresora tiene una luz roja parpadeando", "el papel sale arrugado",
        "no puedo imprimir desde mi celular", "cambiar el cartucho de la impresora", "imprime pero cortado a la mitad",
        "la impresora imprime caracteres raros", "mandé a imprimir y no sale nada", "la multifuncional no copia",
        "falta papel y no sé cómo cambiarlo",
    ],
    "Acceso / Contraseña": [
        "olvidé mi contraseña", "mi usuario está bloqueado", "no puedo iniciar sesión",
        "me pide cambiar la clave y no me deja", "necesito restablecer mi contraseña de {sistema}",
        "no tengo permisos para abrir la carpeta compartida", "necesito acceso a {sistema}",
        "no me llega el código de verificación", "mi cuenta se bloqueó por intentos fallidos",
        "me sale acceso denegado", "no puedo entrar a mi correo", "dice credenciales incorrectas pero la clave es esa",
        "necesito crear un usuario para el nuevo trabajador", "mi contraseña caducó", "no me deja entrar a {sistema}",
        "quiero cambiar mis permisos de solo lectura a edición", "la app de autenticación no funciona",
        "perdí mi celular y no puedo validar mi acceso", "no puedo entrar a mi cuenta", "ya no me deja ingresar",
        "necesito dar de baja el usuario de un ex trabajador", "no recuerdo mi usuario",
        "me pide un token que no tengo", "el acceso a {sistema} dice que no estoy autorizado",
        "necesito permisos de administrador en mi equipo", "mi clave no cumple los requisitos nuevos",
        "me bloquearon la cuenta del dominio", "la cuenta del jefe no deja entrar",
    ],
    "Software": [
        "{programa} se cierra solo", "no puedo instalar {programa} en mi computadora", "excel se queda congelado",
        "sale un error al abrir {sistema}", "necesito actualizar {programa}", "{programa} no abre",
        "{sistema} está muy lento hoy", "la licencia de {programa} ya venció", "sale pantalla azul al abrir {programa}",
        "se cuelga {programa} al guardar", "no puedo abrir un archivo pdf", "el antivirus bloquea {programa}",
        "windows no termina de actualizar", "aparece un mensaje de error al iniciar el programa",
        "word no guarda los cambios", "{sistema} se queda cargando y no avanza", "falló la actualización de {sistema}",
        "el navegador se cierra solo", "necesito instalar {programa}", "excel no reconoce el archivo",
        "la aplicación muestra la pantalla en blanco", "no puedo exportar el reporte desde {sistema}",
        "me sale un mensaje de que falta una dll", "el programa pide reiniciar y se vuelve a abrir igual",
        "no abre el correo de outlook", "{programa} funciona mal después de la última actualización",
        "se me borró un archivo de excel al cerrar", "la macro del excel da error",
    ],
    "Hardware": [
        "la computadora no enciende", "la pantalla de mi laptop parpadea", "el teclado no escribe algunas letras",
        "el mouse no responde", "la laptop se calienta mucho", "la pc se apaga sola", "la computadora hace un ruido fuerte",
        "el monitor no da imagen", "la batería de la laptop dura muy poco", "la laptop no carga",
        "la pc no detecta el disco duro", "se rompió la pantalla", "los parlantes no suenan",
        "el puerto usb no funciona", "el cargador no sirve", "la cámara web no funciona",
        "la computadora se reinicia sola", "el ventilador de la pc hace ruido", "no reconoce los audífonos",
        "algunas teclas están pegadas", "el monitor de {lugar} se ve negro", "la pc de {lugar} no prende",
        "se ve una línea vertical en la pantalla", "el mouse inalámbrico no conecta", "la laptop se cayó y no enciende",
        "el micrófono no capta mi voz", "la pc se queda sin memoria y va muy lenta", "se escucha un pitido al encender la pc",
    ],
}

AREAS = {"Contabilidad": "CONT", "Ventas": "VEN", "Almacén": "ALM", "Recepción": "REC", "RRHH": "RRHH",
         "Gerencia": "GER", "Logística": "LOG", "Atención al cliente": "ATC", "Sistemas": "SIS"}
CONTEXTOS = ["Ya reinicié y sigue igual.", "Me pasó ayer también.", "Tengo una entrega hoy.",
             "Le pasa a otros compañeros del área.", "Antes funcionaba bien.", "Estoy con un cliente esperando.",
             "Ya probé apagar y prender.", "Empezó después del corte de luz.", "No he cambiado nada en mi equipo.",
             "Me urge para el cierre del día."]
CODIGOS = {
    "Red / Internet": ["Error 651", "DNS_PROBE_FINISHED_NO_INTERNET", "ERR_CONNECTION_TIMED_OUT", "sin acceso a internet"],
    "Impresora": ["Error 0x00000709", "estado: sin conexión", "error de papel", "código E-04"],
    "Acceso / Contraseña": ["Error 403", "AADSTS50126", "cuenta bloqueada, evento 4740", "usuario inválido"],
    "Software": ["Error 0x80070005", "código 0xc0000005", "aplicación dejó de funcionar", "Error 1603"],
    "Hardware": ["pitidos al arrancar", "mensaje: no boot device", "luz de carga apagada", "sin señal en el monitor"],
}

CIERRES = ["", "", "", " por favor", ", es urgente", " desde ayer", " desde esta mañana", ", ayuda", " urgente!!",
           " x favor", ", gracias", " otra vez", " de nuevo", ", no sé qué hacer"]
PREFIJOS = ["", "", "", "hola, ", "buenas, ", "oye ", "ayuda: ", "tengo un problema, ", "urgente: ", "hola buen día, "]


def sin_tildes(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def con_ruido(t):
    """Imita a alguien escribiendo rápido: sin tildes, minúsculas, letras cambiadas..."""
    if random.random() < 0.35:
        t = sin_tildes(t)
    if random.random() < 0.30:
        t = t.lower()
    if random.random() < 0.20 and len(t) > 6:  # error de tipeo: intercambiar dos letras
        i = random.randrange(1, len(t) - 2)
        t = t[:i] + t[i + 1] + t[i] + t[i + 2:]
    if random.random() < 0.12:  # abreviaciones comunes
        t = t.replace("computadora", "compu").replace("por favor", "pfv").replace("contraseña", "clave")
    return t


RNG_PRIORIDAD = random.Random(99)  # generador aparte: así los textos no cambian al ajustar prioridades


def prioridad(texto, categoria):
    """Prioridad simulada: reglas por palabras clave + 12% de ruido (como el criterio humano, que no es perfecto)."""
    t = sin_tildes(texto.lower())
    if any(p in t for p in ("urgente", "toda ", "caida", "no enciende", "no prende", "cliente esperando", "cierre")):
        nivel = "Alta"
    elif any(p in t for p in ("instalar", "tinta", "toner", "cartucho", "actualizar", "permisos de", "baja")):
        nivel = "Baja"
    else:
        nivel = "Media"
    if RNG_PRIORIDAD.random() < 0.12:
        nivel = RNG_PRIORIDAD.choice([n for n in ("Alta", "Media", "Baja") if n != nivel])
    return nivel


def main():
    filas = []
    grupo = 0
    for categoria, frases in BASE.items():
        for frase in frases:
            grupo += 1
            vistos = set()
            for _ in range(7):
                t = frase.format(lugar=random.choice(LUGARES), sistema=random.choice(SISTEMAS),
                                 programa=random.choice(PROGRAMAS))
                t = t.replace(" de el ", " del ").replace(" a el ", " al ")
                t = random.choice(PREFIJOS) + t + random.choice(CIERRES)
                if random.random() < 0.30:
                    t += ". " + random.choice(CONTEXTOS)
                if random.random() < 0.22:
                    t += f" ({random.choice(CODIGOS[categoria])})"
                t = con_ruido(t).strip()
                t = t[0].upper() + t[1:] if random.random() < 0.7 else t
                if t not in vistos:
                    vistos.add(t)
                    filas.append([t, categoria, grupo])
    random.shuffle(filas)

    registros = []
    for i, (texto, categoria, g) in enumerate(filas, start=1):
        area = random.choice(list(AREAS))
        mes, dia = random.randint(1, 11), random.randint(1, 28)
        registros.append({
            "id": f"TK-{i:04d}",
            "fecha": f"2026-{mes:02d}-{dia:02d}",
            "area": area,
            "equipo": f"PC-{AREAS[area]}-{random.randint(1, 15):02d}",
            "texto": texto,
            "categoria": categoria,
            "prioridad": prioridad(texto, categoria),
            "grupo": g,
        })
    registros.sort(key=lambda r: r["fecha"])
    with open("datos/tickets.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(registros[0]))
        w.writeheader()
        w.writerows(registros)
    print(f"{len(registros)} tickets simulados en {grupo} frases base -> datos/tickets.csv")


if __name__ == "__main__":
    main()

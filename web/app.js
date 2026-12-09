"use strict";

// --- Configuración -------------------------------------------------------
const ESLOCAL = ["localhost", "127.0.0.1", ""].includes(location.hostname);
const API = ESLOCAL ? window.CONFIG.LOCAL : window.CONFIG.PRODUCCION;
const LIMITE_HISTORIAL = 6;
const CLAVE_HISTORIAL = "clasificador-historial";
const EJEMPLOS = [
  "No hay internet en recepción desde esta mañana",
  "Olvidé mi contraseña del correo",
  "La impresora de contabilidad no imprime",
  "Excel se queda congelado al abrir el archivo",
  "Urgente: la pc de gerencia no prende",
];

// --- Elementos de la página ---------------------------------------------
const $ = (id) => document.getElementById(id);
const formulario = $("formulario"), campoTexto = $("texto"), boton = $("boton");
const estado = $("estado"), estadoTexto = $("estado-texto");

// --- Utilidades ----------------------------------------------------------
async function pedir(ruta, opciones = {}, tiempoMs = 70000) {
  // Render (plan gratis) duerme la API si nadie la usa; despertarla puede tardar ~1 minuto.
  const control = new AbortController();
  const temporizador = setTimeout(() => control.abort(), tiempoMs);
  try {
    const respuesta = await fetch(API + ruta, { ...opciones, signal: control.signal });
    const cuerpo = await respuesta.json().catch(() => ({}));
    if (!respuesta.ok) {
      const detalle = Array.isArray(cuerpo.detail) ? cuerpo.detail.map((d) => d.msg).join(". ") : cuerpo.detail;
      throw new Error(detalle || `La API respondió con el error ${respuesta.status}`);
    }
    return cuerpo;
  } finally {
    clearTimeout(temporizador);
  }
}

function leerHistorial() {
  try { return JSON.parse(localStorage.getItem(CLAVE_HISTORIAL)) || []; } catch { return []; }
}
function guardarHistorial(lista) {
  try { localStorage.setItem(CLAVE_HISTORIAL, JSON.stringify(lista)); } catch { /* sin almacenamiento: no pasa nada */ }
}

// --- Estado de la API ----------------------------------------------------
function marcarEstado(clase, texto) {
  estado.className = "estado " + clase;
  estadoTexto.textContent = texto;
}

async function comprobarApi(intento = 1) {
  try {
    await pedir("/salud", {}, 15000);
    marcarEstado("ok", "API lista");
  } catch {
    if (intento >= 12) return marcarEstado("mal", "No se pudo conectar con la API");
    marcarEstado("", intento === 1 ? "Conectando con la API…" : "Despertando la API (puede tardar hasta 1 minuto)…");
    setTimeout(() => comprobarApi(intento + 1), 5000);
  }
}

// --- Resultado e historial ----------------------------------------------
function mostrarResultado(r) {
  $("error").hidden = true;
  $("r-categoria").textContent = r.categoria;
  const nivel = $("r-prioridad");
  nivel.textContent = r.prioridad;
  nivel.className = "pildora " + r.prioridad;
  const porcentaje = Math.round(r.confianza * 100);
  $("r-confianza").textContent = porcentaje + "%";
  $("r-relleno").style.width = porcentaje + "%";
  $("r-barra").setAttribute("aria-valuenow", porcentaje);
  $("r-aviso").hidden = !r.revisar;
  $("resultado").hidden = false;
}

function mostrarError(mensaje) {
  $("resultado").hidden = true;
  const caja = $("error");
  caja.textContent = mensaje;
  caja.hidden = false;
}

function dibujarHistorial() {
  const lista = leerHistorial();
  const ul = $("historial");
  ul.replaceChildren();
  $("historial-vacio").hidden = lista.length > 0;
  for (const item of lista) {
    const li = document.createElement("li");
    const texto = document.createElement("span");
    texto.className = "texto";
    texto.textContent = item.texto;       // textContent evita inyectar HTML (XSS)
    texto.title = item.texto;
    const meta = document.createElement("span");
    meta.className = "meta";
    const pildora = document.createElement("span");
    pildora.className = "pildora " + item.prioridad;
    pildora.textContent = item.prioridad;
    meta.append(item.categoria + " · " + Math.round(item.confianza * 100) + "%", pildora);
    li.append(texto, meta);
    ul.append(li);
  }
}

function agregarAlHistorial(r) {
  const lista = [r, ...leerHistorial()].slice(0, LIMITE_HISTORIAL);
  guardarHistorial(lista);
  dibujarHistorial();
}

// --- Eventos -------------------------------------------------------------
formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const texto = campoTexto.value.trim();
  if (texto.length < 3) return mostrarError("Escribe al menos 3 caracteres para describir el problema.");
  boton.disabled = true;
  boton.textContent = "Clasificando…";
  try {
    const resultado = await pedir("/clasificar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ texto }),
    });
    mostrarResultado(resultado);
    agregarAlHistorial(resultado);
    marcarEstado("ok", "API lista");
  } catch (error) {
    const sinRed = error.name === "AbortError" || error instanceof TypeError;
    mostrarError(sinRed
      ? "No se pudo conectar con la API. Si está dormida, espera un minuto y vuelve a intentar."
      : error.message);
  } finally {
    boton.disabled = false;
    boton.textContent = "Clasificar";
  }
});

campoTexto.addEventListener("input", () => {
  $("contador").textContent = `${campoTexto.value.length} / 1000`;
});

for (const frase of EJEMPLOS) {
  const chip = document.createElement("button");
  chip.type = "button";
  chip.className = "chip";
  chip.textContent = frase;
  chip.addEventListener("click", () => {
    campoTexto.value = frase;
    campoTexto.dispatchEvent(new Event("input"));
    campoTexto.focus();
  });
  $("ejemplos").append(chip);
}

$("enlace-docs").href = API + "/docs";
dibujarHistorial();
comprobarApi();

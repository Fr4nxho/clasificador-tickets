"use strict";

// --- Configuración -------------------------------------------------------
const ESLOCAL = ["localhost", "127.0.0.1", ""].includes(location.hostname);
const API = ESLOCAL ? window.CONFIG.LOCAL : window.CONFIG.PRODUCCION;
const CLAVE_BANDEJA = "clasificador-bandeja";
const LIMITE_BANDEJA = 200;
const PRIORIDADES = ["Alta", "Media", "Baja"];
const COLOR_CATEGORIA = {
  "Acceso / Contraseña": "c1", "Hardware": "c2", "Impresora": "c3", "Red / Internet": "c4", "Software": "c5",
};
const CATEGORIAS = Object.keys(COLOR_CATEGORIA);   // deben coincidir con las de la API (GET /categorias)
const VISTAS = { clasificar: "Clasificar", bandeja: "Bandeja", metricas: "Métricas", acerca: "Acerca del proyecto" };
const EJEMPLOS = [
  "No hay internet en recepción desde esta mañana",
  "Olvidé mi contraseña del correo",
  "La impresora de contabilidad no imprime",
  "Excel se queda congelado al abrir el archivo",
  "Urgente: la pc de gerencia no prende",
];

// --- Utilidades ----------------------------------------------------------
const $ = (id) => document.getElementById(id);
function el(etiqueta, clase, texto) {
  // Siempre textContent: así lo que escribe el usuario nunca se interpreta como HTML (XSS).
  const nodo = document.createElement(etiqueta);
  if (clase) nodo.className = clase;
  if (texto !== undefined) nodo.textContent = texto;
  return nodo;
}
const porcentaje = (v) => Math.round(v * 100);
const porcentaje1 = (v) => (v * 100).toFixed(1).replace(".", ",") + " %";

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

// --- Bandeja (se guarda solo en este navegador) -------------------------
function leerBandeja() {
  try { return JSON.parse(localStorage.getItem(CLAVE_BANDEJA)) || []; } catch { return []; }
}
function guardarBandeja(lista) {
  try { localStorage.setItem(CLAVE_BANDEJA, JSON.stringify(lista)); } catch { /* sin almacenamiento: no pasa nada */ }
}
function agregarTicket(r) {
  const lista = leerBandeja();
  const siguiente = lista.reduce((m, t) => Math.max(m, parseInt(String(t.id).slice(3), 10) || 0), 0) + 1;
  const ticket = { id: "TK-" + String(siguiente).padStart(3, "0"), fecha: new Date().toISOString(), ...r };
  guardarBandeja([ticket, ...lista].slice(0, LIMITE_BANDEJA));
  actualizarTotal();
  dibujarRecientes();
  return ticket;
}
function actualizarTicket(id, cambios) {
  guardarBandeja(leerBandeja().map((t) => (t.id === id ? { ...t, ...cambios } : t)));
}
function actualizarTotal() {
  $("total-chip").textContent = leerBandeja().length;
}

// --- Estado de la API ----------------------------------------------------
function marcarEstado(clase, texto) {
  $("estado").className = "estado " + clase;
  $("estado-texto").textContent = texto;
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

// --- Navegación entre pestañas ------------------------------------------
function irA() {
  const pedida = location.hash.slice(1);
  const vista = VISTAS[pedida] ? pedida : "clasificar";
  for (const seccion of document.querySelectorAll(".vista")) {
    seccion.hidden = seccion.id !== "vista-" + vista;
  }
  for (const enlace of document.querySelectorAll(".riel a[data-vista]")) {
    if (enlace.dataset.vista === vista) enlace.setAttribute("aria-current", "page");
    else enlace.removeAttribute("aria-current");
  }
  $("titulo-vista").textContent = VISTAS[vista];
  document.title = VISTAS[vista] + " · Clasificador de tickets";
  if (vista === "bandeja") dibujarBandeja();
  if (vista === "metricas") dibujarMetricas();
}

// --- Vista Clasificar ----------------------------------------------------
function ponerBarra(idBarra, valor) {
  $(idBarra).style.width = porcentaje(valor) + "%";
}
function mostrarResultado(r) {
  $("error").hidden = true;
  $("r-categoria").textContent = r.categoria;
  const nivel = $("r-prioridad");
  nivel.textContent = r.prioridad;
  nivel.className = "pildora " + r.prioridad;
  $("r-conf-cat").textContent = porcentaje(r.confianza) + "%";
  ponerBarra("r-barra-cat", r.confianza);
  $("r-conf-pri").textContent = porcentaje(r.confianza_prioridad) + "%";
  ponerBarra("r-barra-pri", r.confianza_prioridad);
  $("r-aviso").hidden = !r.revisar;
  $("r-gracias").hidden = true;
  dibujarPalabras("r-pal-cat", r.explicacion);
  dibujarPalabras("r-pal-pri", r.explicacion_prioridad);
  $("resultado").hidden = false;
}
function dibujarPalabras(idContenedor, lista) {
  const caja = $(idContenedor);
  caja.replaceChildren();
  if (!lista || lista.length === 0) {
    caja.append(el("span", "suave pequeno", "El modelo no reconoció palabras que haya visto al entrenar."));
    return;
  }
  const maximo = Math.max(...lista.map((p) => p.peso));
  for (const p of lista) {
    const chip = el("span", "palabra");
    chip.style.setProperty("--peso", (p.peso / maximo).toFixed(2));   // más peso = color más intenso
    chip.title = `Explica el ${porcentaje(p.peso)} % de la decisión`;
    chip.append(p.palabra, el("small", "", " " + porcentaje(p.peso) + "%"));
    caja.append(chip);
  }
}
function mostrarError(mensaje) {
  $("resultado").hidden = true;
  const caja = $("error");
  caja.textContent = mensaje;
  caja.hidden = false;
}
function dibujarRecientes() {
  const lista = leerBandeja().slice(0, 4);
  const ul = $("recientes");
  ul.replaceChildren();
  $("recientes-vacio").hidden = lista.length > 0;
  for (const t of lista) {
    const li = el("li");
    const texto = el("span", "texto", t.texto);
    texto.title = t.texto;
    const meta = el("span", "meta");
    meta.append(t.categoria, el("span", "pildora " + t.prioridad, t.prioridad));
    li.append(texto, meta);
    ul.append(li);
  }
}

// --- Vista Bandeja -------------------------------------------------------
let filtro = "Todos";
let busqueda = "";
let orden = "recientes";

function coincide(t) {
  if (filtro === "Revisar" && !t.revisar) return false;
  if (PRIORIDADES.includes(filtro) && t.prioridad !== filtro) return false;
  if (busqueda && !(t.texto + " " + t.categoria + " " + t.id).toLowerCase().includes(busqueda)) return false;
  return true;
}
function barraConfianza(valor) {
  const barra = el("div", "barra");
  const relleno = el("div");
  relleno.style.width = porcentaje(valor) + "%";
  barra.append(relleno);
  return barra;
}
function tarjeta(t) {
  const art = el("article", "ticket");
  const cab = el("div", "ticket-cab");
  cab.append(el("span", "etiqueta-cat " + (COLOR_CATEGORIA[t.categoria] || "c0"), t.categoria),
             el("span", "prio-txt " + t.prioridad, t.prioridad));
  const texto = el("h3", "ticket-texto", t.texto);
  const conf = el("div", "ticket-conf");
  const a = el("div"); a.append(el("span", "", "Categoría " + porcentaje(t.confianza) + "%"), barraConfianza(t.confianza));
  const b = el("div"); b.append(el("span", "", "Prioridad " + porcentaje(t.confianza_prioridad) + "%"), barraConfianza(t.confianza_prioridad));
  conf.append(a, b);
  const claves = (t.explicacion || []).slice(0, 3).map((p) => p.palabra).join(" · ");
  const pie = el("div", "ticket-pie");
  const fecha = new Date(t.fecha).toLocaleString("es-PE", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" });
  const izq = el("span", "", fecha);
  const der = el("span");
  if (t.revisar) der.append(el("span", "revisar-chip", "Revisar"), " ");
  if (t.correccion) {
    const chip = el("span", "corregido-chip", "Corregido");
    chip.title = `Corregido a: ${t.correccion.categoria} · ${t.correccion.prioridad}`;
    der.append(chip, " ");
  } else {
    const boton = el("button", "enlace-boton", "Corregir");
    boton.type = "button";
    boton.addEventListener("click", () => abrirCorreccion(t));
    der.append(boton, " ");
  }
  der.append(el("span", "id-chip", t.id));
  pie.append(izq, der);
  art.append(cab, texto);
  if (claves) art.append(el("p", "ticket-claves", "Palabras clave: " + claves));
  if (t.correccion) art.append(el("p", "ticket-corregido", `Corregido a: ${t.correccion.categoria} · ${t.correccion.prioridad}`));
  art.append(conf, pie);
  return art;
}
function dibujarBandeja() {
  const todos = leerBandeja();
  const conteos = { Alta: 0, Media: 0, Baja: 0, Revisar: 0, Todos: todos.length };
  for (const t of todos) {
    if (conteos[t.prioridad] !== undefined) conteos[t.prioridad]++;
    if (t.revisar) conteos.Revisar++;
  }
  for (const clave of Object.keys(conteos)) $("n-" + clave).textContent = conteos[clave];
  for (const f of document.querySelectorAll(".ficha")) f.classList.toggle("activa", f.dataset.filtro === filtro);

  const visibles = todos.filter(coincide);
  if (orden === "prioridad") {
    visibles.sort((x, y) => PRIORIDADES.indexOf(x.prioridad) - PRIORIDADES.indexOf(y.prioridad));
  }
  const contenedor = $("tarjetas");
  contenedor.replaceChildren(...visibles.map(tarjeta));
  const vacia = $("bandeja-vacia");
  vacia.hidden = visibles.length > 0;
  vacia.textContent = todos.length === 0
    ? "Tu bandeja está vacía. Clasifica un ticket y aparecerá aquí."
    : "Ningún ticket coincide con el filtro.";
  contenedor.hidden = visibles.length === 0;
}

// --- Vista Métricas ------------------------------------------------------
let metricas;   // undefined = sin pedir, null = no disponible
async function cargarMetricas() {
  if (metricas !== undefined) return metricas;
  try {
    const r = await fetch("metricas.json");
    metricas = r.ok ? await r.json() : null;
  } catch { metricas = null; }
  return metricas;
}
function filaBarra(etiqueta, valor, texto, color) {
  const fila = el("div", "fila-barra");
  const barra = el("div", "barra");
  const relleno = el("div");
  relleno.style.width = Math.max(0, Math.min(100, valor * 100)) + "%";
  if (color) relleno.style.background = color;
  barra.append(relleno);
  const etq = el("span", "etq", etiqueta);
  etq.title = etiqueta;
  fila.append(etq, barra, el("span", "val", texto));
  return fila;
}
function colorF1(v) {
  return v >= 0.75 ? "var(--turquesa)" : v >= 0.6 ? "var(--oliva)" : "var(--coral)";
}
function kpi(valor, rotulo) {
  const k = el("div", "kpi");
  k.append(el("p", "valor", valor), el("p", "rotulo", rotulo));
  return k;
}
function contar(lista, campo) {
  const m = new Map();
  for (const t of lista) m.set(t[campo], (m.get(t[campo]) || 0) + 1);
  return [...m.entries()].sort((a, b) => b[1] - a[1]);
}
async function dibujarMetricas() {
  const datos = await cargarMetricas();
  const kpis = $("kpis"), fc = $("f1-categoria"), fp = $("f1-prioridad");
  if (datos) {
    kpis.replaceChildren(
      kpi(porcentaje1(datos.categoria.precision), "Precisión en categoría"),
      kpi(porcentaje1(datos.prioridad.precision), "Precisión en prioridad"),
      kpi(String(datos.n_tickets), "Tickets de entrenamiento"),
      kpi(String(datos.n_frases_base), "Frases base distintas"),
    );
    fc.replaceChildren(...Object.entries(datos.categoria.f1_por_clase)
      .map(([c, v]) => filaBarra(c, v, v.toFixed(2).replace(".", ","), colorF1(v))));
    fp.replaceChildren(...PRIORIDADES.filter((c) => c in datos.prioridad.f1_por_clase)
      .map((c) => { const v = datos.prioridad.f1_por_clase[c]; return filaBarra(c, v, v.toFixed(2).replace(".", ","), colorF1(v)); }));
  } else {
    kpis.replaceChildren();
    for (const caja of [fc, fp]) caja.replaceChildren(el("p", "suave pequeno", "No se pudieron cargar las métricas del modelo."));
  }

  pedir("/correcciones/resumen", {}, 8000).then((d) => {   // sin bloquear: la API puede estar dormida
    if ($("vista-metricas").hidden) return;
    for (const viejo of kpis.querySelectorAll(".kpi-correcciones")) viejo.remove();
    const nuevo = kpi(String(d.total), "Correcciones recibidas");
    nuevo.classList.add("kpi-correcciones");
    kpis.append(nuevo);
  }).catch(() => {});

  const mis = leerBandeja();
  const mc = $("mis-categorias"), mp = $("mis-prioridades"), conf = $("mis-confianza");
  if (mis.length === 0) {
    for (const caja of [mc, mp]) caja.replaceChildren(el("p", "suave pequeno", "Aún no hay tickets. Clasifica algunos y verás aquí cómo se reparten."));
    conf.textContent = "";
    return;
  }
  mc.replaceChildren(...contar(mis, "categoria").map(([c, n]) => filaBarra(c, n / mis.length, String(n))));
  mp.replaceChildren(...PRIORIDADES.map((p) => {
    const n = mis.filter((t) => t.prioridad === p).length;
    const color = { Alta: "var(--coral)", Media: "var(--oliva)", Baja: "var(--turquesa)" }[p];
    return filaBarra(p, n / mis.length, String(n), color);
  }));
  const media = mis.reduce((s, t) => s + t.confianza, 0) / mis.length;
  conf.textContent = `Confianza media en la categoría: ${porcentaje(media)} % · ${mis.filter((t) => t.revisar).length} ticket(s) por revisar.`;
}

// --- Corrección ----------------------------------------------------------
let ultimoTicket = null;       // el ticket recién clasificado (lo corrige el botón del resultado)
let ticketACorregir = null;

function abrirCorreccion(ticket) {
  ticketACorregir = ticket;
  $("c-texto").textContent = "«" + ticket.texto + "»";
  const actual = ticket.correccion || ticket;      // se parte de lo que dijo el modelo
  $("c-categoria").value = actual.categoria;
  $("c-prioridad").value = actual.prioridad;
  $("c-error").hidden = true;
  $("dialogo").showModal();
}
for (const c of CATEGORIAS) { const o = el("option", "", c); o.value = c; $("c-categoria").append(o); }
for (const p of PRIORIDADES) { const o = el("option", "", p); o.value = p; $("c-prioridad").append(o); }
$("c-cancelar").addEventListener("click", () => $("dialogo").close());
$("r-corregir").addEventListener("click", () => { if (ultimoTicket) abrirCorreccion(ultimoTicket); });

$("form-corregir").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const ticket = ticketACorregir;
  if (!ticket) return;
  const correccion = { categoria: $("c-categoria").value, prioridad: $("c-prioridad").value };
  $("c-enviar").disabled = true;
  $("c-enviar").textContent = "Enviando…";
  try {
    await pedir("/correcciones", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ texto: ticket.texto, ...correccion }),
    });
    actualizarTicket(ticket.id, { correccion });
    if (ultimoTicket && ultimoTicket.id === ticket.id) ultimoTicket.correccion = correccion;
    $("dialogo").close();
    $("r-gracias").hidden = !(ultimoTicket && ultimoTicket.id === ticket.id && !$("resultado").hidden);
    dibujarRecientes();
    if (!$("vista-bandeja").hidden) dibujarBandeja();
  } catch (error) {
    const sinRed = error.name === "AbortError" || error instanceof TypeError;
    $("c-error").textContent = sinRed ? "No se pudo conectar con la API. Intenta de nuevo en un minuto." : error.message;
    $("c-error").hidden = false;
  } finally {
    $("c-enviar").disabled = false;
    $("c-enviar").textContent = "Enviar corrección";
  }
});

// --- Eventos -------------------------------------------------------------
$("formulario").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const texto = $("texto").value.trim();
  if (texto.length < 3) return mostrarError("Escribe al menos 3 caracteres para describir el problema.");
  $("boton").disabled = true;
  $("boton").textContent = "Clasificando…";
  try {
    const resultado = await pedir("/clasificar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ texto }),
    });
    mostrarResultado(resultado);
    ultimoTicket = agregarTicket(resultado);
    marcarEstado("ok", "API lista");
  } catch (error) {
    const sinRed = error.name === "AbortError" || error instanceof TypeError;
    mostrarError(sinRed
      ? "No se pudo conectar con la API. Si está dormida, espera un minuto y vuelve a intentar."
      : error.message);
  } finally {
    $("boton").disabled = false;
    $("boton").textContent = "Clasificar";
  }
});

$("texto").addEventListener("input", () => {
  $("contador").textContent = `${$("texto").value.length} / 1000 · Ctrl + Enter para enviar`;
});
$("texto").addEventListener("keydown", (e) => {
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) $("formulario").requestSubmit();
});

for (const frase of EJEMPLOS) {
  const chip = el("button", "chip", frase);
  chip.type = "button";
  chip.addEventListener("click", () => {
    $("texto").value = frase;
    $("texto").dispatchEvent(new Event("input"));
    $("texto").focus();
  });
  $("ejemplos").append(chip);
}

for (const f of document.querySelectorAll(".ficha")) {
  f.addEventListener("click", () => { filtro = f.dataset.filtro; dibujarBandeja(); });
}
$("busqueda").addEventListener("input", (e) => { busqueda = e.target.value.trim().toLowerCase(); dibujarBandeja(); });
$("orden").addEventListener("change", (e) => { orden = e.target.value; dibujarBandeja(); });

let temporizadorVaciar;
$("vaciar").addEventListener("click", (e) => {
  const boton = e.currentTarget;
  if (boton.dataset.confirmar !== "1") {
    boton.dataset.confirmar = "1";
    boton.textContent = "¿Seguro? Clic otra vez";
    clearTimeout(temporizadorVaciar);
    temporizadorVaciar = setTimeout(() => { boton.dataset.confirmar = ""; boton.textContent = "Vaciar bandeja"; }, 3000);
    return;
  }
  clearTimeout(temporizadorVaciar);
  boton.dataset.confirmar = "";
  boton.textContent = "Vaciar bandeja";
  guardarBandeja([]);
  actualizarTotal();
  dibujarRecientes();
  dibujarBandeja();
});

// --- Apariencia (color y modo claro/oscuro, guardados en este navegador) ---
function marcarTema() {
  const actual = document.documentElement.dataset.tema;
  for (const b of document.querySelectorAll(".tema")) b.setAttribute("aria-pressed", String(b.dataset.tema === actual));
}
function guardarPreferencia(clave, valor) {
  try { localStorage.setItem("clasificador-" + clave, valor); } catch { /* sin almacenamiento: no pasa nada */ }
}
for (const b of document.querySelectorAll(".tema")) {
  b.addEventListener("click", () => {
    document.documentElement.dataset.tema = b.dataset.tema;
    guardarPreferencia("tema", b.dataset.tema);
    marcarTema();
  });
}
$("modo").addEventListener("click", () => {
  const nuevo = document.documentElement.dataset.modo === "oscuro" ? "claro" : "oscuro";
  document.documentElement.dataset.modo = nuevo;
  guardarPreferencia("modo", nuevo);
});
marcarTema();

window.addEventListener("hashchange", irA);
$("enlace-docs").href = API + "/docs";
actualizarTotal();
dibujarRecientes();
irA();
comprobarApi();

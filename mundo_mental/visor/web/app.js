// Visor de Mundo Mental: une los datos reales (estructura del código, estado de las mentes y pulso de eventos)
// con el cerebro 3D, los paneles y el sonido.

import { REGIONES, generarCerebro, colocarFunciones, colocarRecuerdos, curvaConexion, generarDendritas, bezier, hashTexto } from "./cerebro.js";
import { Render, CALIDADES } from "./render.js";
import { Sonido } from "./sonido.js";

const $ = (id) => document.getElementById(id);
const TOKEN = document.querySelector('meta[name="token"]').content;
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const R = { modelo: 0, corazon: 1, evaluador: 2, escaner: 3, memoria: 4, autoridad: 5, daemon: 6, guardian: 7 };
const AZUL = [0.22, 0.66, 1.0], BLANCO = [0.82, 0.96, 1.0], VIOLETA = [0.56, 0.40, 1.0], ROJO = [1.0, 0.24, 0.38], MENTA = [0.50, 1.0, 0.92];
const PASOS = ["Memoria", "Modelo", "Evaluación", "Confirmación", "Escritura", "Tests"];
const ESTADO = { normal: 0, operable: 1, reforma: 2, optimizada: 3, rechazada: 4, seleccion: 5 };

const E = {
  render: null, cerebro: null, sonido: new Sonido(),
  estructura: null, funciones: [], porNombre: new Map(), estadoFuncion: new Map(),
  recuerdos: [], nFunc: 0, reformas: [],
  impulso: new Float32Array(8), sostenida: new Uint8Array(8), accion: new Array(8).fill(""),
  foco: null, seleccion: -1, sobre: -1,
  cola: [], historial: [], cursores: null, proximo: 0, repitiendo: 0,
  estado: null, tarea: null, conectado: false, dentro: false,
  // Vida del código: cuándo nació cada función (id → instante) y las que se están apagando.
  nacimiento: new Map(), fantasmas: [], aristasVistas: null, recuerdosVistos: null,
  somaInfo: [], salen: [], entran: [], curvas: new Map(),
  viajados: new WeakSet(), ultimoSuceso: 0,
  // Tráfico real: llamadas medidas en los procesos de Mundo Mental, pendientes de dibujar.
  porId: new Map(), pendientes: new Map(), activaciones: new Map(), aprendidas: new Map(), vuelos: [],
  actividadDe: {}, rehacerConexiones: 0, proximaEtiqueta: 0, llamadasVistas: 0,
};

// ------------------------------------------------------------------ red

async function api(ruta) {
  const r = await fetch(ruta, { cache: "no-store" });
  if (!r.ok) throw new Error(`${ruta}: ${r.status}`);
  return r.json();
}

async function accion(cuerpo) {
  const r = await fetch("/api/accion", { method: "POST", headers: { "Content-Type": "application/json", "X-Token": TOKEN }, body: JSON.stringify(cuerpo) });
  return r.json().catch(() => ({ ok: false, error: "respuesta inválida" }));
}

// ------------------------------------------------------------------ estructura → neuronas

function cargarEstructura(estructura, animar = false) {
  const antes = E.estructura;
  const ahora = E.render.tiempo;
  const viejas = new Map();
  if (antes) E.funciones.forEach((f, i) => viejas.set(f.id, { f, pos: E.render.somas[i] && E.render.somas[i].pos, region: E.render.somas[i] && E.render.somas[i].region }));
  E.estructura = estructura;
  E.funciones = estructura.funciones;
  E.nFunc = E.funciones.length;
  E.porNombre.clear();
  E.funciones.forEach((f, i) => {
    if (!E.porNombre.has(f.nombre)) E.porNombre.set(f.nombre, []);
    E.porNombre.get(f.nombre).push(i);
  });
  E.porId = new Map(E.funciones.map((f, i) => [f.id, i]));
  E.salen = E.funciones.map(() => []);
  E.entran = E.funciones.map(() => []);
  for (const [i, j] of estructura.aristas) { E.salen[i].push(j); E.entran[j].push(i); }

  // Qué ha cambiado en el proyecto desde la revisión anterior.
  const cambios = { nuevas: [], modificadas: [], eliminadas: [] };
  if (antes && animar) {
    const actuales = new Set();
    E.funciones.forEach((f, i) => {
      actuales.add(f.id);
      const v = viejas.get(f.id);
      if (!v) { cambios.nuevas.push(i); E.nacimiento.set(f.id, ahora + 0.15 * Math.min(8, cambios.nuevas.length - 1)); }
      else if (f.huella && v.f.huella && f.huella !== v.f.huella) cambios.modificadas.push(i);
    });
    for (const [id, v] of viejas) {
      if (actuales.has(id) || !v.pos) continue;
      cambios.eliminadas.push(v.f);
      E.fantasmas.push({ pos: v.pos, region: v.region, tipo: 0, tam: 6, semilla: 0.5, estado: 0, muerte: ahora, nombre: v.f.nombre });
    }
  }
  reconstruirSomas(animar);
  $("proyecto").textContent = estructura.raices.map((r) => r.ruta).join("  +  ");
  if (antes && animar) anunciarCambios(cambios);
}

// Cada función es una neurona; cada llamada, una conexión con su curva anatómica (la misma que recorren los impulsos).
function reconstruirSomas(animar = false) {
  const ahora = E.render.tiempo;
  const posiciones = colocarFunciones(E.cerebro, E.estructura);
  const reciente = (t) => (t && ahora - t < 3 ? t : 0);
  const lista = E.funciones.map((f, i) => {
    const semilla = (hashTexto(f.id) % 1000) / 1000;
    const lineas = f.lineas || Math.max(1, (f.fin || f.linea) - f.linea + 1);
    // Matiz: cian para las que orquestan (muchas llamadas), índigo para las que calculan (bucles); con un toque propio.
    const llamadas = f.llamadas || 0, bucles = 2 * (f.bucles || 0);
    const matiz = Math.max(0, Math.min(1, 0.5 + 0.5 * (llamadas - bucles) / (llamadas + bucles + 1) + (semilla - 0.5) * 0.24));
    return {
      pos: posiciones[i].pos, region: posiciones[i].region, tipo: 0,
      // Tamaño por la longitud del código, en escala logarítmica: se distingue una función de 3 líneas de una de
      // 150 sin que las grandes tapen nada; el sombreador garantiza un mínimo visible.
      tam: 2.6 + 1.25 * Math.log2(1 + lineas), semilla, matiz,
      ritmo: f.ritmo, periodo: 2.6 + 0.9 * Math.log2(1 + lineas),
      estado: E.estadoFuncion.get(f.id) ?? (f.operable ? ESTADO.operable : ESTADO.normal),
      nac: reciente(E.nacimiento.get(f.id)),
    };
  });
  E.somaInfo = posiciones;
  const posRec = colocarRecuerdos(E.cerebro, E.recuerdos);
  E.recuerdos.forEach((r, i) => {
    lista.push({
      pos: posRec[i].pos, region: 4, tipo: r.categoria === "optimizacion" ? 1 : 2,
      tam: 2.0 + Math.min(1, r.relevancia || 0) * 1.2, semilla: (hashTexto(String(r.id)) % 1000) / 1000, estado: 0,
      nac: reciente(E.nacimiento.get("recuerdo:" + r.id)),
    });
    E.somaInfo.push(posRec[i]);
  });
  E.fantasmas = E.fantasmas.filter((g) => ahora - g.muerte < 2.5);
  for (const g of E.fantasmas) lista.push(g);
  const dendritas = generarDendritas(posiciones, E.funciones);
  E.render.cargarSomas(lista, dendritas);
  construirLineas();

  construirConexiones(animar);
  if (E.seleccion >= lista.length) E.seleccion = -1;
}

// Más líneas reales (cada una es algo que existe en el código o en la memoria):
// - hilos: cada módulo, un hilo que pasa por sus funciones en el orden en que están escritas en el archivo;
// - memorias: cada recuerdo de la biblioteca, unido a la función de la que habla (si esa función está a la vista).
function construirLineas() {
  const porArchivo = new Map();
  E.funciones.forEach((f, i) => {
    if (!E.somaInfo[i]) return;
    let l = porArchivo.get(f.archivo);
    if (!l) porArchivo.set(f.archivo, (l = []));
    l.push(i);
  });
  const hilos = [];
  for (const indices of porArchivo.values()) {
    if (indices.length < 2) continue;
    indices.sort((x, y) => E.funciones[x].linea - E.funciones[y].linea);
    hilos.push({ pts: indices.map((i) => E.somaInfo[i].pos), region: E.somaInfo[indices[0]].region });
  }
  const porNombre = new Map();
  E.funciones.forEach((f, i) => {
    if (!porNombre.has(f.nombre)) porNombre.set(f.nombre, i);
    const corto = f.nombre.split(".").pop();
    if (!porNombre.has(corto)) porNombre.set(corto, i);
  });
  const memorias = [];
  E.curvasRecuerdo = new Map();
  E.recuerdos.forEach((r, n) => {
    const i = r.funcion ? porNombre.get(r.funcion) ?? porNombre.get(String(r.funcion).split(".").pop()) : undefined;
    const m = E.somaInfo[E.nFunc + n];
    if (i === undefined || !m || !E.somaInfo[i]) return;
    const curva = curvaConexion(E.cerebro, m, E.somaInfo[i]);
    E.curvasRecuerdo.set(n, curva);
    memorias.push({ curva, region: 4 });
  });
  E.render.cargarLineas({ hilos, memorias });
}

// Conexiones: las del grafo de llamadas estático y las aprendidas en ejecución (llamadas reales que el análisis estático
// no ve, como `self.modelo.generar`). Nacen creciendo desde quien llama; las que desaparecen se retiran.
function construirConexiones(animar = false) {
  const ahora = E.render.tiempo;
  const id = (i) => E.funciones[i].id;
  const claves = new Map();
  const conexiones = [];
  E.curvas.clear();
  const pares = E.estructura.aristas.map(([i, j]) => [i, j, false]);
  for (const [clave] of E.aprendidas) {
    const [a, b] = clave.split(">");
    const i = E.porId.get(a), j = E.porId.get(b);
    if (i !== undefined && j !== undefined) pares.push([i, j, true]);
  }
  for (const [i, j, aprendida] of pares) {
    const a = E.somaInfo[i], b = E.somaInfo[j];
    if (!a || !b || E.curvas.has(i + ">" + j)) continue;
    const curva = curvaConexion(E.cerebro, a, b);
    E.curvas.set(i + ">" + j, curva);
    const clave = id(i) + ">" + id(j);
    let nac = 0;
    const vieja = E.aristasVistas && E.aristasVistas.get(clave);
    if (animar && E.aristasVistas && !vieja) {
      const tardia = Math.max(E.nacimiento.get(id(i)) || 0, E.nacimiento.get(id(j)) || 0);
      nac = Math.max(ahora, tardia) + (aprendida ? 0.05 : 0.5);
    } else if (vieja && vieja.nac && ahora - vieja.nac < 2) nac = vieja.nac; // sigue creciendo aunque se recargue
    const cruza = a.lado && b.lado && a.lado !== b.lado;
    const col = aprendida ? [0.55, 0.88, 1.0] : a.modulo === b.modulo ? [0.14, 0.52, 1.0] : cruza ? [0.36, 0.80, 1.0] : [0.18, 0.66, 1.0];
    const conexion = { curva, region: a.region, nac, muerte: 0, col };
    claves.set(clave, conexion);
    conexiones.push(conexion);
  }
  // Las conexiones que ya no existen se retiran hacia quien llamaba (siguen en el búfer hasta la próxima carga).
  if (animar && E.aristasVistas) {
    for (const [clave, vieja] of E.aristasVistas) {
      if (claves.has(clave) || vieja.muerte) continue;
      conexiones.push({ ...vieja, nac: 0, muerte: ahora });
    }
  }
  E.aristasVistas = claves;
  E.render.cargarConexiones(conexiones);
}

function anunciarCambios({ nuevas, modificadas, eliminadas }) {
  const rd = E.render, t = Date.now() / 1000;
  const fila = (texto, clase, soma = -1) => anotar({ t }, { texto, clase, region: -1, soma }, false);
  nuevas.slice(0, 12).forEach((i) => {
    const f = E.funciones[i];
    fila(`Nace <b>${esc(f.nombre)}</b> <span class="tenue">${esc(f.archivo)}:${f.linea}</span>`, "bien", i);
    rastro(i, (E.nacimiento.get(f.id) || rd.tiempo) - rd.tiempo + 0.3, "nace");
  });
  if (nuevas.length > 12) fila(`…y ${nuevas.length - 12} funciones nuevas más`, "bien");
  modificadas.slice(0, 8).forEach((i, k) => {
    const f = E.funciones[i];
    fila(`Cambia <b>${esc(f.nombre)}</b> <span class="tenue">${esc(f.archivo)}</span>`, "", i);
    rd.dispararSoma(i, k * 0.1);
    rd.onda(rd.somas[i].pos, k * 0.1);
    // Quien la llama queda afectado: se resaltan esas conexiones (no viaja nada: no hubo llamada).
    if (k === 0) rd.resaltar(E.entran[i].map((j) => curvaEntre(j, i)), 3);
    rastro(i, k * 0.1, "cambia");
  });
  eliminadas.slice(0, 8).forEach((f) => fila(`Se apaga <b>${esc(f.nombre)}</b> <span class="tenue">${esc(f.archivo)}</span>`, "gris"));
  if (nuevas.length || modificadas.length || eliminadas.length) {
    E.sonido.recuerdo();
    // Los fantasmas y las conexiones retiradas se borran cuando terminan de apagarse.
    if (eliminadas.length) setTimeout(() => reconstruirSomas(false), 2600);
  }
}

// ------------------------------------------------------------------ caminos reales por el grafo de llamadas

// Función del propio Mundo Mental por su nombre calificado (`Corazon._proponer`), o -1 si no está a la vista.
function funcionMM(nombre) {
  const lista = E.porNombre.get(nombre);
  if (!lista) return -1;
  for (const i of lista) if (E.funciones[i].raiz === "proyecto" && E.funciones[i].archivo.startsWith("mundo_mental/")) return i;
  return -1;
}

function delModulo(base) {
  const sufijo = "/" + base + ".py", fuera = [];
  E.funciones.forEach((f, i) => { if (f.raiz === "proyecto" && f.archivo.startsWith("mundo_mental/") && f.archivo.endsWith(sufijo)) fuera.push(i); });
  return fuera;
}

// Un punto de paso: "#" (la función del suceso), "@modulo" (cualquier función de ese módulo) o un nombre calificado.
function resolver(paso, objetivo) {
  if (paso === "#") return objetivo >= 0 ? [objetivo] : null;
  if (paso[0] === "@") { const l = delModulo(paso.slice(1)); return l.length ? l : null; }
  const i = funcionMM(paso);
  return i >= 0 ? [i] : null;
}

// Camino más corto de unas funciones a otras por llamadas reales: primero en el sentido de la llamada, luego al
// revés (una respuesta que vuelve) y, si no, en cualquier sentido. null si no hay camino.
function camino(origenes, destinos, profundidad = 6) {
  const meta = new Set(destinos);
  const rehacer = (u, previo) => { const c = [u]; for (let p = previo.get(u); p >= 0; p = previo.get(p)) c.push(p); return c.reverse(); };
  for (const modo of ["llama", "vuelve", "cualquiera"]) {
    const previo = new Map(origenes.map((o) => [o, -1]));
    let frente = origenes.slice();
    for (let d = 0; d <= profundidad && frente.length; d++) {
      const siguiente = [];
      for (const u of frente) {
        if (meta.has(u)) return rehacer(u, previo);
        const vecinos = modo === "llama" ? E.salen[u] : modo === "vuelve" ? E.entran[u] : E.salen[u].concat(E.entran[u]);
        for (const v of vecinos) if (!previo.has(v)) { previo.set(v, u); siguiente.push(v); }
      }
      frente = siguiente;
    }
  }
  return null;
}

// Curva de u a v: la de su conexión si la hay (al revés si se recorre de vuelta) o una nueva con la misma lógica.
function curvaEntre(u, v) {
  const ida = E.curvas.get(u + ">" + v);
  if (ida) return ida;
  const vuelta = E.curvas.get(v + ">" + u);
  if (vuelta) return [vuelta[3], vuelta[2], vuelta[1], vuelta[0]];
  return curvaConexion(E.cerebro, E.somaInfo[u], E.somaInfo[v]);
}

const _q = [0, 0, 0], _r = [0, 0, 0];
function largoCurva(c) {
  let l = 0;
  bezier(c[0], c[1], c[2], c[3], 0, _q);
  for (let k = 1; k <= 6; k++) {
    bezier(c[0], c[1], c[2], c[3], k / 6, _r);
    l += Math.hypot(_r[0] - _q[0], _r[1] - _q[1], _r[2] - _q[2]);
    _q[0] = _r[0]; _q[1] = _r[1]; _q[2] = _r[2];
  }
  return l;
}

// Un impulso que recorre una cadena de neuronas, salto a salto: cada neurona se enciende cuando le llega y, si se
// pide, muestra su nombre. Devuelve cuándo termina (segundos desde ahora).
function recorrer(nodos, { color = BLANCO, retraso = 0, tam = 9, etiquetas = true, fantasma = false } = {}) {
  const rd = E.render;
  let t = retraso;
  for (let k = 0; k + 1 < nodos.length; k++) {
    const u = nodos[k], v = nodos[k + 1];
    if (!E.somaInfo[u] || !E.somaInfo[v] || u === v) continue;
    const curva = curvaEntre(u, v);
    // Lo bastante lento para seguirlo con la vista (antes, un salto dentro de un módulo duraba 0,2 s).
    const dur = Math.min(1.7, 0.42 + largoCurva(curva) * 0.95) / (E.velPulsos || 1);
    if (k === 0) { rd.dispararSoma(u, t); if (etiquetas) rastro(u, t); }
    t = fantasma ? t + dur : rd.impulso(curva, { color, dur, retraso: t, tam });
    rd.dispararSoma(v, t);
    if (etiquetas) rastro(v, t);
  }
  return t;
}

// Cadenas reales de cada suceso: funciones de Mundo Mental que ejecutan ese paso de verdad, unidas por las llamadas
// que hay entre ellas en el código. "#" es la función del suceso; "@modulo", cualquier función de ese módulo.
const CADENAS = {
  reforma_inicio: [["#", "Corazon._preparar"], ["Corazon.ejecutar_reforma_fisica", "Corazon._reformar", "Corazon._preparar"]],
  bateria: [["Corazon._preparar", "Curiosidad.generar_bateria_adversaria"]],
  estres_dirigido: [["Corazon._reformar", "EvaluadorAislado.evaluar", "buscar_con_cache", "buscar", "variantes"]],
  memoria_consulta: [["Corazon._reformar", "Corazon._ejemplos_seguros", "@biblioteca_v3"]],
  memoria_rechazos: [["Corazon._reformar", "Corazon._rechazos_recordados", "@biblioteca_v3"]],
  imports_completados: [["Corazon._proponer", "completar_imports"]],
  modelo_inicio: [["Corazon._reformar", "Corazon._proponer", "construir_prompt"], ["Corazon._proponer", "ModeloLocalGGUF.generar"]],
  modelo_fin: [["ModeloLocalGGUF.generar", "Corazon._proponer", "extraer_codigo"]],
  propuesta_invalida: [["Corazon._proponer", "Corazon._reformar"]],
  remuestreo: [["Corazon._reformar", "Corazon._proponer", "ModeloLocalGGUF.generar"]],
  evaluacion_inicio: [["Corazon._reformar", "Corazon._evaluar_candidato", "EvaluadorAislado.evaluar"], ["EvaluadorAislado.evaluar", "#"]],
  evaluacion: [["EvaluadorAislado.evaluar", "Corazon._evaluar_candidato", "Corazon._reformar"]],
  decision: [["Corazon._reformar", "decidir"]],
  confirmacion_inicio: [["Corazon._reformar", "Corazon._confirmar", "EvaluadorAislado.evaluar"]],
  confirmacion: [["EvaluadorAislado.evaluar", "Corazon._confirmar", "Corazon._reformar"]],
  transaccion_inicio: [["Corazon._reformar", "Corazon._aplicar", "Autoridad.iniciar_transaccion_fisica"]],
  escritura: [["Corazon._aplicar", "CirujanoAST.escribir_archivo_atomico", "#"]],
  suite_inicio: [["Corazon._aplicar", "Guardian.ejecutar_suite_de_pruebas"]],
  taller: [["Corazon._reformar", "Corazon._reformar_con_taller", "Taller.ejecutar"]],
  suite_fin: [["Guardian.ejecutar_suite_de_pruebas", "Corazon._aplicar"]],
  adoptado: [["Corazon._aplicar", "Autoridad.confirmar_transaccion_fisica"], ["Corazon._aplicar", "BibliotecaV3.registrar"]],
  revertido: [["Corazon._aplicar", "Autoridad.revertir_transaccion_fisica", "#"]],
  recuerdo_guardado: [["Corazon._anotar_intento", "@biblioteca_v3"]],
  "recuerdo_guardado:optimizacion": [["Corazon._aplicar", "BibliotecaV3.registrar"]],
  escaneo_inicio: [["@daemon", "EscanerASTIndustrial.escanear_directorio"]],
  candidato_elegido: [["@triage_evolutivo", "#"]],
  alarma: [["BuzonAlarmas.enviar", "@observacion"]],
};

// Recorre la cadena real de un suceso. Devuelve false si alguna función de la cadena no está a la vista (por ejemplo,
// si el visor muestra otro proyecto): entonces se usa el haz anatómico entre los dos sistemas.
function cadenaReal(e, i, color) {
  const tramos = CADENAS[`${e.tipo}:${e.categoria}`] || CADENAS[e.tipo];
  if (!tramos) return false;
  const planes = [];
  for (const pasos of tramos) {
    const puntos = pasos.map((p) => resolver(p, i));
    if (puntos.some((p) => !p)) return false;
    const nodos = [puntos[0][0]];
    for (let k = 1; k < puntos.length; k++) {
      const desde = nodos[nodos.length - 1];
      // Con la función del suceso (vive en el proyecto, no en la mente) el salto es directo: leerla o escribirla.
      const tramo = pasos[k] === "#" || pasos[k - 1] === "#" ? null : camino([desde], puntos[k]);
      if (tramo) nodos.push(...tramo.slice(1));
      else nodos.push(puntos[k][0]);
    }
    planes.push(nodos);
  }
  let t = 0;
  // Si de esa mente ya llegan llamadas medidas, los impulsos los pone el tráfico real: la cadena solo nombra los
  // pasos (no se duplica cada llamada con un impulso deducido).
  const medida = Date.now() / 1000 - (E.actividadDe[e.mente] || 0) < 6;
  for (const nodos of planes) t = recorrer(nodos, { color, retraso: t, fantasma: medida });
  return true;
}

// El viaje visible de un suceso: por su cadena real de llamadas si se conoce. Si no se conoce (otro proyecto, una
// función fuera de la vista), no se inventa un viaje: solo se encienden los sistemas implicados (lo hace quien llama).
// Solo la primera llamada de cada suceso recorre la cadena.
function via(e, i, a, b, opciones = {}) {
  if (E.viajados.has(e)) return;
  E.viajados.add(e);
  e._real = cadenaReal(e, i, opciones.color || AZUL);
}

// ------------------------------------------------------------------ tráfico real

// Llamadas medidas en los procesos de Mundo Mental (ver mundo_mental/actividad.py): cada una queda pendiente en su
// conexión hasta que se dibuja. Una llamada que el grafo estático no tenía se aprende como conexión nueva.
function recibirActividad(llamadas, frescura) {
  const ahora = E.render.tiempo;
  for (const [o, d, n] of llamadas || []) {
    const j = E.porId.get(d);
    if (j === undefined) continue;
    const i = o ? E.porId.get(o) : undefined;
    E.llamadasVistas += n;
    if (i === undefined) { E.activaciones.set(j, (E.activaciones.get(j) || 0) + n); continue; }
    const clave = i + ">" + j;
    const p = E.pendientes.get(clave);
    if (p) { p.n += n; p.t = ahora; } else E.pendientes.set(clave, { i, j, n, t: ahora });
    if (!E.curvas.has(clave) && !E.aprendidas.has(o + ">" + d)) { E.aprendidas.set(o + ">" + d, ahora); E.rehacerConexiones = ahora; }
  }
  for (const [mente, t] of Object.entries(frescura || {})) E.actividadDe[mente] = Math.max(E.actividadDe[mente] || 0, t);
}

// Impulsos reales a la vez (400) y nuevos por fotograma (12); el motor tiene 512 ranuras. Cada uno consume al menos
// una llamada medida: nunca hay más impulsos que llamadas.
const _candidatos = [];

// Elige qué llamadas pendientes se dibujan ahora. Sorteo ponderado por log2(1 + llamadas pendientes) y, un poco, por
// el tamaño de la neurona de destino: las más usadas salen más a menudo, pero las poco usadas también acaban saliendo
// (lo pendiente no se pierde hasta que se dibuja o caduca). Cada impulso consume al menos una llamada real.
function despacharTrafico(t) {
  const rd = E.render;
  if (E.vuelos.length && E.vuelos[0] <= t) E.vuelos = E.vuelos.filter((fin) => fin > t);
  // Lo pendiente se reparte a lo largo del intervalo entre lecturas (~0,75 s, unos 45 fotogramas): un flujo continuo
  // en vez de una ráfaga cada vez que llegan datos.
  let cupo = Math.min(12, 400 - E.vuelos.length, Math.ceil(E.pendientes.size * 3 / 45));
  if (cupo <= 0) return;
  _candidatos.length = 0;
  let suma = 0;
  for (const [clave, p] of E.pendientes) {
    if (rd.tiempo - p.t > 15) { E.pendientes.delete(clave); continue; } // lo de hace más de 15 s ya no está pasando
    const w = Math.log2(1 + p.n) * (0.7 + 0.06 * ((rd.somas[p.j] && rd.somas[p.j].tam) || 5));
    _candidatos.push(p, w);
    suma += w;
  }
  while (cupo-- > 0 && suma > 0) {
    let r = Math.random() * suma, k = 0;
    while (k < _candidatos.length - 2 && (r -= _candidatos[k + 1]) > 0) k += 2;
    const p = _candidatos[k], w = _candidatos[k + 1];
    if (!p || !w) break;
    suma -= w; _candidatos[k + 1] = 0;
    // Una etiqueta de vez en cuando, para la conexión más cargada: se lee qué funciones trabajan más.
    const etiqueta = t > E.proximaEtiqueta && p.n >= 4;
    if (etiqueta) E.proximaEtiqueta = t + 1.4;
    const fin = recorrer([p.i, p.j], { color: [0.45, 0.84, 1.0], tam: 6.5, etiquetas: etiqueta });
    E.vuelos.push(t + fin);
    E.impulso[(rd.somas[p.j] && rd.somas[p.j].region) | 0] += 0.012; // la región que trabaja se aviva
    p.n -= Math.max(1, Math.ceil(p.n * 0.2));
    if (p.n <= 0) E.pendientes.delete(p.i + ">" + p.j);
  }
  if (E.vuelos.length > 1) E.vuelos.sort((a, b) => a - b);
  // Funciones llamadas desde fuera del paquete (sin conexión que recorrer): su neurona se enciende.
  if (E.activaciones.size) {
    let n = 0;
    for (const [j, veces] of E.activaciones) {
      rd.dispararSoma(j, Math.random() * 0.3);
      if (veces <= 1) E.activaciones.delete(j); else E.activaciones.set(j, Math.floor(veces / 2));
      if (++n >= 2) break;
    }
  }
}

// ------------------------------------------------------------------ rastro: el nombre de la función por la que pasa el impulso

const RASTRO_MAX = 14;
const rastros = [];

function rastro(i, retraso = 0, tipo = "") {
  if (i < 0 || i >= E.nFunc || i === E.seleccion) return; // la seleccionada ya lleva su propia etiqueta
  const inicio = E.render.tiempo + retraso;
  let r = rastros.find((x) => x.i === i && x.hasta > inicio - 0.3);
  if (!r && rastros.length < RASTRO_MAX) {
    const el = document.createElement("div");
    el.className = "rastro";
    $("rotulos").appendChild(el);
    r = { el, hasta: 0 };
    rastros.push(r);
  }
  if (!r) r = rastros.reduce((a, b) => (a.hasta < b.hasta ? a : b));
  const f = E.funciones[i];
  r.i = i; r.inicio = inicio; r.hasta = inicio + 1.9;
  r.el.className = "rastro" + (tipo ? " " + tipo : "");
  r.el.textContent = (tipo === "nace" ? "+ " : tipo === "cambia" ? "~ " : "") + corto(f.nombre, 34);
}

function moverRastros() {
  const rd = E.render, t = rd.tiempo;
  const visibles = [];
  for (const r of rastros) {
    if (t < r.inicio || t > r.hasta || !rd.somas[r.i] || !rd.proyectar(rd.somas[r.i].pos, tmp)) {
      if (r.visible) { r.el.style.opacity = 0; r.visible = false; }
      continue;
    }
    visibles.push({ r, x: tmp[0] + 9, y: tmp[1] - 17, ancho: r.el.textContent.length * 6.2 + 6 });
  }
  // Etiquetas que se pisarían (funciones vecinas del mismo módulo): se apilan hacia abajo, sin solaparse.
  visibles.sort((a, b) => a.y - b.y);
  const puestas = [];
  for (const v of visibles) {
    for (let k = 0; k < 12; k++) {
      const choca = puestas.some((o) => Math.abs(o.y - v.y) < 12 && v.x < o.x + o.ancho && o.x < v.x + v.ancho);
      if (!choca) break;
      v.y += 12;
    }
    puestas.push(v);
    const a = Math.min(1, (t - v.r.inicio) / 0.15) * Math.min(1, (v.r.hasta - t) / 0.6);
    v.r.el.style.opacity = a.toFixed(2);
    v.r.el.style.transform = `translate3d(${v.x.toFixed(1)}px, ${v.y.toFixed(1)}px, 0)`;
    v.r.visible = true;
  }
}

function buscarFuncion(e) {
  if (!e.funcion) return -1;
  const lista = E.porNombre.get(e.funcion);
  if (!lista) return -1;
  if (lista.length === 1) return lista[0];
  const raiz = e.mente === "entrenamiento" ? "gimnasio" : "proyecto";
  const base = e.archivo ? String(e.archivo).replace(/\\/g, "/").split("/").pop() : null;
  let mejor = lista[0], pm = -1;
  for (const i of lista) {
    const f = E.funciones[i];
    const p = (f.raiz === raiz ? 2 : 0) + (base && f.archivo.endsWith(base) ? 1 : 0);
    if (p > pm) { pm = p; mejor = i; }
  }
  return mejor;
}

function fijarEstadoFuncion(i, estado) {
  if (i < 0) return;
  E.estadoFuncion.set(E.funciones[i].id, estado);
  if (i !== E.seleccion) E.render.estadoSoma(i, estado);
}

// ------------------------------------------------------------------ efectos sobre el cerebro

// Un punto de un sistema: una de sus neuronas reales si las tiene; si no, un punto de su corteza.
function puntoRegion(r) {
  const c = E.cerebro;
  const reales = [];
  for (let i = 0; i < E.nFunc; i++) if (E.somaInfo[i] && E.somaInfo[i].region === r) reales.push(i);
  if (reales.length) return E.somaInfo[reales[(Math.random() * reales.length) | 0]];
  if (r === 7) {
    const q = c.interior.talamo[(Math.random() * c.interior.talamo.length) | 0];
    return { pos: [c.interior.pos[q * 3], c.interior.pos[q * 3 + 1], c.interior.pos[q * 3 + 2]], nrm: [0, 0, 0], region: 7, lado: 1 };
  }
  const lista = c.porRegion[r];
  const i = lista[(Math.random() * lista.length) | 0];
  const x = c.pos[i * 3];
  return { pos: [x, c.pos[i * 3 + 1], c.pos[i * 3 + 2]], nrm: [c.nrm[i * 3], c.nrm[i * 3 + 1], c.nrm[i * 3 + 2]], region: r, lado: Math.abs(x) < 0.05 ? 0 : Math.sign(x) };
}

// Punto de paso: un sistema (número), una neurona ({pos, region...}) o una posición suelta ([x, y, z]).
function punto(x) {
  if (typeof x === "number") return puntoRegion(x);
  if (Array.isArray(x)) return { pos: x, nrm: [0, 0, 0], region: 8, lado: Math.abs(x[0]) < 0.05 ? 0 : Math.sign(x[0]) };
  return x;
}

function tocar(r, fuerza = 0.75) { E.impulso[r] = Math.min(1.2, E.impulso[r] + fuerza); }
function sostener(r, si) { E.sostenida[r] = si ? 1 : 0; if (si) tocar(r, 0.5); }
function soltarTodo() { E.sostenida.fill(0); E.sonido.pensando(false); }
function decir(r, texto) { E.accion[r] = texto; E.accionCambio = true; }

// ------------------------------------------------------------------ sucesos

const hora = (t) => new Date(t * 1000).toLocaleTimeString("es", { hour: "2-digit", minute: "2-digit", second: "2-digit" }).slice(0, 8);
const pct = (m) => (m == null ? "" : `${m >= 0 ? "+" : ""}${(m * 100).toFixed(0)} %`);
const corto = (s, n = 150) => { s = String(s ?? ""); return s.length > n ? s.slice(0, n) + "…" : s; };

function nuevoFoco(e, i) {
  return {
    nombre: e.funcion, indice: i, mente: e.mente, simular: !!e.simular, inicio: e.t, intento: 0,
    paso: -1, pasos: PASOS.map(() => ""), detalle: "", codigo: "", resultado: null, fase: "preparando",
  };
}

function marcarPaso(n, estado) {
  const f = E.foco;
  if (!f) return;
  f.pasos[n] = estado;
  if (estado === "ahora") { f.paso = n; f.fase = PASOS[n].toLowerCase(); }
}

// Aplica un suceso al estado. Con `vivo`, además lo dibuja y lo hace sonar.
function aplicar(e, vivo) {
  const i = buscarFuncion(e);
  const soma = i >= 0 && E.render.somas[i] ? E.render.somas[i].pos : null;
  const fn = e.funcion ? `<b>${esc(e.funcion)}</b>` : "";
  const s = E.sonido, rd = E.render;
  let texto = "", clase = "", region = -1;

  switch (e.tipo) {
    case "daemon_inicio":
      texto = `Daemon en marcha${e.simular ? " (simulación)" : ""}`; region = R.daemon; decir(R.daemon, "ciclo autónomo en marcha");
      if (vivo) { tocar(R.daemon, 1); rd.onda(punto(R.daemon).pos); s.paso(0); }
      break;
    case "daemon_pausa":
      texto = `Pausa de ${e.segundos} s entre ciclos`; clase = "gris"; region = R.daemon; decir(R.daemon, "pausa entre ciclos");
      if (vivo) tocar(R.daemon, 0.4);
      break;
    case "daemon_fin":
      texto = `Daemon detenido tras ${e.ciclos ?? "?"} ciclos`; clase = "gris"; region = R.daemon; decir(R.daemon, "detenido"); soltarTodo();
      break;
    case "escaneo_inicio":
      texto = "Escáner: leyendo el código"; clase = "gris"; region = R.escaner; decir(R.escaner, "leyendo el código…"); sostener(R.escaner, true);
      if (vivo) { via(e, i, R.daemon, R.escaner); s.pulso(1); }
      break;
    case "escaneo":
      texto = `Escáner: ${e.candidatos} funciones candidatas`; region = R.escaner; decir(R.escaner, `${e.candidatos} candidatas`); sostener(R.escaner, false);
      if (vivo) {
        tocar(R.escaner, 0.9);
        const raiz = e.mente === "entrenamiento" ? "gimnasio" : "proyecto";
        const leidas = [];
        E.funciones.forEach((f, k) => { if (f.raiz === raiz) leidas.push(k); });
        leidas.slice(0, 90).forEach((k, n) => rd.dispararSoma(k, n * 0.018));
        s.pulso(2);
      }
      break;
    case "candidato_elegido":
      texto = `Objetivo elegido: ${fn} <span class="tenue">(${esc(e.motivo || "")})</span>`; region = R.escaner; decir(R.escaner, `objetivo: ${e.funcion}`);
      if (vivo) { if (soma) { via(e, i, R.escaner, E.somaInfo[i], { color: BLANCO }); rd.dispararSoma(i, 0.8); } s.paso(1); }
      break;
    case "reforma_inicio":
      E.foco = nuevoFoco(e, i);
      E.focoCerrado = false;
      fijarEstadoFuncion(i, ESTADO.reforma);
      texto = `Reforma de ${fn}${e.simular ? " (simulación)" : ""}`; region = R.corazon; decir(R.corazon, `reformando ${e.funcion}`);
      if (vivo) {
        tocar(R.corazon, 1);
        if (soma) { rd.onda(soma); via(e, i, E.somaInfo[i], R.corazon, { color: BLANCO }); rd.dispararSoma(i); if (!rd.camara.objetivo && rd.camara.reposo > 4) rd.mirarHacia(soma); }
        s.paso(0);
      }
      break;
    case "bateria":
      if (E.foco) { E.foco.detalle = `Batería adversaria: ${e.casos} casos de prueba`; E.foco.original = e.codigo || ""; if (!E.foco.codigo) E.foco.codigo = e.codigo || ""; }
      texto = `Batería de ${e.casos} casos para ${fn}`; clase = "gris"; region = R.evaluador; decir(R.evaluador, `${e.casos} casos preparados`);
      if (vivo) { via(e, i, R.corazon, R.evaluador); tocar(R.evaluador, 0.5); s.pulso(3); }
      break;
    case "estres_dirigido": {
      // El código buscó entradas con las que el original es lento (todos iguales, 0..n-1, anidados...): con ellas
      // se mide y se verifica, y el modelo sabe qué acelerar.
      const lento = (e.lento || []).map((d) => esc(String(d))).join("; ");
      if (E.foco) E.foco.detalle = `Estrés dirigido: el original es lento con ${lento}`;
      texto = `Estrés dirigido en ${fn}: lento con ${lento}`; region = R.evaluador;
      decir(R.evaluador, `${(e.lento || []).length} peor(es) caso(s)`);
      if (vivo) { via(e, i, R.corazon, R.evaluador, { color: ROJO }); tocar(R.evaluador, 0.7); s.pulso(5); }
      break;
    }
    case "imports_completados":
      texto = `Corazón completa imports olvidados: ${esc((e.imports || []).join("; "))}`; region = R.corazon;
      decir(R.corazon, "completa imports");
      if (vivo) { tocar(R.corazon, 0.3); via(e, i, R.corazon, R.corazon); }
      break;
    case "memoria_rechazos":
      texto = `Memoria: ${e.rechazos} candidato(s) ya rechazado(s) en sesiones anteriores`; region = R.memoria;
      decir(R.memoria, `recuerda ${e.rechazos} fallo(s)`);
      if (vivo) { via(e, i, R.memoria, R.corazon, { color: VIOLETA }); tocar(R.memoria, 0.5); }
      break;
    case "memoria_consulta":
      marcarPaso(0, "hecho");
      texto = e.ejemplos ? `Memoria: ${e.ejemplos} optimización(es) parecida(s) recordada(s)` : "Memoria: nada parecido todavía";
      clase = e.ejemplos ? "" : "gris"; region = R.memoria; decir(R.memoria, e.ejemplos ? `${e.ejemplos} recuerdos útiles` : "sin recuerdos parecidos");
      if (vivo) {
        via(e, i, R.corazon, R.memoria, { color: e.ejemplos ? MENTA : AZUL });
        if (e.ejemplos) {
          // Se encienden los recuerdos de esa misma función y viajan por su línea hasta ella. Si la biblioteca no
          // dice cuáles fueron, no se elige ninguno al azar.
          let k = 0;
          E.recuerdos.forEach((r, n) => {
            if (k >= e.ejemplos || r.funcion !== e.funcion) return;
            const curva = E.curvasRecuerdo && E.curvasRecuerdo.get(n);
            if (curva) rd.impulso(curva, { color: MENTA, dur: 0.9 / (E.velPulsos || 1), retraso: 0.3 + k * 0.06, tam: 5 });
            rd.dispararSoma(E.nFunc + n, 0.3 + k * 0.06);
            k++;
          });
          s.recuerdo();
        } else s.pulso(4);
        tocar(R.memoria, 0.8);
      }
      break;
    case "modelo_inicio":
      if (E.foco) { E.foco.intento = e.intento; E.foco.pasos = E.foco.pasos.map((p, k) => (k === 0 ? p : "")); E.foco.detalle = `Intento ${e.intento}: el modelo escribe un candidato (temperatura ${e.temperatura})`; }
      marcarPaso(1, "ahora");
      texto = `Intento ${e.intento}: el modelo escribe ${fn}`; region = R.modelo; decir(R.modelo, `escribiendo ${e.funcion}… (intento ${e.intento})`); sostener(R.modelo, true);
      if (vivo) { via(e, i, R.corazon, R.modelo, { color: BLANCO }); s.paso(2); s.pensando(true); }
      break;
    case "modelo_fin":
      sostener(R.modelo, false);
      marcarPaso(1, e.ok ? "hecho" : "fallo");
      if (E.foco && e.codigo) { E.foco.codigo = e.codigo; E.foco.detalle = `Candidato recibido en ${e.segundos ?? "?"} s`; E.foco.codigoNuevo = vivo; }
      texto = e.ok ? `El modelo propone un candidato (${e.segundos ?? "?"} s)` : `El modelo no devolvió código${e.error ? ": " + esc(corto(e.error, 90)) : ""}`;
      clase = e.ok ? "" : "mal"; region = R.modelo; decir(R.modelo, e.ok ? `candidato en ${e.segundos} s` : "sin código");
      if (vivo) { s.pensando(false); via(e, i, R.modelo, R.corazon, { color: e.ok ? BLANCO : VIOLETA }); tocar(R.corazon, 0.7); if (!e.ok) s.rechazo(); else s.pulso(5); }
      break;
    case "propuesta_invalida":
      marcarPaso(1, "fallo");
      if (E.foco) E.foco.detalle = `Propuesta inválida: ${e.detalle || ""}`;
      texto = `Propuesta inválida: ${esc(corto(e.detalle, 110))}`; clase = "mal"; region = R.corazon; decir(R.corazon, "propuesta inválida");
      if (vivo) { tocar(R.corazon, 0.5); via(e, i, R.corazon, R.corazon, { color: VIOLETA }); s.rechazo(); }
      break;
    case "remuestreo":
      marcarPaso(1, "fallo");
      if (E.foco) E.foco.detalle = e.repite === "original"
        ? `Devolvió el original sin cambios: se pide otra muestra (${e.muestra}ª) sin gastar el intento`
        : e.mismo_fallo
        ? `Falla con la misma entrada que el intento ${e.repite} (${e.mismo_fallo}): otra muestra (${e.muestra}ª) sin gastar el intento`
        : `Repitió un código ya rechazado (${e.repite ? "intento " + e.repite : "sesión anterior"}): otra muestra (${e.muestra}ª) sin gastar el intento`;
      texto = e.repite === "original" ? "Devolvió el original: otra muestra, más temperatura"
        : e.mismo_fallo ? "Mismo fallo con otra forma: otra muestra, más temperatura"
        : "Repite un rechazado: otra muestra, más temperatura";
      clase = "mal"; region = R.corazon; decir(R.corazon, e.mismo_fallo ? "mismo fallo: otra muestra" : "repetido: otra muestra");
      if (vivo) { tocar(R.corazon, 0.4); via(e, i, R.corazon, R.modelo, { color: VIOLETA }); }
      break;
    case "evaluacion_inicio":
      marcarPaso(2, "ahora");
      if (E.foco) E.foco.detalle = `Evaluando el candidato contra el original (${e.casos} casos + sondeo)…`;
      texto = `Evaluador: comparando candidato y original`; clase = "gris"; region = R.evaluador; decir(R.evaluador, `probando ${e.funcion}…`); sostener(R.evaluador, true);
      if (vivo) { via(e, i, R.corazon, R.evaluador); s.paso(3); }
      break;
    case "evaluacion": {
      sostener(R.evaluador, false);
      const bien = e.estado === "equivalente";
      marcarPaso(2, bien ? "hecho" : "fallo");
      if (E.foco) E.foco.detalle = e.detalle || e.estado;
      texto = bien ? `Equivalente en ${e.casos} casos · ${pct(e.mejora)} de velocidad` : `Rechazado (${esc(e.estado)}): ${esc(corto(e.detalle, 130))}`;
      clase = bien ? "bien" : "mal"; region = R.evaluador; decir(R.evaluador, bien ? `equivalente · ${pct(e.mejora)}` : `rechazado: ${e.estado}`);
      if (vivo) { via(e, i, R.evaluador, R.corazon, { color: bien ? MENTA : VIOLETA }); tocar(R.evaluador, 0.9); if (bien) s.equivalente(); else s.rechazo(); }
      break;
    }
    case "decision":
      texto = e.adoptar ? `Decisión: merece adoptarse · ${esc(e.motivo || "")}` : `Decisión: no basta · ${esc(corto(e.motivo, 110))}`;
      clase = e.adoptar ? "bien" : "mal"; region = R.corazon; decir(R.corazon, e.adoptar ? "candidato aceptable" : "no mejora lo suficiente");
      if (E.foco) E.foco.detalle = e.motivo || "";
      if (vivo) { tocar(R.corazon, 0.9); via(e, i, R.corazon, R.corazon, { color: e.adoptar ? MENTA : VIOLETA }); if (!e.adoptar) s.rechazo(); else s.pulso(6); }
      break;
    case "confirmacion_inicio":
      marcarPaso(3, "ahora");
      if (E.foco) E.foco.detalle = "Segunda medición independiente, en un proceso nuevo…";
      texto = "Confirmando con una segunda medición"; clase = "gris"; region = R.evaluador; decir(R.evaluador, "segunda medición…"); sostener(R.evaluador, true);
      if (vivo) { via(e, i, R.corazon, R.evaluador); s.pulso(4); }
      break;
    case "confirmacion":
      sostener(R.evaluador, false);
      marcarPaso(3, e.confirmada ? "hecho" : "fallo");
      if (E.foco) E.foco.detalle = e.detalle || "";
      texto = e.confirmada ? `Mejora confirmada · ${pct(e.mejora)}` : `No se confirmó: ${esc(corto(e.detalle, 110))}`;
      clase = e.confirmada ? "bien" : "mal"; region = R.evaluador; decir(R.evaluador, e.confirmada ? `confirmado · ${pct(e.mejora)}` : "no confirmado");
      if (vivo) { via(e, i, R.evaluador, R.corazon, { color: e.confirmada ? MENTA : VIOLETA }); if (e.confirmada) s.equivalente(); else s.rechazo(); }
      break;
    case "transaccion_inicio":
      marcarPaso(4, "ahora");
      texto = "Autoridad: respaldo hecho, transacción abierta"; region = R.autoridad; decir(R.autoridad, "transacción abierta"); sostener(R.autoridad, true);
      if (vivo) { via(e, i, R.corazon, R.autoridad, { color: BLANCO }); s.paso(4); }
      break;
    case "escritura":
      marcarPaso(4, "hecho");
      texto = `Escrito en disco: ${fn}`; region = R.autoridad; decir(R.autoridad, `escribió ${e.funcion}`);
      if (vivo) { via(e, i, R.autoridad, soma ? E.somaInfo[i] : R.autoridad, { color: BLANCO }); s.escritura(); }
      break;
    case "suite_inicio":
      marcarPaso(5, "ahora");
      if (E.foco) E.foco.detalle = "Ejecutando la suite de tests del proyecto…";
      texto = "Guardián: ejecutando los tests del proyecto"; clase = "gris"; region = R.guardian; decir(R.guardian, "ejecutando tests…"); sostener(R.guardian, true);
      if (vivo) { via(e, i, R.autoridad, R.guardian); s.pulso(2); }
      break;
    case "suite_fin":
      sostener(R.guardian, false);
      marcarPaso(5, e.ok ? "hecho" : "fallo");
      texto = e.ok ? "Tests del proyecto: en verde" : "Tests del proyecto: FALLAN"; clase = e.ok ? "bien" : "alerta"; region = R.guardian;
      decir(R.guardian, e.ok ? "tests en verde" : "tests en rojo");
      if (vivo) { via(e, i, R.guardian, R.autoridad, { color: e.ok ? MENTA : ROJO }); tocar(R.guardian, 0.9); if (e.ok) s.equivalente(); }
      break;
    case "adoptado":
      sostener(R.autoridad, false);
      fijarEstadoFuncion(i, ESTADO.optimizada);
      if (E.foco) { E.foco.detalle = `Adoptada: ${e.motivo || ""}`; if (e.codigo) E.foco.codigo = e.codigo; }
      texto = `ADOPTADA ${fn} · ${pct(e.mejora)}`; clase = "bien"; region = R.corazon; decir(R.corazon, `adoptó ${e.funcion} ${pct(e.mejora)}`);
      if (vivo) {
        const o = soma || punto(R.corazon).pos;
        rd.onda(o); rd.onda(o, 0.35); rd.onda(o, 0.7);
        via(e, i, R.corazon, R.autoridad, { color: MENTA });
        for (let r = 0; r < 8; r++) tocar(r, 0.9);
        if (i >= 0) {
          rd.dispararSoma(i);
          rd.resaltar(E.entran[i].map((j) => curvaEntre(j, i)), 4); // quien la llama usará la versión nueva
        }
        s.adoptado();
      }
      break;
    case "revertido":
      sostener(R.autoridad, false);
      texto = `REVERTIDO ${fn}: ${esc(corto(e.motivo, 110))}`; clase = "alerta"; region = R.autoridad; decir(R.autoridad, "rollback ejecutado");
      if (vivo) { via(e, i, R.autoridad, soma ? E.somaInfo[i] : R.autoridad, { color: ROJO }); tocar(R.autoridad, 1); s.rechazo(); }
      break;
    case "alarma":
      texto = `ALARMA (${esc(e.nivel || "")}): ${esc(e.mensaje || "")}`; clase = "alerta"; region = R.guardian; decir(R.guardian, `alarma: ${e.mensaje || ""}`);
      if (vivo) { E.alarma = 1; tocar(R.guardian, 1.2); rd.onda(punto(R.guardian).pos); via(e, i, R.guardian, R.corazon, { color: ROJO }); s.alarma(); }
      break;
    case "recuerdo_guardado": {
      const bueno = e.categoria === "optimizacion";
      texto = bueno ? `Memoria: guardada la optimización de ${fn}` : `Memoria: anotado el intento sobre ${fn} <span class="tenue">(${esc(e.resultado || "")})</span>`;
      clase = bueno ? "bien" : "gris"; region = R.memoria; decir(R.memoria, bueno ? `recuerda cómo mejorar ${e.funcion}` : `anota el fallo de ${e.funcion}`);
      if (vivo) {
        via(e, i, R.corazon, R.memoria, { color: bueno ? MENTA : VIOLETA }); tocar(R.memoria, 0.9); s.recuerdo(); E.pedirEstado = true;
        // Hacia el recuerdo más reciente de esa función (si ya está a la vista), por su línea: función → recuerdo.
        const n = E.recuerdos.findIndex((r) => r.funcion === e.funcion);
        const c = n >= 0 && E.curvasRecuerdo && E.curvasRecuerdo.get(n);
        if (c) { rd.impulso([c[3], c[2], c[1], c[0]], { color: bueno ? MENTA : VIOLETA, dur: 0.9 / (E.velPulsos || 1), tam: 5 }); rd.dispararSoma(E.nFunc + n, 0.9 / (E.velPulsos || 1)); }
      }
      break;
    }
    case "reforma_fin": {
      const res = String(e.resultado || "");
      const bien = res.startsWith("adoptado") || res.startsWith("simulado");
      soltarTodo();
      if (i >= 0 && E.estadoFuncion.get(E.funciones[i].id) === ESTADO.reforma) fijarEstadoFuncion(i, bien ? ESTADO.optimizada : res.startsWith("rechazado") ? ESTADO.rechazada : (E.funciones[i].operable ? ESTADO.operable : ESTADO.normal));
      if (E.foco) { E.foco.resultado = res; E.foco.fin = e.t; E.foco.fase = bien ? "adoptada" : "terminada"; if (!bien && e.motivo) E.foco.detalle = e.motivo; }
      E.reformas.push({ t: e.t, funcion: e.funcion, mente: e.mente, resultado: res, motivo: e.motivo || "", indice: i, nueva: vivo });
      if (E.reformas.length > 60) E.reformas.shift();
      E.reformasSucias = true;
      texto = `Fin de la reforma de ${fn}: ${esc(res.replaceAll("_", " "))}`; clase = bien ? "bien" : res.startsWith("rechazado") ? "mal" : "gris"; region = R.corazon;
      decir(R.corazon, `${e.funcion}: ${res.replaceAll("_", " ")}`);
      if (vivo && res === "simulado_adoptable") { const o = soma || punto(R.corazon).pos; rd.onda(o); if (i >= 0) rd.resaltar(E.entran[i].map((j) => curvaEntre(j, i)), 4); s.adoptado(); }
      break;
    }
    case "taller": {
      // Modo taller (mundo_mental/taller.py): cada papel del modelo es un paso corto; el crítico solo propone entradas.
      const m = /^\[(\w+)\]\s*(.*)$/.exec(String(e.paso || ""));
      const papel = m ? m[1] : "taller", dicho = m ? m[2] : String(e.paso || "");
      const nombres = { estratega: "estratega", critico_plan: "crítico del plan", obrero: "obrero", critico: "crítico" };
      const critico = papel.startsWith("critico");
      if (E.foco) E.foco.detalle = `Taller · ${nombres[papel] || papel}: ${corto(dicho, 140)}`;
      texto = `Taller · <b>${esc(nombres[papel] || papel)}</b>${fn ? " en " + fn : ""}: ${esc(corto(dicho, 100))}`;
      clase = critico ? "gris" : ""; region = R.modelo;
      decir(R.modelo, `${nombres[papel] || papel}…`);
      if (vivo) { via(e, i, R.corazon, R.modelo, { color: critico ? VIOLETA : BLANCO }); tocar(R.modelo, critico ? 0.6 : 0.4); }
      break;
    }
    default:
      texto = esc(e.tipo); clase = "gris";
  }
  return { texto, clase, region, soma: i };
}

// ------------------------------------------------------------------ panel de actividad

function anotar(e, d, silencio) {
  const caja = $("actividad");
  const div = document.createElement("div");
  div.className = `suceso ${d.clase}`;
  div.innerHTML = `<time>${hora(e.t)}</time><div class="t">${d.texto}</div>`;
  if (silencio) div.style.animation = "none";
  div.addEventListener("click", () => {
    E.sonido.interfaz();
    if (d.soma >= 0) seleccionar(d.soma);
    else if (d.region >= 0) E.render.mirarHacia(E.cerebro.anclas[d.region]);
  });
  const abajo = caja.scrollTop < 30;
  caja.prepend(div);
  while (caja.children.length > 90) caja.lastChild.remove();
  if (!abajo) caja.scrollTop += div.offsetHeight + 3;
}

function recibir(eventos, inicial) {
  if (!eventos.length) return;
  E.historial.push(...eventos);
  if (E.historial.length > 1500) E.historial.splice(0, E.historial.length - 1500);
  if (inicial) {
    for (const e of eventos) { const d = aplicar(e, false); anotar(e, d, true); }
    // Si lo último ocurrió hace mucho, lo que quedó «a medias» ya no está pasando.
    const ultimo = eventos[eventos.length - 1].t;
    if (Date.now() / 1000 - ultimo > 600) {
      soltarTodo();
      if (E.foco && !E.foco.resultado) { fijarEstadoFuncion(E.foco.indice, ESTADO.normal); E.foco = null; }
    }
    if (E.foco && E.foco.resultado && Date.now() / 1000 - (E.foco.fin || 0) > 30) E.foco = null;
    pintarFoco();
  } else {
    E.cola.push(...eventos);
  }
}

function procesarCola(t) {
  if (!E.cola.length || t < E.proximo) return;
  const e = E.cola.shift();
  E.ultimoSuceso = t;
  const d = aplicar(e, E.dentro);
  anotar(e, d, false);
  pintarFoco();
  if (E.repitiendo > 0 && --E.repitiendo === 0) $("en-vivo").className = "chip vivo", $("en-vivo").textContent = "EN VIVO";
  E.proximo = t + (E.repitiendo > 0 ? 0.42 : E.cola.length > 14 ? 0.07 : 0.2);
}

// Sin fotogramas (pestaña oculta o minimizada) la cola no avanza: se aplica en silencio, sin efectos ni sonido, para
// que al volver el estado esté al día. Con la pestaña visible, solo se recortan los atrasos muy grandes.
function vaciarCola(silencio) {
  const limite = silencio ? 0 : 160;
  if (E.cola.length <= limite) return;
  const sobran = E.cola.splice(0, E.cola.length - limite);
  for (const e of sobran) { const d = aplicar(e, false); anotar(e, d, true); }
  if (E.repitiendo > 0) E.repitiendo = Math.max(0, E.repitiendo - sobran.length);
  pintarFoco();
}

function pintarReformas() {
  if (!E.reformasSucias) return;
  E.reformasSucias = false;
  const caja = $("reformas");
  caja.innerHTML = E.reformas.slice(-40).map((r, k, lista) => {
    const res = r.resultado;
    const clase = res.startsWith("adoptado") ? "bien" : res.startsWith("simulado") ? "sim" : res.startsWith("revertido") ? "alerta" : "mal";
    const titulo = `${hora(r.t)} · ${r.funcion} · ${res.replaceAll("_", " ")}${r.motivo ? " — " + corto(r.motivo, 140) : ""}`;
    return `<i class="${clase}${r.nueva && k === lista.length - 1 ? " nueva" : ""}" data-k="${E.reformas.length - lista.length + k}" title="${esc(titulo)}"></i>`;
  }).join("");
  for (const r of E.reformas) r.nueva = false;
}

function repetir() {
  const fuente = E.historial.slice(-140);
  if (!fuente.length || E.repitiendo > 0) return;
  let desde = 0; // desde el comienzo de las dos últimas reformas completas
  let vistas = 0;
  for (let k = fuente.length - 1; k >= 0; k--) if (fuente[k].tipo === "reforma_inicio" && ++vistas === 2) { desde = k; break; }
  const tramo = fuente.slice(desde);
  E.repitiendo = tramo.length;
  E.cola.unshift(...tramo);
  $("en-vivo").className = "chip repeticion";
  $("en-vivo").textContent = "REPETICIÓN";
}

// ------------------------------------------------------------------ foco y selección

let escritura = null;

function escribirCodigo(texto, animado) {
  const pre = $("foco-codigo");
  if (escritura) { clearInterval(escritura); escritura = null; }
  if (!animado) { pre.textContent = texto; return; }
  let n = 0;
  pre.textContent = "";
  escritura = setInterval(() => {
    n = Math.min(texto.length, n + 5);
    pre.textContent = texto.slice(0, n);
    pre.scrollTop = pre.scrollHeight;
    if (n % 20 === 0) E.sonido.interfaz();
    if (n >= texto.length) { clearInterval(escritura); escritura = null; }
  }, 22);
}

function pintarFoco() {
  const caja = $("foco");
  if (E.seleccion >= 0) return; // manda la selección del usuario
  const f = E.foco;
  if (!f || E.focoCerrado) { caja.classList.add("oculto"); return; }
  caja.classList.remove("oculto");
  $("btn-simular").classList.add("oculto");
  $("foco-titulo").textContent = f.nombre;
  const fin = f.resultado ? ` · ${f.resultado.replaceAll("_", " ")}` : "";
  $("foco-sub").textContent = `${f.simular ? "simulación" : "reforma"} · mente ${f.mente}${f.intento ? " · intento " + f.intento : ""}${fin}`;
  $("foco-pasos").innerHTML = PASOS.map((p, k) => `<span class="${f.pasos[k]}">${p}</span>`).join("");
  $("foco-detalle").textContent = f.detalle;
  if (f.codigo !== f.codigoPintado) {
    escribirCodigo(f.codigo, !!f.codigoNuevo);
    f.codigoPintado = f.codigo; f.codigoNuevo = false;
  }
}

async function seleccionar(i) {
  const rd = E.render;
  if (E.seleccion >= 0 && E.seleccion < E.nFunc) rd.estadoSoma(E.seleccion, E.estadoFuncion.get(E.funciones[E.seleccion].id) ?? (E.funciones[E.seleccion].operable ? 1 : 0));
  else if (E.seleccion >= E.nFunc) rd.estadoSoma(E.seleccion, 0);
  E.seleccion = i;
  if (i < 0) { rd.resaltar(null); if (E.foco) E.foco.codigoPintado = null; pintarFoco(); if (!E.foco || E.focoCerrado) $("foco").classList.add("oculto"); return; }
  rd.estadoSoma(i, ESTADO.seleccion);
  rd.dispararSoma(i);
  rd.mirarHacia(rd.somas[i].pos);
  rd.onda(rd.somas[i].pos);
  if (i < E.nFunc) {
    // Sus conexiones reales se resaltan mientras esté seleccionada (a quién llama y quién la llama).
    rd.resaltar(E.salen[i].map((j) => curvaEntre(i, j)).concat(E.entran[i].map((j) => curvaEntre(j, i))), Infinity);
  } else {
    rd.resaltar(null);
  }
  $("foco").classList.remove("oculto");
  $("foco-pasos").innerHTML = "";
  if (escritura) { clearInterval(escritura); escritura = null; }
  if (i < E.nFunc) {
    const f = E.funciones[i];
    $("foco-titulo").textContent = f.nombre;
    $("foco-sub").textContent = `${f.archivo} · línea ${f.linea} · región ${REGIONES[rd.somas[i].region].nombre}`;
    const est = E.estadoFuncion.get(f.id);
    const etiquetas = [
      f.ritmo ? `<span class="etiq ritmo" title="Ritmo de luz de la neurona: su flujo de control (bucles, condiciones, retornos, llamadas) en el orden del código">${f.ritmo.map((x) => "▁▂▃▄▅▆▇█"[Math.round(x / 15 * 7)]).join("")}</span>` : "",
      `<span class="etiq">${f.lineas || "?"} líneas</span>`,
      `<span class="etiq">complejidad ${f.cc}</span>`, `<span class="etiq">cognitiva ${f.cog}</span>`,
      `<span class="etiq">llama a ${E.salen[i].length}</span>`, `<span class="etiq">la llaman ${E.entran[i].length}</span>`,
      `<span class="etiq">riesgo ${f.riesgo}</span>`,
      f.operable ? `<span class="etiq">pura · optimizable</span>` : `<span class="etiq av">fuera de alcance${f.efectos.length ? ": " + esc(f.efectos[0]) : ""}</span>`,
      ...f.anti.map((a) => `<span class="etiq av">${esc(a)}</span>`),
      est === ESTADO.optimizada ? `<span class="etiq">optimizada</span>` : "", est === ESTADO.rechazada ? `<span class="etiq av">último intento rechazado</span>` : "",
    ];
    $("foco-detalle").innerHTML = etiquetas.join("");
    $("foco-codigo").textContent = "";
    const boton = $("btn-simular");
    boton.classList.toggle("oculto", !(f.raiz === "proyecto" && f.operable));
    boton.onclick = async () => {
      E.sonido.interfaz();
      const r = await accion({ accion: "simular", id: f.id });
      $("tarea").textContent = r.ok ? r.mensaje : (r.error || r.mensaje || "No se pudo lanzar");
      if (r.ok) seleccionar(-1);
    };
    try {
      const dato = await api(`/api/funcion?id=${encodeURIComponent(f.id)}`);
      if (E.seleccion === i) $("foco-codigo").textContent = dato.codigo || "";
    } catch (err) { /* sin código: se queda la ficha */ }
  } else {
    const r = E.recuerdos[i - E.nFunc];
    $("btn-simular").classList.add("oculto");
    $("foco-titulo").textContent = r.categoria === "optimizacion" ? `Recuerdo: optimización de ${r.funcion || "?"}` : `Recuerdo: intento sobre ${r.funcion || "?"}`;
    $("foco-sub").textContent = `memoria ${r.clase} · mente ${r.mente} · relevancia ${r.relevancia} · usado ${r.usos} veces`;
    $("foco-detalle").innerHTML = r.mejora != null ? `<span class="etiq">mejora ${pct(r.mejora)}</span>` : (r.resultado ? `<span class="etiq av">${esc(r.resultado.replaceAll("_", " "))}</span>` : "");
    $("foco-codigo").textContent = r.texto || "";
  }
}

// ------------------------------------------------------------------ paneles de estado

function dato(id, etiqueta, valor, ayuda) {
  let el = document.getElementById("d-" + id);
  if (!el) {
    el = document.createElement("div");
    el.className = "dato"; el.id = "d-" + id;
    if (ayuda) el.title = ayuda;
    el.innerHTML = `<b>—</b><span>${etiqueta}</span>`;
    $("contadores").appendChild(el);
  }
  const b = el.firstChild, texto = String(valor);
  if (b.textContent !== texto) {
    if (b.textContent !== "—") { el.classList.remove("sube"); void el.offsetWidth; el.classList.add("sube"); }
    b.textContent = texto;
  }
}

function pintarEstado() {
  const est = E.estado;
  if (!est || !E.estructura) return;
  const suma = (f) => est.mentes.reduce((a, m) => a + (f(m) || 0), 0);
  dato("fun", "funciones", E.nFunc, "Funciones del código: cada una es una neurona del cerebro");
  dato("ope", "se pueden acelerar", E.funciones.filter((f) => f.operable).length, "Funciones puras (sin efectos externos): las únicas que Mundo Mental intenta acelerar");
  dato("con", "llamadas entre funciones", E.estructura.aristas.length, "Cada conexión del cerebro es una función que llama a otra");
  dato("rec", "recuerdos", suma((m) => m.memoria && m.memoria.recuerdos), "Lo que el sistema recuerda de sus intentos, buenos y malos");
  dato("opt", "mejoras aplicadas", suma((m) => m.memoria && m.memoria.optimizaciones), "Optimizaciones que pasaron el juez y se escribieron");
  dato("fal", "fallos recordados", suma((m) => m.memoria && m.memoria.intentos_reforma), "Intentos que no funcionaron y que el sistema anota para no repetirlos");
  dato("cir", "cambios al código", suma((m) => m.transacciones && m.transacciones.total), "Escrituras en disco con respaldo (cirugías)");
  dato("rev", "deshechos por seguridad", suma((m) => m.transacciones && m.transacciones.revertidas), "Cambios que se revirtieron porque algo no cuadraba");
  dato("ala", "alarmas abiertas", suma((m) => m.guardian && m.guardian.incidentes_abiertos), "Incidentes que el Guardián aún no ha cerrado");
  dato("gen", "generación de la memoria", Math.max(1, ...est.mentes.map((m) => (m.memoria && m.memoria.generacion) || 1)), "Número de generación de la memoria del sistema");

  const ent = est.mentes.map((m) => m.entrenamiento).find(Boolean);
  if (ent) {
    const rondas = ent.rondas.slice(-12);
    const barras = rondas.map((r) => `<div class="ronda" title="Ronda ${r.ronda}: ${r.adoptadas} de ${r.total} adoptadas en ${Math.round(r.segundos / 60)} min"><i style="height:${(100 * r.adoptadas / Math.max(1, r.total)).toFixed(0)}%"></i><span>${r.adoptadas}/${r.total}</span></div>`).join("");
    const filas = Object.entries(ent.funciones).sort().map(([n, m]) => `<div>${esc(n)}</div><div class="marcas">${m.slice(-14).map((x) => (x === 2 ? '<span class="simple" title="adoptada solo por ser más simple">□</span>' : x ? "■" : "<em>·</em>")).join("")}</div>`).join("");
    $("entrenamiento").innerHTML = `<div class="subtitulo">Mejoras adoptadas por ronda (las últimas 12)</div><div class="rondas" style="margin-top:14px">${barras}</div><div class="subtitulo">Ejercicios y sus últimos intentos</div><div class="leyenda-marcas">■ adoptada · □ adoptada por ser más simple · · sin cambio</div><div class="ejercicios">${filas}</div>`;
  }
  $("btn-entrenar").disabled = !(est.acciones && est.acciones.entrenar) || (E.tarea && E.tarea.activa) || est.acciones.entrenando_fuera;
  if (est.acciones && est.acciones.entrenando_fuera && !(E.tarea && E.tarea.activa)) $("tarea").textContent = "Entrenamiento en marcha (lanzado desde la terminal)";
}

async function pintarAprendizaje() {
  let d;
  try { d = await api("/api/curva"); } catch (err) { return; }
  const el = $("aprendizaje");
  const c = (d.curva || []).filter((x) => x.ciego_n);
  if (!c.length) { el.innerHTML = '<div class="tenue">Sin mediciones todavía. Se miden al entrenar.</div>'; return; }
  const ult = c[c.length - 1];
  const tasa = (x) => x.ciego_propias / Math.max(1, x.ciego_n);
  const barras = c.slice(-16).map((x) => `<i title="${x.fecha}: ${x.ciego_propias} de ${x.ciego_n}" style="height:${Math.max(4, 100 * tasa(x) / Math.max(0.01, Math.max(...c.map(tasa))))}%"></i>`).join("");
  const clase = /^MEJORA/.test(d.veredicto) ? "mejora" : /^NO MEJORA/.test(d.veredicto) ? "no" : "";
  el.innerHTML = `<div class="veredicto ${clase}">${esc(d.veredicto)}</div>${c.length > 1 ? `<div class="curva">${barras}</div>` : ""}` +
    `<div class="cifras">Con reglas que aprendió solo: <b>${ult.ciego_propias} de ${ult.ciego_n}</b> ejercicios nuevos · ` +
    `con todas las reglas: <b>${ult.ciego_combinado} de ${ult.ciego_n}</b><br>${d.ejercicios} ejercicios fabricados · ${ult.neuronas} reglas aprendidas</div>`;
}

function pintarTarea() {
  const t = E.tarea;
  const activa = t && t.activa;
  $("btn-detener").disabled = !activa;
  $("btn-entrenar").disabled = activa || !(E.estado && E.estado.acciones && E.estado.acciones.entrenar) || !!(E.estado && E.estado.acciones.entrenando_fuera);
  if (activa) {
    // Progreso de una ronda de entrenamiento, leído de la cola del registro: «--- Ronda 7 (18 ejercicios) ---» y
    // una línea «OK …» o «-- …» por ejercicio terminado.
    let progreso = "";
    const cola = t.cola || "";
    const ronda = [...cola.matchAll(/--- Ronda (\d+) \((\d+) ejercicios\) ---/g)].pop();
    if (ronda) {
      const tras = cola.slice(ronda.index);
      const hechos = (tras.match(/^(OK|--) /gm) || []).length;
      const bien = (tras.match(/^OK /gm) || []).length;
      progreso = ` · ronda ${ronda[1]}: ${hechos}/${ronda[2]} (${bien} adoptadas)`;
    }
    $("tarea").textContent = `${t.nombre}${progreso} · ${String(Math.floor(t.segundos / 60)).padStart(2, "0")}:${String(t.segundos % 60).padStart(2, "0")}`;
  }
  else if (t && t.nombre && t.codigo_salida != null) $("tarea").textContent = `${t.nombre}: terminada`;

  const g = $("estado-global"), f = E.foco;
  let texto = "EN REPOSO", clase = "";
  const daemon = E.estado && E.estado.mentes.some((m) => m.daemon && m.daemon.en_ejecucion);
  if (!E.conectado) { texto = "SIN CONEXIÓN CON EL VISOR"; clase = "alerta"; }
  else if (f && !f.resultado) { texto = `REFORMANDO ${f.nombre} · ${f.fase.toUpperCase()}`; clase = "activo"; }
  else if (activa) { texto = t.nombre.toUpperCase(); clase = "activo"; }
  else if (daemon) { texto = "DAEMON EN MARCHA"; clase = "activo"; }
  if ($("estado-texto").textContent !== texto) $("estado-texto").textContent = texto;
  g.className = clase;
}

function sincronizarRecuerdos() {
  const todos = [];
  for (const m of E.estado.mentes) for (const r of m.recuerdos || []) todos.push({ ...r, id: `${m.nombre}:${r.id}`, mente: m.nombre });
  const antes = E.recuerdos.map((r) => r.id).join("|"), ahora = todos.map((r) => r.id).join("|");
  if (antes === ahora) return;
  if (E.recuerdosVistos) for (const r of todos) if (!E.recuerdosVistos.has(r.id)) E.nacimiento.set("recuerdo:" + r.id, E.render.tiempo);
  E.recuerdosVistos = new Set(todos.map((r) => r.id));
  const eraSeleccion = E.seleccion;
  E.recuerdos = todos;
  if (eraSeleccion >= E.nFunc) seleccionar(-1);
  reconstruirSomas();
  if (E.seleccion >= 0) E.render.estadoSoma(E.seleccion, ESTADO.seleccion);
  if (E.foco && !E.foco.resultado && E.foco.indice >= 0) E.render.estadoSoma(E.foco.indice, ESTADO.reforma);
}

// ------------------------------------------------------------------ rótulos 3D

const rotulos = [];
const tmp = [0, 0, 0];

function crearRotulos() {
  const capa = $("rotulos");
  REGIONES.forEach((r) => {
    const el = document.createElement("div");
    el.className = "rotulo";
    el.innerHTML = `${r.nombre}<span class="accion"></span>`;
    capa.appendChild(el);
    const a = E.cerebro.anclas[r.id], c = E.render.centro;
    const d = [a[0] - c[0], a[1] - c[1], a[2] - c[2]], l = Math.hypot(...d) || 1;
    rotulos.push({ el, accion: el.lastChild, normal: d.map((x) => x / l), pos: r.id === 7 ? a : [a[0] + d[0] / l * 0.07, a[1] + d[1] / l * 0.07, a[2] + d[2] / l * 0.07], texto: "" });
  });
  const foco = document.createElement("div");
  foco.id = "etiqueta-foco"; foco.style.display = "none";
  capa.appendChild(foco);
  const cursor = document.createElement("div");
  cursor.id = "etiqueta-cursor"; cursor.style.display = "none";
  capa.appendChild(cursor);
}

function moverRotulos() {
  const rd = E.render;
  rotulos.forEach((r, id) => {
    if (!rd.proyectar(r.pos, tmp)) { r.el.style.opacity = 0; return; }
    const frente = id === 7 ? 0.45 : rd.deFrente(r.normal);
    const act = rd.act[id];
    const op = Math.max(0.0, Math.min(1, 0.10 + frente * 1.5)) * (0.55 + 0.6 * Math.min(1, act * 1.6));
    r.el.style.opacity = op.toFixed(2);
    r.el.style.transform = `translate3d(${(tmp[0] + 16).toFixed(1)}px, ${(tmp[1] - 7).toFixed(1)}px, 0)`;
    const activo = act > 0.45;
    if (activo !== r.activo) { r.activo = activo; r.el.classList.toggle("activo", activo); }
    const texto = activo ? E.accion[id] : "";
    if (texto !== r.texto) { r.texto = texto; r.accion.textContent = corto(texto, 46); }
  });

  const ef = $("etiqueta-foco"), f = E.foco;
  const objetivo = E.seleccion >= 0 ? E.seleccion : (f && !E.focoCerrado && f.indice >= 0 && (!f.resultado || Date.now() / 1000 - (f.fin || 0) < 8) ? f.indice : -1);
  if (objetivo >= 0 && objetivo < rd.somas.length && rd.proyectar(rd.somas[objetivo].pos, tmp)) {
    const nombre = objetivo < E.nFunc ? E.funciones[objetivo].nombre : "recuerdo";
    const sub = E.seleccion >= 0 ? "seleccionada" : f.resultado ? f.resultado.replaceAll("_", " ") : `${f.fase}${f.intento ? " · intento " + f.intento : ""}`;
    const clave = nombre + sub;
    if (ef.dataset.clave !== clave) { ef.dataset.clave = clave; ef.innerHTML = `${esc(nombre)}<small>${esc(sub)}</small>`; }
    ef.style.display = "";
    ef.style.transform = `translate3d(${(tmp[0] + 18).toFixed(1)}px, ${(tmp[1] - 40).toFixed(1)}px, 0)`;
  } else ef.style.display = "none";
}

// ------------------------------------------------------------------ entrada del usuario

function controles() {
  const lienzo = $("lienzo"), rd = E.render, cam = rd.camara;
  let arrastre = null;
  lienzo.addEventListener("pointerdown", (e) => {
    arrastre = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now() };
    try { lienzo.setPointerCapture(e.pointerId); } catch (err) { /* puntero sintético o ya liberado */ }
    lienzo.classList.add("arrastrando");
    cam.objetivo = null; cam.vyaw = 0; cam.vpitch = 0;
  });
  lienzo.addEventListener("pointermove", (e) => {
    if (arrastre) {
      const ahora = performance.now(), dt = Math.max(1, ahora - arrastre.t) / 1000;
      const dx = (e.clientX - arrastre.x) * 0.0062, dy = (e.clientY - arrastre.y) * 0.0062;
      cam.yaw += dx; cam.pitch += dy;
      cam.vyaw = cam.vyaw * 0.5 + (dx / dt) * 0.5; cam.vpitch = cam.vpitch * 0.5 + (dy / dt) * 0.5;
      arrastre.x = e.clientX; arrastre.y = e.clientY; arrastre.t = ahora;
      cam.reposo = 0;
      return;
    }
    const i = rd.somaEn(e.clientX, e.clientY);
    const el = $("etiqueta-cursor");
    if (i !== E.sobre) {
      E.sobre = i;
      lienzo.style.cursor = i >= 0 ? "pointer" : "";
      if (i >= 0) {
        el.textContent = i < E.nFunc ? `${E.funciones[i].nombre}  ·  ${E.funciones[i].archivo}` : `recuerdo · ${E.recuerdos[i - E.nFunc].funcion || E.recuerdos[i - E.nFunc].categoria}`;
        el.style.display = "";
      } else el.style.display = "none";
    }
    if (i >= 0) el.style.transform = `translate3d(${e.clientX + 14}px, ${e.clientY + 14}px, 0)`;
  });
  const soltar = (e) => {
    if (!arrastre) return;
    const movido = Math.hypot(e.clientX - arrastre.x0, e.clientY - arrastre.y0);
    if (performance.now() - arrastre.t > 90) { cam.vyaw = 0; cam.vpitch = 0; }
    arrastre = null;
    lienzo.classList.remove("arrastrando");
    if (movido < 5) {
      const i = rd.somaEn(e.clientX, e.clientY, 16);
      E.sonido.interfaz();
      seleccionar(i);
    }
    $("pista").style.opacity = 0;
  };
  lienzo.addEventListener("pointerup", soltar);
  lienzo.addEventListener("pointercancel", () => { arrastre = null; lienzo.classList.remove("arrastrando"); });
  lienzo.addEventListener("pointerleave", () => { E.sobre = -1; $("etiqueta-cursor").style.display = "none"; });
  lienzo.addEventListener("wheel", (e) => {
    e.preventDefault();
    cam.distObj = Math.max(2.1, Math.min(7.5, cam.distObj * Math.exp(e.deltaY * 0.0011)));
    cam.reposo = 0;
  }, { passive: false });
  lienzo.addEventListener("dblclick", () => { cam.distObj = 3.9; });
  window.addEventListener("resize", () => rd.redimensionar());

  $("fpsmax").addEventListener("change", (e) => aplicarFpsMax(e.target.value));
  $("velpulsos").addEventListener("change", (e) => aplicarVelPulsos(e.target.value));
  $("calidad").addEventListener("change", (e) => {
    const v = e.target.value;
    if (v === "auto") rd.fijarCalidad(0, true); else rd.fijarCalidad(Number(v), false);
  });
  $("btn-sonido").addEventListener("click", () => {
    const s = E.sonido;
    if (!s.ctx) s.iniciar(); else s.silenciar(s.activo);
    $("btn-sonido").textContent = s.activo ? "♪ sonido" : "♪ silencio";
  });
  $("foco-cerrar").addEventListener("click", () => { E.sonido.interfaz(); if (E.seleccion >= 0) seleccionar(-1); else { E.focoCerrado = true; pintarFoco(); } });
  $("btn-entrenar").addEventListener("click", async () => {
    E.sonido.interfaz();
    const v = $("rondas").value; // "h8": intensivo de 8 horas (los tres gimnasios, lo no dominado primero)
    const r = await accion(v.startsWith("h") ? { accion: "entrenar", horas: Number(v.slice(1)) } : { accion: "entrenar", rondas: Number(v) });
    $("tarea").textContent = r.ok ? `${r.mensaje}: cargando el modelo…` : (r.error || r.mensaje || "No se pudo lanzar");
  });
  $("btn-detener").addEventListener("click", async () => { E.sonido.interfaz(); await accion({ accion: "detener" }); soltarTodo(); });
  $("btn-repetir").addEventListener("click", () => { E.sonido.interfaz(); repetir(); });
  window.addEventListener("keydown", (e) => {
    const escribiendo = e.target instanceof HTMLInputElement || e.target instanceof HTMLSelectElement;
    if (e.key === "Escape") { if (escribiendo) e.target.blur(); cerrarResultados(); seleccionar(-1); return; }
    if (escribiendo) return;
    if (e.key === "/") { e.preventDefault(); $("buscar").focus(); $("buscar").select(); }
    if (e.key === " ") { e.preventDefault(); cam.auto = !cam.auto; cam.reposo = cam.auto ? 99 : 0; E.sonido.interfaz(); }
    else if (e.key === "+" || e.key === "=") cam.distObj = Math.max(2.1, cam.distObj / 1.15);
    else if (e.key === "-") cam.distObj = Math.min(7.5, cam.distObj * 1.15);
    else if (e.key === "ArrowLeft") { cam.vyaw -= 1.6; cam.reposo = 0; }
    else if (e.key === "ArrowRight") { cam.vyaw += 1.6; cam.reposo = 0; }
    else if (e.key === "ArrowUp") { cam.vpitch -= 1.2; cam.reposo = 0; }
    else if (e.key === "ArrowDown") { cam.vpitch += 1.2; cam.reposo = 0; }
  });
  $("btn-ajustes").addEventListener("click", () => $("ajustes").classList.toggle("oculto"));
  const ayuda = (abrir) => { $("ayuda").classList.toggle("oculto", !abrir); };
  $("btn-ayuda").addEventListener("click", () => ayuda($("ayuda").classList.contains("oculto")));
  $("btn-ayuda-cerrar").addEventListener("click", () => ayuda(false));
  $("ayuda").addEventListener("click", (e) => { if (e.target === $("ayuda")) ayuda(false); });
  window.addEventListener("keydown", (e) => {
    const escribiendo = e.target instanceof HTMLInputElement || e.target instanceof HTMLSelectElement;
    if (e.key === "Escape") { ayuda(false); $("ajustes").classList.add("oculto"); }
    else if (e.key === "?" && !escribiendo) ayuda($("ayuda").classList.contains("oculto"));
  });
  pintarAprendizaje();
  setInterval(pintarAprendizaje, 60000);
  buscador();
}

// ------------------------------------------------------------------ buscador de funciones

let resultados = [], resActivo = 0;

function cerrarResultados() { $("resultados").classList.add("oculto"); resultados = []; }

function buscador() {
  const entrada = $("buscar"), caja = $("resultados");
  const pintar = () => {
    if (!resultados.length) { caja.innerHTML = `<div class="vacio">Ninguna función coincide.</div>`; caja.classList.remove("oculto"); return; }
    caja.innerHTML = resultados.map((i, k) => {
      const f = E.funciones[i];
      const marca = E.estadoFuncion.get(f.id) === ESTADO.optimizada ? " · optimizada" : f.operable ? " · optimizable" : "";
      return `<div data-k="${k}" class="${k === resActivo ? "activo" : ""}"><b>${esc(f.nombre)}</b><small>${esc(f.archivo)}:${f.linea}${marca}</small></div>`;
    }).join("");
    caja.classList.remove("oculto");
  };
  const elegir = (k) => {
    const i = resultados[k];
    if (i === undefined) return;
    entrada.value = E.funciones[i].nombre;
    cerrarResultados();
    entrada.blur();
    E.sonido.interfaz();
    seleccionar(i);
  };
  entrada.addEventListener("input", () => {
    const q = entrada.value.trim().toLowerCase();
    if (!q) { cerrarResultados(); return; }
    // Primero los que empiezan por la consulta, luego los que la contienen (en el nombre o en el archivo).
    const empieza = [], contiene = [];
    E.funciones.forEach((f, i) => {
      const n = f.nombre.toLowerCase(), simple = n.split(".").pop();
      if (n.startsWith(q) || simple.startsWith(q)) empieza.push(i);
      else if (n.includes(q) || f.archivo.toLowerCase().includes(q)) contiene.push(i);
    });
    resultados = empieza.concat(contiene).slice(0, 40);
    resActivo = 0;
    pintar();
  });
  entrada.addEventListener("keydown", (e) => {
    if (!resultados.length) return;
    if (e.key === "ArrowDown") { e.preventDefault(); resActivo = (resActivo + 1) % resultados.length; pintar(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); resActivo = (resActivo - 1 + resultados.length) % resultados.length; pintar(); }
    else if (e.key === "Enter") { e.preventDefault(); elegir(resActivo); }
  });
  $("reformas").addEventListener("click", (e) => {
    const celda = e.target.closest("[data-k]");
    if (!celda) return;
    const r = E.reformas[Number(celda.dataset.k)];
    if (r && r.indice >= 0) { E.sonido.interfaz(); seleccionar(r.indice); }
  });
  caja.addEventListener("mousedown", (e) => { // mousedown: antes de que el campo pierda el foco
    const fila = e.target.closest("[data-k]");
    if (fila) { e.preventDefault(); elegir(Number(fila.dataset.k)); }
  });
  entrada.addEventListener("blur", () => setTimeout(cerrarResultados, 150));
}

function pintarSistemas() {
  const caja = $("sistemas");
  REGIONES.forEach((r) => {
    const el = document.createElement("div");
    el.className = "sistema";
    el.title = r.papel;
    el.innerHTML = `<div class="fila"><span class="nombre">${r.nombre}</span><span class="anat">${r.anatomia}</span></div><div class="barra-act"><i></i></div><div class="accion">${esc(r.papel)}</div>`;
    el.addEventListener("click", () => { E.sonido.interfaz(); E.render.mirarHacia(E.cerebro.anclas[r.id]); tocar(r.id, 0.8); E.render.onda(E.cerebro.anclas[r.id]); });
    caja.appendChild(el);
    r._barra = el.querySelector("i"); r._accion = el.querySelector(".accion"); r._el = el;
  });
}

function refrescarSistemas() {
  REGIONES.forEach((r) => {
    const a = Math.min(1, E.render.act[r.id]);
    r._barra.style.transform = `scaleX(${a.toFixed(3)})`;
    const activo = a > 0.45;
    if (activo !== r._activo) { r._activo = activo; r._el.classList.toggle("activo", activo); }
  });
  if (E.accionCambio) {
    E.accionCambio = false;
    REGIONES.forEach((r) => { const t = E.accion[r.id] || r.papel; if (r._accion.textContent !== t) r._accion.textContent = t; });
  }
}

// ------------------------------------------------------------------ fondo de código real

async function fondoDeCodigo() {
  let fragmentos = [];
  try { fragmentos = (await api("/api/codigo")).fragmentos; } catch (e) { return; }
  if (!fragmentos.length) return;
  document.querySelectorAll(".columna").forEach((col, k) => {
    const trozo = [];
    for (let j = 0; j < 7; j++) trozo.push(fragmentos[(k * 5 + j) % fragmentos.length]);
    const texto = trozo.join("\n\n") + "\n\n";
    col.textContent = texto + texto; // duplicado: el bucle de la animación no tiene costura
  });
}

// ------------------------------------------------------------------ bucles

async function sondearEventos() {
  try {
    const c = E.cursores ? encodeURIComponent(JSON.stringify(E.cursores)) : "null";
    const r = await api(`/api/eventos?c=${c}`);
    const inicial = E.cursores === null;
    E.cursores = r.cursores;
    E.tarea = r.tarea;
    E.conectado = true;
    recibir(r.eventos, inicial);
    recibirActividad(r.actividad, r.actividad_t);
    vaciarCola(performance.now() - ultimoFotograma > 1500);
    pintarReformas();
  } catch (err) {
    E.conectado = false;
  }
  pintarTarea();
  setTimeout(sondearEventos, 750);
}

async function sondearEstado() {
  try {
    E.estado = await api("/api/estado");
    E.tarea = E.estado.tarea;
    sincronizarRecuerdos();
    pintarEstado();
    const estructura = await api("/api/estructura");
    if (estructura.revision !== E.estructura.revision) { cargarEstructura(estructura, true); pintarEstado(); }
  } catch (err) { /* se reintenta */ }
  E.pedirEstado = false;
}


// ------------------------------------------------------------------ preferencias: límite de fps y velocidad de los pulsos

function leerPreferencia(clave, porDefecto) {
  try { return localStorage.getItem(clave) ?? porDefecto; } catch { return porDefecto; }
}
function guardarPreferencia(clave, valor) {
  try { localStorage.setItem(clave, valor); } catch { /* sin almacenamiento: solo dura esta sesión */ }
}

// Velocidad de los pulsos: solo cambia cuánto tardan en recorrer su llamada (siguen siendo las mismas llamadas medidas).
function aplicarVelPulsos(valor) {
  E.velPulsos = Math.max(0.25, Math.min(4, Number(valor) || 1));
  $("velpulsos").value = String(E.velPulsos);
  guardarPreferencia("mm.velpulsos", String(E.velPulsos));
}

function aplicarFpsMax(valor) {
  E.fpsMax = Number(valor) || 0; // 0 = sin límite (lo que dé la pantalla)
  E.render.objetivoMs = E.fpsMax ? 1000 / E.fpsMax : 1000 / 60;
  $("fpsmax").value = String(E.fpsMax);
  guardarPreferencia("mm.fpsmax", String(E.fpsMax));
}

let cuadro = 0, previo = 0;
const focoCaja = $("foco");

// El cerebro se coloca y se escala en el hueco libre de la pantalla: entre la barra superior y lo primero que
// haya debajo (la ficha del foco si está abierta; en ventana estrecha, los paneles apilados).
function encuadrar() {
  const rd = E.render, alto = window.innerHeight || 1;
  const arriba = $("barra").getBoundingClientRect().bottom;
  let abajo = alto;
  if (!focoCaja.classList.contains("oculto")) abajo = focoCaja.getBoundingClientRect().top;
  else if (window.innerWidth <= 900) abajo = $("paneles").getBoundingClientRect().top;
  const libre = Math.max(0.2, (abajo - arriba) / alto);
  rd.subidaObj = (0.5 - (arriba + abajo) / 2 / alto) * 2 + 0.05 * libre;
  rd.encuadreObj = 0.60 / libre;
}

let ultimoFotograma = 0;

function bucle(ms) {
  requestAnimationFrame(bucle);
  // Límite de fps: se salta el fotograma si no ha pasado su intervalo (con 1 ms de margen por el redondeo).
  if (E.fpsMax && ms - (E.ultimoDibujo || 0) < 1000 / E.fpsMax - 1) return;
  E.ultimoDibujo = ms;
  ultimoFotograma = performance.now();
  const rd = E.render, t = ms / 1000, dt = Math.min(0.1, t - previo || 0.016);
  previo = t;
  if (E.cerebro) {
    const ocupado = (E.tarea && E.tarea.activa) || (E.foco && !E.foco.resultado) ? 0.05 : 0;
    let media = 0;
    for (let r = 0; r < 8; r++) {
      const base = 0.13 + ocupado;
      const obj = Math.min(1.25, base + E.impulso[r] + (E.sostenida[r] ? 0.60 + 0.20 * Math.sin(t * 5 + r) : 0));
      rd.act[r] += (obj - rd.act[r]) * (1 - Math.exp(-dt * 6));
      E.impulso[r] *= Math.exp(-dt * 1.25);
      media += rd.act[r];
    }
    if (E.alarma > 0) { E.alarma = Math.max(0, E.alarma - dt * 0.45); }
    rd.alarma = E.alarma || 0;
    procesarCola(t);
    // Tráfico real: impulsos por las llamadas medidas en los procesos de Mundo Mental.
    if (E.dentro && document.visibilityState === "visible") despacharTrafico(t);
    if (E.rehacerConexiones && rd.tiempo - E.rehacerConexiones > 2.5) { E.rehacerConexiones = 0; construirConexiones(true); }
    cuadro++;
    if (cuadro % 15 === 0) pintarReformas();
    if (cuadro % 6 === 0) { E.sonido.latido(Math.min(1, (media / 8 - 0.13) * 2.2)); refrescarSistemas(); }
    if (cuadro % 30 === 0) {
      $("fps").textContent = `${Math.round(rd.fps)} fps · ${CALIDADES[rd.calidad].nombre}`;
      if (E.pedirEstado) sondearEstado();
    }
  }
  if (cuadro % 12 === 0) encuadrar();
  rd.fotograma(ms);
  if (E.cerebro) { moverRotulos(); moverRastros(); }
}

// Entrada: el cerebro se arma con el código. Cada módulo nace a su turno (en el orden de su sistema) con sus funciones
// en espiral, y las conexiones crecen después, desde quien llama hacia quien es llamado.
function armarCerebro() {
  if (!E.nFunc) return;
  const t0 = E.render.tiempo + 0.35;
  const orden = new Map();
  E.funciones.forEach((f, i) => {
    const clave = f.archivo;
    if (!orden.has(clave)) orden.set(clave, { region: E.somaInfo[i] ? E.somaInfo[i].region : 9, indices: [] });
    orden.get(clave).indices.push(i);
  });
  const modulos = [...orden.values()].sort((a, b) => a.region - b.region);
  const paso = Math.min(0.14, 3.2 / Math.max(1, modulos.length));
  modulos.forEach((m, k) => m.indices.forEach((i, n) => E.nacimiento.set(E.funciones[i].id, t0 + k * paso + n * 0.025)));
  E.recuerdos.forEach((r, n) => E.nacimiento.set("recuerdo:" + r.id, t0 + 0.6 + (n % 60) * 0.04));
  E.aristasVistas = new Map(); // todas las conexiones son «nuevas»: crecen
  reconstruirSomas(true);
}

async function arrancar() {
  const carga = $("carga");
  try {
    E.render = new Render($("lienzo"));
  } catch (err) {
    carga.textContent = `No se puede dibujar: ${err.message}`;
    return;
  }
  aplicarFpsMax(leerPreferencia("mm.fpsmax", "60"));
  aplicarVelPulsos(leerPreferencia("mm.velpulsos", "1"));
  requestAnimationFrame(bucle);
  await new Promise((r) => setTimeout(r, 30)); // deja pintar la pantalla de entrada antes del cálculo
  const t0 = performance.now();
  const cerebro = generarCerebro();
  E.render.cargarCerebro(cerebro);
  E.cerebro = cerebro;
  carga.textContent = `Corteza formada en ${((performance.now() - t0) / 1000).toFixed(1)} s · leyendo el código…`;
  pintarSistemas();
  crearRotulos();
  controles();
  try {
    cargarEstructura(await api("/api/estructura"));
    await sondearEstado();
    await sondearEventos();
    carga.textContent = `${E.nFunc} funciones · ${E.estructura.aristas.length} conexiones · ${E.recuerdos.length} recuerdos`;
  } catch (err) {
    carga.textContent = `Sin datos del servidor (${err.message}). El cerebro se muestra vacío.`;
  }
  fondoDeCodigo();
  setInterval(sondearEstado, 6000);
  setInterval(fondoDeCodigo, 240000);
  const entrar = (conSonido) => {
    if (conSonido) E.sonido.iniciar(); else $("btn-sonido").textContent = "♪ silencio";
    E.dentro = true;
    $("entrada").classList.add("fuera");
    E.render.onda([0.3, 0.5, 0.3]);
    for (let r = 0; r < 8; r++) tocar(r, 0.7);
    armarCerebro();
  };
  $("btn-entrar").disabled = false; $("btn-entrar-mudo").disabled = false;
  $("btn-entrar").addEventListener("click", () => entrar(true));
  $("btn-entrar-mudo").addEventListener("click", () => entrar(false));
}

window.visor = E; // para inspeccionar desde la consola del navegador
E.depurar = { reconstruirSomas, construirConexiones, cadenaReal, recorrer, recibirActividad, rastro };
arrancar();

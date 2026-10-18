"""Pestanas nuevas del visor (Conversar, Ensenar, Proyectos) y sus rutas, al estilo de visor_vivo_completo.

No reescribe ningun archivo del visor: `agregar_pestanas(pagina)` parchea la pagina en memoria con reemplazos de
texto exactos y devuelve None si algun ancla no aparece exactamente una vez (entonces el visor sigue como estaba).
Funciona con la pagina de 7 pestanas, con o sin la pestana "En vivo". Solo usa textContent via el ayudante h().

`Extras` atiende /api/conversacion, /api/buzon y /api/ensenar/*; se engancha en el servidor de visor_vivo.py.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

JS_FUNCIONES = r'''
function limpiarNodo(el) { while (el.firstChild) el.removeChild(el.firstChild); }
async function pedirApi(ruta, opc) {
  const r = await fetch(ruta, opc); const t = await r.text(); let d = null;
  try { d = JSON.parse(t); } catch (e) { d = null; }
  if (!r.ok || !d) throw new Error((d && (d.motivo || d.error)) || ("error " + r.status));
  return d;
}
function postApi(o) { return { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(o) }; }
function titularClaro() {
  const d = D && D.derivado;
  if (!D || !D.hay_mente || !d) return "Todavía no hay una mente que mostrar.";
  const a = d.adoptadas_n, v = d.vistas_n, p = d.pendientes || [];
  if (a === null || a === undefined) return "Tierra ha visto " + v + " tareas, pero no hay registro de cuáles aprendió.";
  let t = "Tierra ha aprendido " + a + " de " + v + " tareas" + (p.length ? "; " + p.length + " siguen sin resolverse." : "; no queda ninguna pendiente.");
  if (d.atasco) t += " Lleva " + d.atasco.ciclos + " ciclos seguidos atascada en: " + d.atasco.tareas.join(", ") + ".";
  return t;
}
function rResumenClaro(sec) {
  sec.appendChild(h("p", { class: "nota", style: "font-size:1.15em" }, titularClaro()));
  rResumen(sec);
}
function rConversar(sec) {
  const caja = h("textarea", { rows: "3", maxlength: "2000", "aria-label": "Mensaje para Tierra", style: "width:100%" });
  const aviso = h("p", { class: "nota", role: "status" });
  const lista = h("div", { "aria-live": "polite" });
  async function refrescar() {
    try {
      const d = await pedirApi("/api/conversacion"); limpiarNodo(lista);
      if (!d.mensajes.length) { lista.appendChild(h("p", { class: "nota" }, "Todavía no hablaste con Tierra.")); return; }
      d.mensajes.forEach(function (m) {
        lista.appendChild(h("p", null, h("strong", null, "Tú: "), m.usuario));
        lista.appendChild(h("p", { class: "nota" }, h("strong", null, "Tierra: "), m.tierra === null ? "(esperando su próximo latido…)" : m.tierra));
      });
    } catch (e) { aviso.textContent = "No se pudo leer la conversación: " + e.message; }
  }
  async function enviar() {
    const texto = caja.value.trim(); if (!texto) return;
    try { await pedirApi("/api/buzon", postApi({ texto: texto })); caja.value = ""; aviso.textContent = "Mensaje enviado. Tierra lo leerá en su próximo latido."; refrescar(); }
    catch (e) { aviso.textContent = "No se pudo enviar: " + e.message; }
  }
  sec.appendChild(h("p", null, "Escríbele a Tierra. Ella decide si hace caso; el visor solo deja el mensaje en el buzón."));
  sec.appendChild(caja);
  sec.appendChild(h("div", { class: "fila" }, h("button", { class: "boton", type: "button", onclick: enviar }, "Enviar")));
  sec.appendChild(aviso); sec.appendChild(lista); refrescar();
  const reloj = setInterval(function () {
    if (!sec.isConnected || UI.pestana !== "conversar") { clearInterval(reloj); return; }
    refrescar();
  }, 4000);
}
function rEnsenar(sec) {
  const nombre = h("input", { type: "text", "aria-label": "Nombre de la tarea", placeholder: "ajedrez_movimientos" });
  const reglas = h("textarea", { rows: "8", "aria-label": "Reglas de la tarea", style: "width:100%" });
  const estado = h("p", { class: "nota", role: "status" });
  const borrador = h("div"); borrador.hidden = true;
  const ROTULOS = { id: "Nombre", enunciado: "Qué debe hacer", funcion: "Función", visibles: "Pruebas visibles", ocultas: "Pruebas ocultas", referencia: "Solución de referencia (recomendada)" };
  async function proponer() {
    estado.textContent = "Pidiendo un borrador al modelo local… puede tardar.";
    try {
      const d = await pedirApi("/api/ensenar/proponer", postApi({ nombre: nombre.value, reglas: reglas.value }));
      limpiarNodo(borrador); const campos = {};
      borrador.appendChild(h("p", { class: "nota" }, d.aviso));
      Object.keys(ROTULOS).forEach(function (k) {
        const el = (k === "id" || k === "funcion") ? h("input", { type: "text", "aria-label": ROTULOS[k] }) : h("textarea", { rows: "4", style: "width:100%", "aria-label": ROTULOS[k] });
        el.value = d.borrador[k]; campos[k] = el;
        borrador.appendChild(h("h3", null, ROTULOS[k])); borrador.appendChild(el);
      });
      borrador.appendChild(h("div", { class: "fila" }, h("button", { class: "boton", type: "button", onclick: async function () {
        const cuerpo = {}; Object.keys(campos).forEach(function (k) { cuerpo[k] = campos[k].value; });
        try { const r = await pedirApi("/api/ensenar/guardar", postApi(cuerpo)); estado.textContent = r.motivo; borrador.hidden = true; }
        catch (e) { estado.textContent = "No se guardó: " + e.message; }
      } }, "Aprobar y guardar")));
      borrador.hidden = false; estado.textContent = "Revisa el borrador y corrígelo si hace falta.";
    } catch (e) { estado.textContent = "No se pudo proponer: " + e.message; }
  }
  sec.appendChild(h("p", null, "Escribe las reglas de lo que quieres que Tierra aprenda (por ejemplo, las del ajedrez). El modelo propone una tarea con pruebas; tú la revisas y, si la apruebas, Tierra la intentará con las mismas pruebas que las demás."));
  sec.appendChild(h("div", { class: "fila" }, h("label", null, "Nombre ", nombre)));
  sec.appendChild(reglas);
  sec.appendChild(h("div", { class: "fila" }, h("button", { class: "boton", type: "button", onclick: proponer }, "Proponer borrador")));
  sec.appendChild(estado); sec.appendChild(borrador);
}
function rProyectos(sec) {
  const d = D && D.derivado;
  sec.appendChild(h("p", { class: "nota", style: "font-size:1.15em" }, titularClaro()));
  if (!d || !d.nodos) { sec.appendChild(h("p", { class: "nota" }, "Sin datos todavía.")); return; }
  sec.appendChild(h("p", { class: "nota" }, "Una tarjeta por componente. «Sin datos todavía» significa que no dejó ningún archivo en .mente, no que esté apagado."));
  const ids = Object.keys(d.nodos).sort(function (a, b) { return (d.nodos[b].datos ? 1 : 0) - (d.nodos[a].datos ? 1 : 0); });
  const tarjetas = h("div", { class: "tarjetas" });
  ids.forEach(function (id) {
    const info = d.nodos[id];
    const t = h("div", { class: "tarjeta" }, h("h3", null, id), h("p", null, chip(info.datos ? "Con actividad" : "Sin datos todavía", info.datos ? "ok" : "pend")));
    if ((info.detalle || []).length) info.detalle.forEach(function (x) { t.appendChild(h("p", { class: "nota" }, x)); });
    else t.appendChild(h("p", { class: "nota" }, "Nada que mostrar."));
    tarjetas.appendChild(t);
  });
  sec.appendChild(tarjetas);
  const serie = d.serie_adoptadas || [];
  if (serie.length) {
    sec.appendChild(h("h2", null, "Últimos ciclos de Tierra"));
    const filas = []; let ant = 0;
    serie.forEach(function (v, i) { filas.push([String(i + 1), String(v), (v - ant >= 0 ? "+" : "") + (v - ant)]); ant = v; });
    sec.appendChild(tabla(["Ciclo", "Tareas aprendidas hasta ahí", "Nuevas en este ciclo"], filas.slice(-15)));
  }
}
'''

CAMBIOS = [
    ('["resumen","Resumen"],',
     '["resumen","Resumen"],["conversar","Conversar"],["ensenar","Enseñar"],["proyectos","Proyectos"],'),
    ('const RENDER={', JS_FUNCIONES + 'const RENDER={'),
    ('resumen:rResumen,', 'resumen:rResumenClaro,conversar:rConversar,ensenar:rEnsenar,proyectos:rProyectos,'),
]

RUTAS_POST = ("/api/buzon", "/api/ensenar/proponer", "/api/ensenar/guardar")


def agregar_pestanas(pagina: str) -> str | None:
    """Devuelve la pagina con las 3 pestanas, o None si algun ancla no aparece exactamente una vez."""
    if any(pagina.count(antes) != 1 for antes, _ in CAMBIOS):
        return None
    for antes, despues in CAMBIOS:
        pagina = pagina.replace(antes, despues)
    return pagina


class Extras:
    """Rutas de conversar y ensenar. Si faltan los PR del buzon o de las tareas del usuario, responde 503."""

    def __init__(self, raiz: str | Path):
        self.raiz = Path(raiz)
        self._razonador: Any = None

    def _ids(self) -> tuple[str, ...]:
        try:
            from mundo_mental import banco_tareas as banco
        except ImportError:
            return ()
        grupos = (getattr(banco, n, ()) for n in ("TAREAS_BASE", "TAREAS_EXTRA", "TAREAS_DIFICILES", "TAREAS_LOTE2"))
        return tuple(t.id for g in grupos for t in g)

    def manejar(self, metodo: str, ruta: str, cuerpo: bytes) -> tuple[int, dict[str, Any]]:
        try:
            from mundo_mental.api_buzon import manejar
            from mundo_mental.buzon import Buzon
            from mundo_mental.razonador import crear_razonador
            from mundo_mental.tareas_usuario import TareasUsuario
        except ImportError:
            return 503, {"ok": False, "motivo": "Faltan el buzon o las tareas del usuario (PR 32, 33 y 35)."}
        if self._razonador is None:
            self._razonador = crear_razonador()
        return manejar(metodo, ruta, cuerpo, Buzon(self.raiz), TareasUsuario(self.raiz / "tareas_usuario.json"),
                       self._razonador, self._ids())

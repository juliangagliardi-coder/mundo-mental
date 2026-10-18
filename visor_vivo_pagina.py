# -*- coding: utf-8 -*-
"""Pagina del visor vivo. Todo el DOM se crea con textContent; nunca se asigna HTML con datos."""

PAGINA = r"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mundo Mental en vivo</title>
<style>
:root{--f:#0f1420;--p:#171d2c;--p2:#1f2739;--b:#34405d;--t:#e8ebf4;--s:#aab3c8;--a:#7aa2ff;--v:#4cc38a;--am:#f0b429;--r:#ff8f8f}
*{box-sizing:border-box}body{margin:0;background:var(--f);color:var(--t);font:16px/1.5 system-ui,Segoe UI,Arial,sans-serif}
header{position:sticky;top:0;background:var(--p);border-bottom:1px solid var(--b);padding:.6em 1em;display:flex;flex-wrap:wrap;gap:.6em;align-items:center;z-index:5}
h1{font-size:1.2em;margin:0}h2{font-size:1.05em;margin:.2em 0 .5em}
button{background:var(--p2);color:var(--t);border:1px solid var(--b);border-radius:.5em;padding:.4em .9em;font:inherit;cursor:pointer}
button:hover{border-color:var(--a)}button:focus-visible,input:focus-visible{outline:3px solid var(--a);outline-offset:2px}
input{background:var(--p2);color:var(--t);border:1px solid var(--b);border-radius:.5em;padding:.5em .7em;font:inherit}
main{display:grid;grid-template-columns:2fr 1fr;gap:1em;padding:1em;max-width:1500px;margin:0 auto}
@media(max-width:900px){main{grid-template-columns:1fr}}
.panel{background:var(--p);border:1px solid var(--b);border-radius:.8em;padding:.8em 1em;margin-bottom:1em}
.aspectos{display:grid;grid-template-columns:repeat(auto-fit,minmax(18em,1fr));gap:1em}
.chip{display:inline-block;border:1px solid var(--b);border-radius:1em;padding:0 .6em;font-size:.85em;background:var(--p2)}
.ok{color:var(--v);border-color:var(--v)}.pend{color:var(--am);border-color:var(--am)}.mal{color:var(--r);border-color:var(--r)}
.nota{color:var(--s);font-size:.85em}.fila{display:flex;align-items:center;gap:.5em;font-size:.85em;margin:.15em 0}
.fila span.n{width:7.5em;color:var(--s)}.barra{flex:1;height:.7em;background:var(--p2);border:1px solid var(--b);border-radius:.4em;overflow:hidden}
.barra i{display:block;height:100%;background:var(--a)}
.ev{border-bottom:1px solid var(--b);padding:.3em 0;font-size:.88em}.ev b{color:var(--a)}.ev .h{color:var(--s);font-size:.8em}
#actividad{max-height:34em;overflow:auto}#login{max-width:22em;margin:4em auto}
.oculto{display:none}
</style></head><body>
<div id="login" class="panel oculto" role="dialog" aria-label="Entrada">
<h2>Mundo Mental</h2><p class="nota">Escribe la clave para entrar.</p>
<form id="f-login"><input id="clave" type="password" autocomplete="current-password" aria-label="Clave" autofocus>
<button type="submit">Entrar</button></form><p id="msg-login" role="status"></p></div>
<div id="app" class="oculto">
<header><h1>Mundo Mental en vivo</h1><span id="estado" role="status" class="nota">Cargando</span>
<span style="flex:1"></span>
<button id="b-lanzar" type="button">Lanzar Tierra</button><button id="b-parar" type="button">Parar</button>
<button id="b-forzar" type="button">Forzar cierre</button><button id="b-salir" type="button">Salir</button></header>
<main><section><h2>Aspectos</h2><div id="aspectos" class="aspectos"></div></section>
<aside><div class="panel"><h2>Motor</h2><div id="motor"></div></div>
<div class="panel"><h2>Actividad en vivo</h2><div id="actividad"></div></div></aside></main></div>
<script>
"use strict";
const $ = (id) => document.getElementById(id);
function h(tag, cls, ...hijos) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  for (const c of hijos) { if (c === null || c === undefined) continue; e.appendChild(typeof c === "object" ? c : document.createTextNode(String(c))); }
  return e;
}
function vaciar(e) { while (e.firstChild) e.removeChild(e.firstChild); }
function sd(v) { return (v === null || v === undefined || v === "") ? "sin dato" : v; }
function hora(iso) { const d = new Date(iso); return isNaN(d) ? "" : d.toLocaleTimeString("es"); }
async function api(ruta, cuerpo) {
  const op = cuerpo === undefined ? {} : {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(cuerpo)};
  const r = await fetch(ruta, op);
  let datos = {}; try { datos = await r.json(); } catch (e) {}
  return {ok: r.ok, estado: r.status, datos};
}
function barras(obj) {
  const caja = h("div");
  for (const k of Object.keys(obj || {})) {
    const v = Math.max(0, Math.min(1, Number(obj[k]) || 0));
    const i = h("i"); i.style.width = (v * 100).toFixed(0) + "%";
    caja.appendChild(h("div", "fila", h("span", "n", k), h("div", "barra", i), h("span", "nota", v.toFixed(2))));
  }
  return caja;
}
function tarjeta(a) {
  const t = h("div", "panel");
  t.appendChild(h("h2", null, a.nombre));
  t.appendChild(h("span", "chip ok", "estado: " + sd(a.estado_interno)));
  t.appendChild(h("p", "nota", sd(a.proposito)));
  t.appendChild(h("div", "nota", "Necesidades")); t.appendChild(barras(a.necesidades));
  t.appendChild(h("div", "nota", "Disposiciones")); t.appendChild(barras(a.disposiciones));
  t.appendChild(h("p", "nota", "Atendidos: " + sd(a.atendidos) + " · Ignorados: " + sd(a.ignorados)));
  if (a.compromisos && a.compromisos.length) {
    t.appendChild(h("div", "nota", "Compromisos activos"));
    for (const c of a.compromisos) t.appendChild(h("div", "ev", c));
  }
  t.appendChild(h("div", "nota", "Lo ultimo que se contó"));
  for (const e of (a.diario || []).slice().reverse()) t.appendChild(h("div", "ev", h("span", "h", hora(e.momento) + " "), e.relato));
  if (!(a.diario || []).length) t.appendChild(h("div", "nota", "Todavia no ha escrito nada."));
  return t;
}
function pintar(d) {
  $("estado").textContent = d.existe ? "Carpeta " + d.raiz : "No se encuentra " + d.raiz + " (normal si Tierra aun no ha trabajado)";
  const m = $("motor"); vaciar(m);
  if (d.motor) {
    const cls = d.motor.estado === "despierto" ? "chip ok" : "chip pend";
    m.appendChild(h("span", cls, d.motor.estado));
    m.appendChild(h("p", "nota", "Ciclo " + sd(d.motor.ciclo) + " · latidos " + sd(d.motor.latidos_totales) + (d.motor.motivo ? " · motivo: " + d.motor.motivo : "")));
  } else m.appendChild(h("p", "nota", "Sin motor.json: Tierra aun no ha arrancado en esta carpeta."));
  m.appendChild(h("p", "nota", d.tierra.lanzada_por_visor ? "Tierra esta corriendo (lanzada desde este visor)." : "Tierra no esta lanzada desde este visor."));
  if (d.tierra.parar_pedido) m.appendChild(h("p", "nota", "Hay una orden de parar pendiente."));
  const c = $("aspectos"); vaciar(c);
  if (!d.aspectos.length) c.appendChild(h("p", "nota", "Aun no hay Aspectos con identidad guardada."));
  for (const a of d.aspectos) c.appendChild(tarjeta(a));
  const ac = $("actividad"); vaciar(ac);
  for (const e of d.actividad.slice().reverse()) {
    const quien = e.aspecto || e.actor || e.fuente;
    const texto = e.relato || ((e.accion || e.tipo || "") + (e.resultado ? " → " + e.resultado : ""));
    ac.appendChild(h("div", "ev", h("span", "h", hora(e.momento) + " "), h("b", null, quien), " ", texto));
  }
  if (!d.actividad.length) ac.appendChild(h("p", "nota", "Sin actividad registrada todavia."));
}
let temporizador = null;
async function refrescar() {
  const r = await api("/api/estado");
  if (r.estado === 401) { mostrarLogin(); return; }
  if (r.ok) pintar(r.datos);
}
function mostrarApp() { $("login").classList.add("oculto"); $("app").classList.remove("oculto"); refrescar(); if (!temporizador) temporizador = setInterval(refrescar, 2000); }
function mostrarLogin() { $("app").classList.add("oculto"); $("login").classList.remove("oculto"); if (temporizador) { clearInterval(temporizador); temporizador = null; } }
$("f-login").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const r = await api("/api/entrar", {clave: $("clave").value}); $("clave").value = "";
  const frases = {incorrecta: "Clave incorrecta.", bloqueado: "Demasiados intentos. Espera 15 minutos.", sin_clave: "El visor no tiene clave creada."};
  if (r.ok) { $("msg-login").textContent = ""; mostrarApp(); } else $("msg-login").textContent = frases[r.datos.error] || "No se pudo entrar.";
});
async function orden(ruta, cuerpo) { const r = await api(ruta, cuerpo || {}); $("estado").textContent = "Resultado: " + sd(r.datos.resultado || r.datos.error); refrescar(); }
$("b-lanzar").addEventListener("click", () => orden("/api/tierra/lanzar"));
$("b-parar").addEventListener("click", () => orden("/api/tierra/parar"));
$("b-forzar").addEventListener("click", () => { if (confirm("Forzar el cierre de Tierra? Puede interrumpir un ciclo a medias.")) orden("/api/tierra/forzar"); });
$("b-salir").addEventListener("click", async () => { await api("/api/salir", {}); mostrarLogin(); });
refrescar();
</script></body></html>
"""

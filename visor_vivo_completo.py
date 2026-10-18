# -*- coding: utf-8 -*-
"""Une el visor de 7 pestanas (visor_mundo_mental.py + visor_pagina.py) con el visor vivo.

El visor de 7 pestanas no se modifica: aqui se le anade, en memoria, una pestana "En vivo" y se le pone delante
la pagina de entrada con clave. Si esos dos archivos no estan junto a este, el visor vivo funciona en modo basico.
"""
from __future__ import annotations

JS_VIVO = r"""
let msgVivo = "";
async function vivoOrden(ruta) {
  try { const r = await fetch(ruta, {method: "POST", headers: {"Content-Type": "application/json"}, body: "{}"}); const d = await r.json(); msgVivo = "Resultado: " + (d.resultado || d.error || SD); }
  catch (e) { msgVivo = "No se pudo enviar la orden."; }
  render("vivo");
}
function vivoBarras(o) {
  const caja = h("div");
  Object.keys(o || {}).forEach((k) => {
    const v = Math.max(0, Math.min(1, Number(o[k]) || 0));
    caja.appendChild(h("div", {class: "fila"}, h("span", {style: "width:8em"}, k),
      h("div", {class: "barra", style: "flex:1"}, h("span", {class: "b-ok", style: "width:" + (v * 100).toFixed(0) + "%"})), h("span", {class: "nota"}, v.toFixed(2))));
  });
  return caja;
}
function rVivo(sec) {
  const V = D.vivo;
  if (!V) { sec.appendChild(h("p", {class: "nota"}, "Sin datos en vivo.")); return; }
  sec.appendChild(h("h2", null, "Tierra"));
  sec.appendChild(h("div", {class: "fila"},
    h("button", {class: "boton", type: "button", onclick: () => vivoOrden("/api/tierra/lanzar")}, "Lanzar Tierra"),
    h("button", {class: "boton", type: "button", onclick: () => vivoOrden("/api/tierra/parar")}, "Parar"),
    h("button", {class: "boton", type: "button", onclick: () => { if (confirm("Forzar el cierre de Tierra? Puede interrumpir un ciclo a medias.")) vivoOrden("/api/tierra/forzar"); }}, "Forzar cierre"),
    h("span", {class: "nota"}, msgVivo)));
  sec.appendChild(h("p", {class: "nota"}, (V.tierra.lanzada_por_visor ? "Tierra esta corriendo (lanzada desde este visor)." : "Tierra no esta lanzada desde este visor." + (V.motor ? " Puede estar corriendo por fuera." : "")) + (V.tierra.parar_pedido ? " Hay una orden de parar pendiente." : "")));
  if (V.motor) sec.appendChild(h("p", null, chip(String(V.motor.estado), V.motor.estado === "despierto" ? "ok" : "pend"), " Ciclo " + nv(V.motor.ciclo) + " · latidos " + nv(V.motor.latidos_totales)));
  sec.appendChild(h("h2", null, "Aspectos"));
  if (!V.aspectos.length) sec.appendChild(h("div", {class: "vacio", role: "status"}, "Aun no hay Aspectos con identidad guardada."));
  const tarjetas = h("div", {class: "tarjetas"});
  V.aspectos.forEach((a) => {
    const t = h("div", {class: "tarjeta"}, h("h3", null, a.nombre), chip("estado: " + nv(a.estado_interno), "ok"), h("p", {class: "nota"}, nv(a.proposito)),
      h("p", {class: "nota"}, "Necesidades"), vivoBarras(a.necesidades), h("p", {class: "nota"}, "Disposiciones"), vivoBarras(a.disposiciones),
      h("p", {class: "nota"}, "Atendidos: " + nv(a.atendidos) + " · Ignorados: " + nv(a.ignorados)));
    if (!(a.diario || []).length) t.appendChild(h("p", {class: "nota"}, "Su diario esta vacio: solo anota cambios de estado, necesidades que varian 0.2 o mas y compromisos."));
    (a.diario || []).slice().reverse().forEach((e) => t.appendChild(h("p", {class: "nota"}, fecha(e.momento) + " · " + nv(e.relato))));
    tarjetas.appendChild(t);
  });
  sec.appendChild(tarjetas);
  sec.appendChild(h("h2", null, "Actividad"));
  if (!V.actividad.length) { sec.appendChild(h("p", {class: "nota"}, "Sin actividad registrada todavia.")); return; }
  sec.appendChild(tabla(["Cuando", "Quien", "Que"], V.actividad.slice().reverse().map((e) =>
    [fecha(e.momento), nv(e.aspecto || e.actor || e.fuente), e.relato || ((e.accion || e.tipo || SD) + (e.resultado ? " → " + e.resultado : ""))])));
}
"""

PAGINA_LOGIN = r"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mundo Mental</title>
<style>
body{margin:0;background:#0f1420;color:#e8ebf4;font:16px/1.5 system-ui,Segoe UI,Arial,sans-serif}
#login{max-width:22em;margin:5em auto;background:#171d2c;border:1px solid #34405d;border-radius:.8em;padding:1em 1.2em}
input,button{background:#1f2739;color:#e8ebf4;border:1px solid #34405d;border-radius:.5em;padding:.5em .8em;font:inherit}
button{cursor:pointer}input:focus-visible,button:focus-visible{outline:3px solid #7aa2ff;outline-offset:2px}
.nota{color:#aab3c8;font-size:.9em}
</style></head><body>
<main id="login"><h1 style="font-size:1.3em;margin-top:0">Mundo Mental</h1><p class="nota">Escribe la clave para entrar.</p>
<form id="f"><input id="clave" type="password" autocomplete="current-password" aria-label="Clave" autofocus>
<button type="submit">Entrar</button></form><p id="msg" role="status"></p></main>
<script>
"use strict";
document.getElementById("f").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const c = document.getElementById("clave");
  let datos = {}, ok = false;
  try {
    const r = await fetch("/api/entrar", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({clave: c.value})});
    ok = r.ok; datos = await r.json();
  } catch (e) {}
  c.value = "";
  if (ok) { location.reload(); return; }
  const frases = {incorrecta: "Clave incorrecta.", bloqueado: "Demasiados intentos. Espera 15 minutos.", sin_clave: "El visor no tiene clave creada."};
  document.getElementById("msg").textContent = frases[datos.error] || "No se pudo entrar.";
});
</script></body></html>
"""

CAMBIOS = [
    ('const PESTANAS=[["resumen","Resumen"],', 'const PESTANAS=[["vivo","En vivo"],["resumen","Resumen"],'),
    ('const UI={pestana:"resumen"', 'const UI={pestana:"vivo"'),
    ('const RENDER={resumen:rResumen,', JS_VIVO + 'const RENDER={vivo:rVivo,resumen:rResumen,'),
    ('const r=await fetch("/datos.json",{cache:"no-store"});if(!r.ok)',
     'const r=await fetch("/datos.json",{cache:"no-store"});if(r.status===401){location.reload();return;}if(!r.ok)'),
    ('irA("resumen",false)', 'irA("vivo",false)'),
    ('<title>Mundo Mental · visor</title>', '<title>Mundo Mental · visor completo</title>'),
]


def parchear(vieja: str):
    """Anade la pestana En vivo a la pagina de 7 pestanas. Devuelve None si algun punto de anclaje no cuadra."""
    pagina = vieja
    for antes, despues in CAMBIOS:
        if pagina.count(antes) != 1:
            return None
        pagina = pagina.replace(antes, despues)
    return pagina.replace("@@MODO@@", "servir").replace("@@DATOS@@", "null")


def cargar_visor_completo():
    """Devuelve (construir_datos, pagina) si el visor de 7 pestanas esta junto a este archivo; si no, None."""
    try:
        from visor_mundo_mental import construir_datos
        from visor_pagina import PAGINA as vieja
    except ImportError:
        return None
    pagina = parchear(vieja)
    return None if pagina is None else (construir_datos, pagina)

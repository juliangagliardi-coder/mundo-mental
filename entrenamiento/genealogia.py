"""Árbol genealógico de Mundo Mental: de qué idea nació cada neurona y qué reglas generales nacieron de fundirlas.

Lee lo que el propio sistema escribió: `mundo_mental/reglas_aprendidas.py` (cada neurona dice de qué función salió la
idea y qué función aceleró), `mundo_mental/reglas_generales.py` (de qué dos madres nació cada regla general y si fue un
eureka), `neuronas_muertas.json` y los pares de expertos de la arqueología. Genera `genealogia.html`: una página sin
dependencias con las generaciones en columnas; al pasar el ratón por una regla se ilumina su linaje.

    python entrenamiento/genealogia.py [--salida genealogia.html]
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
APRENDIDAS = REPO / "mundo_mental" / "reglas_aprendidas.py"
GENERALES = REPO / "mundo_mental" / "reglas_generales.py"
MUERTAS = REPO / "mundo_mental" / "neuronas_muertas.json"
_ACELERO = re.compile(r"aceleró `([^`]+)`(?: ([\d.]+)×)?")
_ORIGEN = re.compile(r"de una? (.+?) en `([^`]+)`")
_MADRES = re.compile(r"de fundir `([^`]+)` y `([^`]+)`")


def datos() -> dict:
    nodos, aristas = {}, []

    def nodo(ident: str, tipo: str, **extra) -> None:
        nodos.setdefault(ident, {"id": ident, "tipo": tipo, **extra})

    if APRENDIDAS.is_file():
        arbol = ast.parse(APRENDIDAS.read_text(encoding="utf-8"))
        condiciones = {n.targets[0].id[3:] for n in arbol.body if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)
                       and any(k.arg == "condiciones" for k in n.value.keywords)}
        for f in arbol.body:
            if not isinstance(f, ast.FunctionDef):
                continue
            doc = ast.get_docstring(f) or ""
            origen = _ORIGEN.search(doc)
            acelero = _ACELERO.search(doc)
            nodo(f.name, "neurona", fecha=doc[9:19], acelero=acelero.group(1) if acelero else "",
                 factor=float(acelero.group(2)) if acelero and acelero.group(2) else None,
                 condiciones=f.name in condiciones, doc=doc)
            if origen:
                procedencia, funcion = origen.groups()
                tipo = "humano" if "humano" in procedencia else "idea"
                nodo(f"idea:{funcion}", tipo, etiqueta=funcion, procedencia=procedencia)
                aristas.append((f"idea:{funcion}", f.name))
    if GENERALES.is_file():
        for n in ast.parse(GENERALES.read_text(encoding="utf-8")).body:
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call):
                kw = {k.arg: ast.literal_eval(k.value) for k in n.value.keywords}
                nombre = n.targets[0].id[3:]
                doc = kw.get("doc", "")
                acelero = _ACELERO.search(doc)
                nodo(nombre, "general", fecha=doc[9:19], acelero=acelero.group(1) if acelero else "",
                     eureka="eureka" in doc, doc=doc)
                madres = _MADRES.search(doc)
                for madre in (madres.groups() if madres else ()):
                    if madre.startswith("molecula_"):
                        nodo(madre, "molecula", etiqueta=f"mejora verificada {madre[len('molecula_'):]}")
                    aristas.append((madre, nombre))
    for ident in (json.loads(MUERTAS.read_text(encoding="utf-8")) if MUERTAS.is_file() else []):
        nodo(ident, "muerta")
    for origen, destino in aristas:  # madres que ya no existen (muertas o renombradas)
        nodo(origen, "muerta")
    # Generación: 0 ideas y mejoras; 1 neuronas; 2+ reglas generales (una más que su madre más joven).
    generacion = {i: 0 for i, n in nodos.items() if n["tipo"] in ("idea", "humano", "molecula")}
    generacion.update({i: 1 for i, n in nodos.items() if n["tipo"] in ("neurona", "muerta")})
    for _ in range(10):
        for origen, destino in aristas:
            if nodos[destino]["tipo"] == "general":
                generacion[destino] = max(generacion.get(destino, 2), generacion.get(origen, 1) + 1)
    for i, n in nodos.items():
        n["generacion"] = generacion.get(i, 1)
    cifras = {
        "neuronas": sum(n["tipo"] == "neurona" for n in nodos.values()),
        "generales": sum(n["tipo"] == "general" for n in nodos.values()),
        "eurekas": sum(bool(n.get("eureka")) for n in nodos.values()),
        "humanas": sum(n["tipo"] == "humano" for n in nodos.values()),
        "condiciones": sum(bool(n.get("condiciones")) for n in nodos.values()),
        "muertas": sum(n["tipo"] == "muerta" for n in nodos.values()),
    }
    return {"nodos": list(nodos.values()), "aristas": aristas, "cifras": cifras}


PLANTILLA = """<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Genealogía de Mundo Mental</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>
body{margin:0;background:#05070d;color:#cfe8ff;font:13px/1.4 system-ui,sans-serif}
header{padding:16px 22px}h1{margin:0;font-size:20px;letter-spacing:.2em}small{color:#7d93ad}
#cifras{display:flex;flex-wrap:wrap;gap:28px;padding:0 22px 8px}#cifras b{display:block;font-size:26px;color:#fff}
#detalle{padding:6px 22px;min-height:40px;color:#9fe8c8;max-width:1100px}
#lienzo{overflow:auto;padding:0 22px 30px}svg text{font-size:11px;fill:#9fb6cf;cursor:default}
.arista{stroke:#2b4a70;stroke-width:1;fill:none;opacity:.55}.arista.luz{stroke:#9fe8c8;opacity:1;stroke-width:1.6}
.nodo circle{stroke:#05070d;stroke-width:1.5}.nodo.apagado{opacity:.18}.arista.apagado{opacity:.06}
.cabecera{font-size:12px;fill:#7d93ad;letter-spacing:.15em}
</style></head><body><header><h1>GENEALOGÍA DE MUNDO MENTAL</h1>
<small>De qué idea nació cada regla que el sistema escribió solo. Pasa el ratón por una regla para ver su linaje.</small></header>
<div id="cifras"></div><div id="detalle"></div><div id="lienzo"></div>
<script>
const D = __DATOS__;
const C = D.cifras;
document.getElementById('cifras').innerHTML = [['neuronas', 'neuronas vivas'], ['generales', 'reglas generales'],
  ['eurekas', 'eurekas'], ['humanas', 'ideas de expertos'], ['condiciones', 'con condiciones aprendidas'],
  ['muertas', 'muertas']].map(([k, t]) => `<div><b>${C[k]}</b>${t}</div>`).join('');
const color = {idea: '#5b7fa6', humano: '#f2c14e', molecula: '#7d93ad', neurona: '#4fc3f7', general: '#9fe8c8',
  muerta: '#5a5a66'};
const titulos = ['IDEAS Y MEJORAS', 'NEURONAS', 'REGLAS GENERALES', 'GENERALES DE GENERALES', 'NIVEL 4'];
const cols = {};
for (const n of D.nodos) (cols[n.generacion] ??= []).push(n);
const ancho = 300, alto = 15, arriba = 40;
const pos = {};
let maxFilas = 0;
// Cada columna se ordena por la altura media de sus madres (menos cruces); la primera, alfabética.
const madres = {};
for (const [a, b] of D.aristas) (madres[b] ??= []).push(a);
for (const g of Object.keys(cols).map(Number).sort((a, b) => a - b)) {
  const lista = cols[g];
  const media = n => { const ys = (madres[n.id] || []).filter(m => pos[m]).map(m => pos[m][1]);
    return ys.length ? ys.reduce((a, b) => a + b) / ys.length : 1e9; };
  lista.sort((a, b) => g === 0 ? (a.etiqueta || a.id).localeCompare(b.etiqueta || b.id) : media(a) - media(b));
  lista.forEach((n, i) => pos[n.id] = [40 + g * ancho, arriba + i * alto]);
  maxFilas = Math.max(maxFilas, lista.length);
}
const ns = 'http://www.w3.org/2000/svg';
const svg = document.createElementNS(ns, 'svg');
svg.setAttribute('width', 40 + Object.keys(cols).length * ancho);
svg.setAttribute('height', arriba + maxFilas * alto + 20);
const el = (tipo, atr) => { const e = document.createElementNS(ns, tipo); for (const k in atr) e.setAttribute(k, atr[k]); return e; };
for (const g of Object.keys(cols)) {
  const t = el('text', {x: 40 + g * ancho - 6, y: 20, class: 'cabecera'}); t.textContent = titulos[g] || ''; svg.append(t);
}
const aristas = D.aristas.filter(([a, b]) => pos[a] && pos[b]).map(([a, b]) => {
  const [x1, y1] = pos[a], [x2, y2] = pos[b], m = (x1 + x2) / 2;
  const p = el('path', {d: `M${x1},${y1} C${m},${y1} ${m},${y2} ${x2},${y2}`, class: 'arista'});
  svg.append(p); return {a, b, p};
});
const nodos = {};
for (const n of D.nodos) {
  const [x, y] = pos[n.id];
  const g = el('g', {class: 'nodo'});
  g.append(el('circle', {cx: x, cy: y, r: n.eureka ? 6 : 4, fill: n.eureka ? '#ffd166' : color[n.tipo]}));
  const t = el('text', {x: x + 9, y: y + 4}); t.textContent = (n.etiqueta || n.id) + (n.eureka ? '  ★ eureka' : '');
  g.append(t); svg.append(g); nodos[n.id] = {g, n};
  g.addEventListener('mouseenter', () => resaltar(n.id));
  g.addEventListener('mouseleave', () => resaltar(null));
}
const linaje = id => {
  const s = new Set([id]);
  let cambio = true;
  while (cambio) {
    cambio = false;
    for (const {a, b} of aristas) {
      if (s.has(b) && !s.has(a)) { s.add(a); cambio = true; }
      if (s.has(a) && !s.has(b) && a === id) { s.add(b); cambio = true; }
    }
  }
  return s;
};
const detalle = document.getElementById('detalle');
function resaltar(id) {
  const s = id ? linaje(id) : null;
  for (const k in nodos) nodos[k].g.classList.toggle('apagado', !!s && !s.has(k));
  for (const r of aristas) {
    r.p.classList.toggle('luz', !!s && s.has(r.a) && s.has(r.b));
    r.p.classList.toggle('apagado', !!s && !(s.has(r.a) && s.has(r.b)));
  }
  const n = id && nodos[id].n;
  detalle.textContent = !n ? '' : n.doc || (n.tipo === 'humano' ? `Mejora de un experto: ${n.etiqueta} (${n.procedencia})`
    : n.tipo === 'idea' ? `Idea vista en ${n.etiqueta} (${n.procedencia})` : n.tipo === 'muerta' ? `${n.id}: murió por selección natural`
    : n.id);
}
document.getElementById('lienzo').append(svg);
</script></body></html>"""


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--salida", type=Path, default=REPO / "genealogia.html")
    args = parser.parse_args(argv)
    d = datos()
    args.salida.write_text(PLANTILLA.replace("__DATOS__", json.dumps(d, ensure_ascii=False)), encoding="utf-8")
    print(f"{args.salida}: {d['cifras']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

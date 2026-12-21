"""Timelapse del crecimiento de Mundo Mental, sacado del historial de git (cada commit es un fotograma).

Por cada commit que tocó `mundo_mental/` cuenta las funciones del paquete (`def`) y cuántas son neuronas que el
sistema escribió solo (`aprendida_*`, commits con autor «Mundo Mental»). Genera `timelapse.html`: una página sin
dependencias que reproduce el crecimiento con los nacimientos apareciendo en su momento.

    python entrenamiento/timelapse.py [--salida timelapse.html]
"""
from __future__ import annotations

import argparse
import json

import subprocess
import sys
from pathlib import Path

_SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # Windows: sin consola fugaz (el entrenamiento corre con pythonw)

REPO = Path(__file__).resolve().parent.parent


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", creationflags=_SIN_VENTANA).stdout


def fotogramas() -> list:
    salida = []
    for linea in git("log", "--reverse", "--format=%H\x1f%aI\x1f%an\x1f%s", "--", "mundo_mental").splitlines():
        h, fecha, autor, asunto = linea.split("\x1f")
        total = aprendidas = 0
        for fila in git("grep", "-c", "-E", r"^\s*(async )?def ", h, "--", "mundo_mental/*.py").splitlines():
            total += int(fila.rsplit(":", 1)[1])
        for fila in git("grep", "-c", r"^def aprendida_", h, "--", "mundo_mental/reglas_aprendidas.py").splitlines():
            aprendidas += int(fila.rsplit(":", 1)[1])
        antes = salida[-1]["aprendidas"] if salida else 0
        salida.append({"fecha": fecha[:16].replace("T", " "), "total": total, "aprendidas": aprendidas,
                       # Nacimiento: lo guardó el propio sistema o aparecieron neuronas aprendidas nuevas.
                       "solo": autor == "Mundo Mental" or aprendidas > antes, "asunto": asunto[:110]})
    return salida


PAGINA = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>Mundo Mental · timelapse</title>
<style>
body{margin:0;background:#05070d;color:#cfe8ff;font:14px/1.4 system-ui,sans-serif}
header{padding:16px 22px}h1{margin:0;font-size:20px;letter-spacing:.2em}small{color:#7d93ad}
#cifras{display:flex;gap:28px;padding:0 22px 8px}#cifras b{display:block;font-size:26px;color:#fff}
canvas{display:block;width:100%;height:56vh}
#suceso{padding:10px 22px;min-height:44px;color:#9fe8c8}
button{background:#12233a;color:#cfe8ff;border:1px solid #2b4a70;padding:6px 14px;border-radius:6px;cursor:pointer}
input[type=range]{width:60%;vertical-align:middle}
</style></head><body>
<header><h1>MUNDO MENTAL</h1><small>Cada fotograma es un commit. Cian: funciones escritas por personas.
Verde: neuronas que nacieron solas.</small></header>
<div id="cifras"><div><b id="f">0</b>fecha</div><div><b id="t">0</b>funciones</div>
<div><b id="a">0</b>neuronas nacidas solas</div></div>
<canvas id="c"></canvas><div id="suceso"></div>
<div style="padding:0 22px 20px"><button id="p">▶ reproducir</button> <input id="r" type="range" min="0" value="0"></div>
<script>
const F = __DATOS__;
const c = document.getElementById('c'), x = c.getContext('2d'), r = document.getElementById('r');
r.max = F.length - 1;
const maxT = Math.max(...F.map(f => f.total), 1);
function dibujar(i) {
  const W = c.width = c.clientWidth * devicePixelRatio, H = c.height = c.clientHeight * devicePixelRatio;
  x.clearRect(0, 0, W, H);
  const px = k => 30 + (W - 60) * k / Math.max(F.length - 1, 1), py = v => H - 20 - (H - 50) * v / maxT;
  const capa = (clave, color, relleno) => {
    x.beginPath(); x.moveTo(px(0), py(0));
    for (let k = 0; k <= i; k++) x.lineTo(px(k), py(F[k][clave]));
    x.lineTo(px(i), py(0)); x.closePath(); x.fillStyle = relleno; x.fill();
    x.beginPath(); for (let k = 0; k <= i; k++) x[k ? 'lineTo' : 'moveTo'](px(k), py(F[k][clave]));
    x.strokeStyle = color; x.lineWidth = 2 * devicePixelRatio; x.stroke();
  };
  capa('total', '#5fd3ff', 'rgba(95,211,255,.12)');
  capa('aprendidas', '#7dffb5', 'rgba(125,255,181,.35)');
  for (let k = 0; k <= i; k++) if (F[k].solo) {
    x.beginPath(); x.arc(px(k), py(F[k].total), 4 * devicePixelRatio, 0, 7); x.fillStyle = '#7dffb5'; x.fill();
  }
  const f = F[i];
  document.getElementById('f').textContent = f.fecha.slice(0, 10);
  document.getElementById('t').textContent = f.total;
  document.getElementById('a').textContent = f.aprendidas;
  document.getElementById('suceso').textContent = (f.solo ? '🌱 ' : '') + f.asunto;
  r.value = i;
}
let i = 0, t = null;
document.getElementById('p').onclick = () => {
  if (t) { clearInterval(t); t = null; return; }
  if (i >= F.length - 1) i = 0;
  t = setInterval(() => { dibujar(i); if (++i >= F.length) { clearInterval(t); t = null; } }, 4000 / Math.max(F.length, 40));
};
r.oninput = () => { i = +r.value; dibujar(i); };
addEventListener('resize', () => dibujar(+r.value));
dibujar(F.length - 1);
</script></body></html>
"""


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--salida", type=Path, default=REPO / "timelapse.html")
    args = parser.parse_args(argv)
    datos = fotogramas()
    args.salida.write_text(PAGINA.replace("__DATOS__", json.dumps(datos, ensure_ascii=False)), encoding="utf-8")
    print(f"{len(datos)} fotogramas: {args.salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

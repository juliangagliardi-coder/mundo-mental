"""Prepara los datos del modelo propio a partir del autojuego: (función, cambio concreto, definición) → ¿gana?

v1: además de la definición de la jugada, cada par lleva el CAMBIO real que la jugada hace en esa función (diff de
las líneas que cambian), que es lo que el explorador tendrá delante al decidir. Cada función lleva su FAMILIA (el
nombre sin sufijos de variante) para que la validación cruzada no mezcle variantes de una misma función.

    python entrenamiento/modelo_propio/preparar.py
Escribe `datos/pares.json` (lo que se sube a Kaggle).
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ORIGEN = AQUI.parent / "datos"
sys.path.insert(0, str(AQUI.parent.parent))

from mundo_mental.reglas import candidatos  # noqa: E402


def familia(nombre: str) -> str:
    nombre = re.sub(r"_(m\d+|s[0-9a-f]{5})$", "", nombre)  # mutantes y sintéticas: la familia de su original
    return re.sub(r"(_h|_b|_v?\d+|_bis|_lento|_rapido)+$", "", nombre)


def diff(antes: str, despues: str) -> str:
    """Solo las líneas quitadas (-) y puestas (+): lo que la jugada cambia."""
    lineas = difflib.unified_diff(antes.splitlines(), despues.splitlines(), lineterm="", n=0)
    return "\n".join(l for l in lineas if l[:1] in "+-" and not l.startswith(("+++", "---")))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rapido", action="store_true", help="Prueba de humo del kernel (minutos, no horas)")
    ap.add_argument("--fuentes", default="gimnasio,fabrica,sintetica,mutante",
                    help="cuáles mezclar (v1.2: sintéticas y mutantes no mejoraron)")
    args = ap.parse_args()
    config = ({"preentreno_min": 1, "epocas": 1, "particiones": 1, "semillas": 1, "corpus": 2000}
              if args.rapido else {})
    defs = json.loads((ORIGEN / "jugadas.json").read_text(encoding="utf-8"))
    filas, fuente = {}, {}
    # «fabrica»: funciones reales de la fábrica de datos; entrenan pero la prueba sigue siendo solo el gimnasio,
    # así las métricas se comparan con las versiones anteriores.
    for archivo, tipo in (("autojuego.jsonl", "gimnasio"), ("autojuego_fabrica.jsonl", "fabrica"),
                          ("autojuego_sinteticas.jsonl", "sintetica"), ("autojuego_mutantes.jsonl", "mutante")):
        if tipo not in args.fuentes.split(",") or not (ORIGEN / archivo).is_file():
            continue
        for linea in (ORIGEN / archivo).read_text(encoding="utf-8").splitlines():
            d = json.loads(linea)
            filas[d["funcion"]] = d
            fuente[d["funcion"]] = tipo
    pares, sin_cambio = [], 0
    for i, (nombre, d) in enumerate(filas.items()):
        codigos = dict(candidatos(d["codigo"]))
        for j in d["jugadas"]:
            if j["nombre"] not in defs:
                continue
            cambio = diff(d["codigo"], codigos[j["nombre"]]) if j["nombre"] in codigos else ""
            sin_cambio += not cambio
            pares.append({"funcion": nombre, "familia": familia(nombre), "fuente": fuente[nombre],
                          "codigo": d["codigo"], "cambio": cambio,
                          "jugada": j["nombre"], "ok": j["ok"], "factor": j.get("factor")})
        if i % 500 == 0:
            print(i, "funciones", flush=True)
    salida = AQUI / "datos" / "pares.json"
    salida.parent.mkdir(parents=True, exist_ok=True)
    orden = list(defs)  # orden de las reglas = orden fijo actual
    salida.write_text(json.dumps({"definiciones": defs, "orden": orden, "pares": pares, "config": config}, ensure_ascii=False),
                      encoding="utf-8")
    for t in ("gimnasio", "fabrica", "sintetica", "mutante"):
        sel = [p for p in pares if p["fuente"] == t]
        print(f"  {t:<10} {len(sel):>6} pares, {sum(p['ok'] for p in sel):>5} ganan")
    print(f"{len(pares)} pares, {sum(p['ok'] for p in pares)} ganan, {len(filas)} funciones, "
          f"{len({p['familia'] for p in pares})} familias, {sin_cambio} sin cambio recuperado")
    return 0


if __name__ == "__main__":
    sys.exit(main())

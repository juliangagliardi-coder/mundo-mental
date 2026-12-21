"""Autonomía: de lo que resuelven las reglas escritas a mano, ¿cuánto resolvería Mundo Mental solo con sus reglas propias?

Sobre una muestra FIJA de 80 funciones de los gimnasios (por nombres, en `datos_fijos/muestra_autonomia.json`, versionada)
se comprueba si alguna regla propia (neurona aprendida o regla general, que el sistema escribió solo) se adopta con el
criterio real, o si la búsqueda por comportamiento (`comportamiento.py`, registro en `datos/comportamiento.jsonl`) ya la
resolvió. Es la prueba de «borrar las reglas escritas y ver cuánto re-aprende». También se anota si las reglas escritas
a mano adoptan la función (informativo: no cambia la muestra).

La muestra ya no depende del orden ni del tamaño de los gimnasios: antes salía de un `shuffle` sobre la lista y cambiaba
al quitar una función (solo 40 de 80 en común entre el 17 y el 21-dic). Si falta un nombre, la prueba falla con un
mensaje claro en vez de sustituirlo por otro.

    python entrenamiento/autonomia.py [--funciones a,b,c] [--salida ruta.jsonl]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

from condiciones import ejercicios  # noqa: E402
from eurekas import _adoptable  # noqa: E402
from entrenamiento.adopciones import registro_vigente  # noqa: E402

PROPIO = ("aprendida_", "general_")
SALIDA = AQUI / "datos" / "autonomia.jsonl"
MUESTRA = AQUI / "datos_fijos" / "muestra_autonomia.json"


def muestra_fija(lista: list, ruta: Path = MUESTRA, nombres: list | None = None) -> list:
    """Las funciones de la muestra fija, en el orden del archivo. Falla si falta alguna: no se sustituye por otra."""
    if nombres is None:
        nombres = json.loads(ruta.read_text(encoding="utf-8"))["funciones"]
    por_nombre = {n: (archivo, n, codigo) for archivo, n, codigo in lista}
    faltan = [n for n in nombres if n not in por_nombre]
    if faltan:
        raise SystemExit(f"La muestra fija de autonomía ({ruta.name}) nombra funciones que ya no están en los gimnasios: "
                         f"{', '.join(faltan)}. Restáuralas o actualiza la muestra a propósito (cambia la prueba).")
    return [por_nombre[n] for n in nombres]


def main(argv=None) -> int:
    from mundo_mental import reglas

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--funciones", default="", help="solo estas de la muestra (separadas por comas)")
    parser.add_argument("--salida", type=Path, default=SALIDA)
    args = parser.parse_args(argv)
    registro = AQUI / "datos" / "comportamiento.jsonl"
    por_comportamiento = {r["funcion"].split("#")[0] for r in registro_vigente(registro) if r["adoptable"]}
    muestra = muestra_fija(ejercicios())
    elegidas = set(filter(None, args.funciones.split(",")))
    if elegidas:
        muestra = [m for m in muestra if m[1] in elegidas]
    total = escritas_ganan = solo_reglas = propias_tambien = 0
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    with args.salida.open("a", encoding="utf-8") as f:
        for archivo, nombre, codigo in muestra:
            todos = reglas.candidatos(codigo)
            escritos = [c for n, c in todos if not any(p in n for p in PROPIO)]
            propios = [c for n, c in todos if n.startswith(PROPIO)]
            por_escritas = any(_adoptable(archivo, nombre, codigo, c) for c in escritos[:3])
            por_reglas = any(_adoptable(archivo, nombre, codigo, c) for c in propios[:3])
            solo = por_reglas or nombre in por_comportamiento
            total += 1
            escritas_ganan += por_escritas
            solo_reglas += por_reglas
            propias_tambien += solo
            f.write(json.dumps({"funcion": nombre, "propias": len(propios), "solo": solo, "por_reglas": por_reglas,
                                "por_comportamiento": nombre in por_comportamiento, "por_escritas": por_escritas},
                               ensure_ascii=False) + "\n")
            f.flush()
            print(f"{nombre}: {'TAMBIÉN SOLO' if solo else 'NO RESUELTA'}"
                  f"{'' if por_escritas else ' (las escritas tampoco la adoptan esta vez)'}", flush=True)
    print(f"--> de {total} funciones de la muestra fija, el sistema solo resuelve {propias_tambien} "
          f"({100 * propias_tambien / max(1, total):.0f} %); solo con reglas propias {solo_reglas} "
          f"({100 * solo_reglas / max(1, total):.0f} %); las reglas escritas adoptan {escritas_ganan}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

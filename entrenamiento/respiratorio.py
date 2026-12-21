"""Sistema respiratorio v0: ¿cuántas ideas muertas reviven en otra función?

Cada candidato RECHAZADO que guardó la memoria episódica (Corazón recuerda sus rechazos por función) se rompe en una
molécula: el tramo de sentencias que cambió respecto al original, con los nombres normalizados (`plantillas.py`). La
molécula se ofrece a todas las DEMÁS funciones de los gimnasios por encaje de forma, sin IA; lo que casa se verifica
con el ralentizador (equivalente en ≥ 20 entradas y ≥ 1,5× más rápido). Una idea "revive" si su molécula acelera
correctamente una función distinta de aquella en la que murió.

    python entrenamiento/respiratorio.py [--mente entrenamiento/.mente]
"""
from __future__ import annotations

import argparse
import ast
import collections
import json
import sqlite3
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

import plantillas  # noqa: E402
import ralentizador  # noqa: E402
from mundo_mental.evaluador import ejecutar_en_subproceso  # noqa: E402
from mundo_mental.reglas import candidatos  # noqa: E402


def funciones_de_gimnasios() -> dict:
    todas = {}
    for g in sorted(AQUI.glob("gimnasio*")):
        archivo = g / "ejercicios.py"
        if archivo.is_file():
            fuente = archivo.read_text(encoding="utf-8")
            for n in ast.parse(fuente).body:
                if isinstance(n, ast.FunctionDef):
                    todas.setdefault(n.name, ast.get_source_segment(fuente, n))
    return todas


def rechazos(mente: Path) -> list:
    """(función, código rechazado, motivo) de la memoria episódica."""
    c = sqlite3.connect(f"file:{mente / 'memoria' / 'biblioteca.sqlite3'}?mode=ro", uri=True)
    salida = []
    for (m,) in c.execute("select metadata from recuerdos where categoria='intento_reforma'"):
        m = json.loads(m)
        for x in m.get("rechazos") or []:
            if isinstance(x, dict) and x.get("codigo"):
                salida.append((m["funcion"], x["codigo"], str(x.get("motivo"))))
    return salida


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mente", type=Path, default=AQUI / ".mente")
    args = parser.parse_args(argv)
    funciones = funciones_de_gimnasios()
    moleculas = {}
    for funcion, codigo, motivo in rechazos(args.mente):
        original = funciones.get(funcion)
        if not original:
            continue
        m = plantillas.aprender(original, codigo)
        if m:
            clave = tuple(ast.dump(s) for s in m[0]) + ("->",) + tuple(ast.dump(s) for s in m[1])
            moleculas.setdefault(clave, (m, set(), motivo))[1].add(funcion)
    print(f"{len(funciones)} funciones en los gimnasios; {len(moleculas)} moléculas de ideas rechazadas", flush=True)
    cuenta = collections.Counter()
    revividas = set()
    for nombre, lento in funciones.items():
        propuestas = []
        for clave, (m, origenes, _) in moleculas.items():
            if nombre in origenes:
                continue  # en su propia función ya murió
            for c in plantillas.aplicar(m, lento):
                propuestas.append((clave, c))
        if not propuestas:
            continue
        cuenta["funciones_con_encaje"] += 1
        sin_regla = not candidatos(lento)
        for clave, c in propuestas[:4]:
            cuenta["probadas"] += 1
            e, r = ejecutar_en_subproceso(ralentizador.validar, (c, lento, nombre), 60.0)
            ok = e == "ok" and r.get("ok")
            print(("VIVE " if ok else "  -- ") + f"{nombre:<45} de {sorted(moleculas[clave][1])[0]:<35} "
                  + (f"{r['factor']}x" if ok else str((r or {}).get("motivo", e))[:60])
                  + ("  (sin regla)" if sin_regla else ""), flush=True)
            if ok:
                revividas.add(clave)
                cuenta["funciones_aceleradas"] += 1
                cuenta["aceleradas_sin_regla"] += sin_regla
                break
    cuenta["ideas_revividas"] = len(revividas)
    print(dict(cuenta))
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Identidades con DOS listas: descubrir que un doble bucle sobre `xs` y `ys` equivale a una operación de conjuntos.

Misma idea que `identidades.py` (Ruler/QuickSpec: enumerar, agrupar por salidas con las mismas entradas, y dentro de
cada grupo la forma lenta y la rápida dan una regla), para la familia de la intersección, la diferencia y «¿tienen
algo en común?», que en código real se escribe con dos bucles anidados o con `in` sobre una lista.

Las formas rápidas se COMPONEN desde un vocabulario pequeño: operaciones de conjuntos (&, -, |, ^), envoltorios
(sorted, len, bool, lista sin repetir en orden) y filtros que conservan el orden de `xs` con un conjunto precalculado.

    python entrenamiento/identidades_dos.py
Salida: `datos/identidades_pares_dos.jsonl` (pares lento/rápido para `nacer.py`).
"""
from __future__ import annotations

import itertools
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SALIDA = AQUI / "datos" / "identidades_pares_dos.jsonl"

INICIOS = ["res = []", "res = 0", "res = False", "res = set()"]
BUCLES = [  # (cabecera hasta la acción, sangría de la acción)
    ("for v in xs:\n        for w in ys:\n            if v == w:", 16),
    ("for v in xs:\n        if v in ys:", 12),
    ("for v in xs:\n        if v not in ys:", 12),
    ("for v in xs:\n        encontrado = False\n        for w in ys:\n            if v == w:\n                encontrado = True\n"
     "        if not encontrado:", 12),
]
ACCIONES = ["res.append(v)", "res += 1", "res = True", "res.add(v)", "res = True\nbreak"]
RETORNOS = ["res", "len(res)", "sorted(res)", "sorted(set(res))", "list(dict.fromkeys(res))"]

OPERACIONES = ["set(xs) & set(ys)", "set(xs) - set(ys)", "set(xs) | set(ys)", "set(xs) ^ set(ys)"]
ENVOLTORIOS = ["sorted({S})", "len({S})", "bool({S})"]
FILTROS = ["(lambda s: [v for v in xs if v in s])(set(ys))", "(lambda s: [v for v in xs if v not in s])(set(ys))"]
SOBRE_FILTRO = ["{F}", "len({F})", "bool({F})", "sorted({F})", "sorted(set({F}))", "list(dict.fromkeys({F}))"]


def lentas() -> list:
    salida = []
    for inicio, (cabecera, sangria), accion, ret in itertools.product(INICIOS, BUCLES, ACCIONES, RETORNOS):
        cuerpo = "\n".join(" " * sangria + linea for linea in accion.split("\n"))
        salida.append(f"def f(xs, ys):\n    {inicio}\n    {cabecera}\n{cuerpo}\n    return {ret}")
    return salida


def rapidas() -> list:
    exprs = [e.format(S=o) for e in ENVOLTORIOS for o in OPERACIONES]
    exprs += [e.format(F=f) for e in SOBRE_FILTRO for f in FILTROS]
    exprs += ["not set(xs).isdisjoint(ys)", "set(xs).isdisjoint(ys)", "any(v in set(ys) for v in xs)",
              "(lambda s: [i for i, v in enumerate(xs) if v in s])(set(ys))",
              "(lambda s: [i for i, v in enumerate(ys) if v in s])(set(xs))",
              "(lambda s: sorted(i for i, v in enumerate(ys) if v in s))(set(xs))",
              # Posición en una lista de las palabras que también están en la otra (la última posición si se repiten).
              "(lambda s: {v: i for i, v in enumerate(ys) if v in s})(set(xs))",
              "(lambda s: {v: i for i, v in enumerate(xs) if v in s})(set(ys))",
              "(lambda s: {v: i for i, v in enumerate(ys) if v not in s})(set(xs))",
              "(lambda d: {w: d[w] for w in xs if w in d})({v: i for i, v in enumerate(ys)})",
              "(lambda d: {w: d[w] for w in ys if w in d})({v: i for i, v in enumerate(xs)})"]
    return [f"def f(xs, ys):\n    return {e}" for e in exprs]


def _funcion(codigo: str):
    espacio = {}
    exec(compile(codigo, "<identidad>", "exec"), espacio)  # noqa: S102 - programas que genera este mismo módulo
    return espacio["f"]


def _valor(fn, xs, ys):
    try:
        r = fn(list(xs), list(ys))
        return ("ok", type(r).__name__, repr(r))
    except Exception as err:  # noqa: BLE001
        return ("exc", type(err).__name__)


def _entradas(rng: random.Random, n: int = 36) -> list:
    fijas = [([], []), ([1], []), ([], [1]), ([1], [1]), ([1, 2], [2, 3]), ([2, 2, 1], [2]), ([1, 2, 3], [4, 5])]
    return fijas + [([rng.randint(0, 6) for _ in range(rng.randint(0, 8))], [rng.randint(0, 6) for _ in range(rng.randint(0, 8))])
                    for _ in range(n)]


def _coste(fn, xs, ys) -> float:
    inicio = time.perf_counter()
    try:
        fn(xs[:100], ys[:100])
    except Exception:  # noqa: BLE001
        return float("inf")
    if time.perf_counter() - inicio > 0.2:
        return float("inf")
    mejor = float("inf")
    for _ in range(3):
        inicio = time.perf_counter()
        fn(list(xs), list(ys))
        mejor = min(mejor, time.perf_counter() - inicio)
    return mejor


def main() -> int:
    rng = random.Random(5)
    entradas = _entradas(rng)
    programas = lentas() + rapidas()
    grupos = defaultdict(list)
    funciones = {}
    for codigo in programas:
        try:
            fn = funciones[codigo] = _funcion(codigo)
        except SyntaxError:
            continue
        v = tuple(_valor(fn, xs, ys) for xs, ys in entradas)
        if all(x[0] == "exc" for x in v) or len(set(v)) == 1:
            continue
        grupos[v].append(codigo)
    print(f"{len(programas)} programas; {len(grupos)} comportamientos; "
          f"{sum(len(g) > 1 for g in grupos.values())} con más de una forma")
    grande = ([rng.randint(0, 2000) for _ in range(400)], [rng.randint(0, 2000) for _ in range(400)])
    verificacion = _entradas(random.Random(77), 120)
    pares = []
    for formas in grupos.values():
        if len(formas) < 2:
            continue
        costes = sorted((_coste(funciones[f], *grande), f) for f in formas)
        t_rapida, rapida = costes[0]
        for t, lenta in costes[1:]:
            if t == float("inf") or t < 2 * t_rapida or "return" not in rapida:
                continue
            if any(_valor(funciones[lenta], xs, ys) != _valor(funciones[rapida], xs, ys) for xs, ys in verificacion):
                continue
            pares.append({"nombre": "f", "lento": lenta, "rapido": rapida, "factor": round(t / t_rapida, 1)})
    pares.sort(key=lambda p: -p["factor"])
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in pares), encoding="utf-8")
    print(f"--> {len(pares)} pares con dos listas en {SALIDA}")
    for p in pares[:12]:
        print(f"  {p['factor']:>7}x  {p['lento'].splitlines()[2].strip()} ... return {p['lento'].splitlines()[-1].split('return ')[-1]}"
              f"  ->  {p['rapido'].splitlines()[-1].strip()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Mutantes de las funciones lentas de los gimnasios para el autojuego: misma idea, otra forma.

Cambios que no alteran lo que la función hace (renombrar variables, `a < b` → `b > a`, `x += 1` ↔ `x = x + 1`,
invertir un if/else con `not`, sacar el valor devuelto a una variable, quitar el docstring). La etiqueta NO se copia
del original: el autojuego (en Kaggle) vuelve a probar todas las jugadas en cada mutante. Así el explorador ve muchas
formas de los mismos problemas y aprende el problema, no la forma.

    python entrenamiento/mutar.py [--por-funcion 5]
Salida: `datos/mutantes.jsonl` ({nombre, lento, origen}, el formato de `autojuego.py --fuente`).
"""
from __future__ import annotations

import argparse
import ast
import builtins
import hashlib
import json
import random
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

from respiratorio import funciones_de_gimnasios  # noqa: E402

NOMBRES = ["x", "y", "z", "a", "b", "n", "k", "t", "v", "w", "datos", "res", "acc", "total", "valor", "item", "elem",
           "cuenta", "vistos", "salida", "num", "pos", "idx", "tmp", "arr", "seq", "p", "q", "fila", "actual"]
VOLTEO = {ast.Lt: ast.Gt, ast.Gt: ast.Lt, ast.LtE: ast.GtE, ast.GtE: ast.LtE, ast.Eq: ast.Eq, ast.NotEq: ast.NotEq}


def renombrar(fn: ast.FunctionDef, rng: random.Random) -> bool:
    reservados = set(dir(builtins)) | {fn.name}
    for n in ast.walk(fn):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            reservados |= {(a.asname or a.name).split(".")[0] for a in n.names}
        elif isinstance(n, (ast.Global, ast.Nonlocal)):
            return False
    locales = {a.arg for a in ast.walk(fn) if isinstance(a, ast.arg)} | \
              {n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    locales -= reservados
    usados = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)} | locales
    libres = [x for x in NOMBRES if x not in usados]
    rng.shuffle(libres)
    mapa = {v: libres.pop() for v in sorted(locales) if libres and rng.random() < .8}
    if not mapa:
        return False
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and n.id in mapa:
            n.id = mapa[n.id]
        elif isinstance(n, ast.arg) and n.arg in mapa:
            n.arg = mapa[n.arg]
    for n in ast.walk(fn):  # las llamadas con nombre (f(x=1)) usan el nombre del parámetro: se deja como estaba
        if isinstance(n, ast.keyword) and n.arg in mapa:
            return False
    return True


def voltear_comparaciones(fn, rng) -> bool:
    hecho = False
    for n in ast.walk(fn):
        if isinstance(n, ast.Compare) and len(n.ops) == 1 and type(n.ops[0]) in VOLTEO and rng.random() < .6:
            n.left, n.comparators = n.comparators[0], [n.left]
            n.ops = [VOLTEO[type(n.ops[0])]()]
            hecho = True
    return hecho


def incrementos(fn, rng) -> bool:
    hecho = False
    for padre in ast.walk(fn):
        for campo in ("body", "orelse"):
            cuerpo = getattr(padre, campo, None)
            if not isinstance(cuerpo, list):
                continue
            for i, s in enumerate(cuerpo):
                if isinstance(s, ast.AugAssign) and isinstance(s.target, ast.Name) and rng.random() < .6:
                    cuerpo[i] = ast.Assign([ast.Name(s.target.id, ast.Store())],
                                           ast.BinOp(ast.Name(s.target.id, ast.Load()), s.op, s.value))
                    hecho = True
    return hecho


def invertir_if(fn, rng) -> bool:
    hecho = False
    for n in ast.walk(fn):
        if isinstance(n, ast.If) and n.orelse and not (len(n.orelse) == 1 and isinstance(n.orelse[0], ast.If)) \
                and rng.random() < .5:
            n.test = ast.UnaryOp(ast.Not(), n.test)
            n.body, n.orelse = n.orelse, n.body
            hecho = True
    return hecho


def retorno_a_variable(fn, rng) -> bool:
    for cuerpo in (fn.body,):
        if cuerpo and isinstance(cuerpo[-1], ast.Return) and cuerpo[-1].value is not None \
                and not isinstance(cuerpo[-1].value, ast.Name):
            nombre = "resultado_final"
            if any(isinstance(n, ast.Name) and n.id == nombre for n in ast.walk(fn)):
                return False
            valor = cuerpo[-1].value
            cuerpo[-1:] = [ast.Assign([ast.Name(nombre, ast.Store())], valor),
                           ast.Return(ast.Name(nombre, ast.Load()))]
            return True
    return False


def sin_docstring(fn, rng) -> bool:
    if fn.body and isinstance(fn.body[0], ast.Expr) and isinstance(getattr(fn.body[0], "value", None), ast.Constant) \
            and isinstance(fn.body[0].value.value, str) and len(fn.body) > 1:
        fn.body = fn.body[1:]
        return True
    return False


MUTACIONES = [renombrar, voltear_comparaciones, incrementos, invertir_if, retorno_a_variable, sin_docstring]


def mutante(codigo: str, nombre_nuevo: str, rng: random.Random):
    arbol = ast.parse(codigo)
    fn = arbol.body[0]
    aplicadas = []
    for m in rng.sample(MUTACIONES, k=rng.randint(2, len(MUTACIONES))):
        if m(fn, rng):
            aplicadas.append(m.__name__)
    for n in ast.walk(fn):  # recursión: el nombre nuevo también dentro
        if isinstance(n, ast.Name) and n.id == fn.name:
            n.id = nombre_nuevo
    fn.name = nombre_nuevo
    ast.fix_missing_locations(arbol)
    return ast.unparse(arbol), aplicadas


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--por-funcion", type=int, default=5)
    ap.add_argument("--salida", type=Path, default=AQUI / "datos" / "mutantes.jsonl")
    args = ap.parse_args(argv)
    rng = random.Random(7)
    total = 0
    with args.salida.open("w", encoding="utf-8") as f:
        for nombre, codigo in funciones_de_gimnasios().items():
            vistos = {hashlib.md5(ast.unparse(ast.parse(codigo)).encode()).hexdigest()}
            hechos = 0
            for intento in range(args.por_funcion * 3):
                n_nuevo = f"{nombre}_m{intento}"
                try:
                    lento, aplicadas = mutante(codigo, n_nuevo, rng)
                    compile(lento, "<mutante>", "exec")
                except Exception:  # noqa: BLE001
                    continue
                huella = hashlib.md5(lento.replace(n_nuevo, nombre).encode()).hexdigest()
                if huella in vistos or not aplicadas:
                    continue
                vistos.add(huella)
                f.write(json.dumps({"nombre": n_nuevo, "lento": lento, "origen": "+".join(aplicadas),
                                    "familia": nombre}, ensure_ascii=False) + "\n")
                hechos += 1
                if hechos >= args.por_funcion:
                    break
            total += hechos
    print(f"--> {total} mutantes en {args.salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

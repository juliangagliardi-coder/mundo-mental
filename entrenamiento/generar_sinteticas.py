"""Fábrica de funciones lentas para el autojuego: moléculas AL REVÉS sobre funciones rápidas.

Cada molécula (antes → después, de una mejora adoptada, un rechazo o la fábrica) aplicada en sentido contrario
(después → antes) a una función rápida produce una versión lenta con un defecto real, de los que Mundo Mental ya ha
visto en la práctica. Se suman las inversas fijas del ralentizador. Aquí solo se GENERA (trabajo de AST, barato):
la verificación (equivalente y ≥ 1,5× más lenta) y el autojuego se hacen en Kaggle (`modelo_propio/autojuego_kaggle.py`).

Fuentes de funciones rápidas: versiones rápidas de la fábrica, mejoras adoptadas de la memoria procedural y los
pares minados. Salida: `datos/sinteticas.jsonl` con {nombre, rapido, lento, origen}.

    python entrenamiento/generar_sinteticas.py [--mente ...] [--por-funcion 12]
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import random
import sqlite3
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

import nacer  # noqa: E402
import ralentizador  # noqa: E402
from mundo_mental.moleculas import Molecula, formas_de  # noqa: E402
from respiratorio import funciones_de_gimnasios  # noqa: E402

SALIDA = AQUI / "datos" / "sinteticas.jsonl"


def rapidas(mente: Path, fabrica: Path) -> dict:
    """{nombre: código rápido}, sin duplicados de código."""
    salida, vistos = {}, set()

    def meter(nombre, codigo):
        try:
            fn = ast.parse(codigo).body[0]
        except (SyntaxError, IndexError):
            return
        if not isinstance(fn, ast.FunctionDef) or len(codigo) > 2500:
            return
        huella = hashlib.md5(ast.dump(fn).encode()).hexdigest()
        if huella in vistos:
            return
        vistos.add(huella)
        n = nombre
        while n in salida:
            n += "_b"
        salida[n] = codigo

    if fabrica.is_file():
        for linea in fabrica.read_text(encoding="utf-8").splitlines():
            d = json.loads(linea)
            meter(d["nombre"], d["rapido"])
    c = sqlite3.connect(f"file:{mente / 'memoria' / 'biblioteca.sqlite3'}?mode=ro", uri=True)
    for contenido, meta in c.execute("select contenido, metadata from recuerdos where categoria='optimizacion'"):
        meter(json.loads(meta).get("funcion") or "f", contenido)
    pares = AQUI / "datos" / "pares.jsonl"
    if pares.is_file():
        for linea in pares.read_text(encoding="utf-8").splitlines():
            d = json.loads(linea)
            if d.get("despues"):
                meter(d.get("funcion") or "f", d["despues"])
    return salida


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mente", type=Path, default=AQUI / ".mente")
    ap.add_argument("--fabrica", type=Path, default=AQUI / "datos" / "fabrica" / "pares.jsonl")
    ap.add_argument("--por-funcion", type=int, default=12, help="Máximo de versiones lentas por función rápida")
    ap.add_argument("--inversas", type=int, default=3, help="Máximo de inversas fijas por función")
    ap.add_argument("--salida", type=Path, default=SALIDA)
    ap.add_argument("--evitar", nargs="*", type=Path, default=[], help="Rondas anteriores (no se repiten)")
    args = ap.parse_args(argv)
    rng = random.Random(0)
    fuentes = rapidas(args.mente, args.fabrica)
    gimnasio = funciones_de_gimnasios()
    # moléculas al revés: el lado rápido es el patrón y el lento el resultado
    directas = nacer.fuentes(args.mente, gimnasio, args.fabrica)
    inversas = {}
    for m, _, _ in directas:
        try:
            r = Molecula(m.despues, m.antes, m.huecos)
        except SyntaxError:
            continue
        inversas.setdefault(r.ident, r)
    indice = {}
    for r in inversas.values():
        indice.setdefault((r.huecos, r.primera), []).append(r)
    print(f"{len(fuentes)} funciones rápidas; {len(inversas)} moléculas al revés", flush=True)
    total = 0
    vistos = set()
    for previo in args.evitar:  # rondas anteriores: no repetir funciones ya jugadas
        if previo.is_file():
            for linea in previo.read_text(encoding="utf-8").splitlines():
                d = json.loads(linea)
                vistos.add(hashlib.md5(ralentizador._renombrar(d["lento"], "f").encode()).hexdigest())

    def al_reves(codigo):
        fn = ast.parse(codigo).body[0]
        salida = []
        for huecos in (False, True):
            for forma in formas_de(fn, huecos):
                for r in indice.get((huecos, forma), []):
                    arbol = ast.parse(codigo)
                    try:
                        if r.aplicar(arbol.body[0]):
                            salida.append(("mol_" + r.ident, ast.unparse(arbol)))
                    except Exception:  # noqa: BLE001
                        continue
        return salida

    with args.salida.open("w", encoding="utf-8") as f:
        for nombre, rapido in fuentes.items():
            uno = al_reves(rapido)
            rng.shuffle(uno)
            dos = []  # dos defectos encadenados: el explorador tiene que elegir entre varias jugadas buenas
            for origen, lento in uno[:4]:
                try:
                    dos += [(f"{origen}+{o2}", l2) for o2, l2 in al_reves(lento) if o2 != origen]
                except SyntaxError:
                    continue
            rng.shuffle(dos)
            try:
                inv = [("inv_" + i, lento) for i, lento in ralentizador.variantes(rapido, True)]
            except Exception:  # noqa: BLE001
                inv = []
            rng.shuffle(inv)
            opciones = uno[:8] + dos[:4] + inv[:args.inversas]
            n = 0
            for origen, lento in opciones:
                huella = hashlib.md5(ralentizador._renombrar(lento, "f").encode()).hexdigest()
                if huella in vistos or lento.strip() == rapido.strip():
                    continue
                vistos.add(huella)
                nuevo = f"{nombre}_s{huella[:5]}"
                f.write(json.dumps({"nombre": nuevo, "rapido": ralentizador._renombrar(rapido, nuevo),
                                    "lento": ralentizador._renombrar(lento, nuevo),
                                    "origen": origen}, ensure_ascii=False) + "\n")
                n += 1
                if n >= args.por_funcion:
                    break
            total += n
    print(f"--> {total} funciones lentas candidatas en {args.salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Fábrica de datos para la colmena: pares (versión ingenua, versión rápida) verificados, sin parar.

En bucle, por temas: pide a modelos gratuitos (programa local claude-gratis) 40 funciones rápidas e idiomáticas,
luego la versión ingenua de cada una "como la escribiría un principiante", y verifica cada par en un proceso aparte
con `ralentizador.validar` (mismos resultados y excepciones en ≥ 20 entradas generadas, ≥ 1,5× más lenta). Lo
aceptado se acumula en `entrenamiento/datos/fabrica/pares.jsonl`; con `--gimnasio` se vuelca a
`entrenamiento/gimnasio_humano/` (ejercicios + tests + soluciones con la jugada).

Por qué: el explorador v0 aprende bien de pares reales y nada de inversas mecánicas (VISION.md). Hacen falta miles de
pares con aspecto humano, y escribirlos a mano no escala. Solo se envía a los modelos código genérico inventado por
ellos mismos: nada del proyecto ni del usuario.

    python entrenamiento/fabrica_datos.py --horas 8          (para: crear entrenamiento/datos/fabrica/PARAR)
    python entrenamiento/fabrica_datos.py --gimnasio         (vuelca lo acumulado al gimnasio humano)
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent))
import ralentizador  # noqa: E402

_SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # Windows: sin consola fugaz (el entrenamiento corre con pythonw)

CARPETA = AQUI / "datos" / "fabrica"
PARES = CARPETA / "pares.jsonl"
CLAUDE_GRATIS = Path(os.environ.get("CLAUDE_GRATIS", r"<HOME>\claude-gratis\claude_gratis.py"))

TEMAS = [
    "counting characters, words and vowels in strings", "deduplicating lists and strings keeping order",
    "anagrams and permutations of words", "palindromes and symmetric strings", "finding the first or last element "
    "that satisfies a condition", "pairs of numbers with a target sum or difference", "frequencies and modes of "
    "lists", "top-k and ranking by frequency", "grouping words by a key", "merging and intersecting lists",
    "prefix sums and range sums", "sliding windows of fixed size over lists", "longest runs and streaks",
    "two pointers on sorted lists", "binary search on sorted lists", "intervals: merging, overlapping, covering",
    "monotonic stack problems (next greater element, spans)", "queues and simulations with deque",
    "matching brackets and simple parsing", "run-length encoding and compression of strings", "comparing two "
    "strings character by character", "set operations on lists (difference, union, symmetric difference)",
    "counting inversions and order relations", "maximum and minimum with conditions", "cumulative statistics "
    "(running max, running average)", "string building and joining with separators", "searching substrings and "
    "patterns without regex", "digits of integers and number manipulation", "dictionaries of counts: merging, "
    "filtering, inverting", "subarrays with given properties", "duplicates detection and positions of duplicates",
    "sorting by multiple keys and stable ordering", "heaps for k smallest / k largest", "rotations and shifts of "
    "lists and strings", "word statistics in sentences", "validating sequences (increasing, alternating, unique)",
]

ENCARGO_RAPIDAS = """Write 40 small, DIFFERENT, pure Python 3 functions about the theme: {tema}.

Rules for every function:
- Top-level `def`, type-annotated parameters using only: int, str, list[int], list[str], dict[str, int]. One to three parameters.
- One-line docstring in Spanish saying exactly what it returns, including edge cases (empty input, ties, not found).
- The implementation must be the FAST, idiomatic one: set/frozenset for membership, collections.Counter /
  defaultdict / deque, dict lookups, str.join, bisect, heapq, prefix sums, sliding windows, two pointers, early
  exit, invariants computed once before loops. Linear or n log n.
- Any import goes INSIDE the function body (each function must be self-contained).
- Deterministic, no randomness, no I/O, no printing, no global state, must not modify its arguments.
- Must not raise on ordinary inputs of the annotated types (empty lists/strings, negatives, duplicates).
- Must be correct for ANY input of the annotated types: never assume the input is sorted, unique or non-empty
  (if the algorithm needs sorted data, sort a copy inside the function).
- 4 to 20 lines each. Distinct, descriptive names in Spanish snake_case (avoid generic names).

Output ONLY one Python code block containing the 40 functions, nothing else."""

ENCARGO_INGENUAS = """Below are fast Python functions. For EACH one, write the SLOW, naive version that a beginner programmer would write.

Rules:
- Same function name, same parameters and annotations, same docstring.
- It must return EXACTLY the same result as the fast version for every input of the annotated types, including
  edge cases (empty inputs, duplicates, ties, order of results), and raise the same kind of exception in the same
  situations. Correctness matters more than slowness.
- Make it naturally slow, the way real beginners write code: for loops over indexes, lists used for membership
  tests (`if x not in resultado`), `lista.count(x)` or `lista.index(x)` inside loops, nested loops that rescan the
  whole input, recomputing `sorted(...)`, `len(...)` or `max(...)` inside loops, building strings with `+=`,
  slicing copies inside loops.
- Do NOT use set, frozenset, collections, bisect, heapq, functools, or any clever trick. No imports.
- Do not add comments explaining the slowness.

Output ONLY one Python code block with all the naive functions, nothing else.

FAST FUNCTIONS:
"""


def funciones_de_respuesta(texto: str) -> Dict[str, str]:
    """{nombre: código} de cada `def` de nivel superior que compila sola (se descarta lo que no)."""
    bloques = re.findall(r"```(?:python)?\n(.*?)```", texto, re.S) or [texto]
    salida: Dict[str, str] = {}
    for trozo in re.split(r"\n(?=def )", "\n" + "\n".join(bloques)):
        trozo = trozo.strip("\n")
        if not trozo.startswith("def "):
            continue
        lineas = trozo.split("\n")
        for fin in range(len(lineas), 0, -1):
            candidato = "\n".join(lineas[:fin])
            try:
                arbol = ast.parse(candidato)
            except SyntaxError:
                continue
            if len(arbol.body) == 1 and isinstance(arbol.body[0], ast.FunctionDef):
                salida.setdefault(arbol.body[0].name, candidato)
            break
    return salida


def pedir(texto: str, tiempo_s: float = 1800) -> str:
    proceso = subprocess.Popen([sys.executable, str(CLAUDE_GRATIS), "tarea", "auto", "-"], stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
                               errors="replace", creationflags=_SIN_VENTANA)
    try:
        salida, _ = proceso.communicate(texto, timeout=tiempo_s)
    except subprocess.TimeoutExpired:
        # Matar el árbol entero: si solo muere el hijo, el nieto (claude.exe) se queda con la tubería abierta y
        # `communicate` espera para siempre (pasó: la fábrica parada horas sin gastar CPU).
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proceso.pid)], capture_output=True, creationflags=_SIN_VENTANA)
        else:
            proceso.kill()
        try:
            proceso.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            pass
        raise
    return salida


def ya_vistos() -> set:
    if not PARES.is_file():
        return set()
    return {json.loads(linea)["nombre"] for linea in PARES.read_text(encoding="utf-8").splitlines() if linea}


def una_ronda(tema: str, registrar) -> int:
    vistos = ya_vistos()
    del_tema = sorted(json.loads(l)["nombre"] for l in PARES.read_text(encoding="utf-8").splitlines()
                      if l and json.loads(l).get("tema") == tema) if PARES.is_file() else []
    encargo = ENCARGO_RAPIDAS.format(tema=tema)
    if del_tema:  # el mismo tema devolvía las mismas funciones: pedir otras
        encargo += ("\n\nThese functions ALREADY exist, do NOT repeat them or write near-duplicates; explore other "
                    "problems of the theme: " + ", ".join(del_tema[-80:]))
    rapidas = funciones_de_respuesta(pedir(encargo))
    if not rapidas:  # el servicio a veces responde vacío: un reintento
        rapidas = funciones_de_respuesta(pedir(encargo))
    if not rapidas:
        registrar(f"{tema}: respuesta vacía del modelo")
        return 0
    rapidas = {n: c for n, c in rapidas.items() if n not in vistos}
    if not rapidas:
        registrar(f"{tema}: sin funciones rápidas nuevas")
        return 0
    lentas = funciones_de_respuesta(pedir(ENCARGO_INGENUAS + "\n\n\n".join(rapidas.values())))
    faltan = [n for n in rapidas if n not in lentas]
    if len(faltan) > len(rapidas) // 2:  # respuesta cortada o vacía: pedir lo que falta en tandas pequeñas
        for k in range(0, len(faltan), 10):
            tanda = faltan[k:k + 10]
            lentas.update({n: c for n, c in funciones_de_respuesta(pedir(
                ENCARGO_INGENUAS + "\n\n\n".join(rapidas[n] for n in tanda))).items() if n in tanda})
    fallos: Dict[str, dict] = {}
    aceptadas = verificar_y_guardar(rapidas, lentas, tema, fallos)
    reparadas = 0
    if fallos:  # para diagnosticar temas que no dan pares (p. ej. entradas que la versión rápida supone ordenadas)
        with (CARPETA / "errores.txt").open("a", encoding="utf-8") as f:
            for n, fallo in fallos.items():
                f.write(f"[{datetime.now():%Y-%m-%d %H:%M}] {tema} | {n} | entrada {fallo.get('entrada')} | "
                        f"rápida {fallo.get('esperado')} | ingenua {fallo.get('obtenido')}\n")
    if fallos:
        partes = [f"{lentas[n]}\n# For input {f['entrada']} it must return {f['esperado']} "
                  f"(('ok', value) or ('exc', ExceptionName)) but returns {f['obtenido']}.\n# Fast reference:\n"
                  + "\n".join("# " + linea for linea in rapidas[n].splitlines()) for n, f in fallos.items()]
        arregladas = funciones_de_respuesta(pedir(ENCARGO_REPARAR + "\n\n\n".join(partes)))
        reparadas = verificar_y_guardar({n: rapidas[n] for n in arregladas if n in rapidas}, arregladas, tema)
    registrar(f"{tema}: {len(rapidas)} rápidas, {len(lentas)} ingenuas, {aceptadas} pares verificados"
              f" + {reparadas} reparados de {len(fallos)}")
    return aceptadas + reparadas


ENCARGO_REPARAR = """Each naive Python function below gives a WRONG result for the input shown in the comment under it
(the expected result comes from the fast reference version, also shown in comments). Fix each naive function so it
returns exactly what the fast version returns for EVERY input, keeping it naive and slow in the same beginner style
(plain loops, lists for membership, no set, no collections, no imports). Same name, parameters and docstring.

Output ONLY one Python code block with the fixed naive functions, nothing else.

"""


def verificar_y_guardar(rapidas: Dict[str, str], lentas: Dict[str, str], tema: str,
                        fallos: Optional[Dict[str, dict]] = None) -> int:
    """Verifica cada par y guarda los buenos. En `fallos` deja los que dieron otro resultado (para repararlos)."""
    from mundo_mental.evaluador import ejecutar_en_subproceso
    vistos = ya_vistos()
    aceptadas = 0
    with PARES.open("a", encoding="utf-8") as f:
        for nombre, rapido in rapidas.items():
            if nombre not in lentas or nombre in vistos:
                continue
            estado, r = ejecutar_en_subproceso(ralentizador.validar, (rapido, lentas[nombre], nombre), 60.0)
            if estado != "ok" or not r.get("ok"):
                if fallos is not None and estado == "ok" and r.get("motivo") == "distinto":
                    fallos[nombre] = r
                continue
            jugada = ralentizador._jugada_por_diferencia(lentas[nombre], rapido)
            f.write(json.dumps({"nombre": nombre, "tema": tema, "rapido": rapido, "lento": lentas[nombre],
                                "jugada": jugada, "factor": r["factor"], "ejemplos": r["ejemplos"]},
                               ensure_ascii=False) + "\n")
            f.flush()
            aceptadas += 1
    return aceptadas


def volcar_gimnasio(destino: Path = AQUI / "gimnasio_humano") -> int:
    otros = {n.name for g in AQUI.glob("gimnasio*") if g.is_dir() and g.resolve() != destino.resolve()
             and (g / "ejercicios.py").is_file()
             for n in ast.parse((g / "ejercicios.py").read_text(encoding="utf-8")).body if isinstance(n, ast.FunctionDef)}
    ejercicios = []
    for linea in PARES.read_text(encoding="utf-8").splitlines():
        p = json.loads(linea)
        nombre = p["nombre"] + ("_h" if p["nombre"] in otros else "")
        ejercicios.append({"nombre": nombre, "origen": p["nombre"], "inversas": ["humana"],
                           "jugadas": [ralentizador._jugada_por_diferencia(p["lento"], p["rapido"])],
                           "factor": p["factor"], "codigo": ralentizador._renombrar(p["lento"], nombre),
                           "rapido": p["rapido"], "ejemplos": p["ejemplos"]})
    ralentizador.escribir_gimnasio(ejercicios, destino)
    return len(ejercicios)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--horas", type=float, default=8.0)
    parser.add_argument("--gimnasio", action="store_true", help="Solo volcar lo acumulado al gimnasio humano")
    parser.add_argument("--importar", nargs=2, type=Path, metavar=("RAPIDAS", "LENTAS"),
                        help="Verifica y añade pares de dos archivos .py escritos aparte (mismos nombres)")
    args = parser.parse_args(argv)
    CARPETA.mkdir(parents=True, exist_ok=True)
    if args.importar:
        leer = [funciones_de_respuesta(r.read_text(encoding="utf-8")) for r in args.importar]
        print(f"{verificar_y_guardar(leer[0], leer[1], 'importado')} pares añadidos")
        return 0
    if args.gimnasio:
        print(f"{volcar_gimnasio()} ejercicios en gimnasio_humano")
        return 0

    def registrar(texto: str) -> None:
        linea = f"[{datetime.now():%Y-%m-%d %H:%M}] {texto}"
        print(linea, flush=True)
        with (CARPETA / "fabrica.log").open("a", encoding="utf-8") as f:
            f.write(linea + "\n")

    fin = time.time() + args.horas * 3600
    k = len(ya_vistos())  # empezar por temas distintos en cada arranque
    total = 0
    while time.time() < fin and not (CARPETA / "PARAR").exists():
        tema = TEMAS[k % len(TEMAS)]
        k += 1
        try:
            total += una_ronda(tema, registrar)
        except Exception as err:  # noqa: BLE001 - un tema que falla (red, cuota) no detiene la fábrica
            registrar(f"{tema}: error {type(err).__name__}: {err}")
            time.sleep(60)
    registrar(f"Fin: {total} pares nuevos; acumulados {len(ya_vistos())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

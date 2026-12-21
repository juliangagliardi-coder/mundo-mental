"""Arqueología: pares lento → rápido escritos por programadores expertos, sacados del historial de proyectos reales.

Hasta ahora Mundo Mental aprendía de ejercicios que escribíamos nosotros (y de pares sintéticos que dejan huella: el
explorador acertaba el 91 % en sintéticos y el 5 % en código real). Los commits de rendimiento de CPython, sympy o
networkx («Speed up X», «faster Y») son lo contrario: código real, escrito por expertos, y con la solución incluida.

1. `minar`: commits cuyo mensaje habla de velocidad; de cada archivo .py tocado (sin tests), las funciones de nivel
   superior que cambian entre el padre y el commit. Las versiones de los archivos se descargan por lotes (la copia es
   parcial: `git clone --filter=blob:none`).
2. `verificar`: el juez de siempre compara la versión vieja (el módulo entero del padre) con la nueva función puesta en
   su sitio: equivalente y adoptable según el criterio real. Solo los pares verificados se guardan en
   `datos/arqueologia/pares.jsonl` (formato de la fábrica: nombre, lento, rapido), de donde beben `nacer.py` y
   `generalizar.py`.

Los repositorios se clonan aparte (fuera de este proyecto); el código ajeno solo se ejecuta dentro del subproceso
aislado del evaluador, con límite de tiempo.

    python entrenamiento/arqueologia.py minar --repo ../repos_ajenos/cpython --rutas "Lib/*.py"
    python entrenamiento/arqueologia.py verificar [--hilos 2] [--maximo 200]
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import pickle
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent
sys.path.insert(0, str(REPO))

_SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # Windows: sin consola fugaz (el entrenamiento corre con pythonw)
DATOS = AQUI / "datos" / "arqueologia"
CANDIDATOS = DATOS / "candidatos.jsonl"
VEREDICTOS = DATOS / "veredictos.jsonl"
PARES = DATOS / "pares.jsonl"
PATRON = r"speed ?up|faster|optimi[sz]|performance|perf:|quicker|efficien"
MAX_LINEAS = 60
# Seguridad (16-dic): el sondeo llama a las funciones con entradas inventadas, y `webbrowser`, `shutil`... abrieron
# páginas en el navegador y crearon un archivo. Solo se verifican funciones de cálculo: ni módulos con efectos sobre el
# sistema ni funciones que nombren algo que toque archivos, red, procesos, el intérprete o la consola.
MODULOS_PROHIBIDOS = {
    "antigravity", "asyncio", "bdb", "code", "compileall", "concurrent", "ctypes", "curses", "dbm", "distutils",
    "doctest", "ensurepip", "faulthandler", "filecmp", "fileinput", "ftplib", "getpass", "gettext", "glob", "http",
    "idlelib", "imaplib", "importlib", "linecache", "locale", "logging", "mailbox", "mimetypes", "msvcrt", "multiprocessing",
    "netrc", "ntpath", "os", "pathlib", "pdb", "pip", "pkgutil", "platform", "poplib", "posixpath", "profile", "pty",
    "py_compile", "pydoc", "resource", "runpy", "sched", "select", "selectors", "setuptools", "shelve", "shutil",
    "signal", "site", "smtplib", "socket", "socketserver", "sqlite3", "ssl", "subprocess", "sysconfig", "tarfile",
    "tempfile", "test", "threading", "timeit", "tkinter", "trace", "tty", "turtle", "turtledemo", "unittest", "urllib",
    "venv", "webbrowser", "winreg", "wsgiref", "xmlrpc", "zipfile", "zipimport", "zoneinfo", "atexit", "gc", "io",
    # Líneas de órdenes, gráficos, visores y escritura de archivos de sympy y networkx; utilidades que compilan código.
    "cli", "profiling", "plotting", "preview", "interactive", "testing", "external", "utilities", "codegen",
    "benchmarks", "drawing", "readwrite", "conftest", "setup", "bin", "release", "doc", "docs", "examples",
}
FUNCIONES_PROHIBIDAS = {"main", "_main", "run", "cli", "test"}
NOMBRES_PROHIBIDOS = {
    "open", "exec", "eval", "compile", "__import__", "input", "print", "breakpoint", "exit", "quit", "globals",
    "locals", "vars", "setattr", "delattr", "os", "sys", "subprocess", "shutil", "webbrowser", "socket", "urllib",
    "http", "tempfile", "pathlib", "Path", "glob", "signal", "threading", "multiprocessing", "ctypes", "io", "time",
    "random", "warnings", "logging", "importlib", "builtins",
}


def es_segura(d: dict) -> bool:
    """¿Se puede ejecutar esta función con entradas inventadas sin tocar el sistema? (lista de exclusión; ver arriba)"""
    partes = {p.removesuffix(".py") for p in Path(d["archivo"]).parts}
    if partes & MODULOS_PROHIBIDOS or "__main__" in partes or d["nombre"] in FUNCIONES_PROHIBIDAS:
        return False
    for codigo in (d["lento"], d["rapido"]):
        try:
            arbol = ast.parse(codigo)
        except SyntaxError:
            return False
        nombres = {n.id for n in ast.walk(arbol) if isinstance(n, ast.Name)}
        nombres |= {n.attr for n in ast.walk(arbol) if isinstance(n, ast.Attribute) and n.attr in ("system", "remove",
                                                                                                      "unlink", "rmtree")}
        if nombres & NOMBRES_PROHIBIDOS or any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal))
                                              for n in ast.walk(arbol)):
            return False
    return True


def _git(repo: Path, *args: str, entrada: str | None = None) -> str:
    r = subprocess.run(["git", *args], cwd=repo, input=entrada, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", creationflags=_SIN_VENTANA)
    return r.stdout


def _leer_blobs(repo: Path, ids: list) -> dict:
    """{id: texto} leyendo con `git cat-file --batch` (una sola llamada)."""
    if not ids:
        return {}
    r = subprocess.run(["git", "cat-file", "--batch"], cwd=repo, input=("\n".join(ids) + "\n").encode("ascii"),
                       capture_output=True, creationflags=_SIN_VENTANA, env={**os.environ, "GIT_NO_LAZY_FETCH": "1"})
    salida, datos, i = {}, r.stdout, 0
    for oid in ids:
        fin = datos.index(b"\n", i)
        cabecera = datos[i:fin].decode("utf-8", "replace").split()
        i = fin + 1
        if len(cabecera) < 3 or cabecera[1] != "blob":
            continue
        tam = int(cabecera[2])
        salida[oid] = datos[i:i + tam].decode("utf-8", "replace")
        i += tam + 1
    return salida


def _sin_docstring(fn: ast.FunctionDef) -> str:
    fn = ast.parse(ast.unparse(fn)).body[0]
    if fn.body and isinstance(fn.body[0], ast.Expr) and isinstance(getattr(fn.body[0], "value", None), ast.Constant):
        fn.body = fn.body[1:] or [ast.Pass()]
    return ast.dump(fn)


def _funciones(texto: str) -> dict:
    try:
        arbol = ast.parse(texto)
    except SyntaxError:
        return {}
    salida = {}
    for n in arbol.body:
        if isinstance(n, ast.FunctionDef) and not any(isinstance(x, (ast.Yield, ast.YieldFrom, ast.Await))
                                                       for x in ast.walk(n)):
            codigo = ast.get_source_segment(texto, n)
            if codigo and codigo.count("\n") < MAX_LINEAS:
                salida[n.name] = (codigo, _sin_docstring(n))
    return salida


def minar(repo: Path, rutas: str, maximo: int) -> None:
    nombre_repo = repo.resolve().name
    commits = _git(repo, "log", "--format=%H%x09%s", "-i", "-E", f"--grep={PATRON}", "--", rutas).splitlines()[:maximo]
    print(f"{nombre_repo}: {len(commits)} commits de rendimiento", flush=True)
    vistos = set()
    if CANDIDATOS.is_file():
        for linea in CANDIDATOS.read_text(encoding="utf-8").splitlines():
            d = json.loads(linea)
            vistos.add((d["repo"], d["commit"], d["archivo"], d["nombre"]))
    DATOS.mkdir(parents=True, exist_ok=True)
    nuevos = 0
    for k in range(0, len(commits), 40):
        tanda = [c.split("\t", 1) for c in commits[k:k + 40]]
        pares = []  # (commit, mensaje, archivo)
        for c, mensaje in tanda:
            for f in _git(repo, "diff-tree", "--no-commit-id", "-r", "--name-only", c, "--", rutas).split():
                if f.endswith(".py") and "test" not in f.lower():
                    pares.append((c, mensaje, f))
        refs = [x for c, _, f in pares for x in (f"{c}^:{f}", f"{c}:{f}")]
        if not refs:
            continue
        ids = _git(repo, "rev-parse", *refs).split()
        if len(ids) != len(refs):  # algún archivo nuevo o borrado: se resuelven uno a uno
            ids = [_git(repo, "rev-parse", "--verify", "-q", r).strip() for r in refs]
        validos = sorted({i for i in ids if len(i) == 40})
        # Por argumentos y no por stdin: en Windows el modo texto añade \r y git rechaza el refspec sin descargar nada.
        for t in range(0, len(validos), 300):
            _git(repo, "-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "origin", "--no-tags", *validos[t:t + 300])
        textos = _leer_blobs(repo, validos)
        with CANDIDATOS.open("a", encoding="utf-8") as salida:
            for j, (c, mensaje, f) in enumerate(pares):
                viejo, nuevo = textos.get(ids[2 * j]), textos.get(ids[2 * j + 1])
                if not viejo or not nuevo:
                    continue
                fv, fn = _funciones(viejo), _funciones(nuevo)
                for nombre in fv.keys() & fn.keys():
                    if fv[nombre][1] == fn[nombre][1] or (nombre_repo, c, f, nombre) in vistos:
                        continue
                    salida.write(json.dumps({"repo": nombre_repo, "ruta_repo": str(repo.resolve()), "commit": c,
                                             "mensaje": mensaje, "archivo": f, "nombre": nombre,
                                             "lento": fv[nombre][0], "rapido": fn[nombre][0],
                                             "blob_viejo": ids[2 * j]}, ensure_ascii=False) + "\n")
                    nuevos += 1
        print(f"  {min(k + 40, len(commits))}/{len(commits)} commits; {nuevos} funciones candidatas", flush=True)


def paquete_de_archivo(archivo: str) -> str:
    """Paquete instalado al que pertenece el archivo del historial (`sympy/polys/x.py` → `sympy.polys`,
    `Lib/re/_parser.py` → `re`), para que sus imports relativos se resuelvan contra la versión instalada.
    Cadena vacía si es un módulo suelto (`Lib/textwrap.py`)."""
    partes = list(Path(archivo).parts[:-1])
    if partes and partes[0] == "Lib":
        partes = partes[1:]
    return ".".join(partes)


def _verificar(d: dict) -> dict:
    from mundo_mental.adopcion import decidir, medir_complejidad
    from mundo_mental.cirujano_ast import CirujanoAST
    from mundo_mental.evaluador import EvaluadorAislado

    repo = Path(d["ruta_repo"])
    modulo = _leer_blobs(repo, [d["blob_viejo"]]).get(d["blob_viejo"])
    salida = {k: d[k] for k in ("repo", "commit", "archivo", "nombre")}
    if not modulo:
        return {**salida, "estado": "sin_modulo"}
    try:
        compile(modulo, d["archivo"], "exec")
        candidato = CirujanoAST.reemplazar_funcion_en_fuente(modulo, d["nombre"], d["rapido"])
    except Exception as err:  # noqa: BLE001 - Python 2, sintaxis vieja, función anidada...
        return {**salida, "estado": "no_carga", "error": f"{type(err).__name__}"}
    from mundo_mental.evaluador import ENTRADA_REAL
    from mundo_mental.tipos import CasoPrueba

    # Entradas reales grabadas de los tests del proyecto (`entradas_reales.py`): el contrato de verdad. Con ellas basta
    # un mínimo menor de casos válidos (son pocas, pero son las que la función recibe de verdad).
    reales = [CasoPrueba(entrada=pickle.loads(b), descripcion=ENTRADA_REAL) for b in ENTRADAS.get(
        f"{d['archivo']}::{d['nombre']}", [])]
    informe = EvaluadorAislado(tiempo_limite_s=60.0, minimo_casos_validos=8 if len(reales) >= 3 else 20).evaluar(
        modulo, candidato, d["nombre"], reales, paquete=paquete_de_archivo(d["archivo"]))
    salida["entradas_reales"] = len(reales)
    decision = decidir(informe, complejidad_original=medir_complejidad(d["lento"], d["nombre"]),
                       complejidad_candidato=medir_complejidad(d["rapido"], d["nombre"]))
    return {**salida, "estado": informe.estado, "adoptable": decision.adoptar,
            "mejora": round(informe.mejora, 3) if informe.estado == "equivalente" else None}


ENTRADAS: dict = {}


def verificar(hilos: int, maximo: int, reintentar: set = frozenset()) -> None:
    hechos = set()
    if VEREDICTOS.is_file():
        for linea in VEREDICTOS.read_text(encoding="utf-8").splitlines():
            v = json.loads(linea)
            if v["estado"] not in reintentar:
                hechos.add((v["repo"], v["commit"], v["archivo"], v["nombre"]))
    candidatos = [json.loads(l) for l in CANDIDATOS.read_text(encoding="utf-8").splitlines()]
    pendientes = [d for d in candidatos if (d["repo"], d["commit"], d["archivo"], d["nombre"]) not in hechos]
    inseguras = [d for d in pendientes if not es_segura(d)]
    pendientes = [d for d in pendientes if es_segura(d)][:maximo]
    print(f"{len(inseguras)} descartadas por seguridad (tocarían el sistema)", flush=True)
    # Los módulos antiguos de sympy/networkx importan piezas de su versión en desarrollo, no de la publicada: se usa la
    # copia actual del repositorio (`repos_ajenos/actual_<repo>`, clon ligero) si existe. Los subprocesos heredan
    # sys.path. Los commits muy viejos pueden seguir sin cargar (se quedan en error_original).
    for repo in sorted({d["repo"] for d in pendientes if d["repo"] != "cpython"}):
        actual = Path(pendientes[0]["ruta_repo"]).parent / f"actual_{repo}"
        if actual.is_dir():
            sys.path.insert(0, str(actual))
    ruta_entradas = DATOS / "entradas_reales.pkl"
    if ruta_entradas.is_file():
        ENTRADAS.update(pickle.loads(ruta_entradas.read_bytes()))
    # Cualquier archivo que se escape va a una carpeta vacía propia, no al proyecto.
    jaula = DATOS / "jaula"
    jaula.mkdir(parents=True, exist_ok=True)
    os.chdir(jaula)
    print(f"{len(candidatos)} candidatos; {len(pendientes)} por verificar", flush=True)
    por_clave = {(d["repo"], d["commit"], d["archivo"], d["nombre"]): d for d in candidatos}
    buenos = 0
    with ThreadPoolExecutor(hilos) as pool, VEREDICTOS.open("a", encoding="utf-8") as fv, \
            PARES.open("a", encoding="utf-8") as fp:
        for i, v in enumerate(pool.map(_verificar, pendientes), 1):
            fv.write(json.dumps(v, ensure_ascii=False) + "\n")
            fv.flush()
            if v.get("adoptable"):
                d = por_clave[(v["repo"], v["commit"], v["archivo"], v["nombre"])]
                fp.write(json.dumps({"nombre": d["nombre"], "lento": d["lento"], "rapido": d["rapido"],
                                     "origen": f"{d['repo']}@{d['commit'][:10]}", "mensaje": d["mensaje"],
                                     "mejora": v["mejora"]}, ensure_ascii=False) + "\n")
                fp.flush()
                buenos += 1
                print(f"VERIFICADO {d['repo']} {d['nombre']} {v['mejora']:+.0%}  ({d['mensaje'][:60]})", flush=True)
            if i % 20 == 0:
                print(f"  {i}/{len(pendientes)}; verificados {buenos}", flush=True)
    print(f"--> {buenos} pares humanos verificados")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="orden", required=True)
    m = sub.add_parser("minar")
    m.add_argument("--repo", type=Path, required=True)
    m.add_argument("--rutas", default="*.py")
    m.add_argument("--maximo", type=int, default=5000)
    v = sub.add_parser("verificar")
    v.add_argument("--hilos", type=int, default=2)
    v.add_argument("--maximo", type=int, default=10**9)
    v.add_argument("--reintentar", default="", help="estados a repetir (p. ej. error_original), separados por comas")
    args = parser.parse_args(argv)
    if args.orden == "minar":
        minar(args.repo, args.rutas, args.maximo)
    else:
        verificar(args.hilos, args.maximo, set(filter(None, args.reintentar.split(","))))
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Entradas reales para el juez: los tests de cada proyecto, grabados mientras se ejecutan.

Para cada función candidata de la arqueología (sympy, networkx, more-itertools) se busca el test de su módulo en la
copia actual del proyecto (`repos_ajenos/actual_<repo>`: `paquete/tests/test_<módulo>.py`, o `tests/` en la raíz) y
se ejecuta con pytest y el complemento `grabador_entradas.py`. Cada test corre en un proceso aparte, en la jaula, con
límite de tiempo y de memoria (16-dic: una función de sympy pidió 21 GB y tumbó el escritorio).

    python entrenamiento/entradas_reales.py [--maximo 999]
Salida: `datos/arqueologia/entradas_reales.pkl` {"archivo::nombre": [bytes de pickle de los argumentos, ...]}.
"""
from __future__ import annotations

import argparse
import json
import os
import pickle
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

from arqueologia import CANDIDATOS, DATOS, es_segura  # noqa: E402

_SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # Windows: sin consola fugaz (el entrenamiento corre con pythonw)
SALIDA = DATOS / "entradas_reales.pkl"
LIMITE_S = 600
LIMITE_MB = 1500


def test_de(actual: Path, archivo: str) -> Path | None:
    """El archivo de test del módulo, si existe en la copia actual."""
    ruta = Path(archivo)
    if ruta.parts[0] == "Lib":  # CPython: Lib/test/test_<módulo>.py o el paquete Lib/test/test_<módulo>/
        nombre = (ruta.parent.name if ruta.stem.startswith("_") and len(ruta.parts) > 2 else ruta.stem).lstrip("_")
        for candidato in (actual / "test" / f"test_{nombre}.py", actual / "test" / f"test_{nombre}"):
            if candidato.exists():
                return candidato
        return None
    for candidato in (actual / ruta.parent / "tests" / f"test_{ruta.stem}.py",
                      actual / "tests" / f"test_{ruta.stem}.py",
                      actual / ruta.parent / "tests" / f"test_{ruta.parent.name}.py"):
        if candidato.is_file():
            return candidato
    return None


def _ejecutar(test: Path, actual: Path, objetivos: list, salida: Path, jaula: Path) -> str:
    import psutil

    env = dict(os.environ, MM_OBJETIVOS=json.dumps(objetivos), MM_SALIDA=str(salida),
               PYTHONPATH=os.pathsep.join([str(actual), str(AQUI)]), PYTHONDONTWRITEBYTECODE="1")
    proceso = subprocess.Popen([sys.executable, "-m", "pytest", "-q", "-p", "grabador_entradas", "-p", "no:cacheprovider",
                                "--continue-on-collection-errors",
                                "--rootdir", str(jaula), str(test)], cwd=jaula, env=env, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, creationflags=_SIN_VENTANA)
    vigilado = psutil.Process(proceso.pid)
    limite = time.monotonic() + LIMITE_S
    while proceso.poll() is None:
        try:
            info = vigilado.memory_info()
            memoria = getattr(info, "private", info.rss)
        except psutil.Error:
            memoria = 0
        if time.monotonic() > limite or memoria > LIMITE_MB * 1024 * 1024:
            proceso.kill()
            proceso.wait()
            return "tiempo" if time.monotonic() > limite else "memoria"
        time.sleep(0.5)
    return "ok"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--maximo", type=int, default=10**9, help="archivos de test como mucho")
    args = parser.parse_args(argv)
    candidatos = [json.loads(l) for l in CANDIDATOS.read_text(encoding="utf-8").splitlines()]
    por_test: dict = defaultdict(set)
    for d in candidatos:
        if not es_segura(d):
            continue
        actual = Path(d["ruta_repo"]).parent / f"actual_{d['repo']}"
        test = test_de(actual, d["archivo"])
        if test is not None:
            por_test[(test, actual)].add((d["archivo"], d["nombre"]))
    grabadas = pickle.loads(SALIDA.read_bytes()) if SALIDA.is_file() else {}
    jaula = DATOS / "jaula"
    jaula.mkdir(parents=True, exist_ok=True)
    print(f"{len(por_test)} archivos de test para {sum(len(v) for v in por_test.values())} funciones", flush=True)
    for i, ((test, actual), objetivos) in enumerate(sorted(por_test.items())[:args.maximo], 1):
        if all(grabadas.get(f"{a}::{n}") for a, n in objetivos):  # solo se repite si falta alguna
            continue
        temporal = jaula / "grabacion.pkl"
        temporal.unlink(missing_ok=True)
        estado = _ejecutar(test, actual, sorted(objetivos), temporal, jaula)
        nuevas = pickle.loads(temporal.read_bytes()) if temporal.is_file() else {}
        for clave, lista in nuevas.items():
            grabadas[clave] = sorted(set(grabadas.get(clave, [])) | set(lista))
        for a, n in objetivos:
            grabadas.setdefault(f"{a}::{n}", [])
        SALIDA.write_bytes(pickle.dumps(grabadas))
        con = sum(1 for a, n in objetivos if grabadas.get(f"{a}::{n}"))
        print(f"  [{i}/{len(por_test)}] {test.name}: {estado}; {con}/{len(objetivos)} funciones con entradas", flush=True)
    total = sum(1 for v in grabadas.values() if v)
    print(f"--> {total} funciones con entradas reales")
    return 0


if __name__ == "__main__":
    sys.exit(main())

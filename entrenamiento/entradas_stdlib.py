"""Entradas reales para la librería estándar: los tests de CPython, grabados mientras llaman a sus funciones.

Para cada módulo con funciones que reciben propuestas (`datos/librerias.jsonl`), se baja su test de CPython
(`repos_ajenos/cpython`, clon parcial) a `repos_ajenos/actual_cpython/test` y se ejecuta con el complemento
`grabador_entradas.py` contra la stdlib instalada. Salida: `datos/entradas_stdlib.pkl` {"modulo::funcion": [args]}.
Con límite de tiempo y de memoria por test, como `entradas_reales.py`.

    python entrenamiento/entradas_stdlib.py
"""
from __future__ import annotations

import json
import pickle
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

from entradas_reales import _ejecutar  # noqa: E402

REPOS = AQUI.parent.parent / "repos_ajenos"
SALIDA = AQUI / "datos" / "entradas_stdlib.pkl"


def bajar_test(modulo: str) -> Path | None:
    destino = REPOS / "actual_cpython" / "test"
    nombre = modulo.lstrip("_")
    for ruta in (f"Lib/test/test_{nombre}.py", f"Lib/test/test_{nombre}/"):
        archivos = subprocess.run(["git", "ls-tree", "-r", "--name-only", "HEAD", ruta], cwd=REPOS / "cpython",
                                  capture_output=True, text=True).stdout.split()
        if not archivos:
            continue
        for f in archivos:
            texto = subprocess.run(["git", "show", f"HEAD:{f}"], cwd=REPOS / "cpython", capture_output=True).stdout
            p = REPOS / "actual_cpython" / Path(f).relative_to("Lib")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(texto)
        return destino / Path(ruta).relative_to("Lib/test")
    return None


def main() -> int:
    filas = [json.loads(l) for l in (AQUI / "datos" / "librerias.jsonl").read_text(encoding="utf-8").splitlines()]
    por_modulo: dict = {}
    for d in filas:
        if d["candidatas"]:
            por_modulo.setdefault(d["modulo"], []).append(d["funcion"])
    grabadas = pickle.loads(SALIDA.read_bytes()) if SALIDA.is_file() else {}
    jaula = AQUI / "datos" / "arqueologia" / "jaula"
    jaula.mkdir(parents=True, exist_ok=True)
    for modulo, funciones in sorted(por_modulo.items()):
        test = bajar_test(modulo)
        if test is None:
            print(f"{modulo}: sin test", flush=True)
            continue
        temporal = jaula / "stdlib.pkl"
        temporal.unlink(missing_ok=True)
        estado = _ejecutar(test, REPOS / "actual_cpython", [[f"Lib/{modulo}.py", f] for f in funciones], temporal, jaula)
        nuevas = pickle.loads(temporal.read_bytes()) if temporal.is_file() else {}
        for clave, lista in nuevas.items():
            grabadas[f"{modulo}::{clave.split('::')[1]}"] = lista
        SALIDA.write_bytes(pickle.dumps(grabadas))
        print(f"{modulo}: {estado}; {sum(1 for f in funciones if grabadas.get(f'{modulo}::{f}'))}/{len(funciones)} "
              f"funciones con entradas", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

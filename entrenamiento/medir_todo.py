"""Mide todos los indicadores v1.0 con el mismo intérprete, dejando resultados en disco por etapas.

    python entrenamiento/medir_todo.py [--salida ruta] [--hilos 1]
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent


def _filas(ruta):
    if not ruta.is_file():
        return []
    return [json.loads(l) for l in ruta.read_text(encoding="utf-8").splitlines() if l.strip()]


def cifras(etapa, carpeta, texto):
    if etapa == "juez":
        estados = Counter(r["estado"] for r in _filas(carpeta / "precision.jsonl"))
        cazados = estados["divergente"] + estados["timeout"]
        return {"total": sum(estados.values()), "cazados": cazados, "estados": dict(estados)}
    if etapa == "autonomia":
        filas = _filas(carpeta / "autonomia.jsonl")
        return {"total": len(filas), "combinadas": sum(r["solo"] for r in filas),
                "reglas_propias": sum(r["por_reglas"] for r in filas)}
    if etapa == "librerias":
        filas = _filas(carpeta / "librerias.jsonl")
        return {"total": len(filas), "adoptadas": sum(bool(r["adoptada"]) for r in filas),
                "efectos_bloqueados": sum("efecto_bloqueado" in r for r in filas)}
    if etapa == "ancla":
        ancla = re.search(r"ancla: (\d+) de (\d+)", texto)
        expertos = re.search(r"supera la mejora registrada por el experto en (\d+) de (\d+)", texto)
        return {"resueltas": int(ancla[1]), "total": int(ancla[2]), "supera_experto": int(expertos[1])} if ancla and expertos else {}
    if etapa == "sobre_expertos":
        resultado = re.search(r"mejora la versión del experto en (\d+) de (\d+)", texto)
        return {"mejoradas": int(resultado[1]), "total": int(resultado[2])} if resultado else {}
    return {}


def guardar(carpeta, informe):
    json_path = carpeta / "medicion.json"
    temporal = json_path.with_suffix(".tmp")
    temporal.write_text(json.dumps(informe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporal.replace(json_path)
    lineas = ["# Medición Mundo Mental", "", f"Python {informe['python']} · {informe['fecha']}",
              f"Commit {informe.get('commit', 'desconocido')} · PYTHONHASHSEED=0 · cambios locales {informe.get('git_sucio', 'desconocido')}", "",
              "| Etapa | Estado | Cifras | Segundos |", "| --- | --- | --- | ---: |"]
    for nombre, fila in informe["etapas"].items():
        valores = ", ".join(f"{k}={v}" for k, v in fila.get("cifras", {}).items())
        lineas.append(f"| {nombre} | {fila['estado']} | {valores} | {fila.get('segundos', 0):.1f} |")
    lineas.extend(("", "Las cifras parciales de una etapa fallida no cuentan como medición completa.",
                   "Autonomía conserva el criterio original, incluido el registro histórico de comportamiento."))
    (carpeta / "medicion.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--salida", type=Path, default=REPO / datetime.now().strftime(".tmp_medicion_%Y%m%d_%H%M%S"))
    parser.add_argument("--hilos", type=int, choices=(1, 2), default=1)
    args = parser.parse_args(argv)
    carpeta = args.salida.resolve()
    carpeta.mkdir(parents=True, exist_ok=True)
    if any(carpeta.iterdir()):
        parser.error("La carpeta de salida debe estar vacía para evitar reutilizar resultados de otra medición.")
    etapas = {
        "juez": ["entrenamiento/precision.py", "--hilos", str(args.hilos), "--salida", str(carpeta / "precision.jsonl")],
        "autonomia": ["entrenamiento/autonomia.py", "--salida", str(carpeta / "autonomia.jsonl")],
        "ancla": ["entrenamiento/ancla.py"],
        "sobre_expertos": ["entrenamiento/ancla.py", "--sobre-expertos"],
        "librerias": ["entrenamiento/librerias.py", "--salida", str(carpeta / "librerias.jsonl")],
        "pytest": ["-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests"],
    }
    informe = {"fecha": datetime.now().astimezone().isoformat(), "python": platform.python_version(),
               "interprete": sys.executable, "paquetes": {}, "etapas": {e: {"estado": "pendiente"} for e in etapas}}
    for paquete in ("pytest", "numpy", "pyflakes", "psutil"):
        try:
            informe["paquetes"][paquete] = version(paquete)
        except PackageNotFoundError:
            informe["paquetes"][paquete] = None
    try:
        git = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, check=False)
        if git.returncode == 0:
            informe["commit"] = git.stdout.strip()
        estado_git = subprocess.run(["git", "status", "--porcelain"], cwd=REPO,
                                    capture_output=True, text=True, check=False)
        if estado_git.returncode == 0:
            informe["git_sucio"] = bool(estado_git.stdout.strip())
    except OSError:
        pass
    guardar(carpeta, informe)
    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONHASHSEED": "0", "MUNDO_FISCAL": "0"}
    for nombre, argumentos in etapas.items():
        comando = [sys.executable, "-u", *argumentos]
        inicio = time.perf_counter()
        log = carpeta / f"{nombre}.log"
        informe["etapas"][nombre] = {"estado": "en curso", "comando": comando}
        guardar(carpeta, informe)
        print(f"=== {nombre} ===", flush=True)
        fila = informe["etapas"][nombre]
        try:
            with log.open("w", encoding="utf-8") as salida, subprocess.Popen(
                    comando, cwd=REPO, env=entorno, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, encoding="utf-8", errors="replace") as proceso:
                for linea in proceso.stdout:
                    salida.write(linea)
                    salida.flush()
                    print(linea, end="", flush=True)
                codigo = proceso.wait()
            fila.update(estado="ok" if codigo == 0 else "error", codigo_salida=codigo,
                        cifras=cifras(nombre, carpeta, log.read_text(encoding="utf-8")))
        except (OSError, ValueError) as error:
            fila.update(estado="error", error=str(error))
        fila["segundos"] = time.perf_counter() - inicio
        guardar(carpeta, informe)
    print(f"--> Informe: {carpeta / 'medicion.md'}")
    return int(any(f["estado"] != "ok" for f in informe["etapas"].values()))


if __name__ == "__main__":
    sys.exit(main())

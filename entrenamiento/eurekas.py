"""Eurekas: funciones que Mundo Mental acelera gracias a una neurona que aprendió solo y que ninguna regla escrita a mano
consigue acelerar. Es la medida de si aprende algo nuevo o solo redescubre lo que ya le escribimos.

Para cada función de los gimnasios donde una neurona aprendida propone algo: se evalúan (equivalencia + benchmark,
criterio de adopción real) primero los candidatos de las reglas escritas y, si ninguno se adopta, los de las neuronas.

    python entrenamiento/eurekas.py [--funciones a,b,c] [--hilos 2]
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(AQUI))

from condiciones import ejercicios  # noqa: E402

SALIDA = AQUI / "datos" / "condiciones" / "eurekas.jsonl"


def _adoptable(archivo: Path, nombre: str, original: str, candidato: str) -> bool:
    from mundo_mental.adopcion import medir_complejidad, veredicto_estable
    from mundo_mental.evaluador import EvaluadorAislado

    fuente = archivo.read_text(encoding="utf-8")
    evaluador = EvaluadorAislado(tiempo_limite_s=90.0, reintento_por_tiempo=2.0)
    # Veredicto estable: la evaluación se repite en procesos nuevos solo si el ahorro cae cerca de un umbral del criterio.
    return veredicto_estable(
        lambda: evaluador.evaluar(fuente, fuente.replace(original, candidato, 1), nombre, [], ruta_modulo=archivo),
        complejidad_original=medir_complejidad(original, nombre),
        complejidad_candidato=medir_complejidad(candidato, nombre)).adoptar


def examinar(archivo: Path, nombre: str, codigo: str) -> dict:
    from mundo_mental import reglas

    todos = reglas.candidatos(codigo)
    # Lo que el sistema escribió solo (neuronas y reglas generales) frente a lo escrito a mano.
    propio = ("aprendida_", "general_")
    escritos = [(n, c) for n, c in todos if not any(p in n for p in propio)]
    aprendidos = [(n, c) for n, c in todos if n.startswith(propio)]
    r = {"funcion": nombre, "escritos": len(escritos), "aprendidos": len(aprendidos), "gana": None}
    if not aprendidos:
        return r
    for n, c in escritos:
        if _adoptable(archivo, nombre, codigo, c):
            r["gana"] = f"escrita:{n}"
            return r
    for n, c in aprendidos:
        if _adoptable(archivo, nombre, codigo, c):
            r["gana"] = f"EUREKA:{n}"
            return r
    return r


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--funciones", default="", help="lista separada por comas (por defecto, todas)")
    parser.add_argument("--hilos", type=int, default=2)
    args = parser.parse_args(argv)
    elegidas = set(filter(None, args.funciones.split(",")))
    trabajo = [e for e in ejercicios() if not elegidas or e[1] in elegidas]
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    eurekas = 0
    with ThreadPoolExecutor(args.hilos) as pool, SALIDA.open("a", encoding="utf-8") as f:
        for r in pool.map(lambda e: examinar(*e), trabajo):
            if r["aprendidos"]:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
                f.flush()
                eurekas += str(r["gana"]).startswith("EUREKA")
                print(f"{r['funcion']}: {r['gana']}", flush=True)
    print(f"EUREKAS: {eurekas}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Experimentos acotados de esqueletos y saturación sobre funciones existentes.

    python entrenamiento/medir_busqueda.py --salida busqueda.jsonl
"""
from __future__ import annotations

import argparse
import ast
import copy
import json
import random
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

from entrenamiento import comportamiento as C
from entrenamiento.adopciones import registro_vigente
from entrenamiento.deriva import medir
from mundo_mental import reglas
from mundo_mental.evaluador import EvaluadorAislado


def funciones():
    """Mismo inventario de condiciones.ejercicios, con extracción de fuente diferida."""
    resultado = {}
    for archivo in sorted(AQUI.glob("gimnasio*/ejercicios.py")):
        fuente = archivo.read_text(encoding="utf-8")
        for fn in ast.parse(fuente).body:
            if isinstance(fn, ast.FunctionDef):
                resultado.setdefault(fn.name, (archivo, fuente, fn))
    return resultado


def guardar(salida, fila):
    with salida.open("a", encoding="utf-8") as f:
        f.write(json.dumps(fila, ensure_ascii=False) + "\n")
    print(fila["etapa"], fila["funcion"], fila.get("adoptada", False), flush=True)


def esqueletos(inventario, salida, evaluador, hechos):
    registro = AQUI / "datos" / "comportamiento.jsonl"
    resueltas = {r["funcion"] for r in registro_vigente(registro) if r["adoptable"]}
    elegibles = []
    for nombre, (archivo, fuente, fn) in inventario.items():
        tipos = [ast.unparse(a.annotation) if a.annotation else "" for a in fn.args.args]
        if (nombre not in resueltas and tipos == ["list[int]", "int"]
                and sum(isinstance(n, (ast.For, ast.While)) for n in ast.walk(fn)) >= 2):
            elegibles.append(nombre)
    random.Random(2026).shuffle(elegibles)
    entradas, anteriores = C.tabla_k()
    nuevos = C._agrupar(C.esqueletos("k"), entradas, ("xs", "k"))
    for nombre in elegibles[:20]:
        if ("esqueletos", nombre) in hechos:
            continue
        archivo, fuente, fn = inventario[nombre]
        codigo = ast.get_source_segment(fuente, fn)
        fila = {"etapa": "esqueletos", "funcion": nombre, "anteriores": 0, "nuevas": 0,
                "adoptada": False, "antes": [], "despues": []}
        try:
            vector = C._vector(codigo, nombre, entradas)
        except Exception as err:
            fila["error"] = str(err)
            guardar(salida, fila)
            continue
        viejas, formas = anteriores.get(vector, []), nuevos.get(vector, [])
        fila.update(anteriores=len(viejas), nuevas=len(formas))
        for forma in sorted(viejas, key=len)[:3]:
            cand = C.candidata_programa(codigo, forma) if forma.startswith("def f(") else C.candidata(codigo, forma)
            fila["antes"].append({"forma": forma, **medir(archivo, nombre, codigo, cand, evaluador)})
        # CEGIS conserva los contraejemplos entre los rellenos de los nuevos esqueletos.
        if formas:
            forma, cand, probadas = C.refinar_esqueletos(archivo, nombre, codigo, formas, entradas)
            fila["probadas_cegis"] = probadas
            if cand is not None:
                fila["despues"].append({"forma": forma, **medir(archivo, nombre, codigo, cand, evaluador)})
                fila["adoptada"] = fila["despues"][-1]["adoptada"]
        guardar(salida, fila)


def saturacion(inventario, salida, evaluador, hechos):
    muestra = AQUI / "datos" / "autonomia_5.jsonl"
    propias = reglas._aprendidas()
    for r in map(json.loads, muestra.read_text(encoding="utf-8").splitlines()):
        nombre = r["funcion"]
        if ("saturacion", nombre) in hechos:
            continue
        if nombre not in inventario:
            guardar(salida, {"etapa": "saturacion", "funcion": nombre, "error": "función ausente"})
            continue
        archivo, fuente, fn = inventario[nombre]
        original = ast.get_source_segment(fuente, fn)
        semillas = []
        for n, regla in propias.items():
            variante = copy.deepcopy(fn)
            try:
                if regla(variante):
                    semillas.append((n, ast.unparse(ast.fix_missing_locations(variante))))
            except Exception:
                continue
        combinaciones = reglas.saturar_neuronas(fn, propias, semillas)
        fila = {"etapa": "saturacion", "funcion": nombre, "semillas": len(semillas),
                "combinaciones": len(combinaciones), "adoptada": False, "antes": [], "despues": []}
        # Solo se necesita medir las funciones donde la saturación realmente aporta código nuevo.
        if combinaciones:
            for n, cand in semillas[:3]:
                medida = medir(archivo, nombre, original, cand, evaluador)
                fila["antes"].append({"regla": n, **medida})
                if medida["adoptada"]:
                    break
            if not any(m["adoptada"] for m in fila["antes"]):
                for n, cand in combinaciones[:3]:
                    medida = medir(archivo, nombre, original, cand, evaluador)
                    fila["despues"].append({"regla": n, **medida})
                    if medida["adoptada"]:
                        fila["adoptada"] = True
                        break
        guardar(salida, fila)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--etapa", choices=("esqueletos", "saturacion", "ambas"), default="ambas")
    parser.add_argument("--reanudar", action="store_true", help="Continúa una medición interrumpida con el mismo código y registros")
    args = parser.parse_args(argv)
    if args.salida.exists() and not args.reanudar:
        parser.error("Usa un archivo de salida nuevo.")
    hechos = {(r["etapa"], r["funcion"]) for r in map(json.loads, args.salida.read_text(encoding="utf-8").splitlines())} \
        if args.salida.exists() else set()
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    inventario = funciones()
    evaluador = EvaluadorAislado(tiempo_limite_s=60)
    if args.etapa in ("esqueletos", "ambas"):
        esqueletos(inventario, args.salida, evaluador, hechos)
    if args.etapa in ("saturacion", "ambas"):
        saturacion(inventario, args.salida, evaluador, hechos)
    return 0


if __name__ == "__main__":
    sys.exit(main())

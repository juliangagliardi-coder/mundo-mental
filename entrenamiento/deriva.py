"""Mide los mutantes supervivientes y explora variantes neutras verificadas.

    python entrenamiento/deriva.py --registro entrenamiento/datos/precision_dic21.jsonl --salida deriva.jsonl

Cada fila conserva las tres medidas, incluso las perdedoras. No se modifica el gimnasio.
"""
from __future__ import annotations

import argparse
import ast
import json
import random
import sys
from pathlib import Path
from statistics import median

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

from entrenamiento import mutar, precision
from mundo_mental.adopcion import decidir
from mundo_mental.evaluador import EvaluadorAislado


def variantes(codigo: str, semilla: str, limite: int = 6):
    """Deriva de hasta dos pasos. Conserva firma y documentación de la función."""
    if limite <= 0:
        return
    rng = random.Random(semilla)
    original = ast.unparse(ast.parse(codigo))
    vistos = {original}
    frontera = [(original, ())]
    operadores = (mutar.voltear_comparaciones, mutar.incrementos, mutar.invertir_if)
    for _ in range(2):
        siguiente = []
        for texto, camino in frontera:
            for operador in operadores:
                arbol = ast.parse(texto)
                if not operador(arbol.body[0], rng):
                    continue
                nuevo = ast.unparse(ast.fix_missing_locations(arbol))
                if nuevo in vistos:
                    continue
                vistos.add(nuevo)
                pasos = camino + (operador.__name__,)
                yield "+".join(pasos), nuevo
                siguiente.append((nuevo, pasos))
                if len(vistos) > limite:
                    return
        frontera = siguiente


def medir(archivo, nombre, original, candidata, evaluador):
    fuente = archivo.read_text(encoding="utf-8")
    nueva = fuente.replace(original, candidata, 1)
    informes = []
    for _ in range(3):
        informe = evaluador.evaluar(fuente, nueva, nombre, [], ruta_modulo=archivo)
        informes.append({"estado": informe.estado, "mejora": informe.mejora,
                         "victorias": informe.victorias, "rondas": len(informe.tiempos_original),
                         "tiempos_original": informe.tiempos_original, "tiempos_candidata": informe.tiempos_candidato,
                         "original_s": informe.mediana_original, "candidata_s": informe.mediana_candidato,
                         "adopta": decidir(informe).adoptar, "contraejemplo": informe.contraejemplo_repr,
                         "error": informe.error})
        if not informe.equivalente:
            break
    adoptada = len(informes) == 3 and sum(m["adopta"] for m in informes) >= 2
    return {"medidas": informes, "adoptada": adoptada,
            "mejora_mediana": median(m["mejora"] for m in informes) if len(informes) == 3 else None}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--registro", type=Path, required=True)
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--variantes", type=int, default=3, help="Variantes neutras adicionales por función")
    parser.add_argument("--revalidar", action="store_true", help="Repite las ganadoras de una salida anterior")
    parser.add_argument("--despachos", action="store_true", help="Prueba despachos sobre las rechazadas parciales")
    args = parser.parse_args(argv)
    registros = [json.loads(l) for l in args.registro.read_text(encoding="utf-8").splitlines()]
    muestra = {nombre: (archivo, codigo) for archivo, nombre, codigo in precision.funciones(2026, 60)}
    if args.revalidar or args.despachos:
        trabajo = [(r["funcion"], r["operador"], r["candidata"]) for r in registros
                   if (r["adoptada"] and args.revalidar) or
                   (args.despachos and not r["adoptada"] and len(r["medidas"]) == 3
                    and all(m["estado"] == "equivalente" for m in r["medidas"]) and any(m["adopta"] for m in r["medidas"]))]
    else:
        vivos = [r for r in registros if r["estado"] == "equivalente"]
        trabajo = [(r["funcion"], r["operador"], r["mutante"]) for r in vivos]
    if args.variantes > 0 and not (args.revalidar or args.despachos):
        for nombre in dict.fromkeys(r["funcion"] for r in vivos):
            for operador, candidata in variantes(muestra[nombre][1], nombre, args.variantes):
                trabajo.append((nombre, operador, candidata))
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    hechos = set()
    if args.salida.exists():
        hechos = {(r["funcion"], r["candidata"]) for r in map(json.loads, args.salida.read_text(encoding="utf-8").splitlines())}
    evaluador = EvaluadorAislado(tiempo_limite_s=60)
    for nombre, operador, candidata in trabajo:
        if (nombre, candidata) in hechos:
            continue
        archivo, original = muestra[nombre]
        fila = {"funcion": nombre, "operador": operador, "candidata": candidata}
        previa = next((r for r in registros if r.get("candidata") == candidata and r["funcion"] == nombre), None)
        if previa is not None:
            fila["mejora_anterior"] = previa["mejora_mediana"]
        if args.despachos and not (previa and previa["adoptada"]):
            from entrenamiento.despacho import proponer

            despacho = proponer(archivo.read_text(encoding="utf-8"), original, candidata, nombre, archivo, [])
            if despacho is None:
                fila.update(adoptada=False, mejora_mediana=None, medidas=[], curva=None)
            else:
                codigo, curva = despacho
                fila.update(despacho=codigo, curva=curva, **medir(archivo, nombre, original, codigo, evaluador))
        else:
            fila.update(medir(archivo, nombre, original, candidata, evaluador))
            from mundo_mental.reglas import eliminar_ordenacion_muerta

            fn = ast.parse(original).body[0]
            if args.revalidar and eliminar_ordenacion_muerta(fn):
                codigo = ast.unparse(fn)
                fila["regla_general"] = {"codigo": codigo, **medir(archivo, nombre, original, codigo, evaluador)}
        with args.salida.open("a", encoding="utf-8") as salida:
            salida.write(json.dumps(fila, ensure_ascii=False) + "\n")
        print(nombre, operador, fila["adoptada"], fila["mejora_mediana"], flush=True)
        hechos.add((nombre, candidata))
    return 0


if __name__ == "__main__":
    sys.exit(main())

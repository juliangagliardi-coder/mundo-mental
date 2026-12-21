"""Experimento del taller (mundo_mental/taller.py) sobre ejercicios del gimnasio, con el modelo real.

Cada ejecución queda en `<mente>/taller.jsonl` con el plan, los pasos, las llamadas al modelo y los ataques del crítico
(cuántos propuso y cuántos rompieron de verdad, por origen), para comparar variantes:

    python entrenamiento/taller_experimento.py unir_con_comas prefijo_comun
    python entrenamiento/taller_experimento.py prefijo_comun --sin-critico     # ablación: ¿cuánto aporta el crítico?
    python entrenamiento/taller_experimento.py --resumen
"""
from __future__ import annotations

import argparse
import ast
import json
import random
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mundo_mental.cirujano_ast import CirujanoAST  # noqa: E402
from mundo_mental.curiosidad import Curiosidad  # noqa: E402
from mundo_mental.modelos import crear_modelo  # noqa: E402
from mundo_mental.recetas import RecetarioAprendido  # noqa: E402
from mundo_mental.taller import Taller  # noqa: E402

AQUI = Path(__file__).resolve().parent
GIMNASIO = AQUI / "gimnasio"
MENTE = AQUI / ".mente"


def semillas_de_tests(funcion: str) -> List[Tuple[Any, ...]]:
    """Argumentos de las llamadas `e.<funcion>(...)` en los tests del gimnasio."""
    semillas = []
    for ruta in (GIMNASIO / "tests").glob("test_*.py"):
        for nodo in ast.walk(ast.parse(ruta.read_text(encoding="utf-8"))):
            if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute) and nodo.func.attr == funcion:
                try:
                    semillas.append(tuple(ast.literal_eval(a) for a in nodo.args))
                except ValueError:
                    continue
    return semillas


def bateria(funcion: str, fuente: str) -> List[Tuple[Any, ...]]:
    random.seed(1234)
    semillas = semillas_de_tests(funcion)
    casos = Curiosidad(MENTE).generar_bateria_adversaria(funcion, semillas, volumen_fuzz=200,
                                                         codigo_fuente_oraculo=fuente)
    return [c.entrada for c in casos]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("funciones", nargs="*")
    parser.add_argument("--repeticiones", type=int, default=1)
    parser.add_argument("--intentos", type=int, default=4)
    parser.add_argument("--sin-critico", action="store_true", help="Sin crítico del plan ni del código (ablación)")
    parser.add_argument("--resumen", action="store_true")
    parser.add_argument("--escalada", type=int, default=0, help="Pasos de escalada con ediciones pequeñas")
    parser.add_argument("--gimnasio", type=Path, default=AQUI / "gimnasio", help="Carpeta con ejercicios.py y tests/")
    args = parser.parse_args(argv)
    globals()["GIMNASIO"] = args.gimnasio.resolve()  # semillas_de_tests y bateria lo leen
    registro = MENTE / "taller.jsonl"
    if args.resumen:
        for linea in registro.read_text(encoding="utf-8").splitlines() if registro.is_file() else []:
            r = json.loads(linea)
            print(f"{r['fecha']} {r['funcion']:<16} {r['variante']:<11} {'OK ' if r['exito'] else '-- '}"
                  f"mejora={r.get('mejora')} llamadas={r['llamadas_modelo']} {r['segundos']:.0f}s "
                  f"ataques={r['ataques_por_origen']}")
        return 0

    fuente = (GIMNASIO / "ejercicios.py").read_text(encoding="utf-8")
    modelo = crear_modelo(MENTE)
    variante = ("sin_critico" if args.sin_critico else "completo") + (f"+escalada{args.escalada}" if args.escalada else "")
    MENTE.mkdir(exist_ok=True)
    for funcion in args.funciones:
        CirujanoAST.extraer_codigo_funcion(fuente, funcion)  # falla pronto si no existe
        entradas = bateria(funcion, fuente)
        for rep in range(args.repeticiones):
            print(f"=== {funcion} ({variante}, {rep + 1}/{args.repeticiones}, {len(entradas)} entradas) ===", flush=True)
            taller = Taller(modelo, intentos=args.intentos, criticar_plan=not args.sin_critico,
                            aprendido=RecetarioAprendido(MENTE / "recetas_aprendidas.jsonl"),
                            pasos_escalada=args.escalada,
                            criticar_codigo=not args.sin_critico, informar=lambda t: print(t, flush=True))
            res = taller.ejecutar(fuente, funcion, entradas)
            fila = {"fecha": datetime.now().isoformat(timespec="seconds"), "funcion": funcion, "variante": variante,
                    "gimnasio": GIMNASIO.name,
                    **res.resumen()}
            with registro.open("a", encoding="utf-8") as f:
                f.write(json.dumps(fila, ensure_ascii=False) + "\n")
            print(f"--> {'ÉXITO' if res.exito else 'fallo'}  mejora={fila['mejora']}  "
                  f"llamadas={res.llamadas_modelo}  {res.segundos:.0f}s  ataques={fila['ataques_por_origen']}", flush=True)
            if res.codigo:
                print(res.codigo, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

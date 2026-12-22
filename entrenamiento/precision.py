"""Precisión de Curiosidad medida con mutantes que SÍ rompen la función (mutation testing).

Cada mutante cambia una sola cosa que altera el comportamiento: `<` → `<=`, una constante entera ±1, `and` ↔ `or`,
`+=` → `-=`, o una sentencia sustituida por `pass`. Un mutante está «cazado» si el evaluador lo declara divergente
con solo validar (sin medir rendimiento). Porcentaje de cazados = lo bien que la batería ve los errores. Algunos
mutantes son equivalentes por casualidad (ninguna batería los caza); son los mismos en todas las variantes, así que
las comparaciones entre variantes son justas.

    python entrenamiento/precision.py [--funciones 60] [--por-funcion 4] [--hilos 3]
Resultado (2026-12-16, 60 funciones, 231 mutantes): 197 cazados; los 34 vivos son equivalentes (3.000 entradas a
fuerza bruta no los distinguen). La batería ya caza todo lo cazable aquí; probar exhaustivamente las entradas pequeñas
y guiar el fuzzing por cobertura no cazó ninguno más, así que no se adoptaron.
"""
from __future__ import annotations

import argparse
import ast
import json
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

ESTADOS_CAZADOS = ("divergente", "timeout", "memoria")
OPERADORES = ("comparacion", "constante", "logico", "aumento", "sentencia")


def _ocurrencias(fn: ast.FunctionDef, operador: str) -> list:
    nodos = list(ast.walk(fn))
    if operador == "comparacion":
        return [(n, i) for n in nodos if isinstance(n, ast.Compare)
                for i, op in enumerate(n.ops) if isinstance(op, (ast.Lt, ast.LtE, ast.Gt, ast.GtE))]
    if operador == "constante":
        return [(n, None) for n in nodos if isinstance(n, ast.Constant) and type(n.value) is int]
    if operador == "logico":
        return [(n, None) for n in nodos if isinstance(n, ast.BoolOp)]
    if operador == "aumento":
        return [(n, None) for n in nodos if isinstance(n, ast.AugAssign) and isinstance(n.op, (ast.Add, ast.Sub))]
    return []


def _sentencias(fn: ast.FunctionDef) -> list:
    salida = []
    for n in ast.walk(fn):
        for campo in ("body", "orelse"):
            cuerpo = getattr(n, campo, None)
            if isinstance(cuerpo, list) and len(cuerpo) > 1:
                for i, s in enumerate(cuerpo):
                    if isinstance(s, ast.stmt) and not isinstance(s, (ast.Return, ast.FunctionDef, ast.Expr)):
                        salida.append(((n, campo), i))
    return salida


def _aplicar(objetivo, extra, operador: str) -> None:
    if operador == "comparacion":
        cambio = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt}
        objetivo.ops[extra] = cambio[type(objetivo.ops[extra])]()
    elif operador == "constante":
        objetivo.value = objetivo.value + 1 if objetivo.value != 1 else 0
    elif operador == "logico":
        objetivo.op = ast.Or() if isinstance(objetivo.op, ast.And) else ast.And()
    elif operador == "aumento":
        objetivo.op = ast.Sub() if isinstance(objetivo.op, ast.Add) else ast.Add()
    elif operador == "sentencia":
        nodo, campo = objetivo
        getattr(nodo, campo)[extra] = ast.Pass()


def mutantes(codigo: str, nombre: str, cuantos: int, rng: random.Random) -> list:
    """Hasta `cuantos` variantes de `codigo` (fuente de una función) que difieren del original."""
    vistas, salida = {ast.unparse(ast.parse(codigo))}, []
    for _ in range(cuantos * 6):
        if len(salida) >= cuantos:
            break
        arbol = ast.parse(codigo)
        fn = next(n for n in arbol.body if isinstance(n, ast.FunctionDef) and n.name == nombre)
        operador = rng.choice(OPERADORES)
        sitios = _sentencias(fn) if operador == "sentencia" else _ocurrencias(fn, operador)
        if not sitios:
            continue
        objetivo, extra = rng.choice(sitios)
        _aplicar(objetivo, extra, operador)
        try:
            texto = ast.unparse(ast.fix_missing_locations(arbol))
            compile(texto, "<mutante>", "exec")
        except Exception:
            continue
        if texto not in vistas:
            vistas.add(texto)
            salida.append((operador, texto))
    return salida


def funciones(semilla: int, cuantas: int) -> list:
    """(archivo, nombre, fuente de la función) de los gimnasios, muestra fija."""
    todas = []
    for g in sorted(AQUI.glob("gimnasio*")):
        if "vivo" in g.name:  # el gimnasio vivo crece solo: la muestra de mutantes debe ser la misma de siempre
            continue
        archivo = g / "ejercicios.py"
        if not archivo.is_file():
            continue
        fuente = archivo.read_text(encoding="utf-8")
        for n in ast.parse(fuente).body:
            if isinstance(n, ast.FunctionDef) and not n.name.startswith("_"):
                todas.append((archivo, n.name, fuente, n))
    rng = random.Random(semilla)
    rng.shuffle(todas)
    return [(archivo, nombre, ast.get_source_segment(fuente, nodo))
            for archivo, nombre, fuente, nodo in todas[:cuantas]]


def etiqueta_de_limite(estado: str, valor) -> str:
    """Nombre del resultado cuando el subproceso no devolvió un informe.

    `memoria`: el mutante pasó del límite de memoria del juez (un bucle que no avanza y va llenando una lista). Igual que
    `timeout`, es un mutante que no termina mientras el original sí (comprobado a mano con `posiciones_no_simetricas`
    y `rangos`, 2026-12-21): el juez lo rechaza, así que cuenta como cazado. Cualquier otro error sigue siendo `error`.
    """
    if estado == "error" and str(valor).startswith("MemoryError: el subproceso pasó de"):
        return "memoria"
    return estado


def evaluar_mutante(archivo: Path, nombre: str, original: str, mutante: str, *, detalles: bool = False):
    from mundo_mental.evaluador import _trabajo_evaluacion, ejecutar_en_subproceso

    fuente = archivo.read_text(encoding="utf-8")
    modificada = fuente.replace(original, mutante, 1)
    estado, valor = ejecutar_en_subproceso(
        _trabajo_evaluacion, (fuente, modificada, nombre, [], str(archivo), None, 1, 1.0, 1, True), 45.0)
    if estado != "ok":
        estado = etiqueta_de_limite(estado, valor)
        return {"estado": estado} if detalles else estado  # timeout / memoria / crash / error
    if detalles:
        return {"estado": valor.estado, "contraejemplo": valor.contraejemplo_repr,
                "error": valor.error, "casos_atacados": valor.casos_atacados}
    return valor.estado


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--funciones", type=int, default=60)
    parser.add_argument("--por-funcion", type=int, default=4)
    parser.add_argument("--hilos", type=int, default=3)
    parser.add_argument("--semilla", type=int, default=2026)
    parser.add_argument("--salida", type=Path, default=None, help="JSONL con el resultado de cada mutante")
    args = parser.parse_args(argv)

    trabajo = []
    for archivo, nombre, codigo in funciones(args.semilla, args.funciones):
        rng = random.Random(f"{args.semilla}:{nombre}")
        for operador, texto in mutantes(codigo, nombre, args.por_funcion, rng):
            trabajo.append((archivo, nombre, codigo, operador, texto))

    inicio = time.perf_counter()
    estados = []
    with ThreadPoolExecutor(args.hilos) as pool:
        resultados = pool.map(lambda t: evaluar_mutante(t[0], t[1], t[2], t[4], detalles=True), trabajo)
        if args.salida:
            args.salida.parent.mkdir(parents=True, exist_ok=True)
            with args.salida.open("w", encoding="utf-8") as f:
                for (_, nombre, _, operador, texto), resultado in zip(trabajo, resultados):
                    estados.append(resultado["estado"])
                    f.write(json.dumps({"funcion": nombre, "operador": operador, "mutante": texto, **resultado},
                                       ensure_ascii=False) + "\n")
                    f.flush()
        else:
            estados = [r["estado"] for r in resultados]
    cazados = sum(e in ESTADOS_CAZADOS for e in estados)
    vivos = sum(e == "equivalente" for e in estados)
    otros = len(estados) - cazados - vivos
    print(f"mutantes {len(estados)} | cazados {cazados} | vivos {vivos} | otros {otros} "
          f"| precision {100 * cazados / max(1, cazados + vivos):.1f} % | {time.perf_counter() - inicio:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())

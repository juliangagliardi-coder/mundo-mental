"""Datos para el fiscal: pares (original, candidata) con el veredicto del juez y el TIPO de entrada que los delata.

El fiscal es un modelo pequeño (Kaggle) que ayuda al juez sin sustituirlo: dado el original y una candidata, predice
si divergen y qué clase de entrada lo demostraría (vacía, un elemento, negativos, mayúsculas, no hasheables...),
para que el sondeo pruebe esas primero. El veredicto final siempre lo da la ejecución.

Fuentes por función de los gimnasios: mutantes que rompen el comportamiento (`precision.mutantes`) y candidatas
reales de las reglas (`reglas.candidatos`). Cada par se valida con el juez (`solo_validar`).

    python entrenamiento/fiscal_datos.py [--hilos 2] [--mutantes 5] [--reglas 3]
Salida: datos/fiscal/pares.jsonl (se puede cortar y reanudar).
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

from condiciones import ejercicios  # noqa: E402

SALIDA = AQUI / "datos" / "fiscal" / "pares.jsonl"
CATEGORIAS = ("vacia", "un_elemento", "negativo", "cero", "mayusculas", "espacios", "repetidos", "no_hasheable",
              "unicode", "grande", "solapado", "frontera_numerica", "otro")


def categorias(contraejemplo) -> list:
    """Clases de entrada a las que pertenece un contraejemplo (varias a la vez)."""
    salida = set()
    for v in contraejemplo if isinstance(contraejemplo, tuple) else (contraejemplo,):
        if isinstance(v, (list, tuple, str, dict, set)) and len(v) == 0:
            salida.add("vacia")
        if isinstance(v, (list, tuple, str)) and len(v) == 1:
            salida.add("un_elemento")
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            salida.add("negativo" if v < 0 else "cero" if v == 0 else "frontera_numerica" if abs(v) > 10**6 else "otro")
        if isinstance(v, str):
            if any(c.isupper() for c in v):
                salida.add("mayusculas")
            if any(c.isspace() for c in v):
                salida.add("espacios")
            if any(ord(c) > 127 for c in v):
                salida.add("unicode")
            if len(v) != len(set(v)):
                salida.add("repetidos")
            if len(v) > 200:
                salida.add("grande")
        if isinstance(v, (list, tuple)):
            if any(isinstance(e, (list, dict, set)) for e in v):
                salida.add("no_hasheable")
            elif len(v) != len({repr(e) for e in v}):
                salida.add("repetidos")
            if any(isinstance(e, (int, float)) and not isinstance(e, bool) and e < 0 for e in v):
                salida.add("negativo")
            if any(isinstance(e, str) and any(c.isupper() for c in e) for e in v):
                salida.add("mayusculas")
            if len(v) > 200:
                salida.add("grande")
    if (isinstance(contraejemplo, tuple) and len(contraejemplo) == 2 and all(isinstance(v, str) for v in contraejemplo)
            and contraejemplo[1] and contraejemplo[0].count(contraejemplo[1]) >= 1 and len(contraejemplo[1]) > 1):
        salida.add("solapado")
    return sorted(salida or {"otro"})


def _juzgar(trabajo: tuple) -> dict:
    from mundo_mental.evaluador import _trabajo_evaluacion, ejecutar_en_subproceso

    archivo, nombre, original, candidata, fuente_cand = trabajo
    fuente = Path(archivo).read_text(encoding="utf-8")
    estado, valor = ejecutar_en_subproceso(
        _trabajo_evaluacion, (fuente, fuente.replace(original, candidata, 1), nombre, [], str(archivo), None, 1, 1.0, 1,
                              True), 45.0)
    salida = {"funcion": nombre, "fuente_candidata": fuente_cand, "original": original, "candidata": candidata,
              "estado": valor.estado if estado == "ok" else estado}
    if estado == "ok" and valor.estado == "divergente" and valor.contraejemplo is not None:
        salida["contraejemplo"] = repr(valor.contraejemplo)[:300]
        salida["categorias"] = categorias(valor.contraejemplo)
    return salida


def main(argv=None) -> int:
    from mundo_mental import reglas
    from precision import mutantes

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--hilos", type=int, default=2)
    parser.add_argument("--mutantes", type=int, default=5)
    parser.add_argument("--reglas", type=int, default=3)
    args = parser.parse_args(argv)
    hechos = set()
    if SALIDA.is_file():
        for linea in SALIDA.read_text(encoding="utf-8").splitlines():
            d = json.loads(linea)
            hechos.add((d["funcion"], d["candidata"]))
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    trabajo = []
    for archivo, nombre, codigo in ejercicios():
        rng = random.Random(nombre)
        try:
            for operador, m in mutantes(codigo, nombre, args.mutantes, rng):
                trabajo.append((str(archivo), nombre, codigo, m, f"mutante:{operador}"))
            for regla, cand in reglas.candidatos(codigo)[:args.reglas]:
                trabajo.append((str(archivo), nombre, codigo, cand, f"regla:{regla}"))
        except Exception:  # noqa: BLE001
            continue
    trabajo = [t for t in trabajo if (t[1], t[3]) not in hechos]
    print(f"{len(trabajo)} pares por juzgar", flush=True)
    with ThreadPoolExecutor(args.hilos) as pool, SALIDA.open("a", encoding="utf-8") as f:
        for i, r in enumerate(pool.map(_juzgar, trabajo), 1):
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.flush()
            if i % 100 == 0:
                print(f"  {i}/{len(trabajo)}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

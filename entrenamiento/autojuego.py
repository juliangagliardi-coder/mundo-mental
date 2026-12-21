"""Autojuego v0: datos para el modelo propio. Por cada función de los gimnasios, juega cada jugada que aplica y anota
si gana (verificada: equivalente y ≥ 1,5× más rápida) y por cuánto.

Una jugada es una regla de `mundo_mental/reglas.py` (escrita) o de `reglas_aprendidas.py` (nacida sola). Cada una se
guarda con su DEFINICIÓN (el docstring de la regla o la molécula antes → después): el modelo aprende a casar código
con definiciones, así que una jugada que nazca mañana se puede usar sin reentrenar (vocabulario que crece).

Salida: `entrenamiento/datos/autojuego.jsonl`, una línea por función: {funcion, codigo, jugadas: [{nombre, ok,
factor}]}, y `entrenamiento/datos/jugadas.json` con {nombre: definición}. Reanuda: las funciones ya jugadas no se
repiten (salvo que su código o el conjunto de jugadas cambie).

    python entrenamiento/autojuego.py [--trabajadores 2]
"""
from __future__ import annotations

import argparse
import ast
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

import ralentizador  # noqa: E402
from mundo_mental.evaluador import ejecutar_en_subproceso  # noqa: E402
from mundo_mental.reglas import REGLAS, _aprendidas, candidatos  # noqa: E402
from respiratorio import funciones_de_gimnasios  # noqa: E402

SALIDA = AQUI / "datos" / "autojuego.jsonl"
JUGADAS = AQUI / "datos" / "jugadas.json"


def definiciones() -> dict:
    """{nombre de jugada: texto que la define}."""
    salida = {n: (f.__doc__ or n).strip() for n, f in REGLAS.items()}
    try:
        import mundo_mental.reglas_aprendidas as ra
        for n in _aprendidas():
            m = getattr(ra, f"_M_{n}")
            salida[n] = f"{m.antes}\n=>\n{m.despues}" + ("\n(con huecos)" if m.huecos else "")
    except Exception:  # noqa: BLE001
        pass
    salida["normalizar"] = "Normalización: incrementos aumentados, range desde cero, bucles de una sola vuelta."
    return salida


def jugar(nombre: str, lento: str, trabajadores: int) -> list:
    """[{nombre, ok, factor}] para cada jugada SIMPLE (sin combinaciones ni respaldo) que cambia la función."""
    simples = [(n, c) for n, c in candidatos(lento) if "+" not in n]
    if not simples:
        return []

    def uno(par):
        e, r = ejecutar_en_subproceso(ralentizador.validar, (par[1], lento, nombre), 90.0)
        r = r if isinstance(r, dict) else {}
        return {"nombre": par[0], "ok": bool(e == "ok" and r.get("ok")), "factor": r.get("factor"),
                "motivo": (str(r.get("motivo") or e))[:60] if not (e == "ok" and r.get("ok")) else ""}

    with ThreadPoolExecutor(max_workers=max(1, min(trabajadores, len(simples)))) as grupo:
        return list(grupo.map(uno, simples))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--trabajadores", type=int, default=2)
    parser.add_argument("--horas", type=float, default=24.0)
    parser.add_argument("--fuente", type=Path, default=None,
                        help="jsonl de generar_sinteticas.py: se verifica que la lenta lo sea y se juega")
    parser.add_argument("--parte", default="0/1", help="i/n: solo la parte i de n (para repartir en varias máquinas)")
    parser.add_argument("--salida", type=Path, default=SALIDA)
    args = parser.parse_args(argv)
    SALIDA_ = args.salida
    fin = time.monotonic() + args.horas * 3600
    defs = definiciones()
    SALIDA_.parent.mkdir(parents=True, exist_ok=True)
    if args.fuente is None:
        JUGADAS.write_text(json.dumps(defs, ensure_ascii=False, indent=1), encoding="utf-8")
    hechas = set()
    if SALIDA_.is_file():
        for linea in SALIDA_.read_text(encoding="utf-8").splitlines():
            d = json.loads(linea)
            hechas.add((d["funcion"], d["codigo"], d.get("n_jugadas")))
    rapidas = {}
    if args.fuente:
        funciones = {}
        for linea in args.fuente.read_text(encoding="utf-8").splitlines():
            d = json.loads(linea)
            funciones[d["nombre"]] = d["lento"]
            if d.get("rapido"):
                rapidas[d["nombre"]] = d["rapido"]
    else:
        funciones = funciones_de_gimnasios()
    i, n = map(int, args.parte.split("/"))
    funciones = {k: v for k, v in sorted(funciones.items())[i::n]}
    n_jugadas = len(defs)
    nuevas = descartadas = 0
    with SALIDA_.open("a", encoding="utf-8") as f:
        for nombre, lento in funciones.items():
            if time.monotonic() > fin:
                break
            if (nombre, lento, n_jugadas) in hechas:
                continue
            try:
                ast.parse(lento)
                if nombre in rapidas:  # sintética: solo vale si de verdad es más lenta que su versión rápida
                    e, r = ejecutar_en_subproceso(ralentizador.validar, (rapidas[nombre], lento, nombre), 90.0)
                    if not (e == "ok" and isinstance(r, dict) and r.get("ok")):
                        descartadas += 1
                        continue
                resultados = jugar(nombre, lento, args.trabajadores)
            except Exception as err:  # noqa: BLE001
                print(f"!! {nombre}: {type(err).__name__}: {err}"[:150], flush=True)
                continue
            f.write(json.dumps({"funcion": nombre, "codigo": lento, "n_jugadas": n_jugadas, "jugadas": resultados},
                               ensure_ascii=False) + "\n")
            f.flush()
            nuevas += 1
            ganan = [j["nombre"] for j in resultados if j["ok"]]
            print(f"{nombre:<45} {len(resultados)} jugadas, ganan {len(ganan)}: {', '.join(ganan)[:70]}", flush=True)
    print(f"--> {nuevas} funciones jugadas; {descartadas} sintéticas descartadas (no eran más lentas)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

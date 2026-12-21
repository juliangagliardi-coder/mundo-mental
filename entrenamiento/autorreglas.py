"""Automejora sin modelo sobre el PROPIO código de Mundo Mental: el cirujano determinista aplicado a sus funciones puras.

Cada función pura del paquete pasa por las reglas de `mundo_mental/reglas.py` con la misma verificación que en el
gimnasio (fiscal con estrés dirigido y doble medición), usando como semillas las llamadas REALES que se registraron
durante el entrenamiento (`<mente>/entradas_reales.jsonl`). No escribe nada: informa de qué reglas aceleran qué
funciones y deja el código propuesto en un JSON para revisarlo y aplicarlo (con la suite completa) a mano.

    python entrenamiento/autorreglas.py [--mente entrenamiento/.mente] [--salida autorreglas.json]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from mundo_mental import actividad  # noqa: E402
from mundo_mental.curiosidad import Curiosidad  # noqa: E402
from mundo_mental.modelos import ModeloGuionado  # noqa: E402
from mundo_mental.reglas import candidatos as candidatos_reglas  # noqa: E402
from mundo_mental.taller import Taller  # noqa: E402
from mundo_mental.triage_evolutivo import MotorTriageEvolutivo  # noqa: E402
from mundo_mental.cirujano_ast import CirujanoAST  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mente", type=Path, default=REPO / "entrenamiento" / ".mente")
    parser.add_argument("--salida", type=Path, default=None)
    args = parser.parse_args(argv)

    triage = MotorTriageEvolutivo(REPO / "mundo_mental")
    todos = triage.compilar_candidatos(limite_candidatos=10**9, incluir_metodos=True, solo_puras=True)
    operables = [c for c in todos if c.operable]
    hallazgos, con_regla = [], 0
    for c in operables:
        ruta = REPO / "mundo_mental" / c.archivo if not Path(c.archivo).is_absolute() else Path(c.archivo)
        if not ruta.is_file():
            ruta = REPO / c.archivo
        fuente = ruta.read_text(encoding="utf-8")
        try:
            funcion = CirujanoAST.extraer_codigo_funcion(fuente, c.funcion)
        except Exception:  # noqa: BLE001
            continue
        if not candidatos_reglas(funcion):
            continue  # ninguna regla reconoce nada: no hace falta preparar batería
        con_regla += 1
        relativo = ruta.relative_to(REPO).as_posix()
        semillas = actividad.entradas_reales(args.mente, relativo, c.funcion)
        inicio = time.monotonic()
        try:
            bateria = Curiosidad(args.mente).generar_bateria_adversaria(c.funcion, semillas, volumen_fuzz=150,
                                                                       codigo_fuente_oraculo=fuente)
            taller = Taller(ModeloGuionado([""]), intentos=0, criticar_plan=False, criticar_codigo=False,
                            usar_recetas=False)
            taller.ruta_modulo = str(ruta)
            res = taller.ejecutar(fuente, c.funcion, [caso.entrada for caso in bateria])
        except Exception as err:  # noqa: BLE001
            print(f"!! {c.funcion:<45} {type(err).__name__}: {err}"[:160], flush=True)
            continue
        ok = res.exito and str(res.receta).startswith("regla:")
        mejora = res.resumen().get("mejora")
        print(f"{'OK ' if ok else '-- '}{relativo:<32} {c.funcion:<40} {(res.receta or '') if ok else '':<36} "
              f"{mejora if ok else ''}  ({len(semillas)} reales, {time.monotonic() - inicio:.0f} s)", flush=True)
        if ok:
            hallazgos.append({"archivo": relativo, "funcion": c.funcion, "regla": res.receta, "mejora": mejora,
                              "original": funcion, "propuesta": res.codigo})
    print(f"--> {len(operables)} funciones puras; {con_regla} con algún patrón; {len(hallazgos)} aceleradas sin modelo")
    if args.salida:
        args.salida.write_text(json.dumps(hallazgos, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

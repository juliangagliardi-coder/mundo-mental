"""¿Cuántos ejercicios resuelve el cirujano determinista SIN modelo? Misma verificación y doble medición del taller.

    python entrenamiento/reglas_experimento.py [gimnasio ...]   # por defecto, los tres gimnasios
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import taller_experimento as te  # noqa: E402
from entrenar import listar_ejercicios  # noqa: E402
from mundo_mental.modelos import ModeloGuionado  # noqa: E402
from mundo_mental.taller import Taller  # noqa: E402

AQUI = Path(__file__).resolve().parent


def main() -> int:
    total = resueltos = 0
    for gimnasio in [AQUI / g for g in (sys.argv[1:] or ("gimnasio", "gimnasio_dificil", "gimnasio_amplio", "gimnasio_ciego",
                                                             "gimnasio_sintetico", "gimnasio_humano"))]:
        te.GIMNASIO = gimnasio
        fuente = (gimnasio / "ejercicios.py").read_text(encoding="utf-8")
        for funcion in listar_ejercicios(gimnasio):
            total += 1
            sin_modelo = ModeloGuionado([""])  # si se le llamara, no aportaría nada
            taller = Taller(sin_modelo, intentos=0, criticar_plan=False, criticar_codigo=False, usar_recetas=True)
            inicio = time.monotonic()
            res = taller.ejecutar(fuente, funcion, te.bateria(funcion, fuente))
            ok = res.exito and str(res.receta).startswith("regla:")
            resueltos += ok
            mejora = res.resumen()["mejora"]
            print(f"{'OK ' if ok else '-- '}{gimnasio.name:<17} {funcion:<22} "
                  f"{(res.receta or '') if ok else '':<45} {mejora if ok else ''}  ({time.monotonic() - inicio:.0f} s)",
                  flush=True)
    print(f"--> {resueltos}/{total} resueltos sin llamar al modelo")
    return 0


if __name__ == "__main__":
    sys.exit(main())

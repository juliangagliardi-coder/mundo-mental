"""Estado del entrenamiento en lenguaje llano: qué se ha hecho, qué funciona y si el sistema aprende.

Lee el historial real (`.mente/historial_entrenamiento.jsonl`) y la curva del gimnasio vivo; no inventa nada.

    python entrenamiento/estado_entrenamiento.py [--mente ruta] [--ultimas 10]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

ADOPTADOS = ("adoptado_y_escrito_en_disco", "simulado_adoptable")


def _viva(pid_archivo: Path) -> str:
    try:
        pid = int(pid_archivo.read_text().strip())
        if sys.platform == "win32":
            import ctypes
            h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
            if not h:
                return "parado"
            ctypes.windll.kernel32.CloseHandle(h)
            return f"en marcha (proceso {pid})"
        os.kill(pid, 0)
        return f"en marcha (proceso {pid})"
    except (OSError, ValueError):
        return "parado"


def _leer(historial: Path) -> List[Dict[str, Any]]:
    if not historial.is_file():
        return []
    filas = []
    for linea in historial.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            filas.append(json.loads(linea))
        except ValueError:
            continue
    return filas


def resumen(mente: Path, ultimas: int = 10) -> str:
    filas = _leer(mente / "historial_entrenamiento.jsonl")
    sal = ["ENTRENAMIENTO DE MUNDO MENTAL", "=" * 30]
    sal.append(f"Estado ahora: {_viva(mente / 'entrenamiento.candado.pid')}")
    if not filas:
        sal.append("Todavía no hay intentos registrados.")
    else:
        rondas = {f.get("ronda") for f in filas if f.get("ronda") is not None}
        sal.append(f"Historial: {len(filas)} intentos en {len(rondas)} rondas · del {str(filas[0].get('fecha', '?'))[:10]} "
                   f"al {str(filas[-1].get('fecha', '?'))[:16].replace('T', ' ')}")
        por_gim: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"intentos": 0, "ok": 0, "ejercicios": set(), "dominados": set()})
        for f in filas:
            g = por_gim[str(f.get("gimnasio", "?"))]
            g["intentos"] += 1
            g["ejercicios"].add(f.get("funcion"))
            if f.get("resultado") in ADOPTADOS:
                g["ok"] += 1
                g["dominados"].add(f.get("funcion"))
        sal += ["", "POR GIMNASIO (dominado = ya se adoptó una mejora en ese ejercicio)",
                f"{'gimnasio':<22}{'ejercicios':>11}{'dominados':>11}{'intentos':>10}{'adoptados':>11}"]
        for nombre, g in sorted(por_gim.items()):
            sal.append(f"{nombre:<22}{len(g['ejercicios']):>11}{len(g['dominados']):>11}{g['intentos']:>10}"
                       f"{g['ok']:>8} ({100 * g['ok'] / max(1, g['intentos']):.0f} %)")
        rechazos = Counter(str(f.get("resultado", "?")).replace("_", " ") for f in filas if f.get("resultado") not in ADOPTADOS)
        sal += ["", "POR QUÉ SE RECHAZA LO QUE NO SE ADOPTA (los 5 motivos más frecuentes)"]
        sal += [f"  {n:>5} × {motivo}" for motivo, n in rechazos.most_common(5)]
        sal += ["", f"ÚLTIMOS {ultimas} INTENTOS"]
        for f in filas[-ultimas:]:
            mejora = f"{f['mejora']:+.0%}" if isinstance(f.get("mejora"), (int, float)) else ""
            marca = "✔" if f.get("resultado") in ADOPTADOS else "·"
            sal.append(f"  {marca} {str(f.get('fecha', ''))[11:16]}  {str(f.get('funcion', '?'))[:34]:<34} "
                       f"{str(f.get('resultado', '?')).replace('_', ' ')} {mejora}")
    try:
        import gimnasio_vivo as gv
        curva = gv.leer_curva()
        sal += ["", "¿APRENDE DE VERDAD? (ejercicios ciegos: nunca se entrena con ellos)", f"  {gv.veredicto(curva)}"]
        if curva:
            u = curva[-1]
            sal.append(f"  Última medida ({u['fecha']}): {u['ciego_propias']} de {u['ciego_n']} con reglas propias, "
                       f"{u['ciego_combinado']} de {u['ciego_n']} con todas las reglas · {u['neuronas']} reglas aprendidas")
    except Exception:  # noqa: BLE001
        pass
    sal += ["", "Cómo leerlo: «adoptado» = el juez comprobó que la nueva versión hace lo mismo y es más rápida o más simple."]
    return "\n".join(sal)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mente", type=Path, default=AQUI / ".mente")
    parser.add_argument("--ultimas", type=int, default=10)
    args = parser.parse_args(argv)
    print(resumen(args.mente, args.ultimas))
    return 0


if __name__ == "__main__":
    sys.exit(main())

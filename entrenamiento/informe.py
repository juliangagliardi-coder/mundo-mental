"""Informe de una pantalla: qué hizo Mundo Mental mientras no mirabas.

Lee los registros del entrenamiento largo (`entrenamiento/largo/`), el historial de la mente, la fábrica de datos y
los gimnasios; no ejecuta nada pesado.

    python entrenamiento/informe.py [--dias 3]
"""
from __future__ import annotations

import argparse
import ast
import json
import sys
import time
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def _historial(desde: datetime):
    ruta = AQUI / ".mente" / "historial_entrenamiento.jsonl"
    if not ruta.is_file():
        return []
    salida = []
    for linea in ruta.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            d = json.loads(linea)
            if datetime.fromisoformat(d["fecha"]) >= desde:
                salida.append(d)
        except (ValueError, KeyError):
            continue
    return salida


def informe(dias: float = 3.0) -> str:
    desde = datetime.now() - timedelta(days=dias)
    lineas = [f"=== Mundo Mental: últimos {dias:g} días (desde {desde:%d/%m %H:%M}) ==="]

    estado = AQUI / "largo" / "estado.json"
    latido = AQUI / "largo" / "latido.txt"
    if estado.is_file():
        e = json.loads(estado.read_text(encoding="utf-8"))
        vivo = latido.is_file() and time.time() - float(latido.read_text().split()[0]) < 180
        lineas.append(f"Entrenamiento largo: {'EN MARCHA' if vivo else 'parado'}"
                      f"{' (terminado)' if e.get('terminado') else ''}, hasta "
                      f"{datetime.fromtimestamp(e['fin']):%d/%m %H:%M}")
        cortes = [l for p in sorted((AQUI / "largo").glob("*.log"))
                  for l in p.read_text(encoding="utf-8", errors="replace").splitlines() if "Reanudo tras un corte" in l]
        if cortes:
            lineas.append(f"  cortes y reanudaciones: {len(cortes)} (último: {cortes[-1][:60]})")

    h = _historial(desde)
    if h:
        resultados = Counter(d["resultado"] for d in h)
        adoptados = [d for d in h if d["resultado"] in ("adoptado_y_escrito_en_disco", "simulado_adoptable")]
        lineas.append(f"Ejercicios intentados: {len(h)}; adoptados: {len(adoptados)} "
                      f"({len(adoptados) / len(h):.0%}); horas de trabajo: {sum(d.get('segundos', 0) for d in h) / 3600:.1f}")
        lineas.append("  resultados: " + ", ".join(f"{k} {v}" for k, v in resultados.most_common()))
        # Ideas por 1.000 intentos: si sube, piensa mejor (menos propuestas para el mismo acierto), no solo más.
        from mundo_mental.fiebre import ideas_por_mil_por_dia
        lineas.append("  ideas por 1.000 intentos: " + ", ".join(f"{dia[5:]} {v:.0f}" for dia, v, _ in ideas_por_mil_por_dia(h)))
        por_gim = Counter((d.get("gimnasio"), d["resultado"] in ("adoptado_y_escrito_en_disco", "simulado_adoptable"))
                          for d in h)
        gims = sorted({g for g, _ in por_gim})
        lineas.append("  por gimnasio: " + ", ".join(f"{g} {por_gim[(g, True)]}/{por_gim[(g, True)] + por_gim[(g, False)]}"
                                                     for g in gims))
        mejores = sorted((d for d in adoptados if d.get("mejora")), key=lambda d: -float(d["mejora"]))[:5]
        if mejores:
            lineas.append("  mejores: " + ", ".join(f"{d['funcion']} +{float(d['mejora']):.0%}" for d in mejores))
        # Lo que resuelven las reglas tarda segundos; con el 3B, cada llamada pasa del minuto en el i3.
        ab = [d for d in h if d.get("ab_grupo") and d.get("segundos", 0) >= 60]
        if ab:
            partes = []
            for nombre, grupo in (("con pista", [d for d in ab if d["ab_grupo"] == "con"]),
                                  ("sin pista", [d for d in ab if d["ab_grupo"] == "sin"])):
                if grupo:
                    ok = sum(d["resultado"] in ("adoptado_y_escrito_en_disco", "simulado_adoptable") for d in grupo)
                    partes.append(f"{nombre} {ok}/{len(grupo)} adoptados, "
                                  f"{sum(d.get('intentos', 0) for d in grupo) / len(grupo):.1f} intentos de media")
            lineas.append("  A/B pista del explorador (con el modelo): " + "; ".join(partes))
        proyecto = [d for d in adoptados if d.get("gimnasio") == "proyecto"]
        if proyecto:
            lineas.append("  mejoras del PROPIO Mundo Mental (simuladas, para revisar y aplicar): "
                          + ", ".join(d["funcion"] for d in proyecto[:10]))

    fabrica = AQUI / "datos" / "fabrica" / "pares.jsonl"
    if fabrica.is_file():
        pares = [json.loads(l) for l in fabrica.read_text(encoding="utf-8").splitlines() if l]
        lineas.append(f"Fábrica de datos: {len(pares)} pares verificados (ingenua → rápida)")
        log = AQUI / "datos" / "fabrica" / "fabrica.log"
        if log.is_file():
            ultimas = log.read_text(encoding="utf-8").splitlines()[-2:]
            lineas += [f"  {l}" for l in ultimas]

    tam = []
    for g in sorted(AQUI.glob("gimnasio*")):
        if (g / "ejercicios.py").is_file():
            n = sum(isinstance(x, ast.FunctionDef) for x in ast.parse((g / "ejercicios.py").read_text(encoding="utf-8")).body)
            tam.append(f"{g.name.replace('gimnasio_', '').replace('gimnasio', 'básico')} {n}")
    lineas.append("Gimnasios: " + ", ".join(tam))
    return "\n".join(lineas)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dias", type=float, default=3.0)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # la consola de Windows no admite "→" si se redirige
    print(informe(parser.parse_args(argv).dias))
    return 0


if __name__ == "__main__":
    sys.exit(main())

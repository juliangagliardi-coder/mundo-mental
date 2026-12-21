"""Prepara los pares juzgados y las particiones del fiscal para Kaggle."""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ORIGEN = AQUI.parent / "datos" / "fiscal" / "pares.jsonl"
DESTINO = AQUI / "salida" / "fiscal" / "datos"
KERNEL = AQUI / "kernel_fiscal"
sys.path.insert(0, str(AQUI.parent.parent))

from mundo_mental.fiscal import CATEGORIAS, L_DIFF, L_ORIGINAL, tramos  # noqa: E402


def leer_pares(ruta: Path) -> list[dict]:
    pares = []
    with ruta.open(encoding="utf-8") as archivo:
        for numero, linea in enumerate(archivo, 1):
            if not linea.strip():
                continue
            try:
                par = json.loads(linea)
                estado = par["estado"]
                if estado not in {"equivalente", "divergente"}:
                    continue
                divergente = estado == "divergente"
                etiquetas = set(par.get("categorias", ())) if divergente else set()
                if etiquetas.difference(CATEGORIAS):
                    raise ValueError(f"categorías desconocidas: {etiquetas.difference(CATEGORIAS)}")
                original, cambio = tramos(par["original"], par["candidata"])
                pares.append({
                    "funcion": par["funcion"],
                    "original": original,
                    "diff": cambio,
                    "divergente": int(divergente),
                    "categorias": [int(c in etiquetas) for c in CATEGORIAS],
                    # Una divergencia sin contraejemplo etiquetado aún sirve para la primera cabeza.
                    "categorias_conocidas": not divergente or bool(etiquetas),
                })
            except (TypeError, ValueError, KeyError) as error:
                raise ValueError(f"{ruta}:{numero}: {error}") from error
    return pares


def repartir(pares: list[dict], pliegues: int, semilla: int) -> int:
    """Asigna funciones enteras e intenta equilibrar ambas clases por pliegue."""
    grupos = {}
    for par in pares:
        grupos.setdefault(par["funcion"], []).append(par)
    n = min(pliegues, len(grupos))
    if n < 2:
        raise ValueError("La validación requiere al menos dos funciones distintas y dos pliegues")
    orden = sorted(grupos)
    random.Random(semilla).shuffle(orden)
    orden.sort(key=lambda nombre: -len(grupos[nombre]))
    positivos = sum(p["divergente"] for p in pares)
    totales = (len(pares) - positivos, positivos)
    cargas = [[0, 0] for _ in range(n)]
    for i, nombre in enumerate(orden):
        grupo = grupos[nombre]
        positivos = sum(p["divergente"] for p in grupo)
        cuentas = (len(grupo) - positivos, positivos)
        # Incremento del desequilibrio cuadrático, normalizado por frecuencia de clase.
        destino = i if i < n else min(
            range(n),
            key=lambda k: (sum((2 * a + b) * b / max(t, 1) ** 2
                               for a, b, t in zip(cargas[k], cuentas, totales)), sum(cargas[k])),
        )
        for par in grupo:
            par["pliegue"] = destino
        for clase, cuenta in enumerate(cuentas):
            cargas[destino][clase] += cuenta
    return n


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origen", type=Path, default=ORIGEN)
    parser.add_argument("--salida", type=Path, default=DESTINO)
    parser.add_argument("--pliegues", type=int, default=5)
    parser.add_argument("--epocas", type=int, default=8)
    parser.add_argument("--semilla", type=int, default=0)
    args = parser.parse_args()
    if args.epocas < 1:
        parser.error("--epocas debe ser positivo")
    pares = leer_pares(args.origen)
    n = repartir(pares, args.pliegues, args.semilla)
    if len({p["divergente"] for p in pares}) < 2:
        parser.error("Se necesitan pares equivalentes y divergentes")
    meta = json.loads((KERNEL / "kernel-metadata.json").read_text(encoding="utf-8"))
    dataset = meta["dataset_sources"][0]
    paquete = {
        "categorias": CATEGORIAS,
        "largos": [L_ORIGINAL, L_DIFF],
        "pliegues": n,
        "epocas": args.epocas,
        "semilla": args.semilla,
        "pares": pares,
    }
    args.salida.mkdir(parents=True, exist_ok=True)
    (args.salida / "dataset-metadata.json").write_text(json.dumps({
        "id": dataset, "title": dataset.split("/")[-1], "licenses": [{"name": "other"}],
    }), encoding="utf-8")
    (args.salida / "pares_fiscal.json").write_text(json.dumps(paquete, ensure_ascii=False), encoding="utf-8")
    print(f"{len(pares)} pares en {n} pliegues. Dataset: {args.salida}")


if __name__ == "__main__":
    main()

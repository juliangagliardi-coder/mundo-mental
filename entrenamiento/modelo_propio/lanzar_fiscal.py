"""Sube el dataset del fiscal, ejecuta el kernel e instala sus resultados."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from lanzar import esperar, kaggle
from preparar_fiscal import DESTINO, KERNEL

SALIDA = KERNEL.parents[2] / "modelos" / "fiscal"


def descargar(ejecucion: str) -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="descarga-", dir=SALIDA) as temporal:
        destino = Path(temporal)
        token = []
        while True:
            salida = kaggle("kernels", "output", ejecucion, "-p", destino, *token)
            siguiente = re.search(r"Next page token: (\S+)", salida)
            if not siguiente:
                break
            token = ["--page-token", siguiente[1]]
        archivos = ("fiscal.npz", "metrics.json")
        if not all((destino / nombre).is_file() for nombre in archivos):
            raise SystemExit(f"La ejecución {ejecucion} no produjo ambos archivos del fiscal")
        for nombre in archivos:
            (destino / nombre).replace(SALIDA / nombre)
    print(f"Resultados instalados en {SALIDA}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datos", type=Path, default=DESTINO)
    parser.add_argument("--solo-descargar", help="Referencia de ejecución: propietario/kernel/versión")
    parser.add_argument("--timeout-min", type=int, default=120)
    args = parser.parse_args()
    if args.solo_descargar:
        descargar(args.solo_descargar)
        return
    if args.timeout_min < 1:
        parser.error("--timeout-min debe ser positivo")

    dataset = json.loads((args.datos / "dataset-metadata.json").read_text(encoding="utf-8"))["id"]
    meta = json.loads((KERNEL / "kernel-metadata.json").read_text(encoding="utf-8"))
    if dataset not in meta["dataset_sources"]:
        parser.error("El dataset preparado debe coincidir con el indicado en kernel-metadata.json")
    huella = hashlib.sha256((args.datos / "pares_fiscal.json").read_bytes()).hexdigest()[:10]
    slug = dataset.split("/", 1)[1]
    existe = dataset in kaggle("datasets", "list", "--mine", "-s", slug)

    def estado_ds():
        return json.loads(kaggle("datasets", "status", dataset, "--format", "json"))

    previa = int(estado_ds()["current_version_number"]) if existe else 0
    if existe:
        kaggle("datasets", "version", "-p", args.datos, "-t", "-m", f"fiscal {huella}", mostrar=True)
    else:
        kaggle("datasets", "create", "-p", args.datos, "-t", mostrar=True)

    def dataset_listo():
        estado = estado_ds()
        version = int(estado.get("current_version_number") or 0)
        return estado["status"], estado["status"] == "ready" and version > previa

    esperar(dataset, dataset_listo, 20, {"pending", "processing", "creating", "queued", "ready"})
    subida = kaggle("kernels", "push", "-p", KERNEL, "-t", args.timeout_min * 60, mostrar=True)
    version = re.search(r"Kernel version (\d+) successfully pushed", subida)
    if not version:
        raise SystemExit("Kaggle no devolvió la versión del kernel")
    ejecucion = f"{meta['id']}/{version[1]}"

    def kernel_listo():
        salida = kaggle("kernels", "status", ejecucion).strip()
        estado = re.search(r'has status "([^"]+)"', salida)
        if not estado or "Failure message:" in salida:
            raise SystemExit(salida)
        nombre = estado[1].lower().split(".")[-1]
        return nombre, nombre == "complete"

    esperar(ejecucion, kernel_listo, args.timeout_min + 10, {"queued", "running", "pending", "starting"})
    descargar(ejecucion)


if __name__ == "__main__":
    main()

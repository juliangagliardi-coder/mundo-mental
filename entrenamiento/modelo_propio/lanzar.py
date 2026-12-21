"""Sube los datos del autojuego a Kaggle (dataset privado), entrena el modelo propio (GPU T4), espera y descarga
pesos y métricas a `salida/descarga/`. Adaptado de CanalYouTube/tools/kaggle_voces/lanzar.py.

Uso: python entrenamiento/modelo_propio/lanzar.py [--solo-descargar <slug/version>]
El token de Kaggle lo lee el cliente de ~/.kaggle; este script nunca lo imprime.
"""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
DATOS = RAIZ / "datos"
KERNEL = RAIZ / "kernel"
SALIDA = RAIZ / "salida"


def kaggle(*args, mostrar=False, check=True):
    for intento in range(6):  # fallos de red puntuales (SSL EOF) no deben tumbar la espera
        r = subprocess.run([sys.executable, "-m", "kaggle", *map(str, args)], stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", timeout=900)
        if not r.returncode or not re.search(r"SSLError|ConnectionError|Max retries|Timeout|502|503", r.stdout):
            break
        time.sleep(20)
    if check and r.returncode:
        raise SystemExit(f"kaggle {' '.join(map(str, args))[:80]} fallo:\n{r.stdout[-1500:]}")
    if mostrar and r.stdout.strip():
        print(r.stdout.strip(), flush=True)
    return r.stdout


def esperar(etiqueta, leer, minutos, pendientes):
    fin = time.monotonic() + minutos * 60
    ultimo = None
    while time.monotonic() < fin:
        estado, listo = leer()
        if estado != ultimo:
            print(time.strftime("%H:%M:%S"), etiqueta, estado, flush=True)
            ultimo = estado
        if listo:
            return
        if estado not in pendientes:
            raise SystemExit(f"{etiqueta} termino en estado {estado}")
        time.sleep(30)
    raise SystemExit(f"Tiempo agotado esperando {etiqueta}")


def descargar(ejecucion):
    destino = SALIDA / "descarga"
    if destino.exists():
        shutil.rmtree(destino)
    token = []
    while True:
        r = kaggle("kernels", "output", ejecucion, "-p", destino, *token, check=False)
        sig = re.search(r"Next page token: (\S+)", r)
        if not sig:
            break
        token = ["--page-token", sig[1]]
    print("descargado en", destino)
    return destino


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo-descargar", help="ref de ejecucion, p. ej. <usuario-kaggle>/mundo-mental-cerebro/1")
    ap.add_argument("--timeout-min", type=int, default=120)
    ap.add_argument("--version", default="", help="Sufijo: usa datos<sufijo>/ y kernel<sufijo>/ (otra versión en paralelo)")
    a = ap.parse_args()
    global DATOS, KERNEL, SALIDA
    DATOS, KERNEL = RAIZ / f"datos{a.version}", RAIZ / f"kernel{a.version}"
    if a.version:
        SALIDA = RAIZ / "salida" / a.version.strip("_")
    if a.solo_descargar:
        descargar(a.solo_descargar)
        return
    dataset = json.loads((DATOS / "dataset-metadata.json").read_text())["id"]
    meta = json.loads((KERNEL / "kernel-metadata.json").read_text())
    huella = hashlib.sha256((DATOS / "pares.json").read_bytes()).hexdigest()[:10]

    existe = dataset.split("/")[1] in kaggle("datasets", "list", "--mine", "-s", dataset.split("/")[1])

    def estado_ds():
        return json.loads(kaggle("datasets", "status", dataset, "--format", "json"))

    previa = estado_ds()["current_version_number"] if existe else 0
    if existe:
        kaggle("datasets", "version", "-p", DATOS, "-t", "-m", f"autojuego {huella}", mostrar=True)
    else:
        kaggle("datasets", "create", "-p", DATOS, "-t", mostrar=True)

    def ds_listo():
        d = estado_ds()
        return d["status"], d["status"] == "ready" and d["current_version_number"] > previa

    esperar(dataset, ds_listo, 20, {"pending", "processing", "creating", "queued"})
    out = kaggle("kernels", "push", "-p", KERNEL, "-t", a.timeout_min * 60, mostrar=True)
    v = re.search(r"Kernel version (\d+) successfully pushed", out)
    if not v:
        raise SystemExit("Kaggle no devolvio la version del kernel")
    ejecucion = f"{meta['id']}/{v[1]}"
    print("ejecucion:", ejecucion, flush=True)

    def estado_k():
        r = kaggle("kernels", "status", ejecucion).strip()
        m = re.search(r'has status "([^"]+)"', r)
        if not m:
            raise SystemExit(r)
        e = m[1].lower().split(".")[-1]
        if "Failure message:" in r:
            print(r, flush=True)
        return e, e in ("complete", "error", "cancelacknowledged", "cancelled")

    esperar(ejecucion, estado_k, a.timeout_min + 10, {"queued", "running", "pending", "starting"})
    descargar(ejecucion)


if __name__ == "__main__":
    main()

"""Fábrica de datos en la GPU de Kaggle: sube el código, lanza `entrenamiento/fabrica_gpu.py` y añade los pares
nuevos (verificados allí) a `entrenamiento/datos/fabrica/pares.jsonl`, como si los hubiera hecho la fábrica local.

    python entrenamiento/modelo_propio/lanzar_fabrica.py [--horas 4]
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent.parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(REPO / "entrenamiento"))
from lanzar import descargar, esperar, kaggle  # noqa: E402
from lanzar_autojuego import DATASET, USUARIO, empaquetar  # noqa: E402

TRABAJO = AQUI / "salida" / "fabrica_gpu"
KERNEL_ID = f"{USUARIO}/mundo-mental-fabrica-gpu"

KERNEL = '''import subprocess, sys, glob, os, shutil
subprocess.run(["nvidia-smi"])
raiz = os.path.dirname(os.path.dirname(glob.glob("/kaggle/input/**/mundo_mental/reglas.py", recursive=True)[0]))
shutil.copytree(raiz, "/kaggle/working/mm")
os.chdir("/kaggle/working/mm")
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vllm"], check=True)
r = subprocess.run([sys.executable, "-u", "entrenamiento/fabrica_gpu.py", "--horas", "{horas}",
                    "--vistos", "entrenamiento/datos/fabrica_vistos.json",
                    "--salida", "/kaggle/working/fabrica_gpu.jsonl"], env=dict(os.environ, PYTHONIOENCODING="utf-8"))
shutil.rmtree("/kaggle/working/mm", ignore_errors=True)
sys.exit(r.returncode)
'''


def main() -> int:
    import fabrica_datos as fd
    ap = argparse.ArgumentParser()
    ap.add_argument("--horas", type=float, default=4)
    a = ap.parse_args()
    if TRABAJO.exists():
        shutil.rmtree(TRABAJO)
    datos = TRABAJO / "datos"
    datos.mkdir(parents=True)
    pares = fd.PARES  # lanzar desde el repo donde corre la fábrica (main), para sumar a sus pares
    vistos = {json.loads(l)["nombre"]: json.loads(l).get("tema", "") for l in
              pares.read_text(encoding="utf-8").splitlines() if l}
    ruta_vistos = TRABAJO / "fabrica_vistos.json"
    ruta_vistos.write_text(json.dumps(vistos, ensure_ascii=False), encoding="utf-8")
    empaquetar(datos / "codigo.zip", ruta_vistos)
    (datos / "dataset-metadata.json").write_text(json.dumps(
        {"id": DATASET, "title": "mundo-mental-codigo", "licenses": [{"name": "other"}]}))

    def estado_ds():
        return json.loads(kaggle("datasets", "status", DATASET, "--format", "json"))

    previa = estado_ds()["current_version_number"]
    kaggle("datasets", "version", "-p", datos, "-m", "fabrica gpu", mostrar=True)
    esperar(DATASET, lambda: (estado_ds()["status"], estado_ds()["status"] == "ready"
                              and estado_ds()["current_version_number"] > previa), 20,
            {"pending", "processing", "creating", "queued"})
    k = TRABAJO / "kernel"
    k.mkdir()
    (k / "fabrica.py").write_text(KERNEL.format(horas=a.horas), encoding="utf-8")
    (k / "kernel-metadata.json").write_text(json.dumps({
        "id": KERNEL_ID, "title": "mundo-mental-fabrica-gpu", "code_file": "fabrica.py", "language": "python",
        "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
        "machine_shape": "NvidiaTeslaT4", "dataset_sources": [DATASET]}))
    out = kaggle("kernels", "push", "-p", k, "-t", int(a.horas * 3600 + 3600), mostrar=True)
    v = re.search(r"Kernel version (\d+) successfully pushed", out)
    if not v:
        raise SystemExit("Kaggle no devolvió la versión del kernel")
    ejecucion = f"{KERNEL_ID}/{v[1]}"

    def estado_k():
        r = kaggle("kernels", "status", ejecucion).strip()
        m = re.search(r'has status "([^"]+)"', r)
        if not m:
            raise SystemExit(r)
        s = m[1].lower().split(".")[-1]
        return s, s in ("complete", "error", "cancelacknowledged", "cancelled")

    esperar(ejecucion, estado_k, a.horas * 60 + 90, {"queued", "running", "pending", "starting"})
    destino = descargar(ejecucion)
    nuevos = 0
    ya = set(vistos)
    with pares.open("a", encoding="utf-8") as f:
        for r in destino.glob("fabrica_gpu.jsonl"):
            for linea in r.read_text(encoding="utf-8").splitlines():
                d = json.loads(linea)
                if d["nombre"] not in ya:
                    f.write(linea + "\n")
                    ya.add(d["nombre"])
                    nuevos += 1
    print(f"--> {nuevos} pares nuevos añadidos a {pares} (total {len(ya)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

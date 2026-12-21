"""Autojuego en Kaggle (CPU gratis): reparte las funciones sintéticas entre varios kernels a la vez.

Sube el código de Mundo Mental y `datos/sinteticas.jsonl` como dataset privado, lanza N kernels (cada uno juega su
parte con 4 procesos) y junta lo que devuelven en `entrenamiento/datos/autojuego_sinteticas.jsonl`.

    python entrenamiento/modelo_propio/lanzar_autojuego.py [--partes 4] [--horas 10]
"""
import argparse
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent.parent
sys.path.insert(0, str(AQUI))
from lanzar import descargar, esperar, kaggle  # noqa: E402

USUARIO = "<usuario-kaggle>"
DATASET = f"{USUARIO}/mundo-mental-codigo"
TRABAJO = AQUI / "salida" / "autojuego"

KERNEL = '''import subprocess, sys, zipfile, glob, os, shutil
# Kaggle descomprime los .zip de los datasets: se busca el código suelto (o el zip, por si acaso)
zips = glob.glob("/kaggle/input/**/codigo.zip", recursive=True)
if zips:
    zipfile.ZipFile(zips[0]).extractall("/kaggle/working/mm")
else:
    raiz = os.path.dirname(os.path.dirname(glob.glob("/kaggle/input/**/mundo_mental/reglas.py", recursive=True)[0]))
    shutil.copytree(raiz, "/kaggle/working/mm")
os.chdir("/kaggle/working/mm")
r = subprocess.run([sys.executable, "-u", "entrenamiento/autojuego.py", "--fuente", "entrenamiento/datos/{fuente}",
                    "--parte", "{parte}/{partes}", "--trabajadores", "4", "--horas", "{horas}",
                    "--salida", "/kaggle/working/autojuego_{parte}.jsonl"], env=dict(os.environ, PYTHONIOENCODING="utf-8"))
shutil.rmtree("/kaggle/working/mm", ignore_errors=True)
sys.exit(r.returncode)
'''


def empaquetar(destino: Path, fuente: Path) -> None:
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for ruta in (REPO / "mundo_mental").rglob("*.py"):
            z.write(ruta, ruta.relative_to(REPO).as_posix())
        for ruta in (REPO / "entrenamiento").glob("*.py"):
            z.write(ruta, f"entrenamiento/{ruta.name}")
        z.write(fuente, f"entrenamiento/datos/{fuente.name}")
        for g in (REPO / "entrenamiento").glob("gimnasio*/ejercicios.py"):  # respiratorio los lee al importarse
            z.write(g, g.relative_to(REPO).as_posix())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--partes", type=int, default=4)
    ap.add_argument("--horas", type=float, default=10)
    ap.add_argument("--fuente", type=Path, default=REPO / "entrenamiento" / "datos" / "sinteticas.jsonl")
    ap.add_argument("--salida", type=Path, default=REPO / "entrenamiento" / "datos" / "autojuego_sinteticas.jsonl")
    a = ap.parse_args()
    if TRABAJO.exists():
        shutil.rmtree(TRABAJO)
    datos = TRABAJO / "datos"
    datos.mkdir(parents=True)
    empaquetar(datos / "codigo.zip", a.fuente.resolve())
    (datos / "dataset-metadata.json").write_text(json.dumps(
        {"id": DATASET, "title": "mundo-mental-codigo", "licenses": [{"name": "other"}]}))
    existe = DATASET.split("/")[1] in kaggle("datasets", "list", "--mine", "-s", DATASET.split("/")[1])

    def estado_ds():
        return json.loads(kaggle("datasets", "status", DATASET, "--format", "json"))

    previa = estado_ds()["current_version_number"] if existe else 0
    if existe:
        kaggle("datasets", "version", "-p", datos, "-m", "autojuego", mostrar=True)
    else:
        kaggle("datasets", "create", "-p", datos, mostrar=True)
    esperar(DATASET, lambda: (estado_ds()["status"], estado_ds()["status"] == "ready"
                              and estado_ds()["current_version_number"] > previa), 20,
            {"pending", "processing", "creating", "queued"})
    ejecuciones = []
    for i in range(a.partes):
        k = TRABAJO / f"kernel{i}"
        k.mkdir()
        (k / "autojuego.py").write_text(KERNEL.format(parte=i, partes=a.partes, horas=a.horas, fuente=a.fuente.name), encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({
            "id": f"{USUARIO}/mundo-mental-autojuego-{i}", "title": f"mundo-mental-autojuego-{i}",
            "code_file": "autojuego.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": False, "enable_internet": False, "dataset_sources": [DATASET]}))
        out = kaggle("kernels", "push", "-p", k, "-t", int(a.horas * 3600 + 1800), mostrar=True)
        v = re.search(r"Kernel version (\d+) successfully pushed", out)
        if not v:
            raise SystemExit(f"Kaggle no devolvió la versión del kernel {i}")
        ejecuciones.append(f"{USUARIO}/mundo-mental-autojuego-{i}/{v[1]}")
    for e in ejecuciones:
        def estado_k(e=e):
            r = kaggle("kernels", "status", e).strip()
            m = re.search(r'has status "([^"]+)"', r)
            if not m:
                raise SystemExit(r)
            s = m[1].lower().split(".")[-1]
            return s, s in ("complete", "error", "cancelacknowledged", "cancelled")
        esperar(e, estado_k, a.horas * 60 + 60, {"queued", "running", "pending", "starting"})
    salida = a.salida
    n = 0
    with salida.open("a", encoding="utf-8") as f:
        for e in ejecuciones:
            for r in descargar(e).glob("autojuego_*.jsonl"):
                for linea in r.read_text(encoding="utf-8").splitlines():
                    f.write(linea + "\n")
                    n += 1
            shutil.move(str(AQUI / "salida" / "descarga"), str(TRABAJO / e.split("/")[1]))
    print(f"--> {n} funciones jugadas añadidas a {salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

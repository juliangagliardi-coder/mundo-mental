"""Entrenamiento de varios días sin vigilancia: el intensivo con supervisor.

- Lanza `entrenar.py --horas <lo que queda> --con-proyecto`: los cuatro gimnasios (lo no dominado primero) y, como
  fuente casi inagotable, las funciones puras del propio Mundo Mental en simulación (nunca escribe en el código).
- Si el proceso termina antes de tiempo (un fallo, un corte), espera un minuto y vuelve a lanzarlo. Si cae diez
  veces en menos de cinco minutos cada una, se detiene (algo está roto de verdad y repetirlo no ayuda).
- Pide a Windows que no suspenda el equipo mientras dura (sin cambiar ninguna configuración).
- Un registro por día en `entrenamiento/largo/AAAA-MM-DD.log`. El código nuevo que se confirme (commit) entra solo.
- Sobrevive a un apagado: guarda la hora de fin en `largo/estado.json` y escribe un latido cada minuto en
  `largo/latido.txt`. Con `--reanudar` (lo que lanza el arranque de Windows) sigue hasta la misma hora de fin y anota
  en el registro cuánto tiempo estuvo cortado. El entrenamiento de 4 días de noviembre murió a las 5,5 h por un
  apagado y no quedó ni rastro: esto lo evita.

    python entrenamiento/entrenar_dias.py --dias 4
    python entrenamiento/entrenar_dias.py --reanudar          (sigue uno cortado; si no hay ninguno, no hace nada)
    python entrenamiento/entrenar_dias.py --instalar-arranque (reanudar solo al iniciar sesión en Windows)
    (para pararlo: crear el archivo entrenamiento/.mente/PARAR_TODO, o cerrar el proceso)
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from entrenar import mantener_despierto  # noqa: E402
from mundo_mental.daemon import CandadoInstancia, CandadoOcupado  # noqa: E402

_SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # Windows: sin consola fugaz (el entrenamiento corre con pythonw)

CARPETA = AQUI / "largo"
LATIDO_S = 60
NOMBRE_ARRANQUE = "MundoMental_reanudar.cmd"


def escribir_atomico(ruta: Path, texto: str) -> None:
    """Escribe entero o nada: un apagado a mitad de escritura no deja el archivo cortado."""
    tmp = ruta.with_name(ruta.name + ".tmp")
    tmp.write_text(texto, encoding="utf-8")
    os.replace(tmp, ruta)


def leer_estado(carpeta: Path) -> Optional[dict]:
    try:
        return json.loads((carpeta / "estado.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def guardar_estado(carpeta: Path, estado: dict) -> None:
    escribir_atomico(carpeta / "estado.json", json.dumps(estado, ensure_ascii=False))


def ultimo_latido(carpeta: Path) -> Optional[float]:
    try:
        return float((carpeta / "latido.txt").read_text(encoding="utf-8").split()[0])
    except (OSError, ValueError, IndexError):
        return None


def latir(carpeta: Path, parar: threading.Event, cada_s: float = LATIDO_S) -> None:
    """Hora actual en `latido.txt` cada minuto: si el equipo se apaga, el último latido dice cuándo."""
    while True:
        ahora = time.time()
        escribir_atomico(carpeta / "latido.txt", f"{ahora:.0f} {datetime.fromtimestamp(ahora):%Y-%m-%d %H:%M:%S}\n")
        if parar.wait(cada_s):
            return


def instalar_arranque() -> Path:
    """Pone en la carpeta Inicio de Windows un .cmd que reanuda el entrenamiento al iniciar sesión.
    Sin entrenamiento pendiente, `--reanudar` sale enseguida sin hacer nada. Para quitarlo, borrar ese archivo."""
    inicio = Path(os.environ["APPDATA"]) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    ejecutable = pythonw if pythonw.is_file() else Path(sys.executable)
    destino = inicio / NOMBRE_ARRANQUE
    destino.write_text(
        f'@echo off\r\ncd /d "{AQUI.parent}"\r\nstart "" /min "{ejecutable}" -u "{Path(__file__).resolve()}" --reanudar\r\n',
        encoding="utf-8")
    return destino


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dias", type=float, default=4.0)
    parser.add_argument("--sin-proyecto", action="store_true", help="Solo los gimnasios")
    parser.add_argument("--reanudar", action="store_true", help="Sigue el entrenamiento cortado, si lo hay")
    parser.add_argument("--instalar-arranque", action="store_true", help="Reanudar solo al iniciar sesión")
    args = parser.parse_args(argv)
    if args.instalar_arranque:
        print(f"Instalado: {instalar_arranque()}")
        return 0

    carpeta = CARPETA
    carpeta.mkdir(exist_ok=True)
    parar = AQUI / ".mente" / "PARAR_TODO"

    def registrar(texto: str) -> None:
        with (carpeta / f"{datetime.now():%Y-%m-%d}.log").open("a", encoding="utf-8") as f:
            f.write(f"[{datetime.now():%H:%M:%S}] {texto}\n")

    candado = CandadoInstancia(carpeta / "supervisor.candado")
    try:
        candado.adquirir()
    except CandadoOcupado:
        if not args.reanudar:
            print("Ya hay un supervisor en marcha.")
        return 0

    try:
        estado = leer_estado(carpeta)
        if args.reanudar:
            if not estado or estado.get("terminado") or estado["fin"] <= time.time() + 120:
                return 0
            latido = ultimo_latido(carpeta)
            corte = f"último latido {datetime.fromtimestamp(latido):%Y-%m-%d %H:%M}" if latido else "sin latido"
            registrar(f"=== Reanudo tras un corte ({corte}); sigo hasta "
                      f"{datetime.fromtimestamp(estado['fin']):%Y-%m-%d %H:%M} ===")
        else:
            estado = {"fin": time.time() + args.dias * 86400, "sin_proyecto": args.sin_proyecto,
                      "inicio": time.time(), "terminado": False}
            guardar_estado(carpeta, estado)
            registrar(f"=== Supervisor: {args.dias:g} días, hasta "
                      f"{datetime.fromtimestamp(estado['fin']):%Y-%m-%d %H:%M} ===")

        mantener_despierto()
        fin_latido = threading.Event()
        threading.Thread(target=latir, args=(carpeta, fin_latido), daemon=True).start()
        try:
            motivo = supervisar(estado, parar, carpeta, registrar)
        finally:
            fin_latido.set()
        if motivo is not None:
            estado["terminado"] = True
            guardar_estado(carpeta, estado)
        return 1 if motivo == "caidas" else 0
    finally:
        candado.liberar()


def supervisar(estado: dict, parar: Path, carpeta: Path, registrar) -> Optional[str]:
    """Bucle de relanzamiento. Devuelve por qué terminó ("tiempo", "parar", "caidas")."""
    fin = estado["fin"]
    caidas_rapidas = 0
    while time.time() < fin - 120:
        if parar.exists():
            parar.unlink(missing_ok=True)
            registrar("PARAR_TODO: fin del entrenamiento largo.")
            return "parar"
        horas = (fin - time.time()) / 3600
        orden = [sys.executable, "-u", str(AQUI / "entrenar.py"), "--horas", f"{horas:.3f}"]
        if not estado.get("sin_proyecto"):
            orden.append("--con-proyecto")
        registrar(f"Lanzo el intensivo ({horas:.1f} h restantes)")
        inicio = time.time()
        with (carpeta / f"{datetime.now():%Y-%m-%d}.log").open("a", encoding="utf-8") as salida:
            codigo = subprocess.call(orden, cwd=AQUI.parent, stdout=salida, stderr=subprocess.STDOUT, creationflags=_SIN_VENTANA)
        duracion = time.time() - inicio
        registrar(f"El intensivo terminó (código {codigo}, {duracion / 60:.0f} min)")
        caidas_rapidas = caidas_rapidas + 1 if duracion < 300 else 0
        if caidas_rapidas >= 10:
            registrar("Diez caídas seguidas en menos de cinco minutos: me detengo (revisa el registro).")
            return "caidas"
        time.sleep(60)
    registrar("Tiempo cumplido.")
    return "tiempo"


if __name__ == "__main__":
    sys.exit(main())

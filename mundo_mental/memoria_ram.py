"""Modos de uso de RAM del entrenamiento: cuánta memoria gasta Mundo Mental a cambio de lo rápido que aprende.

Mundo Mental entrena sin modelo de lenguaje (decisión del 2026-12-15: nada de 3B; el modelo propio vendrá aparte).
Lo que gasta RAM es el trabajo en paralelo: cada verificación corre en un proceso propio (~60–150 MB). Más procesos a
la vez = más neuronas probadas por minuto.

- `bajo` (~0,3 GB): una verificación a la vez. Deja el PC libre.
- `medio` (~0,6 GB): dos a la vez (uno por núcleo).
- `alto` (~1,2 GB): cuatro a la vez (los cuatro hilos del i3) y pasadas de nacimiento más largas.
- `auto`: en cada pasada mira la RAM libre y elige el más alto que cabe.

El modo se guarda en `<mente>/config.json` (`modo_ram`) y el entrenamiento lo vuelve a leer en cada pasada: se puede
cambiar sin pararlo (`python -m mundo_mental ram alto`).
"""
from __future__ import annotations

import ctypes
import json
import sys
from pathlib import Path
from typing import Dict, Mapping, Tuple

MODOS = ("bajo", "medio", "alto", "auto")
POR_DEFECTO = "auto"

AJUSTES: Dict[str, dict] = {
    "bajo": {"trabajadores": 1, "nacer_maximo": 5, "nacer_minutos": 15, "ram_mb": 300},
    "medio": {"trabajadores": 2, "nacer_maximo": 10, "nacer_minutos": 25, "ram_mb": 600},
    "alto": {"trabajadores": 4, "nacer_maximo": 20, "nacer_minutos": 40, "ram_mb": 1200},
}
MARGEN_MB = 500  # lo que se deja libre para Windows y el resto de programas


def ram_libre_mb() -> int:
    """RAM física disponible en MB (sin dependencias)."""
    if sys.platform == "win32":
        class _Estado(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        estado = _Estado()
        estado.dwLength = ctypes.sizeof(_Estado)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(estado))
        return int(estado.ullAvailPhys // 2**20)
    try:
        for linea in Path("/proc/meminfo").read_text().splitlines():
            if linea.startswith("MemAvailable:"):
                return int(linea.split()[1]) // 1024
    except OSError:
        pass
    return 4096


def elegir(modo: str, libre_mb: int) -> str:
    """El modo efectivo: el pedido o, con `auto`, el más alto que cabe en la RAM libre."""
    if modo in AJUSTES:
        return modo
    for candidato in ("alto", "medio"):
        if libre_mb >= AJUSTES[candidato]["ram_mb"] + MARGEN_MB:
            return candidato
    return "bajo"


def leer_modo(mente: Path) -> str:
    try:
        modo = json.loads((mente / "config.json").read_text(encoding="utf-8")).get("modo_ram", POR_DEFECTO)
    except (OSError, ValueError):
        modo = POR_DEFECTO
    return modo if modo in MODOS else POR_DEFECTO


def guardar_modo(mente: Path, modo: str) -> None:
    if modo not in MODOS:
        raise ValueError(f"Modo de RAM desconocido: {modo!r} (usa {', '.join(MODOS)})")
    ruta = mente / "config.json"
    try:
        config = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        config = {}
    config["modo_ram"] = modo
    mente.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(config, ensure_ascii=False, indent=1), encoding="utf-8")


def sin_modelo(mente: Path, entorno: Mapping[str, str]) -> Dict[str, str]:
    """Entorno para los ejercicios sin modelo de lenguaje: el proveedor «guionado» con una respuesta vacía, así que el
    taller no recibe código de ningún modelo y todo lo que se adopta sale de las reglas (escritas y aprendidas)."""
    vacias = mente / "respuestas_vacias.json"
    if not vacias.is_file():
        mente.mkdir(parents=True, exist_ok=True)
        vacias.write_text('[""]', encoding="utf-8")
    env = dict(entorno)
    env["MUNDO_MENTAL_PROVEEDOR"] = "guionado"
    env["MUNDO_MENTAL_RESPUESTAS"] = str(vacias)
    return env


def aplicar(modo: str, mente: Path, entorno: Mapping[str, str]) -> Tuple[str, Dict[str, str], dict]:
    """(modo efectivo, entorno sin modelo para los ejercicios, ajustes) según el modo pedido y la RAM libre ahora."""
    efectivo = elegir(modo, ram_libre_mb())
    return efectivo, sin_modelo(mente, entorno), AJUSTES[efectivo]


def describir() -> str:
    return "\n".join(f"  {m:<6} ~{AJUSTES[m]['ram_mb'] / 1000:.1f} GB, {AJUSTES[m]['trabajadores']} a la vez"
                     for m in AJUSTES) + "\n  auto   elige en cada pasada según la RAM libre"

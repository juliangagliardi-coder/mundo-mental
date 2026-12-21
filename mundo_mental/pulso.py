"""Pulso: el diario de eventos en vivo de una mente (`<mente>/pulso.jsonl`).

Cada paso del ciclo evolutivo (elegir un candidato, llamar al modelo, evaluar, decidir, escribir, recordar...) deja una
línea JSON aquí. Lo lee el visor (`mundo-mental visor`) para mostrar en el cerebro 3D lo que está pasando de verdad,
mientras pasa. Es solo observabilidad: `emitir` nunca lanza y nada del ciclo depende de que funcione.

Formato de cada línea: `{"t": <epoch>, "tipo": "<evento>", "pid": <proceso>, ...datos}`.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ARCHIVO = "pulso.jsonl"
ARCHIVO_ANTERIOR = "pulso.1.jsonl"
MAX_BYTES = 2_000_000  # al superarlo, el diario rota (se conserva solo el anterior)
MAX_TEXTO = 4000  # recorte de cada cadena (código, motivos): el diario no es un almacén
_FIRMA = 48  # bytes iniciales que identifican un archivo (para detectar la rotación al leer)


def _recortar(valor: Any) -> Any:
    if isinstance(valor, str) and len(valor) > MAX_TEXTO:
        return valor[:MAX_TEXTO] + "…"
    return valor


def emitir(raiz_mente: Optional[str | Path], tipo: str, **datos: Any) -> None:
    """Añade un evento al diario de la mente. No lanza nunca (sin mente, sin disco o sin permisos: no hace nada)."""
    if raiz_mente is None:
        return
    try:
        raiz = Path(raiz_mente)
        raiz.mkdir(parents=True, exist_ok=True)
        ruta = raiz / ARCHIVO
        registro: Dict[str, Any] = {"t": round(time.time(), 3), "tipo": tipo, "pid": os.getpid()}
        registro.update({k: _recortar(v) for k, v in datos.items() if v is not None})
        linea = json.dumps(registro, ensure_ascii=False, default=str) + "\n"
        try:
            if ruta.stat().st_size > MAX_BYTES:
                os.replace(ruta, raiz / ARCHIVO_ANTERIOR)
        except OSError:
            pass  # aún no existe, o lo tiene abierto un lector: se rotará más adelante
        with open(ruta, "a", encoding="utf-8") as f:
            f.write(linea)
    except Exception:  # noqa: BLE001 - observabilidad: jamás debe romper una reforma
        return


def leer(
    raiz_mente: str | Path, cursor: Optional[Dict[str, Any]] = None, limite: int = 500, archivo: str = ARCHIVO
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Eventos nuevos desde `cursor` (None = los últimos `limite`) y el cursor para la próxima lectura.

    El cursor es `{"firma": <inicio del archivo>, "pos": <byte>}`; si el archivo rotó, se vuelve a leer desde el
    principio. Solo se devuelven líneas completas. `archivo` permite leer otro diario de la mente (la actividad).
    """
    ruta = Path(raiz_mente) / archivo
    try:
        with open(ruta, "rb") as f:
            firma = f.read(_FIRMA).decode("utf-8", errors="replace")
            pos = 0
            if cursor and cursor.get("firma") == firma:
                pos = max(0, int(cursor.get("pos", 0)))
            f.seek(0, os.SEEK_END)
            if pos > f.tell():
                pos = 0
            f.seek(pos)
            datos = f.read()
    except OSError:
        return [], {"firma": "", "pos": 0}
    fin = datos.rfind(b"\n") + 1  # una línea a medio escribir se deja para la próxima lectura
    eventos: List[Dict[str, Any]] = []
    for linea in datos[:fin].splitlines():
        try:
            evento = json.loads(linea)
        except ValueError:
            continue
        if isinstance(evento, dict):
            eventos.append(evento)
    if cursor is None or len(eventos) > limite:
        eventos = eventos[-limite:]
    return eventos, {"firma": firma, "pos": pos + fin}

"""Predicciones auxiliares del fiscal, ejecutadas en NumPy."""

from __future__ import annotations

import difflib
from functools import lru_cache
from pathlib import Path

import numpy as np

from mundo_mental.cerebro_propio import INI, SEP, Red, _bytes

CATEGORIAS = (
    "vacia", "un_elemento", "negativo", "cero", "mayusculas", "espacios", "repetidos",
    "no_hasheable", "unicode", "grande", "solapado", "frontera_numerica", "otro",
)
L_ORIGINAL, L_DIFF = 384, 256
PESOS = Path(__file__).resolve().parent.parent / "modelos" / "fiscal" / "fiscal.npz"


def tramos(original: str, candidata: str) -> tuple[str, str]:
    """Reserva espacio para ambos tramos y corta por bytes UTF-8."""
    cambio = "\n".join(difflib.unified_diff(
        original.split("\n"), candidata.split("\n"),
        fromfile="original", tofile="candidata", lineterm="", n=0,
    ))
    diff_bytes = cambio.encode("utf-8")
    if len(diff_bytes) > L_DIFF:
        # Guarda los dos extremos para que una eliminación larga no tape toda la adición.
        marca = b"\n...\n"
        mitad = (L_DIFF - len(marca)) // 2
        inicio = diff_bytes[:mitad].decode("utf-8", "ignore")
        final = diff_bytes[-(L_DIFF - len(marca) - mitad):].decode("utf-8", "ignore")
        cambio = inicio + marca.decode("ascii") + final
    return original.encode("utf-8")[:L_ORIGINAL].decode("utf-8", "ignore"), cambio


@lru_cache(maxsize=1)
def _cargar(ruta: Path, firma: tuple[int, int]) -> Red:
    """La firma invalida la caché al instalar otros pesos."""
    red = Red(ruta)
    if red.largos != (L_ORIGINAL, L_DIFF, 0) or tuple(red.w["_categorias"]) != CATEGORIAS:
        raise ValueError("Formato de pesos del fiscal incompatible")
    return red


def predecir(original: str, candidata: str) -> tuple[float | None, dict[str, float]]:
    """Devuelve probabilidades auxiliares, o (None, {}) si el fiscal no está disponible."""
    try:
        info = PESOS.stat()
        red = _cargar(PESOS, (info.st_mtime_ns, info.st_size))
        codigo, cambio = tramos(original, candidata)
        x = np.array([[INI, *_bytes(codigo, L_ORIGINAL), SEP, *_bytes(cambio, L_DIFF)]])
        h = red.representar(x)
        w = red.w
        divergencia = h @ w["divergencia.weight"].T + w["divergencia.bias"]
        categorias = h @ w["categorias.weight"].T + w["categorias.bias"]
        logits = np.concatenate((divergencia[0], categorias[0]))
        if logits.shape != (1 + len(CATEGORIAS),) or not np.isfinite(logits).all():
            return None, {}
        p, *ps = (1 / (1 + np.exp(-np.clip(logits, -80, 80)))).tolist()
        return p, dict(zip(CATEGORIAS, ps))
    except Exception:
        return None, {}

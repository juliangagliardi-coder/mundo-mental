"""Invalidaciones demostradas que preservan los registros históricos originales."""
import hashlib
import json
from pathlib import Path

REFUTADAS = Path(__file__).with_name("adopciones_refutadas.json")


def refutadas():
    return json.loads(REFUTADAS.read_text(encoding="utf-8")) if REFUTADAS.is_file() else []


def huella_par(nombre, lento, rapido):
    return hashlib.sha256(json.dumps([nombre, lento, rapido]).encode()).hexdigest()


def registro_vigente(ruta):
    """Mantiene las filas y trata como rechazos las adopciones refutadas por una entrada ejecutada."""
    if not ruta.is_file():
        return []
    descartadas = {(r["funcion"], r["expresion"]) for r in refutadas() if "expresion" in r}
    filas = []
    for fila in map(json.loads, ruta.read_text(encoding="utf-8").splitlines()):
        if (fila["funcion"], fila["expresion"]) in descartadas:
            fila["adoptable"] = False
        filas.append(fila)
    return filas

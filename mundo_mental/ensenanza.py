"""Ensenar a Tierra con reglas en prosa (por ejemplo, las de ajedrez).

El modelo local solo propone un BORRADOR (enunciado, funcion y pruebas con assert).
Nada se guarda hasta que el usuario lo revisa y lo aprueba; al guardar, la tarea entra
al mismo banco y pasa por las mismas pruebas visibles y ocultas que las demas.
"""

from __future__ import annotations

import json
import re
import unicodedata
from typing import Any

CAMPOS = ("id", "enunciado", "funcion", "visibles", "ocultas", "referencia")
_OBLIGATORIOS = ("id", "enunciado", "funcion", "visibles", "ocultas")
_ID = re.compile(r"^[a-z][a-z0-9_]{2,40}$")

INSTRUCCION = (
    "Convierte estas reglas en UNA tarea de programacion en Python. Responde SOLO con un objeto JSON "
    "con las claves: enunciado (que debe hacer la funcion), funcion (firma, por ejemplo mover(tablero, jugada)), "
    "visibles (2 o 3 lineas assert de ejemplo), ocultas (4 o mas lineas assert que cubran casos limite) "
    "y referencia (una solucion completa en Python). Cada linea de prueba debe empezar con assert.\n"
    "Nombre de la tarea: @NOMBRE@\nReglas:\n@REGLAS@"
)


def normalizar_id(nombre: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "_", sin_tildes.lower()).strip("_")


def _extraer(texto: str) -> dict[str, Any] | None:
    ini, fin = texto.find("{"), texto.rfind("}")
    if ini < 0 or fin <= ini:
        return None
    try:
        datos = json.loads(texto[ini:fin + 1])
    except ValueError:
        return None
    return datos if isinstance(datos, dict) else None


def proponer_borrador(razonador: Any, nombre: str, reglas: str) -> dict[str, Any]:
    id_ = normalizar_id(nombre)
    if not reglas.strip() or not id_:
        return {"ok": False, "motivo": "Falta el nombre o las reglas."}
    if not _ID.match(id_):
        return {"ok": False, "motivo": "El nombre debe tener entre 3 y 41 letras o numeros."}
    texto = str(razonador.responder(INSTRUCCION.replace("@NOMBRE@", id_).replace("@REGLAS@", reglas.strip())) or "")
    if not texto.strip():
        motivo = getattr(razonador, "ultimo_error", "") or "no hay un modelo configurado"
        return {"ok": False, "motivo": f"El modelo no respondio ({motivo})."}
    datos = _extraer(texto)
    if datos is None:
        return {"ok": False, "motivo": "El modelo no devolvio un borrador legible. Intenta de nuevo o reescribe las reglas."}
    borrador = {c: str(datos.get(c, "")).strip() for c in CAMPOS}
    borrador["id"] = id_
    faltan = [c for c in _OBLIGATORIOS if not borrador[c]]
    if faltan:
        return {"ok": False, "motivo": "El borrador no trae: " + ", ".join(faltan) + "."}
    return {"ok": True, "borrador": borrador,
            "aviso": "Es un borrador del modelo local: revisalo y corrigelo antes de guardarlo."}


def guardar_borrador(tareas: Any, borrador: dict[str, Any], ids_existentes: tuple[str, ...] = ()) -> dict[str, Any]:
    """`tareas` es un TareasUsuario. Valida (incluida la referencia contra sus pruebas) y guarda."""
    datos = {c: str(borrador.get(c, "")) for c in CAMPOS}
    return tareas.agregar(**datos, ids_existentes=ids_existentes)

"""Rutas del visor para conversar y ensenar. Funcion pura: no abre sockets ni toca el servidor.

El servidor del visor la llama así (para GET y POST):
    estado, cuerpo = manejar(metodo, ruta, bytes_del_cuerpo, buzon, tareas, razonador)

El visor solo escribe en .mente/buzon/entrada y en .mente/tareas_usuario.json; nunca ejecuta nada.
"""

from __future__ import annotations

import json
from typing import Any

from .ensenanza import guardar_borrador, proponer_borrador

LIMITE_CUERPO = 20000


def manejar(metodo: str, ruta: str, cuerpo: bytes, buzon: Any, tareas: Any, razonador: Any,
            ids_existentes: tuple[str, ...] = ()) -> tuple[int, dict[str, Any]]:
    ruta = "/" + ruta.split("?")[0].lstrip("/")
    if len(cuerpo) > LIMITE_CUERPO:
        return 413, {"ok": False, "motivo": "El mensaje es demasiado grande."}
    try:
        datos = json.loads(cuerpo.decode("utf-8")) if cuerpo else {}
    except (ValueError, UnicodeDecodeError):
        return 400, {"ok": False, "motivo": "El cuerpo no es JSON valido."}
    if not isinstance(datos, dict):
        return 400, {"ok": False, "motivo": "El cuerpo debe ser un objeto JSON."}
    if metodo == "GET" and ruta == "/api/conversacion":
        return 200, {"mensajes": buzon.conversacion()}
    if metodo == "POST" and ruta == "/api/buzon":
        try:
            return 200, {"ok": True, "id": buzon.enviar(str(datos.get("texto", "")))}
        except ValueError as error:
            return 400, {"ok": False, "motivo": str(error)}
    if metodo == "POST" and ruta == "/api/ensenar/proponer":
        r = proponer_borrador(razonador, str(datos.get("nombre", "")), str(datos.get("reglas", "")))
        return (200 if r["ok"] else 422), r
    if metodo == "POST" and ruta == "/api/ensenar/guardar":
        r = guardar_borrador(tareas, datos, ids_existentes)
        return (200 if r["ok"] else 422), r
    return 404, {"ok": False, "motivo": "Ruta desconocida."}

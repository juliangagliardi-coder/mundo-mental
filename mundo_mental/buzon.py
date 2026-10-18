"""Buzon: el usuario deja mensajes como archivos y Tierra los lee en su siguiente latido.

El visor solo escribe en entrada/ y lee salida/; nunca ejecuta nada.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

LIMITE_TEXTO = 2000


class Buzon:
    def __init__(self, raiz: str | Path = ".mente"):
        self.entrada = Path(raiz) / "buzon" / "entrada"
        self.salida = Path(raiz) / "buzon" / "salida"

    def _asegurar(self) -> None:
        self.entrada.mkdir(parents=True, exist_ok=True)
        self.salida.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _escribir(ruta: Path, datos: dict[str, Any]) -> None:
        tmp = ruta.with_suffix(".tmp")
        tmp.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        tmp.replace(ruta)

    @staticmethod
    def _leer(ruta: Path) -> dict[str, Any] | None:
        try:
            datos = json.loads(ruta.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        return datos if isinstance(datos, dict) and isinstance(datos.get("texto"), str) else None

    def enviar(self, texto: str) -> str:
        texto = texto.strip()
        if not texto:
            raise ValueError("El mensaje esta vacio")
        if len(texto) > LIMITE_TEXTO:
            raise ValueError(f"El mensaje supera {LIMITE_TEXTO} caracteres")
        self._asegurar()
        id_ = str(time.time_ns())
        self._escribir(self.entrada / f"{id_}.json", {"id": id_, "texto": texto, "hora": time.time()})
        return id_

    def pendientes(self) -> list[dict[str, Any]]:
        if not self.entrada.exists():
            return []
        mensajes = []
        for ruta in sorted(self.entrada.glob("*.json")):
            datos = self._leer(ruta)
            if datos is not None:
                datos["id"] = ruta.stem
                mensajes.append(datos)
        return mensajes

    def responder(self, id_: str, texto: str) -> None:
        self._asegurar()
        original = self._leer(self.entrada / f"{id_}.json") or {}
        self._escribir(self.salida / f"{id_}.json",
                       {"id": id_, "pregunta": original.get("texto", ""), "texto": texto[:LIMITE_TEXTO],
                        "hora": time.time()})
        try:
            (self.entrada / f"{id_}.json").unlink()
        except OSError:
            pass

    def conversacion(self, ultimas: int = 50) -> list[dict[str, Any]]:
        """Mensajes del usuario (pendientes o respondidos) en orden de llegada, con la respuesta si existe."""
        items: dict[str, dict[str, Any]] = {}
        for m in self.pendientes():
            items[m["id"]] = {"id": m["id"], "usuario": m["texto"], "tierra": None}
        if self.salida.exists():
            for ruta in self.salida.glob("*.json"):
                datos = self._leer(ruta)
                if datos is not None:
                    items[ruta.stem] = {"id": ruta.stem, "usuario": datos.get("pregunta", ""),
                                        "tierra": datos["texto"]}
        return [items[k] for k in sorted(items)][-ultimas:]

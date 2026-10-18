"""Tareas escritas por el usuario: se guardan en un JSON y entran al mismo banco, con las mismas pruebas.

No modifica BancoTareas. Para usarlas:

    usuario = TareasUsuario(".mente/tareas_usuario.json")
    banco = BancoTareas(TAREAS_BASE + TAREAS_EXTRA + TAREAS_DIFICILES + TAREAS_LOTE2 + usuario.tareas())
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .banco_tareas import Tarea
from .verificador import Verificador

_ID = re.compile(r"^[a-z][a-z0-9_]{2,40}$")
_CAMPOS = ("id", "enunciado", "funcion", "visibles", "ocultas")


class TareasUsuario:
    def __init__(self, ruta: str | Path, verificador: Verificador | None = None):
        self._ruta = Path(ruta)
        self._verificador = verificador or Verificador()

    def _leer(self) -> list[dict[str, str]]:
        if not self._ruta.exists():
            return []
        try:
            datos = json.loads(self._ruta.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []
        if not isinstance(datos, list):
            return []
        return [d for d in datos
                if isinstance(d, dict) and all(isinstance(d.get(c), str) and d[c].strip() for c in _CAMPOS)]

    def _guardar(self, lista: list[dict[str, str]]) -> None:
        self._ruta.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._ruta.with_suffix(".tmp")
        tmp.write_text(json.dumps(lista, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self._ruta)

    def listar(self) -> list[dict[str, str]]:
        return self._leer()

    def tareas(self) -> tuple[Tarea, ...]:
        return tuple(
            Tarea(d["id"], d["enunciado"], d["funcion"], d["visibles"], d["ocultas"], d.get("referencia", ""))
            for d in self._leer()
        )

    def agregar(self, id: str, enunciado: str, funcion: str, visibles: str, ocultas: str,
                referencia: str = "", ids_existentes: tuple[str, ...] = ()) -> dict[str, Any]:
        """Valida y guarda una tarea. Si trae referencia, debe pasar sus propias pruebas."""
        id = id.strip()
        if not _ID.match(id):
            return {"ok": False, "motivo": "El id debe ir en minusculas, con letras, numeros o _ (3 a 41 caracteres)."}
        actuales = self._leer()
        if id in ids_existentes or any(d["id"] == id for d in actuales):
            return {"ok": False, "motivo": f"Ya existe una tarea con el id {id}."}
        for nombre, valor in (("enunciado", enunciado), ("funcion", funcion),
                              ("visibles", visibles), ("ocultas", ocultas)):
            if not valor.strip():
                return {"ok": False, "motivo": f"Falta el campo {nombre}."}
        if "assert" not in visibles or "assert" not in ocultas:
            return {"ok": False, "motivo": "Las pruebas deben usar assert."}
        if referencia.strip():
            for etiqueta, pruebas in (("visibles", visibles), ("ocultas", ocultas)):
                if not self._verificador.verificar(referencia, pruebas).ok:
                    return {"ok": False, "motivo": f"La solucion de referencia no pasa las pruebas {etiqueta}."}
        actuales.append({"id": id, "enunciado": enunciado.strip(), "funcion": funcion.strip(),
                         "visibles": visibles, "ocultas": ocultas, "referencia": referencia})
        self._guardar(actuales)
        return {"ok": True, "motivo": "Tarea guardada. Tierra la intentara en su proximo ciclo."}

    def eliminar(self, id: str) -> bool:
        actuales = self._leer()
        quedan = [d for d in actuales if d["id"] != id]
        if len(quedan) == len(actuales):
            return False
        self._guardar(quedan)
        return True

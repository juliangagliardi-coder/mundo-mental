"""Laboratorio de Tierra: tareas elegibles en caliente y memoria de lecciones.

No modifica ningun modulo existente. Todo se guarda bajo <raiz>/control y <raiz>/lecciones.jsonl.

Uso previsto (cuando se conecte):
    control = ControlTareas(".mente")
    # en TierraViva.un_latido: self.ciclo.ejecutar(conceptos, control.elegir(self.tareas), presupuesto)
    lecciones = Lecciones(".mente")
    # en RolProgramadora._prompt: anadir lecciones.bloque_prompt(tarea.id) a las partes del prompt
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

LIMITE_LECCION = 300


def _leer(ruta: Path, defecto: Any) -> Any:
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return defecto


def _guardar(ruta: Path, datos: Any) -> None:
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(ruta)


class ControlTareas:
    """Lista de tareas que el usuario elige desde el visor; el ciclo la consulta en cada vuelta."""

    def __init__(self, raiz: str | Path = ".mente"):
        self.ruta = Path(raiz) / "control" / "tareas_activas.json"

    def estado(self) -> dict[str, Any]:
        d = _leer(self.ruta, {})
        d = d if isinstance(d, dict) else {}
        activas = [x for x in d.get("activas", []) if isinstance(x, str)]
        return {"activas": activas, "pausado": bool(d.get("pausado")), "solo_estas": bool(d.get("solo_estas", True))}

    def fijar(self, activas: list[str], solo_estas: bool = True, pausado: bool = False) -> dict[str, Any]:
        estado = {"activas": [str(a) for a in activas][:200], "pausado": bool(pausado), "solo_estas": bool(solo_estas)}
        _guardar(self.ruta, estado)
        return estado

    def elegir(self, por_defecto: list[str] | tuple[str, ...]) -> list[str]:
        estado = self.estado()
        if estado["pausado"]:
            return []
        if not estado["activas"]:
            return list(por_defecto)
        if estado["solo_estas"]:
            return list(estado["activas"])
        return estado["activas"] + [t for t in por_defecto if t not in estado["activas"]]


class Lecciones:
    """Memoria de errores: una frase corta por experimento, reutilizable en los prompts siguientes."""

    def __init__(self, raiz: str | Path = ".mente"):
        self.ruta = Path(raiz) / "lecciones.jsonl"

    def anadir(self, area: str, texto: str, origen: str = "tierra") -> bool:
        texto = " ".join(str(texto).split())[:LIMITE_LECCION]
        if not texto:
            return False
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        with self.ruta.open("a", encoding="utf-8") as archivo:
            archivo.write(json.dumps({"momento": time.time(), "area": area, "texto": texto, "origen": origen},
                                     ensure_ascii=False) + "\n")
        return True

    def todas(self) -> list[dict[str, Any]]:
        try:
            lineas = self.ruta.read_text(encoding="utf-8").splitlines()
        except OSError:
            return []
        salida = []
        for linea in lineas:
            try:
                dato = json.loads(linea)
            except ValueError:
                continue
            if isinstance(dato, dict) and isinstance(dato.get("texto"), str):
                salida.append(dato)
        return salida

    def recientes(self, area: str, n: int = 5) -> list[str]:
        return [x["texto"] for x in self.todas() if x.get("area") == area][-n:]

    def bloque_prompt(self, area: str, n: int = 5) -> str:
        recientes = self.recientes(area, n)
        return ("Lecciones de errores anteriores:\n- " + "\n- ".join(recientes)) if recientes else ""

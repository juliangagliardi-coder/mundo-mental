"""Rutas de estudio: cada seccion entera se hace por niveles (1 a 5), o la IA elige que aprender.

Programacion usa el curriculo propio; las demas categorias reparten su catalogo en 5 tramos por orden.
El progreso se guarda en <raiz>/control/progreso.json. No modifica ningun modulo existente.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .curriculo_programacion import CURRICULO, METODO
from .entrenamientos import NIVELES, catalogo, construir_enunciado

NUM_NIVELES = 5


def rutas() -> dict[str, dict[int, list[str]]]:
    """categoria -> nivel -> ids ordenados."""
    salida: dict[str, dict[int, list[str]]] = {
        "programacion": {n: [f"programacion.nivel{n}.{t}" for t in datos[1].split()] for n, datos in CURRICULO.items()}}
    por_categoria: dict[str, list[str]] = {}
    for e in catalogo():
        if e["categoria"] != "programacion":
            por_categoria.setdefault(e["categoria"], []).append(e["id"])
    for categoria, ids in por_categoria.items():
        tramo = max(1, -(-len(ids) // NUM_NIVELES))
        salida[categoria] = {n + 1: ids[n * tramo:(n + 1) * tramo] for n in range(NUM_NIVELES)
                             if ids[n * tramo:(n + 1) * tramo]}
    return salida


def enunciado(id_: str, nivel: int = 0) -> str:
    partes = id_.split(".")
    if partes[0] == "programacion" and len(partes) == 3 and partes[1].startswith("nivel"):
        n = int(partes[1][5:])
        titulo = CURRICULO[n][0]
        tema = partes[2].replace("_", " ")
        return f"Programacion, nivel {n} ({titulo}): aprende {tema} en Python. {METODO}"
    return construir_enunciado(id_, nivel or 2)


class RutaEstudio:
    def __init__(self, raiz: str | Path = ".mente"):
        self.ruta = Path(raiz) / "control" / "progreso.json"
        self._rutas = rutas()

    def _leer(self) -> dict[str, Any]:
        try:
            d = json.loads(self.ruta.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            d = {}
        d = d if isinstance(d, dict) else {}
        return {"activas": [c for c in d.get("activas", []) if isinstance(c, str)],
                "hechos": {k: v for k, v in d.get("hechos", {}).items() if isinstance(k, str) and isinstance(v, bool)}}

    def _guardar(self, d: dict[str, Any]) -> None:
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.ruta.with_suffix(".tmp")
        tmp.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.ruta)

    def activar(self, categoria: str, activa: bool = True) -> list[str]:
        if categoria not in self._rutas:
            raise KeyError(f"No existe la seccion {categoria}")
        d = self._leer()
        d["activas"] = [c for c in d["activas"] if c != categoria] + ([categoria] if activa else [])
        self._guardar(d)
        return d["activas"]

    def marcar(self, id_: str, ok: bool) -> None:
        d = self._leer()
        d["hechos"][id_] = bool(ok)
        self._guardar(d)

    def avance(self, categoria: str) -> dict[str, Any]:
        hechos = self._leer()["hechos"]
        niveles = self._rutas[categoria]
        total = sum(len(v) for v in niveles.values())
        logrados = sum(1 for v in niveles.values() for i in v if hechos.get(i))
        nivel = next((n for n in sorted(niveles) if not all(hechos.get(i) for i in niveles[n])), max(niveles))
        return {"categoria": categoria, "nivel_actual": nivel, "nombre_nivel": NIVELES.get(nivel, ""),
                "logrados": logrados, "total": total, "fraccion": logrados / total if total else 0.0}

    def siguiente(self, categoria: str) -> str | None:
        """Primero reintenta lo que fallo en el nivel actual; si no, lo primero sin hacer."""
        hechos = self._leer()["hechos"]
        ids = self._rutas[categoria][self.avance(categoria)["nivel_actual"]]
        return next((i for i in ids if hechos.get(i) is False), None) or next((i for i in ids if i not in hechos), None)

    def elegir_ia(self) -> str | None:
        """Si hay secciones activadas, avanza la menos completa; si no, la IA elige entre todas."""
        d = self._leer()
        candidatas = [c for c in d["activas"] if c in self._rutas] or list(self._rutas)
        pendientes = [(self.avance(c)["fraccion"], c) for c in candidatas if self.siguiente(c)]
        return self.siguiente(min(pendientes)[1]) if pendientes else None

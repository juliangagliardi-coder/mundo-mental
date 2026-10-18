"""Catalogo de entrenamientos de Tierra: listar, buscar y construir el enunciado de una practica.

Los datos viven en entrenamientos_datos.py. Cada entrada tiene id estable "categoria.subcategoria.tema".
No modifica ningun modulo existente.
"""

from __future__ import annotations

import unicodedata
from typing import Any

from .entrenamientos_datos import SECCIONES

NIVELES = {1: "muy facil", 2: "facil", 3: "intermedio", 4: "dificil", 5: "muy dificil"}
PARAMETROS = {"nivel": {"tipo": "numero", "min": 1, "max": 5, "defecto": 2},
              "intentos": {"tipo": "numero", "min": 1, "max": 8, "defecto": 3}}


def _plano(texto: str) -> str:
    base = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in base if unicodedata.category(c) != "Mn")


def catalogo() -> list[dict[str, Any]]:
    entradas: list[dict[str, Any]] = []
    vistos: set[str] = set()
    for categoria, sub, temas, verificable, plantilla in SECCIONES:
        for tema in temas.split():
            id_ = f"{categoria}.{sub}.{tema}"
            if id_ in vistos:
                continue
            vistos.add(id_)
            entradas.append({"id": id_, "categoria": categoria, "subcategoria": sub, "tema": tema,
                             "nombre": tema.replace("_", " "), "verificable": verificable,
                             "plantilla": plantilla, "parametros": PARAMETROS})
    return entradas


def categorias() -> dict[str, dict[str, int]]:
    salida: dict[str, dict[str, int]] = {}
    for e in catalogo():
        sub = salida.setdefault(e["categoria"], {})
        sub[e["subcategoria"]] = sub.get(e["subcategoria"], 0) + 1
    return salida


def por_id(id_: str) -> dict[str, Any] | None:
    return next((e for e in catalogo() if e["id"] == id_), None)


def buscar(texto: str = "", categoria: str = "", solo_verificables: bool = False) -> list[dict[str, Any]]:
    palabras = _plano(texto).split()
    resultado = []
    for e in catalogo():
        if categoria and e["categoria"] != categoria:
            continue
        if solo_verificables and not e["verificable"]:
            continue
        pajar = _plano(f"{e['categoria']} {e['subcategoria']} {e['nombre']}")
        if all(p in pajar for p in palabras):
            resultado.append(e)
    return resultado


def construir_enunciado(id_: str, nivel: int = 2, extra: str = "") -> str:
    entrada = por_id(id_)
    if entrada is None:
        raise KeyError(f"No existe el entrenamiento {id_}")
    nivel = max(1, min(5, int(nivel)))
    texto = entrada["plantilla"].format(tema=entrada["nombre"], nivel=f"{nivel} ({NIVELES[nivel]})")
    return f"{texto} {extra.strip()}".strip()

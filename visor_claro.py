"""Datos legibles para el visor: convierte lo que calcula construir_datos() en texto y tablas claras.

Funciones puras, sin leer ni escribir archivos. Reciben el diccionario que devuelve
visor_mundo_mental.construir_datos() y devuelven estructuras listas para la pagina.
"""

from __future__ import annotations

from typing import Any


def titular(datos: dict[str, Any]) -> str:
    """Una frase que resume el estado, en lugar de una lista de numeros sueltos."""
    if not datos.get("hay_mente"):
        return "Todavia no hay una mente que mostrar."
    d = datos["derivado"]
    aprendidas, vistas, pendientes = d["adoptadas_n"], d["vistas_n"], d["pendientes"]
    if aprendidas is None:
        return f"Tierra ha visto {vistas} tareas, pero no hay registro de cuales aprendio."
    texto = f"Tierra ha aprendido {aprendidas} de {vistas} tareas"
    texto += f"; {len(pendientes)} siguen sin resolverse." if pendientes else "; no queda ninguna pendiente."
    atasco = d.get("atasco")
    if atasco:
        texto += f" Lleva {atasco['ciclos']} ciclos seguidos atascada en: {', '.join(atasco['tareas'])}."
    return texto


def serie_legible(datos: dict[str, Any]) -> list[dict[str, int]]:
    """Una fila por ciclo: tareas aprendidas hasta ahi y cuantas se sumaron en ese ciclo."""
    anterior, filas = 0, []
    for numero, total in enumerate(datos["derivado"]["serie_adoptadas"], start=1):
        filas.append({"ciclo": numero, "aprendidas": total, "nuevas": total - anterior})
        anterior = total
    return filas


def estado_tareas(datos: dict[str, Any]) -> list[dict[str, str]]:
    """Cada tarea con una etiqueta en palabras: Aprendida, Sin resolver o Sin dato."""
    filas = []
    for t in datos["derivado"]["tareas"]:
        if t["estado"] == "adoptada":
            texto = "Aprendida"
        elif t["estado"] == "pendiente":
            texto = f"Sin resolver (intentos: {t['ciclos_intentada']})"
        else:
            texto = "Sin dato"
        filas.append({"id": t["id"], "estado": texto})
    return filas


def tarjetas_experimentos(datos: dict[str, Any]) -> list[dict[str, Any]]:
    """Una tarjeta por componente (Tierra, Curiosidad, Evidencia...) con su evidencia en palabras."""
    tarjetas = []
    for nombre, info in datos["derivado"]["nodos"].items():
        tarjetas.append({
            "nombre": nombre,
            "estado": "Con actividad" if info["datos"] else "Sin datos todavia",
            "detalle": list(info["detalle"]),
        })
    tarjetas.sort(key=lambda t: t["estado"] != "Con actividad")
    return tarjetas

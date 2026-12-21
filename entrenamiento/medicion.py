"""Confirmación independiente de mejoras de rendimiento en código real."""

from typing import Callable

from mundo_mental.adopcion import veredicto_estable
from mundo_mental.evaluador import InformeEvaluacion


def confirmar_mejora(evaluar: Callable[[], InformeEvaluacion]) -> float | None:
    """Ahorro medio entre procesos si el veredicto estable (`adopcion.veredicto_estable`) es adoptar; None si no.

    Antes eran tres medidas y la mediana, con dos victorias bastando: una mejora cercana a un umbral salía adoptada o
    rechazada según la corrida. Ahora se repite en procesos nuevos mientras el intervalo del 95 % aún contenga un
    umbral del criterio (el criterio es el mismo)."""
    decision = veredicto_estable(evaluar)
    return decision.mejora if decision.adoptar else None


def confirmar_con_despacho(fuente, original, candidata, nombre, archivo, casos, evaluar, *, biblioteca=False):
    """Confirma una candidata o, si es equivalente pero pierde, prueba un umbral medido.

    `evaluar` recibe el código de la función y ejecuta el mismo juez para ambas alternativas.
    """
    from entrenamiento.despacho import confirma_reales, proponer

    informes = []

    def medir():
        informe = evaluar(candidata)
        informes.append(informe)
        return informe

    mejora = confirmar_mejora(medir)
    if mejora is not None:
        return mejora, candidata, None
    if not informes or not all(i.equivalente for i in informes):
        return None, candidata, None
    despacho = proponer(fuente, original, candidata, nombre, archivo, casos, biblioteca=biblioteca)
    if despacho is None:
        return None, candidata, None
    codigo, curva = despacho
    mejora = confirmar_mejora(lambda: evaluar(codigo))
    if mejora is not None and biblioteca and not confirma_reales(fuente, original, codigo, nombre, archivo, casos):
        mejora = None
    return mejora, codigo, curva

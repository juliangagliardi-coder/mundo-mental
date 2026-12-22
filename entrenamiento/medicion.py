"""Confirmación independiente de mejoras de rendimiento en código real."""

from statistics import median
from typing import Callable

from mundo_mental.adopcion import decidir, veredicto_estable
from mundo_mental.evaluador import InformeEvaluacion


def confirmar_mejora(evaluar: Callable[[], InformeEvaluacion]) -> float | None:
    """Exige la mayoría de tres contrastes bootstrap y el veredicto estable."""
    informes = []
    votos = 0
    for _ in range(3):
        informe = evaluar()
        if not informe.equivalente:
            return None
        informes.append(informe)
        votos += decidir(informe).adoptar
        if votos + 3 - len(informes) < 2:
            return None

    pendientes = iter(informes)

    def medir():
        informe = next(pendientes, None)
        return informe if informe is not None else evaluar()

    decision = veredicto_estable(medir)
    return median(i.mejora for i in informes) if decision.adoptar else None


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

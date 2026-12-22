"""Criterio de adopción: un candidato solo se escribe si es equivalente Y mejora de forma medible.

Mejora medible = la mediana del candidato es al menos `mejora_minima` más rápida y el intervalo bootstrap
emparejado confirma que el ahorro llega a ese mínimo (límite inferior al 95 %, no solo mayor que cero: así un ahorro
de justo el 10 % medido con ruido no se adopta unas veces sí y otras no); o bien reduce la complejidad (ciclomática + cognitiva) sin ser más de
`tolerancia_lentitud` más lento.
La suite de tests del proyecto se comprueba después, al aplicar la cirugía (ver `Corazon`).
"""
from __future__ import annotations

import ast
import math
import random
from statistics import median
from dataclasses import dataclass
from typing import Callable, Optional

from mundo_mental.cirujano_ast import CirujanoAST
from mundo_mental.escaner_ast import CalculadorComplejidadCognitiva, VisitadorMetricasDetalladas
from mundo_mental.evaluador import (InformeEvaluacion, TOLERANCIA_TIPICA, TOLERANCIA_TIPICA_SI_GRAN_GANANCIA)


@dataclass(frozen=True)
class Complejidad:
    ciclomatica: int
    cognitiva: int

    @property
    def total(self) -> int:
        return self.ciclomatica + self.cognitiva


def medir_complejidad(codigo: str, nombre_funcion: str) -> Optional[Complejidad]:
    """Complejidad de una función dentro de `codigo` (módulo o función suelta). None si no se encuentra."""
    try:
        nodo = CirujanoAST._buscar_funcion(ast.parse(codigo), nombre_funcion)
    except SyntaxError:
        return None
    if nodo is None:
        return None
    visitador = VisitadorMetricasDetalladas()
    visitador.visit(nodo)
    return Complejidad(visitador.complejidad_ciclomatica, CalculadorComplejidadCognitiva.evaluar(nodo))


@dataclass(frozen=True)
class CriterioAdopcion:
    mejora_minima: float = 0.10          # el candidato debe ahorrar al menos un 10 % de tiempo (mediana)
    fraccion_victorias: float = 5 / 7    # suelo de consistencia conservado al añadir el contraste estadístico
    tolerancia_lentitud: float = 0.02    # si solo reduce complejidad, puede ser hasta un 2 % más lento

    def victorias_necesarias(self, rondas: int) -> int:
        return max(1, math.ceil(rondas * self.fraccion_victorias - 1e-9))


@dataclass(frozen=True)
class DecisionAdopcion:
    adoptar: bool
    motivo: str
    mejora: float = 0.0
    victorias: int = 0
    rondas: int = 0
    reduce_complejidad: bool = False
    ahorro_inferior: Optional[float] = None


def limite_inferior_bootstrap(informe: InformeEvaluacion, remuestras: int = 2048) -> Optional[float]:
    """Límite inferior unilateral al 95 % de la mediana del ahorro relativo por ronda.

    Se remuestrean pares, nunca tiempos independientemente: cada par comparte el ruido de su ronda.
    La semilla fija hace reproducible la decisión sobre una misma serie de tiempos.
    """
    originales, candidatas = informe.tiempos_original, informe.tiempos_candidato
    if len(originales) != len(candidatas) or len(originales) < 3 or remuestras < 20:
        return None
    if any(not math.isfinite(t) or t <= 0 for t in [*originales, *candidatas]):
        return None
    ahorros = [1 - c / o for o, c in zip(originales, candidatas)]
    rng = random.Random(2026)
    n = len(ahorros)
    muestras = sorted(median(rng.choices(ahorros, k=n)) for _ in range(remuestras))
    return muestras[int(0.05 * remuestras)]


def decidir(
    informe: InformeEvaluacion,
    criterio: CriterioAdopcion = CriterioAdopcion(),
    complejidad_original: Optional[Complejidad] = None,
    complejidad_candidato: Optional[Complejidad] = None,
) -> DecisionAdopcion:
    if not informe.equivalente:
        return DecisionAdopcion(False, f"No es equivalente: {informe.resumen()}")

    rondas = len(informe.tiempos_original)
    mejora, victorias = informe.mejora, informe.victorias
    reduce = (
        complejidad_original is not None
        and complejidad_candidato is not None
        and complejidad_candidato.total < complejidad_original.total
    )
    inferior = limite_inferior_bootstrap(informe) if mejora >= criterio.mejora_minima else None
    comun = dict(mejora=mejora, victorias=victorias, rondas=rondas, reduce_complejidad=reduce,
                 ahorro_inferior=inferior)

    if (rondas and mejora >= criterio.mejora_minima and victorias >= criterio.victorias_necesarias(rondas)
            and inferior is not None and inferior > 0 and inferior >= criterio.mejora_minima):
        return DecisionAdopcion(True, f"Más rápido: {mejora:+.1%} de mediana, límite inferior bootstrap {inferior:+.1%} "
                                f"(gana {victorias}/{rondas} rondas).", **comun)
    if reduce and mejora >= -criterio.tolerancia_lentitud:
        return DecisionAdopcion(
            True,
            f"Menos complejo ({complejidad_original.total} → {complejidad_candidato.total}) "  # type: ignore[union-attr]
            f"sin perder rendimiento ({mejora:+.1%}).",
            **comun,
        )
    if mejora < 0:
        motivo = f"Es más lento que el original ({mejora:+.1%} de mediana)."
    elif mejora < criterio.mejora_minima:
        motivo = f"La mejora ({mejora:+.1%}) no llega al mínimo exigido ({criterio.mejora_minima:.0%})."
    else:
        motivo = f"La mejora no es consistente: gana {victorias}/{rondas} rondas; " \
                 f"límite inferior bootstrap {inferior:+.1%}." if inferior is not None else \
                 f"La mejora no es consistente: gana {victorias}/{rondas} rondas sin suficientes pares válidos."
    return DecisionAdopcion(False, motivo, **comun)


# ---------------------------------------------------------------------------------------------
# Veredicto estable (fila 4 de OBJETIVOS_V1.md): la misma función, el mismo veredicto en cada corrida
# ---------------------------------------------------------------------------------------------
# Medido el 21-dic-2026 (`shlex.quote`, 14 procesos de evaluación seguidos, con el PC cargado por otros trabajos): el
# ahorro total varía entre procesos con una desviación típica de 0,03 y el de las entradas típicas con 0,11, aunque
# dentro de un proceso el ruido sea mucho menor (cada proceso arranca con otra disposición de memoria y otro estado de
# la CPU). Si el ahorro verdadero está cerca de un umbral, UNA medición vota al azar. Aquí la medición se repite en
# procesos nuevos solo cuando el resultado no está claro: se para en cuanto el intervalo del 99 % de la media entre
# procesos queda a un lado de todos los umbrales del criterio, y si tras `MAX_PROCESOS` sigue dentro se decide con la
# media de todos (el error de esa media es 4 veces menor que el de una sola medición). Los umbrales no cambian.
RUIDO_AHORRO = 0.03
RUIDO_TIPICO = 0.12
# Lo típico, además, se mueve con la carga del equipo: `shlex.quote` (candidata 1,9-2,05 veces más lenta con lo típico,
# límite 2) se adoptó en unas corridas y se rechazó en otras con 15 procesos cada vez. Una candidata que no queda
# claramente por debajo del límite no es una mejora estable: el veredicto estable exige quedar MARGEN_TIPICO por
# debajo (dos veces el ruido medido). Es más estricto, nunca más laxo.
MARGEN_TIPICO = 0.3
MAX_PROCESOS = 15
_T99 = {2: 6.965, 3: 4.541, 4: 3.747, 5: 3.365, 6: 3.143, 7: 2.998, 8: 2.896, 9: 2.821, 10: 2.764, 11: 2.718, 12: 2.681,
        13: 2.650, 14: 2.624}


def _intervalo(valores: list, ruido: float) -> tuple:
    """Intervalo unilateral al 99 % por cada lado de la media entre procesos. Con un solo proceso se usa el ruido medido;
    con varios, la dispersión observada (sin bajar de la mitad del ruido medido: tres lecturas casuales no son precisión)."""
    n = len(valores)
    media = sum(valores) / n
    if n == 1:
        margen = 2.326 * ruido
    else:
        desviacion = max(math.sqrt(sum((v - media) ** 2 for v in valores) / (n - 1)), ruido / 2)
        margen = _T99.get(n, 2.6) * desviacion / math.sqrt(n)
    return media - margen, media + margen


def _estado_agrupado(informes: list, criterio: CriterioAdopcion, reduce: bool) -> tuple:
    """(adoptar | None, datos): `None` mientras el intervalo entre procesos aún contenga algún umbral del criterio.
    `datos["por_media"]` es lo que diría la media sola (para cuando se agoten los procesos)."""
    ahorros = [1 - i.mediana_candidato / i.mediana_original if i.mediana_original else 0.0 for i in informes]
    tipicos = [i.mejora_tipica for i in informes]
    ganancias = [i.victorias / max(1, len(i.tiempos_original)) for i in informes]
    inferior, superior = _intervalo(ahorros, RUIDO_AHORRO)
    media_ahorro = sum(ahorros) / len(ahorros)
    media_ganancias = sum(ganancias) / len(ganancias)
    if all(t is not None for t in tipicos):
        grande = sorted(d for d in (i.mejora_dirigida for i in informes) if d is not None)
        gran_ganancia = bool(grande) and grande[len(grande) // 2] >= 0.8
        tolerancia = (TOLERANCIA_TIPICA_SI_GRAN_GANANCIA if gran_ganancia else TOLERANCIA_TIPICA) - MARGEN_TIPICO
        t_inferior, t_superior = _intervalo(tipicos, RUIDO_TIPICO)
        tipico_ok, tipico_no = t_inferior >= -tolerancia, t_superior < -tolerancia
        tipico_media_ok = sum(tipicos) / len(tipicos) >= -tolerancia
    else:
        t_inferior = None
        tipico_ok, tipico_no, tipico_media_ok = True, False, True
    rapido_ok = inferior >= criterio.mejora_minima and tipico_ok and media_ganancias >= criterio.fraccion_victorias
    rapido_no = superior < criterio.mejora_minima or tipico_no or media_ganancias < criterio.fraccion_victorias - 0.15
    simple_ok = reduce and tipico_ok and inferior >= -criterio.tolerancia_lentitud
    simple_no = (not reduce) or tipico_no or superior < -criterio.tolerancia_lentitud
    por_media = bool(tipico_media_ok and (
        (media_ahorro >= criterio.mejora_minima and media_ganancias >= criterio.fraccion_victorias)
        or (reduce and media_ahorro >= -criterio.tolerancia_lentitud)))
    datos = dict(ahorro=media_ahorro, inferior=inferior, superior=superior, tipico=t_inferior,
                 ganancias=media_ganancias, por_media=por_media)
    if rapido_ok or simple_ok:
        return True, datos
    if rapido_no and simple_no:
        return False, datos
    return None, datos


def veredicto_estable(
    evaluar: Callable[[], InformeEvaluacion],
    criterio: CriterioAdopcion = CriterioAdopcion(),
    complejidad_original: Optional[Complejidad] = None,
    complejidad_candidato: Optional[Complejidad] = None,
    max_procesos: int = MAX_PROCESOS,
) -> DecisionAdopcion:
    """Decide con tantas evaluaciones (cada una en un proceso nuevo) como haga falta para que el veredicto no dependa del
    azar. `evaluar()` devuelve un `InformeEvaluacion` nuevo cada vez. Una evaluación que no es equivalente basta para
    rechazar (la equivalencia no depende del tiempo)."""
    reduce = (complejidad_original is not None and complejidad_candidato is not None
              and complejidad_candidato.total < complejidad_original.total)
    informes: list = []
    estado, datos = None, {}
    while len(informes) < max_procesos:
        informe = evaluar()
        if not informe.equivalente:
            return decidir(informe, criterio, complejidad_original, complejidad_candidato)
        informes.append(informe)
        estado, datos = _estado_agrupado(informes, criterio, reduce)
        if estado is not None:
            break
    n = len(informes)
    adoptar = bool(estado) if estado is not None else datos["por_media"]
    if estado is None:
        motivo = (f"Cerca de un umbral del criterio tras {n} procesos: se decide con su media "
                  f"({datos['ahorro']:+.1%} de ahorro).")
    elif adoptar:
        motivo = (f"Confirmado en {n} proceso{'s' if n > 1 else ''}: ahorro medio {datos['ahorro']:+.1%}, "
                  f"límite inferior {datos['inferior']:+.1%}.")
    else:
        motivo = f"Rechazado en {n} proceso{'s' if n > 1 else ''}: ahorro medio {datos['ahorro']:+.1%}."
    return DecisionAdopcion(adoptar, motivo, mejora=datos["ahorro"], victorias=round(datos["ganancias"] * len(
        informes[0].tiempos_original)), rondas=len(informes[0].tiempos_original), reduce_complejidad=reduce,
        ahorro_inferior=datos["inferior"])

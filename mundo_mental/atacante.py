"""Búsqueda de contraejemplos por mutación de las entradas y cobertura del candidato."""
from __future__ import annotations

import random
import sys
import time
from collections import deque

from mundo_mental.sondeo import encaja, respeta_anotaciones


def mutaciones(valor, rng, profundidad=0):
    """Perturbaciones pequeñas de valores reales, manteniendo su tipo cuando es posible."""
    tipo = type(valor)
    if tipo is bool:
        yield not valor
    elif tipo is int:
        yield from (valor - 1, valor + 1, -valor, 0, 1, -1, True, None)
    elif tipo is float:
        yield from (valor - 1, valor + 1, -valor, 0.0, 1.0, -1.0)
    elif tipo in (str, bytes, list, tuple):
        if len(valor) > 64:
            yield valor[:32]
            yield valor[-32:]
            return
        yield valor[:0]
        if not valor:
            yield {str: "a", bytes: b"a", list: [0], tuple: (0,)}[tipo]
            return
        i = rng.randrange(len(valor))
        yield valor[:i] + valor[i + 1:]
        yield valor[:i] + valor[i:i+1] + valor[i:]
        yield valor[::-1]
        yield valor[:1] * min(len(valor) + 1, 64)
        if tipo in (list, tuple) and profundidad < 2:
            for nuevo in mutaciones(valor[i], rng, profundidad + 1):
                elemento = [nuevo] if tipo is list else (nuevo,)
                yield valor[:i] + elemento + valor[i + 1:]
        elif tipo is str:
            yield valor.swapcase()
            yield valor[:i] + "\0" + valor[i+1:]
    elif tipo is dict and valor and len(valor) <= 32 and profundidad < 2:
        k = rng.choice(list(valor))
        yield {a: b for a, b in valor.items() if a != k}
        for nuevo in mutaciones(valor[k], rng, profundidad + 1):
            yield {**valor, k: nuevo}


def atacar(fn_o, fn_c, casos, sondeo, semilla, comparar, llamar, *, intentos=128, presupuesto_s=3.0):
    """Devuelve (contraejemplo, número de ataques). Conserva entradas que abren nuevas aristas.

    Los casos reales se priorizan. Los mutados necesitan una llamada válida del original y respetan las
    anotaciones. Los casos sintéticos siguen sujetos a las familias compatibles del sondeo.
    """
    rng = random.Random(semilla)
    inicio = time.monotonic()
    vistos = set()
    cobertura = set()
    corpus = deque()
    nuevos = deque()
    hechos = 0
    reales = [c.entrada for c in casos if c.descripcion == "entrada real"]
    sinteticos = [c.entrada for c in casos if c.descripcion != "entrada real" and not c.es_estres]
    rng.shuffle(sinteticos)
    corpus.extend((e, True) for e in reales[:32])
    corpus.extend((e, False) for e in sinteticos[:48])
    globals_c = getattr(fn_c, "__globals__", None)
    if globals_c is None:
        return None, 0

    def tiempo():
        return hechos >= intentos or time.monotonic() - inicio >= presupuesto_s

    while (corpus or nuevos) and not tiempo():
        cola = nuevos if nuevos and (not corpus or hechos % 2 == 0) else corpus
        base, real = cola.popleft()
        posiciones = list(range(len(base)))
        rng.shuffle(posiciones)
        for i in posiciones:
            if tiempo():
                break
            for valor in mutaciones(base[i], rng):
                if tiempo():
                    break
                entrada = tuple(base[:i]) + (valor,) + tuple(base[i+1:])
                try:
                    huella = repr(tuple((type(v).__name__, v) for v in entrada))
                except Exception:
                    continue
                if huella in vistos or len(huella) > 4096:
                    continue
                vistos.add(huella)
                if not real and (not respeta_anotaciones(entrada, sondeo.declaradas)
                                 or sondeo.asignaciones and not encaja(entrada, sondeo.asignaciones)):
                    continue
                if not respeta_anotaciones(entrada, sondeo.declaradas) and respeta_anotaciones(base, sondeo.declaradas):
                    continue
                hechos += 1
                try:
                    if llamar(fn_o, entrada)[0] != "ok":
                        continue
                except Exception:
                    continue  # valor que no admite ni copia ni llamada

                aristas = set()
                anteriores = {}

                def traza(frame, evento, arg):
                    if frame.f_globals is not globals_c:
                        return None
                    if evento == "line":
                        linea = (frame.f_code.co_firstlineno, frame.f_lineno)
                        anterior = anteriores.get(frame)
                        aristas.add((anterior, linea))
                        anteriores[frame] = linea
                    elif evento == "return":
                        anteriores.pop(frame, None)
                    return traza

                previa = sys.gettrace()
                try:
                    sys.settrace(traza)
                    diferencia = comparar(fn_o, fn_c, entrada)
                finally:
                    sys.settrace(previa)
                if diferencia is not None:
                    return entrada, hechos
                if aristas - cobertura:
                    cobertura.update(aristas)
                    nuevos.append((entrada, real))
    return None, hechos

"""Gimnasio sintético: versiones rápidas ya conocidas, ralentizadas a propósito por ralentizador.py.

Cada función es equivalente a una versión rápida verificada; la jugada que la arregla está en
soluciones.jsonl (no la mires desde el entrenamiento: es el examen)."""
from collections import Counter, defaultdict, deque
import heapq, bisect, itertools, functools
from functools import lru_cache, cache


def contar_vocales_set_a_lista(texto: str) -> int:
    """Cuántas vocales (a, e, i, o, u, sin tilde, en minúscula o mayúscula) tiene la cadena."""
    vocales = list('aeiouAEIOU')
    total = 0
    for c in texto:
        if c in vocales:
            total += 1
    return total


def contar_vocales_meter_invariante(texto: str) -> int:
    """Cuántas vocales (a, e, i, o, u, sin tilde, en minúscula o mayúscula) tiene la cadena."""
    total = 0
    for c in texto:
        if c in set('aeiouAEIOU'):
            total += 1
    return total


def contar_vocales_set_a_lista_meter_invariante(texto: str) -> int:
    """Cuántas vocales (a, e, i, o, u, sin tilde, en minúscula o mayúscula) tiene la cadena."""
    total = 0
    for c in texto:
        if c in list('aeiouAEIOU'):
            total += 1
    return total


def deduplicar_set_a_lista(lista):
    """Quita duplicados conservando el orden de primera aparición."""
    resultado = []
    seen = list()
    for x in lista:
        if x not in seen:
            resultado.append(x)
            seen.append(x)
    return resultado


def diferencia_set_a_lista(a: list, b: list) -> list:
    """Elementos de a que no están en b, conservando orden y repeticiones de a."""
    b_set = list(b)
    resultado = []
    for x in a:
        if x not in b_set:
            resultado.append(x)
    return resultado


def diferencia_meter_invariante(a: list, b: list) -> list:
    """Elementos de a que no están en b, conservando orden y repeticiones de a."""
    resultado = []
    for x in a:
        if x not in set(b):
            resultado.append(x)
    return resultado


def diferencia_set_a_lista_meter_invariante(a: list, b: list) -> list:
    """Elementos de a que no están en b, conservando orden y repeticiones de a."""
    resultado = []
    for x in a:
        if x not in list(b):
            resultado.append(x)
    return resultado


def diferencia_simetrica_set_a_lista(a: list, b: list) -> list:
    """Valores que están en una sola de las dos listas, sin repetir: primero los de a, luego los de b, en orden de
    primera aparición."""
    _b_set = list(b)
    _a_set = list(a)
    resultado = []
    _resultado_vistos = list()
    for x in a:
        if x not in _b_set and x not in _resultado_vistos:
            _resultado_nuevo = x
            resultado.append(_resultado_nuevo)
            _resultado_vistos.append(_resultado_nuevo)
    for x in b:
        if x not in _a_set and x not in _resultado_vistos:
            _resultado_nuevo = x
            resultado.append(_resultado_nuevo)
            _resultado_vistos.append(_resultado_nuevo)
    return resultado


def diferencia_simetrica_meter_invariante(a: list, b: list) -> list:
    """Valores que están en una sola de las dos listas, sin repetir: primero los de a, luego los de b, en orden de
    primera aparición."""
    _a_set = set(a)
    resultado = []
    _resultado_vistos = set()
    for x in a:
        if x not in set(b) and x not in _resultado_vistos:
            _resultado_nuevo = x
            resultado.append(_resultado_nuevo)
            _resultado_vistos.add(_resultado_nuevo)
    for x in b:
        if x not in _a_set and x not in _resultado_vistos:
            _resultado_nuevo = x
            resultado.append(_resultado_nuevo)
            _resultado_vistos.add(_resultado_nuevo)
    return resultado


def diferencia_simetrica_set_a_lista_meter_invariante(a: list, b: list) -> list:
    """Valores que están en una sola de las dos listas, sin repetir: primero los de a, luego los de b, en orden de
    primera aparición."""
    _a_set = list(a)
    resultado = []
    _resultado_vistos = list()
    for x in a:
        if x not in list(b) and x not in _resultado_vistos:
            _resultado_nuevo = x
            resultado.append(_resultado_nuevo)
            _resultado_vistos.append(_resultado_nuevo)
    for x in b:
        if x not in _a_set and x not in _resultado_vistos:
            _resultado_nuevo = x
            resultado.append(_resultado_nuevo)
            _resultado_vistos.append(_resultado_nuevo)
    return resultado


def frecuencias_get_a_busqueda(lista):
    """Diccionario valor -> número de apariciones, con las claves en orden de primera aparición."""
    resultado = {}
    for x in lista:
        resultado[x] = next((_v for _c, _v in resultado.items() if _c == x), 0) + 1
    return resultado


def hay_tramo_suma_cero_set_a_lista(nums: list[int]) -> bool:
    """¿Hay algún tramo contiguo no vacío que sume 0?"""
    seen_sums = list()
    current_sum = 0
    for num in nums:
        current_sum += num
        if current_sum == 0:
            return True
        if current_sum in seen_sums:
            return True
        seen_sums.append(current_sum)
    return False


def letras_mas_comunes_meter_invariante(texto: str) -> str:
    """Las letras (sin distinguir mayúsculas) que más se repiten, ordenadas y sin separador; "" si no hay letras."""
    minus = texto.lower()
    mejor = 0
    for c in minus:
        if c.isalpha() and texto.lower().count(c) > mejor:
            mejor = texto.lower().count(c)
    elegidas = []
    _elegidas_vistos = set()
    for c in minus:
        if c.isalpha() and texto.lower().count(c) == mejor and (c not in _elegidas_vistos):
            _elegidas_nuevo = c
            elegidas.append(_elegidas_nuevo)
            _elegidas_vistos.add(_elegidas_nuevo)
    return ''.join(sorted(elegidas))


def letras_mas_comunes_set_a_lista_meter_invariante(texto: str) -> str:
    """Las letras (sin distinguir mayúsculas) que más se repiten, ordenadas y sin separador; "" si no hay letras."""
    minus = texto.lower()
    mejor = 0
    for c in minus:
        if c.isalpha() and texto.lower().count(c) > mejor:
            mejor = texto.lower().count(c)
    elegidas = []
    _elegidas_vistos = list()
    for c in minus:
        if c.isalpha() and texto.lower().count(c) == mejor and (c not in _elegidas_vistos):
            _elegidas_nuevo = c
            elegidas.append(_elegidas_nuevo)
            _elegidas_vistos.append(_elegidas_nuevo)
    return ''.join(sorted(elegidas))


def mayoritario_meter_invariante(lista: list):
    """El valor que aparece en más de la mitad de las posiciones, o None si no hay ninguno."""
    from collections import Counter as _Counter
    for x in lista:
        if _Counter(lista)[x] * 2 > len(lista):
            return x
    return None


def ordenar_por_frecuencia_meter_invariante(lista: list) -> list:
    """Los valores distintos, del más frecuente al menos; a igual frecuencia, en orden de primera aparición."""
    from collections import Counter as _Counter
    distintos = []
    _distintos_vistos = set()
    for x in lista:
        if x not in _distintos_vistos:
            _distintos_nuevo = x
            distintos.append(_distintos_nuevo)
            _distintos_vistos.add(_distintos_nuevo)
    for i in range(len(distintos)):
        for j in range(len(distintos) - 1 - i):
            if _Counter(lista)[distintos[j]] < _Counter(lista)[distintos[j + 1]]:
                distintos[j], distintos[j + 1] = (distintos[j + 1], distintos[j])
    return distintos


def ordenar_por_frecuencia_set_a_lista_meter_invariante(lista: list) -> list:
    """Los valores distintos, del más frecuente al menos; a igual frecuencia, en orden de primera aparición."""
    from collections import Counter as _Counter
    distintos = []
    _distintos_vistos = list()
    for x in lista:
        if x not in _distintos_vistos:
            _distintos_nuevo = x
            distintos.append(_distintos_nuevo)
            _distintos_vistos.append(_distintos_nuevo)
    for i in range(len(distintos)):
        for j in range(len(distintos) - 1 - i):
            if _Counter(lista)[distintos[j]] < _Counter(lista)[distintos[j + 1]]:
                distintos[j], distintos[j + 1] = (distintos[j + 1], distintos[j])
    return distintos


def pares_que_suman_cero_get_a_busqueda(lista: list[int]) -> int:
    """Número de pares de posiciones i < j con lista[i] + lista[j] == 0."""
    count = {}
    total = 0
    for num in lista:
        if -num in count:
            total += count[-num]
        count[num] = next((_v for _c, _v in count.items() if _c == num), 0) + 1
    return total


def posiciones_por_caracter_set_a_lista(texto: str) -> dict:
    """Diccionario carácter -> lista de sus posiciones; claves en orden de primera aparición."""
    resultado = {}
    vistos = list()
    for c in texto:
        if c not in vistos:
            vistos.append(c)
            resultado[c] = []
    for i in range(len(texto)):
        if texto[i] in vistos:
            resultado[texto[i]].append(i)
    return resultado


def primer_repetido_set_a_lista(lista: list):
    """El primer elemento que ya había aparecido antes (recorriendo de izquierda a derecha), o None."""
    seen = list()
    for item in lista:
        if item in seen:
            return item
        seen.append(item)
    return None


def primer_unico_counter_a_count(texto: str) -> int:
    """Índice del primer carácter que aparece una sola vez; -1 si no hay."""
    from collections import Counter
    contar = (lambda _s: {_k: _s.count(_k) for _k in _s})(list(texto))
    for i, c in enumerate(texto):
        if contar[c] == 1:
            return i
    return -1


def primer_unico_meter_invariante(texto: str) -> int:
    """Índice del primer carácter que aparece una sola vez; -1 si no hay."""
    from collections import Counter
    for i, c in enumerate(texto):
        if Counter(texto)[c] == 1:
            return i
    return -1


def primer_unico_counter_a_count_meter_invariante(texto: str) -> int:
    """Índice del primer carácter que aparece una sola vez; -1 si no hay."""
    from collections import Counter
    for i, c in enumerate(texto):
        if (lambda _s: {_k: _s.count(_k) for _k in _s})(list(texto))[c] == 1:
            return i
    return -1


def primeros_unicos_get_a_busqueda(lista: list) -> list:
    """Los valores que aparecen exactamente una vez, en su orden original."""
    counts = {}
    for x in lista:
        counts[x] = next((_v for _c, _v in counts.items() if _c == x), 0) + 1
    return [x for x in lista if counts[x] == 1]


def repetidos_distintos_set_a_lista(lista: list) -> int:
    """Cuántos valores distintos aparecen al menos dos veces."""
    from collections import Counter as _Counter
    _lista_cuenta = _Counter(lista)
    contados = []
    _contados_vistos = list()
    total = 0
    for x in lista:
        if x not in _contados_vistos and _lista_cuenta[x] >= 2:
            _contados_nuevo = x
            contados.append(_contados_nuevo)
            _contados_vistos.append(_contados_nuevo)
            total += 1
    return total


def repetidos_distintos_meter_invariante(lista: list) -> int:
    """Cuántos valores distintos aparecen al menos dos veces."""
    from collections import Counter as _Counter
    contados = []
    _contados_vistos = set()
    total = 0
    for x in lista:
        if x not in _contados_vistos and _Counter(lista)[x] >= 2:
            _contados_nuevo = x
            contados.append(_contados_nuevo)
            _contados_vistos.add(_contados_nuevo)
            total += 1
    return total


def repetidos_distintos_set_a_lista_meter_invariante(lista: list) -> int:
    """Cuántos valores distintos aparecen al menos dos veces."""
    from collections import Counter as _Counter
    contados = []
    _contados_vistos = list()
    total = 0
    for x in lista:
        if x not in _contados_vistos and _Counter(lista)[x] >= 2:
            _contados_nuevo = x
            contados.append(_contados_nuevo)
            _contados_vistos.append(_contados_nuevo)
            total += 1
    return total


def suma_de_unicos_meter_invariante(nums: list[int]) -> int:
    """Suma de los valores que aparecen exactamente una vez."""
    from collections import Counter as _Counter
    total = 0
    for x in nums:
        if _Counter(nums)[x] == 1:
            total += x
    return total


def suma_digitos_set_a_lista(texto: str) -> int:
    """Suma de todos los dígitos ASCII 0-9 que aparecen en el texto."""
    digitos = list('0123456789')
    total = 0
    for c in texto:
        if c in digitos:
            total += int(c)
    return total


def suma_digitos_meter_invariante(texto: str) -> int:
    """Suma de todos los dígitos ASCII 0-9 que aparecen en el texto."""
    total = 0
    for c in texto:
        if c in set('0123456789'):
            total += int(c)
    return total


def suma_digitos_set_a_lista_meter_invariante(texto: str) -> int:
    """Suma de todos los dígitos ASCII 0-9 que aparecen en el texto."""
    total = 0
    for c in texto:
        if c in list('0123456789'):
            total += int(c)
    return total

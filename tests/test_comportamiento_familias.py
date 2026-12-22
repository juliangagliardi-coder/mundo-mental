"""Familias nuevas de la búsqueda por comportamiento: una función escrita a mano cae en el grupo de su expresión.

Cada caso es una función lenta ESCRITA AQUÍ (no del gimnasio) con el comportamiento de una familia general: acumulados de
una medida por elemento, rango de una medida, filtros por cuenta, posición del más frecuente, palabras palíndromas sin
distinguir mayúsculas, agrupar por la medida más frecuente, contar por propiedad, ranking de frecuencia, acumulados con
separador, suma de un tramo ordenado y palabras comunes normalizadas.
"""
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "entrenamiento"))
sys.path.insert(0, str(RAIZ))

import comportamiento as C  # noqa: E402


def _grupo(tabla, codigo, nombre="f"):
    entradas, grupos = tabla
    return C._sin_alias(list(grupos.get(C._vector(codigo, nombre, entradas), [])))


@pytest.fixture(scope="module")
def tabla_palabras():
    return C.tabla("palabras")


@pytest.fixture(scope="module")
def tabla_texto():
    return C.tabla(True)


def test_acumulados_de_longitudes_mas_uno(tabla_palabras):
    codigo = ("def f(p):\n    r = []\n    t = 0\n    for i in range(len(p)):\n        n = 0\n        for c in p[i]:\n"
              "            n += 1\n        t += n + 1\n        r.append(t)\n    return r")
    assert _grupo(tabla_palabras, codigo)


def test_rango_de_longitudes(tabla_palabras):
    codigo = ("def f(p):\n    if len(p) == 0:\n        return 0\n    a = b = len(p[0])\n    for w in p:\n        a = min(a, len(w))\n"
              "        b = max(b, len(w))\n    return b - a")
    assert _grupo(tabla_palabras, codigo)


def test_repetidos_en_orden_de_aparicion(tabla_palabras):
    entradas, grupos = C.tabla(False)
    codigo = "def f(p):\n    r = []\n    for v in p:\n        if p.count(v) > 1:\n            r.append(v)\n    return r"
    assert _grupo((entradas, grupos), codigo)


def test_indice_del_valor_mas_repetido():
    entradas, grupos = C.tabla(False)
    codigo = ("def f(p):\n    if not p:\n        return -1\n    mejor = 0\n    for i in range(len(p)):\n"
              "        if p.count(p[i]) > p.count(p[mejor]):\n            mejor = i\n    return mejor")
    assert _grupo((entradas, grupos), codigo)


def test_palindromas_sin_distinguir_mayusculas_ordenadas_y_sin_repetir(tabla_palabras):
    codigo = ("def f(p):\n    r = []\n    for w in p:\n        if w.lower() == w.lower()[::-1] and w not in r:\n"
              "            r.append(w)\n    return sorted(r)")
    assert _grupo(tabla_palabras, codigo)


def test_agrupar_por_la_longitud_mas_frecuente(tabla_palabras):
    codigo = ("def f(p):\n    if not p:\n        return {}\n    c = {}\n    for w in p:\n        c[len(w)] = c.get(len(w), 0) + 1\n"
              "    mejor = None\n    for n in c:\n        if mejor is None or c[n] > c[mejor] or (c[n] == c[mejor] and n < mejor):\n"
              "            mejor = n\n    return {mejor: [w for w in p if len(w) == mejor]}")
    assert _grupo(tabla_palabras, codigo)


def test_acumulado_de_codigos_de_un_texto(tabla_texto):
    codigo = "def f(s):\n    r = []\n    for i in range(len(s)):\n        r.append(sum(ord(c) for c in s[:i + 1]))\n    return r"
    assert _grupo(tabla_texto, codigo)


def test_contar_por_propiedad_y_ranking_de_frecuencia():
    entradas, grupos = C.tabla_palsub()
    contar = ("def f(p, k):\n    r = {}\n    for w in p:\n        t = k in w\n        r[t] = r.get(t, 0) + 1\n    return r")
    rank = ("def f(p, k):\n    c = {}\n    for w in p:\n        c[w] = c.get(w, 0) + 1\n    if k not in c:\n        return 0\n"
            "    return 1 + sum(1 for w in c if c[w] > c[k] or (c[w] == c[k] and w < k))")
    rank_con_salida_anticipada = (
        "def f(p, k):\n    aparece = False\n    for w in p:\n        if w == k:\n            aparece = True\n    if not aparece:\n"
        "        return 0\n    c = {}\n    for w in p:\n        c[w] = c.get(w, 0) + 1\n"
        "    return 1 + sum(1 for w in c if c[w] > c[k] or (c[w] == c[k] and w < k))")
    for codigo in (contar, rank, rank_con_salida_anticipada):
        assert C._sin_alias(list(grupos.get(C._vector(codigo, "f", entradas), [])))


def test_acumulados_con_separador():
    codigo = ("def f(p, k):\n    r = ''\n    for i in range(len(p)):\n        t = 1\n        for j in range(i + 1):\n"
              "            t *= p[j]\n        if i > 0:\n            r += k\n        r += str(t)\n    return r")
    assert _grupo(C.tabla_enteros_y_texto(), codigo)


def test_suma_de_un_tramo_de_la_lista_ordenada():
    codigo = ("def f(p, a, b):\n    q = sorted(p)\n    if a > b or a >= len(q) or b < 0:\n        return 0\n"
              "    return sum(q[max(a, 0):min(b, len(q) - 1) + 1])")
    assert _grupo(C.tabla_rango_de_enteros(), codigo)


def test_comunes_tras_normalizar():
    codigo = ("def f(a, b):\n    x = {w.strip().lower() for w in a}\n    y = {w.strip().lower() for w in b}\n"
              "    return sorted(x & y)")
    assert _grupo(C.tabla_dos_palabras(), codigo)


def test_divisibilidad_por_la_prueba_de_la_suma_de_cifras():
    codigo = ("def f(n):\n    if n == 0:\n        return True\n    m = abs(n)\n    while m >= 10:\n        m = sum(int(c) for c in str(m))\n"
              "    return m % 9 == 0")
    assert _grupo(C.tabla_entero(), codigo)


def test_colapsar_rachas_de_espacios_salvo_la_inicial(tabla_texto):
    codigo = ("def f(s):\n    r = ''\n    i = 0\n    while i < len(s) and s[i] == ' ':\n        r += ' '\n        i += 1\n"
              "    previo = False\n    while i < len(s):\n        if s[i] == ' ':\n            if not previo:\n                r += ' '\n"
              "            previo = True\n        else:\n            r += s[i]\n            previo = False\n        i += 1\n    return r")
    assert _grupo(tabla_texto, codigo)

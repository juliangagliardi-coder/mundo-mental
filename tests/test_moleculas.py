import ast
import copy

from mundo_mental.moleculas import Molecula

LENTO = ("def f(a: list[int]) -> int:\n    t = 0\n    for x in a:\n        if x in a[:3]:\n            t += 1\n"
         "    return t\n")
RAPIDO = ("def f(a: list[int]) -> int:\n    t = 0\n    s = set(a[:3])\n    for x in a:\n        if x in s:\n"
          "            t += 1\n    return t\n")


def test_molecula_encaja_con_otros_nombres():
    m = Molecula.de_par(LENTO, RAPIDO)
    assert m is not None
    otra = ast.parse("def g(b: list[int]) -> int:\n    u = 0\n    for y in b:\n        if y in b[:3]:\n"
                     "            u += 1\n    return u\n").body[0]
    assert m.aplicar(otra)
    codigo = ast.unparse(otra)
    assert "set(b[:3])" in codigo and "if y in _m_" in codigo
    entorno = {}
    exec(codigo, entorno)
    assert entorno["g"]([1, 2, 3, 1, 5]) == 4


def test_molecula_no_encaja_con_otra_forma():
    m = Molecula.de_par(LENTO, RAPIDO)
    otra = ast.parse("def g(b: list[int]) -> int:\n    return len(b)\n").body[0]
    assert not m.aplicar(otra)


def test_sin_cambio_no_hay_molecula():
    assert Molecula.de_par(LENTO, LENTO) is None


def test_molecula_con_huecos_lleva_la_constante_real():
    lento = ("def f(t: str) -> int:\n    n = 0\n    for c in t:\n        if c in ['a', 'e', 'i']:\n            n += 1\n"
             "    return n\n")
    rapido = ("def f(t: str) -> int:\n    n = 0\n    s = set(['a', 'e', 'i'])\n    for c in t:\n        if c in s:\n"
              "            n += 1\n    return n\n")
    m = Molecula.de_par(lento, rapido)
    otra = ast.parse("def g(t: str) -> int:\n    n = 0\n    for c in t:\n        if c in ['x', 'y', 'z']:\n"
                     "            n += 1\n    return n\n").body[0]
    assert not m.aplicar(copy.deepcopy(otra))  # exacta: otras constantes no encajan
    h = m.con_huecos()
    assert h is not None and h.ident.endswith("h")
    assert h.aplicar(otra)
    codigo = ast.unparse(otra)
    assert "set(['x', 'y', 'z'])" in codigo and "'a'" not in codigo

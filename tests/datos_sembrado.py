"""Datos compartidos por los tests del daemon y de integración: un proyecto sembrado y respuestas del modelo."""

SEMBRADO = '''"""Proyecto sembrado: `deduplicar` tiene una búsqueda lineal dentro de un bucle (O(N²))."""


def deduplicar(lista):
    """Quita duplicados conservando el orden."""
    resultado = []
    for x in lista:
        if x not in resultado:
            resultado.append(x)
    return resultado


def leer(ruta):
    with open(ruta, encoding="utf-8") as f:
        return f.read()
'''

TESTS_DEL_PROYECTO = '''import unittest

from sembrado import deduplicar


class TestSembrado(unittest.TestCase):
    def test_conserva_el_orden(self):
        self.assertEqual(deduplicar([3, 1, 3, 2, 1]), [3, 1, 2])

    def test_documentada(self):
        self.assertEqual(deduplicar.__doc__, "Quita duplicados conservando el orden.")
'''

BUENO = '''```python
def deduplicar(lista):
    """Quita duplicados conservando el orden."""
    vistos = set()
    resultado = []
    for x in lista:
        if x not in vistos:
            vistos.add(x)
            resultado.append(x)
    return resultado
```'''
# Equivalente y más rápido, pero pierde la docstring: pasa la batería y rompe la suite del proyecto.
ROMPE_SUITE = BUENO.replace('    """Quita duplicados conservando el orden."""\n', "")
MALO = "```python\ndef deduplicar(lista):\n    return sorted(set(lista))\n```"
COLGADO = "```python\ndef deduplicar(lista):\n    while True:\n        pass\n```"

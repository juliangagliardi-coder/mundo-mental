"""Reparación determinista de imports olvidados por el modelo."""
import unittest

from mundo_mental.imports_conocidos import completar_imports


class TestCompletarImports(unittest.TestCase):
    def test_anade_el_import_tras_el_docstring(self):
        codigo = 'def f(lista):\n    """Doc."""\n    return dict(Counter(lista))'
        nuevo, sentencias = completar_imports(codigo)
        self.assertEqual(sentencias, ["from collections import Counter"])
        self.assertEqual(nuevo.splitlines()[1:3], ['    """Doc."""', "    from collections import Counter"])
        espacio: dict = {}
        exec(nuevo, espacio)
        self.assertEqual(espacio["f"]([1, 1, 2]), {1: 2, 2: 1})

    def test_varios_nombres_y_modulos(self):
        codigo = "def f(xs):\n    d = defaultdict(int)\n    return math.fsum(xs), list(accumulate(xs)), d"
        _, sentencias = completar_imports(codigo)
        self.assertEqual(sentencias, ["from collections import defaultdict", "from itertools import accumulate",
                                      "import math"])

    def test_no_toca_lo_que_ya_existe(self):
        # Importado en el módulo, definido en la función, parámetro, builtin o nombre desconocido: nada que hacer.
        casos = [
            ("def f(x):\n    return Counter(x)", "from collections import Counter\n"),
            ("def f(x):\n    from collections import Counter\n    return Counter(x)", ""),
            ("def f(Counter):\n    return Counter(1)", ""),
            ("def f(x):\n    return sorted(x)", ""),
            ("def f(x):\n    return cosa_rara(x)", ""),
            ("def f(x):\n    return Counter(x)", "from mi_modulo import *\n"),
            ("def f(x):\n    return Counter(x)", "Counter = dict\n"),
        ]
        for codigo, modulo in casos:
            with self.subTest(codigo=codigo, modulo=modulo):
                self.assertEqual(completar_imports(codigo, modulo), (codigo, []))

    def test_codigo_invalido_se_devuelve_intacto(self):
        self.assertEqual(completar_imports("def f(:\n"), ("def f(:\n", []))


if __name__ == "__main__":
    unittest.main()

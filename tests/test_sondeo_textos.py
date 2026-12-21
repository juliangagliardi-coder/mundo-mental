"""Huecos del juez encontrados el 17-dic: contar solapadas con `str.count` y devolver la entrada sin copia."""
import unittest

from mundo_mental.evaluador import EvaluadorAislado

SOLAPADAS = '''def contar(texto: str, sub: str) -> int:
    if not sub:
        return 0
    n = 0
    for i in range(len(texto)):
        if texto[i:i + len(sub)] == sub:
            n += 1
    return n
'''
CON_COUNT = '''def contar(texto: str, sub: str) -> int:
    return texto.count(sub) if sub else 0
'''


class TestSondeoTextos(unittest.TestCase):
    def test_count_no_sustituye_a_contar_solapadas(self):
        informe = EvaluadorAislado(tiempo_limite_s=60.0).evaluar(SOLAPADAS, CON_COUNT, "contar", [], solo_validar=True)
        self.assertEqual(informe.estado, "divergente")


if __name__ == "__main__":
    unittest.main()


class TestAlias(unittest.TestCase):
    def test_devolver_la_entrada_sin_copia_es_divergente(self):
        original = "def copia(xs: list) -> list:\n    r = []\n    for v in xs:\n        r.append(v)\n    return r\n"
        alias = "def copia(xs: list) -> list:\n    return xs\n"
        informe = EvaluadorAislado(tiempo_limite_s=60.0).evaluar(original, alias, "copia", [], solo_validar=True)
        self.assertEqual(informe.estado, "divergente")
        con_copia = "def copia(xs: list) -> list:\n    return list(xs)\n"
        informe = EvaluadorAislado(tiempo_limite_s=60.0).evaluar(original, con_copia, "copia", [], solo_validar=True)
        self.assertEqual(informe.estado, "equivalente")


class TestDiccionario(unittest.TestCase):
    def test_strip_vacio_no_sustituye_a_vacio_o_almohadilla(self):
        original = "import re\n\ndef junk(line, pat=re.compile(r'\\s*(?:#\\s*)?$').match):\n    return pat(line) is not None\n"
        falsa = "import re\n\ndef junk(line, pat=re.compile(r'\\s*(?:#\\s*)?$').match):\n    return not line.strip()\n"
        informe = EvaluadorAislado(tiempo_limite_s=60.0).evaluar(original, falsa, "junk", [], solo_validar=True)
        self.assertEqual(informe.estado, "divergente")


class TestMayusculas(unittest.TestCase):
    def test_pasar_a_minusculas_no_sustituye_a_distinguirlas(self):
        original = ("def primero(texto: str) -> int:\n    for i, c in enumerate(texto):\n        if texto.count(c) == 1:\n"
                    "            return i\n    return -1\n")
        falsa = ("def primero(texto: str) -> int:\n    t = texto.lower()\n    for i, c in enumerate(t):\n"
                 "        if t.count(c) == 1:\n            return i\n    return -1\n")
        informe = EvaluadorAislado(tiempo_limite_s=60.0).evaluar(original, falsa, "primero", [], solo_validar=True)
        self.assertEqual(informe.estado, "divergente")

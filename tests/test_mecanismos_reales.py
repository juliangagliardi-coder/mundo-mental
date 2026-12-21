"""Pruebas de las propuestas, sin medir tiempos ni cargar el gimnasio real."""

import tempfile
import unittest
from pathlib import Path

from entrenamiento import mecanismos_reales as M


class TestMecanismosReales(unittest.TestCase):
    def preparar(self, mecanismo, modulo, funcion):
        with tempfile.TemporaryDirectory() as directorio:
            archivo = Path(directorio) / "ejemplo.py"
            archivo.write_text(modulo + funcion, encoding="utf-8")
            candidatas = mecanismo(archivo, "f", funcion)
        return candidatas

    def test_regex_por_lineas(self):
        modulo = (
            "import re\n"
            "BLANCAS = re.compile('^[ \\t]+$', re.M)\n"
            "PREFIJOS = re.compile('(^[ \\t]*)(?:[^ \\t\\n])', re.M)\n"
        )
        funcion = (
            "def f(texto):\n"
            "    limpio = BLANCAS.sub('', texto)\n"
            "    return limpio, PREFIJOS.findall(limpio)\n"
        )
        [(_, candidata)] = self.preparar(M.regex_por_lineas, modulo, funcion)
        original, nuevo = {}, {}
        exec(modulo + funcion, original)
        exec(modulo + candidata, nuevo)
        for entrada in ("", "  ", " \ta", " \t\n\tb\n", "\n\n \t", " \r\n \v", " \u2028", "a\x00"):
            with self.subTest(entrada=entrada):
                self.assertEqual(nuevo["f"](entrada), original["f"](entrada))

    def test_regex_distinta_no_se_reescribe(self):
        modulo = "import re\nP = re.compile('^[a-z]+$', re.M)\n"
        funcion = "def f(texto):\n    return P.sub('', texto)\n"
        self.assertEqual(self.preparar(M.regex_por_lineas, modulo, funcion), [])

    def test_issubclass_con_tipos_exactos(self):
        funcion = (
            "def f(obj):\n"
            "    clase = type(obj)\n"
            "    try:\n"
            "        es_clase = issubclass(clase, type)\n"
            "    except TypeError:\n"
            "        es_clase = False\n"
            "    return es_clase\n"
        )
        [(_, candidata)] = self.preparar(M.despacho_sin_excepcion, "", funcion)
        nuevo = {}
        exec(candidata, nuevo)
        self.assertNotIn("except", candidata)
        self.assertTrue(nuevo["f"](int))
        self.assertFalse(nuevo["f"](1))
        self.assertEqual(self.preparar(M.despacho_sin_excepcion, "type = lambda x: x\n", funcion), [])
        reasignada = funcion.replace("    try:", "    clase = obj\n    try:")
        self.assertEqual(self.preparar(M.despacho_sin_excepcion, "", reasignada), [])




class TestDespachoIdentidad(unittest.TestCase):
    def test_atajo_para_los_tipos_que_se_devuelven_tal_cual(self):
        modulo = ("def _igual(x):\n    return x\n\ndef _lista(x):\n    return list(x)\n\n"
                  "D = {int: _igual, str: _igual, list: _lista}\n\n")
        funcion = "def f(x):\n    cls = type(x)\n    h = D.get(cls)\n    if h:\n        return h(x)\n    return None\n"
        with tempfile.TemporaryDirectory() as directorio:
            archivo = Path(directorio) / "m.py"
            archivo.write_text(modulo + funcion, encoding="utf-8")
            [(_, candidata)] = M.despacho_identidad(archivo, "f", funcion)
        self.assertIn("if cls in (int, str):", candidata)
        original, nuevo = {}, {}
        exec(modulo + funcion, original)
        exec(modulo + candidata, nuevo)
        for x in (3, "a", [1], 2.5, True):
            self.assertEqual(nuevo["f"](x), original["f"](x))
        lista = [1]
        self.assertIsNot(nuevo["f"](lista), lista)  # las listas siguen copiándose

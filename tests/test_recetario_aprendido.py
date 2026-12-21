"""Recetario aprendido: los aciertos del taller se convierten en ejemplos reales para OTRAS funciones."""
import tempfile
import unittest
from pathlib import Path

from mundo_mental.modelos import ModeloGuionado
from mundo_mental.recetas import RecetarioAprendido
from mundo_mental.taller import Taller

MODULO = '''def gritar(palabras: list) -> str:
    texto = ""
    for p in palabras:
        texto += str(p).upper()
    return texto


def susurrar(palabras: list) -> str:
    texto = ""
    for p in palabras:
        texto += str(p).lower()
    return texto
'''
GRITAR = "```python\ndef gritar(palabras):\n    return ''.join(str(p).upper() for p in palabras)\n```"
SUSURRAR = "```python\ndef susurrar(palabras):\n    return ''.join(str(p).lower() for p in palabras)\n```"
ENTRADAS = [([f"Pa{i}" for i in range(n)],) for n in range(0, 60, 3)]


class TestRecetarioAprendido(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.libro = RecetarioAprendido(Path(self.tmp.name) / "recetas_aprendidas.jsonl")

    def tearDown(self):
        self.tmp.cleanup()

    def test_nunca_se_ofrece_el_acierto_de_la_misma_funcion(self):
        self.libro.anotar("unir_al_final", "gritar", "def gritar(): ...", "def gritar(): pass", 0.5)
        self.assertIsNone(self.libro.ejemplo_para("unir_al_final", "gritar"))
        self.assertIn("+50% faster", self.libro.ejemplo_para("unir_al_final", "susurrar"))
        self.assertIsNone(self.libro.ejemplo_para("otra_receta", "susurrar"))

    def test_un_acierto_del_taller_ensena_a_la_siguiente_funcion(self):
        primero = ModeloGuionado([GRITAR, "INPUT: ['x']"])
        res = Taller(primero, intentos=1, criticar_plan=False, mejora_minima=-10, aprendido=self.libro, usar_reglas=False).ejecutar(
            MODULO, "gritar", ENTRADAS)
        self.assertTrue(res.exito, res.resumen())
        self.assertEqual(res.receta, "unir_al_final")

        segundo = ModeloGuionado([SUSURRAR, "INPUT: ['y']"])
        Taller(segundo, intentos=1, criticar_plan=False, mejora_minima=-10, aprendido=self.libro, usar_reglas=False).ejecutar(
            MODULO, "susurrar", ENTRADAS)
        prompt = segundo.peticiones[0]["usuario"]
        self.assertIn("A REAL example of this move that worked in this project", prompt)
        self.assertIn("str(p).upper() for p in palabras", prompt)  # el acierto de gritar, no el de susurrar

    def test_sin_exito_no_se_anota_nada(self):
        malo = ModeloGuionado(["```python\ndef gritar(palabras):\n    return ''\n```"])
        Taller(malo, intentos=1, criticar_plan=False, criticar_codigo=False, aprendido=self.libro, usar_reglas=False).ejecutar(
            MODULO, "gritar", ENTRADAS)
        self.assertFalse(self.libro.ruta.exists())


if __name__ == "__main__":
    unittest.main()

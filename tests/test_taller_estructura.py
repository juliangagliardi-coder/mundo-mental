"""Mutaciones de estructura: el crítico propone un texto con formato y el código lo deforma como lo haría la vida real."""
import unittest

from mundo_mental.taller import mutaciones_de_estructura, variaciones


class TestMutacionesDeEstructura(unittest.TestCase):
    def test_quita_prefijos_envuelve_en_bloques_y_pone_vinetas(self):
        ms = mutaciones_de_estructura("INPUT: ['a']\nINPUT: []\n")
        self.assertIn("['a']\n[]\n", ms)                      # sin «clave:»: líneas desnudas
        self.assertIn("```python\nINPUT: ['a']\nINPUT: []\n```", ms)
        self.assertIn("- INPUT: ['a']\n- INPUT: []\n", ms)
        self.assertIn("INPUT: ['a']\r\nINPUT: []\r\n", ms)
        self.assertNotIn("INPUT: ['a']\nINPUT: []\n", ms)     # nunca el mismo texto

    def test_texto_vacio_no_da_mutaciones(self):
        self.assertEqual(mutaciones_de_estructura(""), [])

    def test_las_variaciones_de_un_texto_incluyen_la_estructura(self):
        vs = variaciones(("INPUT: [1]\nINPUT: [2]\n", 1), cuantas=100)
        self.assertIn(("[1]\n[2]\n", 1), vs)
        self.assertIn(("INPUT: [1]\nINPUT: [2]\n", 0), vs)    # y los enteros también varían


if __name__ == "__main__":
    unittest.main()

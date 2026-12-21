"""Condiciones aprendidas de los contraejemplos: rasgos del sitio y molécula que solo se aplica donde es correcta."""
import ast
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "entrenamiento"))

from mundo_mental.moleculas import Molecula  # noqa: E402
from condiciones import aprender_condicion  # noqa: E402

# Lista → set: correcto si la lista solo se mide; incorrecto si se devuelve (cambia el tipo y el orden).
MOL = dict(antes="v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)",
           despues="v0 = set()\nfor v1 in v2:\n    if v1 not in v0:\n        v0.add(v1)")
CUENTA = '''def distintos(xs):
    vistos = []
    for x in xs:
        if x not in vistos:
            vistos.append(x)
    return len(vistos)
'''
DEVUELVE = CUENTA.replace("return len(vistos)", "return vistos").replace("distintos", "unicos")


def _fn(codigo):
    return ast.parse(codigo).body[0]


class TestCondiciones(unittest.TestCase):
    def test_rasgos_distinguen_medir_de_devolver(self):
        m = Molecula(**MOL)
        cuenta, devuelve = m.sitios(_fn(CUENTA))[0], m.sitios(_fn(DEVUELVE))[0]
        self.assertIn(("v0", "uso:len", True), cuenta)
        self.assertIn(("v0", "uso:return", False), cuenta)
        self.assertIn(("v0", "uso:return", True), devuelve)
        self.assertIn(("v2", "parametro", True), cuenta)

    def test_aprende_la_condicion_y_la_molecula_la_respeta(self):
        m = Molecula(**MOL)
        cond = aprender_condicion([m.sitios(_fn(CUENTA))[0]], [m.sitios(_fn(DEVUELVE))[0]])
        self.assertTrue(cond)
        prudente = Molecula(**MOL, condiciones=cond)
        self.assertEqual(prudente.ident, m.ident)  # la misma idea, más prudente
        self.assertTrue(prudente.aplicar(_fn(CUENTA)))
        self.assertFalse(prudente.aplicar(_fn(DEVUELVE)))
        self.assertTrue(m.aplicar(_fn(DEVUELVE)))  # sin condición, encaja (y rompería)

    def test_sin_aciertos_no_hay_condicion(self):
        self.assertEqual(aprender_condicion([], [{("v0", "parametro", True)}]), ())


if __name__ == "__main__":
    unittest.main()

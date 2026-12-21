"""Fase 3.3: criterio de adopción (equivalencia + mejora medible o menor complejidad)."""
import unittest

from mundo_mental.adopcion import Complejidad, CriterioAdopcion, decidir, medir_complejidad
from mundo_mental.evaluador import InformeEvaluacion


def informe(original, candidato, estado="equivalente"):
    return InformeEvaluacion(estado, casos_evaluados=10, tiempos_original=list(original), tiempos_candidato=list(candidato))


class TestDecidir(unittest.TestCase):
    def test_adopta_si_es_claramente_mas_rapido(self):
        d = decidir(informe([1.0] * 7, [0.5] * 7))
        self.assertTrue(d.adoptar)
        self.assertAlmostEqual(d.mejora, 0.5)
        self.assertEqual((d.victorias, d.rondas), (7, 7))

    def test_rechaza_si_no_es_equivalente_aunque_sea_rapido(self):
        d = decidir(informe([1.0] * 7, [0.1] * 7, estado="divergente"))
        self.assertFalse(d.adoptar)
        self.assertIn("No es equivalente", d.motivo)

    def test_rechaza_si_es_mas_lento(self):
        d = decidir(informe([1.0] * 7, [1.3] * 7))
        self.assertFalse(d.adoptar)
        self.assertIn("más lento", d.motivo)

    def test_rechaza_una_mejora_por_debajo_del_umbral(self):
        d = decidir(informe([1.0] * 7, [0.95] * 7))
        self.assertFalse(d.adoptar)
        self.assertIn("no llega al mínimo", d.motivo)

    def test_rechaza_una_mejora_inconsistente_entre_rondas(self):
        # mediana claramente mejor, pero solo gana 4 de 7 rondas
        d = decidir(informe([1.0] * 7, [0.5, 0.5, 0.5, 0.5, 1.2, 1.2, 1.2]))
        self.assertFalse(d.adoptar)
        self.assertIn("4/7", d.motivo)

    def test_adopta_si_reduce_complejidad_sin_perder_rendimiento(self):
        d = decidir(informe([1.0] * 7, [1.01] * 7), complejidad_original=Complejidad(6, 8), complejidad_candidato=Complejidad(2, 1))
        self.assertTrue(d.adoptar)
        self.assertTrue(d.reduce_complejidad)
        lento = decidir(informe([1.0] * 7, [1.2] * 7), complejidad_original=Complejidad(6, 8), complejidad_candidato=Complejidad(2, 1))
        self.assertFalse(lento.adoptar)

    def test_el_criterio_es_configurable(self):
        exigente = CriterioAdopcion(mejora_minima=0.6)
        self.assertFalse(decidir(informe([1.0] * 7, [0.5] * 7), exigente).adoptar)
        self.assertEqual(CriterioAdopcion().victorias_necesarias(7), 5)
        self.assertEqual(CriterioAdopcion().victorias_necesarias(3), 3)


class TestMedirComplejidad(unittest.TestCase):
    def test_mide_funciones_y_metodos(self):
        codigo = (
            "def f(xs):\n    for x in xs:\n        if x:\n            return x\n"
            "class A:\n    @staticmethod\n    def g():\n        return 1\n"
        )
        f = medir_complejidad(codigo, "f")
        self.assertGreater(f.total, medir_complejidad(codigo, "A.g").total)
        self.assertIsNone(medir_complejidad(codigo, "no_existe"))
        self.assertIsNone(medir_complejidad("def roto(:", "roto"))


if __name__ == "__main__":
    unittest.main()

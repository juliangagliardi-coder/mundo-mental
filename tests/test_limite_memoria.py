"""Un subproceso de evaluación que se come la memoria se detiene antes de dejar sin memoria al equipo (16-dic)."""
import unittest

import mundo_mental.evaluador as evaluador


def _glotona():
    bloques = []
    while True:
        bloques.append(bytearray(50 * 1024 * 1024))


def _sobria():
    return sum(range(1000))


class TestLimiteMemoria(unittest.TestCase):
    def test_se_detiene_al_pasar_el_limite(self):
        anterior = evaluador.LIMITE_MEMORIA_MB
        evaluador.LIMITE_MEMORIA_MB = 300
        try:
            estado, valor = evaluador.ejecutar_en_subproceso(_glotona, (), 30.0)
        finally:
            evaluador.LIMITE_MEMORIA_MB = anterior
        self.assertEqual(estado, "error")
        self.assertIn("MemoryError", valor)

    def test_lo_normal_no_se_toca(self):
        self.assertEqual(evaluador.ejecutar_en_subproceso(_sobria, (), 30.0), ("ok", 499500))


if __name__ == "__main__":
    unittest.main()


class TestEntradasReales(unittest.TestCase):
    def test_una_entrada_real_cuenta_aunque_el_sondeo_no_la_entienda(self):
        # Fraction: un tipo que el sondeo no sabe generar. Solo con entradas reales hay evidencia suficiente.
        from fractions import Fraction

        from mundo_mental.tipos import CasoPrueba
        fuente = "def triple(c):\n    return [c * 2 for _ in range(3)]\n"
        rapida = "def triple(c):\n    return [c * 2] * 3\n"
        casos = [CasoPrueba(entrada=(Fraction(i, 3),), descripcion=evaluador.ENTRADA_REAL) for i in range(10)]
        informe = evaluador.EvaluadorAislado(minimo_casos_validos=8).evaluar(fuente, rapida, "triple", casos,
                                                                             solo_validar=True)
        self.assertEqual(informe.estado, "equivalente", informe.error)

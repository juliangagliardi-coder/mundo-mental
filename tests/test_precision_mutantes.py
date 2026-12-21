"""Clasificación de los mutantes sin informe del juez (`entrenamiento/precision.py`)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class TestClasificacionDeMutantes(unittest.TestCase):
    def test_un_mutante_que_agota_la_memoria_cuenta_como_cazado_y_otro_error_no(self):
        from entrenamiento import precision

        memoria = "MemoryError: el subproceso pasó de 1500 MB y se detuvo (una entrada enorme no puede dejar sin memoria)"
        self.assertEqual(precision.etiqueta_de_limite("error", memoria), "memoria")
        self.assertIn("memoria", precision.ESTADOS_CAZADOS)
        self.assertEqual(precision.etiqueta_de_limite("error", "ValueError: otra cosa"), "error")
        self.assertNotIn("error", precision.ESTADOS_CAZADOS)
        self.assertEqual(precision.etiqueta_de_limite("timeout", None), "timeout")


if __name__ == "__main__":
    unittest.main()

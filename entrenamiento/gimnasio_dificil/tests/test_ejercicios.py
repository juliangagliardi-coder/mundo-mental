"""Comportamiento del gimnasio difícil: lo que cualquier versión optimizada debe conservar (con las trampas)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ejercicios as e  # noqa: E402


class TestDificil(unittest.TestCase):
    def test_comprimir_espacios(self):
        self.assertEqual(e.comprimir_espacios("a  b   c"), "a b c")
        self.assertEqual(e.comprimir_espacios("   a  b"), "   a b")

    def test_ultimo_indice(self):
        self.assertEqual(e.ultimo_indice([1, 2, 1, 3], 1), 2)
        self.assertEqual(e.ultimo_indice([1, 2], 5), -1)

    def test_sufijo_comun(self):
        self.assertEqual(e.sufijo_comun(["cantar", "bailar", "jugar"]), "ar")
        self.assertEqual(e.sufijo_comun([]), "")
        self.assertEqual(e.sufijo_comun(["a", ""]), "")

    def test_alternar_mayusculas(self):
        self.assertEqual(e.alternar_mayusculas("hola mundo"), "HoLa MuNdO")

    def test_contar_solapadas(self):
        self.assertEqual(e.contar_solapadas("aaaa", "aa"), 3)
        self.assertEqual(e.contar_solapadas("abc", ""), 0)

    def test_primer_repetido(self):
        self.assertEqual(e.primer_repetido([3, 1, 2, 1, 3]), 1)
        self.assertIsNone(e.primer_repetido([1, 2]))

    def test_quitar_consecutivos(self):
        self.assertEqual(e.quitar_consecutivos([1, 1, 2, 1]), [1, 2, 1])

    def test_rangos(self):
        self.assertEqual(e.rangos([1, 2, 3, 5, 7, 8]), "1-3,5,7-8")
        self.assertEqual(e.rangos([4, 4, 5]), "4-5")
        self.assertEqual(e.rangos([]), "")


if __name__ == "__main__":
    unittest.main()

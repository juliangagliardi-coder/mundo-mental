"""Contrato del gimnasio ciego: lo que cualquier versión optimizada debe conservar (con sus casos límite)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ejercicios as e  # noqa: E402


class TestCiego(unittest.TestCase):
    def test_primer_unico(self):
        self.assertEqual(e.primer_unico("aabcb"), 3)
        self.assertEqual(e.primer_unico("aa"), -1)
        self.assertEqual(e.primer_unico(""), -1)

    def test_diferencia_simetrica(self):
        self.assertEqual(e.diferencia_simetrica([1, 2, 2, 3], [3, 4, 4, 1, 5]), [2, 4, 5])
        self.assertEqual(e.diferencia_simetrica([], []), [])
        self.assertEqual(e.diferencia_simetrica([1, True], [1.0]), [])  # comparan con ==

    def test_suma_ventana_maxima(self):
        self.assertEqual(e.suma_ventana_maxima([1, -2, 3, 4, -1], 2), 7)
        self.assertEqual(e.suma_ventana_maxima([5], 1), 5)
        self.assertIsNone(e.suma_ventana_maxima([1, 2], 3))
        self.assertIsNone(e.suma_ventana_maxima([1, 2], 0))
        self.assertEqual(e.suma_ventana_maxima([-3, -1, -2], 1), -1)

    def test_pares_iguales(self):
        self.assertEqual(e.pares_iguales([1, 1, 1, 2, 2]), 4)
        self.assertEqual(e.pares_iguales([]), 0)

    def test_agrupar_por_longitud(self):
        r = e.agrupar_por_longitud(["sol", "a", "mar", "", "a"])
        self.assertEqual(list(r.items()), [(0, [""]), (1, ["a", "a"]), (3, ["sol", "mar"])])
        self.assertEqual(e.agrupar_por_longitud([]), {})

    def test_comunes_ordenados(self):
        self.assertEqual(e.comunes_ordenados([5, 1, 3, 3], [3, 5, 7]), [3, 5])
        self.assertEqual(e.comunes_ordenados([], [1]), [])

    def test_es_anagrama(self):
        self.assertTrue(e.es_anagrama("roma", "amor"))
        self.assertFalse(e.es_anagrama("Roma", "amor"))
        self.assertFalse(e.es_anagrama("aab", "abb"))
        self.assertTrue(e.es_anagrama("", ""))

    def test_invertir_cada_palabra(self):
        self.assertEqual(e.invertir_cada_palabra("  hola   mundo "), "aloh odnum")
        self.assertEqual(e.invertir_cada_palabra(""), "")

    def test_menores_a_la_derecha(self):
        self.assertEqual(e.menores_a_la_derecha([5, 2, 6, 1]), [2, 1, 1, 0])
        self.assertEqual(e.menores_a_la_derecha([2, 2]), [0, 0])
        self.assertEqual(e.menores_a_la_derecha([]), [])

    def test_colapsar_repetidos(self):
        self.assertEqual(e.colapsar_repetidos("aaabccd"), "abcd")
        self.assertEqual(e.colapsar_repetidos("abab"), "abab")
        self.assertEqual(e.colapsar_repetidos(""), "")

    def test_producto_maximo(self):
        self.assertEqual(e.producto_maximo([-10, -3, 1, 2]), 30)
        self.assertEqual(e.producto_maximo([3, 4, 5]), 20)
        self.assertIsNone(e.producto_maximo([7]))
        self.assertEqual(e.producto_maximo([-1, 0]), 0)

    def test_subcadenas_palindromas(self):
        self.assertEqual(e.subcadenas_palindromas("aaa"), 6)
        self.assertEqual(e.subcadenas_palindromas("abc"), 3)
        self.assertEqual(e.subcadenas_palindromas(""), 0)

    def test_suma_digitos(self):
        self.assertEqual(e.suma_digitos("a1b22c9"), 14)
        self.assertEqual(e.suma_digitos("sin"), 0)
        self.assertEqual(e.suma_digitos("٣"), 0)  # solo dígitos ASCII

    def test_union_ordenada(self):
        self.assertEqual(e.union_ordenada([3, 1, 3], [2, 1]), [1, 2, 3])
        self.assertEqual(e.union_ordenada([], []), [])

    def test_hay_tramo_suma_cero(self):
        self.assertTrue(e.hay_tramo_suma_cero([4, 2, -3, 1, 6]))
        self.assertTrue(e.hay_tramo_suma_cero([0]))
        self.assertFalse(e.hay_tramo_suma_cero([1, 2, 3]))
        self.assertFalse(e.hay_tramo_suma_cero([]))

    def test_palabra_mas_larga(self):
        self.assertEqual(e.palabra_mas_larga("el sol brilla y quema"), "brilla")
        self.assertEqual(e.palabra_mas_larga("ab cd"), "ab")
        self.assertEqual(e.palabra_mas_larga("   "), "")

    def test_ceros_al_final(self):
        self.assertEqual(e.ceros_al_final([0, 1, 0, 3, 12]), [1, 3, 12, 0, 0])
        self.assertEqual(e.ceros_al_final([0, 0]), [0, 0])
        self.assertEqual(e.ceros_al_final([]), [])

    def test_comprimir_lista(self):
        self.assertEqual(e.comprimir_lista([1, 1, 2, 1]), [[1, 2], [2, 1], [1, 1]])
        self.assertEqual(e.comprimir_lista([]), [])

    def test_mayoritarios_tercio(self):
        self.assertEqual(e.mayoritarios_tercio([3, 2, 3]), [3])
        self.assertEqual(e.mayoritarios_tercio([1, 2, 1, 2, 3]), [1, 2])
        self.assertEqual(e.mayoritarios_tercio([]), [])

    def test_pico(self):
        self.assertEqual(e.pico([1, 3, 2, 4, 1]), 1)
        self.assertEqual(e.pico([5, 1]), 0)
        self.assertEqual(e.pico([1, 1, 1]), -1)
        self.assertEqual(e.pico([7]), 0)
        self.assertEqual(e.pico([]), -1)


if __name__ == "__main__":
    unittest.main()

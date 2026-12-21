"""Contrato de los ejercicios: la suite que protege cada reforma del entrenamiento."""
import unittest

import ejercicios as e


class TestEjercicios(unittest.TestCase):
    def test_deduplicar(self):
        self.assertEqual(e.deduplicar([3, 1, 3, 2, 1]), [3, 1, 2])
        self.assertEqual(e.deduplicar([]), [])

    def test_interseccion(self):
        self.assertEqual(e.interseccion([3, 1, 3, 2], [2, 3, 3]), [3, 2])
        self.assertEqual(e.interseccion([1], []), [])

    def test_diferencia(self):
        self.assertEqual(e.diferencia([1, 2, 1, 3], [2]), [1, 1, 3])

    def test_contar_repetidos(self):
        self.assertEqual(e.contar_repetidos([1, 1, 2, 1]), 2)

    def test_frecuencias(self):
        self.assertEqual(list(e.frecuencias(["b", "a", "b"]).items()), [("b", 2), ("a", 1)])

    def test_mas_frecuente(self):
        self.assertEqual(e.mas_frecuente([2, 1, 1, 2]), 2)
        self.assertIsNone(e.mas_frecuente([]))

    def test_pares_que_suman_cero(self):
        self.assertEqual(e.pares_que_suman_cero([1, -1, 0, 0, -1]), 3)

    def test_hay_duplicados(self):
        self.assertTrue(e.hay_duplicados([1, 2, 1]))
        self.assertFalse(e.hay_duplicados([1, 2, 3]))

    def test_unir_con_comas(self):
        self.assertEqual(e.unir_con_comas(["a", "b"]), "a,b")
        self.assertEqual(e.unir_con_comas(["", "a"]), "a")

    def test_invertir_cadena(self):
        self.assertEqual(e.invertir_cadena("hola"), "aloh")

    def test_caracteres_unicos(self):
        self.assertEqual(e.caracteres_unicos("banana"), "ban")

    def test_acumulados(self):
        self.assertEqual(e.acumulados([1, 2, 3]), [1, 3, 6])
        self.assertEqual(e.acumulados([]), [])

    def test_primeros_unicos(self):
        self.assertEqual(e.primeros_unicos([3, 1, 3, 2]), [1, 2])

    def test_ordenar_burbuja(self):
        original = [3, -1, 2, 2]
        self.assertEqual(e.ordenar_burbuja(original), [-1, 2, 2, 3])
        self.assertEqual(original, [3, -1, 2, 2])

    def test_contar_palabras(self):
        self.assertEqual(list(e.contar_palabras("b a  b").items()), [("b", 2), ("a", 1)])

    def test_prefijo_comun(self):
        self.assertEqual(e.prefijo_comun(["flor", "flora", "flota"]), "flo")
        self.assertEqual(e.prefijo_comun([]), "")
        self.assertEqual(e.prefijo_comun(["", "a"]), "")

    def test_maximo(self):
        self.assertEqual(e.maximo([2, 9, 9, -1]), 9)
        self.assertIsNone(e.maximo([]))

    def test_contar_vocales(self):
        self.assertEqual(e.contar_vocales("Hola, Ana"), 4)


if __name__ == "__main__":
    unittest.main()

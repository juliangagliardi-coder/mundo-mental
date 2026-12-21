"""Contrato del gimnasio amplio: lo que cualquier versión optimizada debe conservar (con sus casos límite)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ejercicios as e  # noqa: E402


class TestAmplio(unittest.TestCase):
    def test_indices_de(self):
        self.assertEqual(e.indices_de([1, 2, 1, 3, 1], 1), [0, 2, 4])
        self.assertEqual(e.indices_de([], 1), [])
        self.assertEqual(e.indices_de([1, 1.0, True], 1), [0, 1, 2])

    def test_maximo_acumulado(self):
        self.assertEqual(e.maximo_acumulado([3, 1, 4, 1, 5]), [3, 3, 4, 4, 5])
        self.assertEqual(e.maximo_acumulado([]), [])
        self.assertEqual(e.maximo_acumulado([-2, -5]), [-2, -2])

    def test_segundo_mayor(self):
        self.assertEqual(e.segundo_mayor([5, 1, 5, 3]), 3)
        self.assertIsNone(e.segundo_mayor([2, 2]))
        self.assertIsNone(e.segundo_mayor([]))

    def test_agrupar_anagramas(self):
        self.assertEqual(e.agrupar_anagramas(["amor", "roma", "sol", "mora", "los", "amor"]),
                         [["amor", "roma", "mora", "amor"], ["sol", "los"]])
        self.assertEqual(e.agrupar_anagramas([]), [])

    def test_codificar_rachas(self):
        self.assertEqual(e.codificar_rachas("aaabcc"), "a3b1c2")
        self.assertEqual(e.codificar_rachas(""), "")
        self.assertEqual(e.codificar_rachas("abab"), "a1b1a1b1")

    def test_palabras_unicas(self):
        self.assertEqual(e.palabras_unicas("el sol y el mar  y"), ["el", "sol", "y", "mar"])
        self.assertEqual(e.palabras_unicas("   "), [])

    def test_invertir_palabras(self):
        self.assertEqual(e.invertir_palabras("  hola   mundo cruel "), "cruel mundo hola")
        self.assertEqual(e.invertir_palabras(""), "")

    def test_es_subsecuencia(self):
        self.assertTrue(e.es_subsecuencia("ace", "abcde"))
        self.assertFalse(e.es_subsecuencia("aec", "abcde"))
        self.assertTrue(e.es_subsecuencia("", "x"))
        self.assertFalse(e.es_subsecuencia("aa", "a"))

    def test_pares_con_suma(self):
        self.assertEqual(e.pares_con_suma([1, 2, 3, 2, 1], 3), 4)
        self.assertEqual(e.pares_con_suma([2, 2, 2], 4), 3)
        self.assertEqual(e.pares_con_suma([], 0), 0)

    def test_aplanar(self):
        self.assertEqual(e.aplanar([1, [2, 3], [], [[4]], "ab"]), [1, 2, 3, [4], "ab"])

    def test_fusionar_ordenadas(self):
        self.assertEqual(e.fusionar_ordenadas([1, 4, 9], [2, 3, 10]), [1, 2, 3, 4, 9, 10])
        self.assertEqual(e.fusionar_ordenadas([3, 1], []), [1, 3])

    def test_mediana(self):
        self.assertEqual(e.mediana([3, 1, 2]), 2)
        self.assertEqual(e.mediana([4, 1, 3, 2]), 2.5)
        self.assertIsNone(e.mediana([]))

    def test_menor_ausente(self):
        self.assertEqual(e.menor_ausente([3, 0, 1]), 2)
        self.assertEqual(e.menor_ausente([]), 0)
        self.assertEqual(e.menor_ausente([-1, 5]), 0)

    def test_racha_mas_larga(self):
        self.assertEqual(e.racha_mas_larga([1, 1, 2, 2, 2, 1]), 3)
        self.assertEqual(e.racha_mas_larga([]), 0)

    def test_parentesis_balanceados(self):
        self.assertTrue(e.parentesis_balanceados("a(b[c]{d})"))
        self.assertFalse(e.parentesis_balanceados("([)]"))
        self.assertFalse(e.parentesis_balanceados("(("))
        self.assertTrue(e.parentesis_balanceados(""))

    def test_mas_frecuentes(self):
        self.assertEqual(e.mas_frecuentes(["b", "a", "b", "c", "a", "d"], 2), ["b", "a"])
        self.assertEqual(e.mas_frecuentes([1, 2], 5), [1, 2])
        self.assertEqual(e.mas_frecuentes([1, 2], 0), [])
        self.assertEqual(e.mas_frecuentes([1, 2], -1), [])

    def test_es_palindromo(self):
        self.assertTrue(e.es_palindromo("Anita lava la tina"))
        self.assertFalse(e.es_palindromo("hola"))
        self.assertTrue(e.es_palindromo(""))

    def test_posiciones_por_caracter(self):
        self.assertEqual(list(e.posiciones_por_caracter("abca").items()), [("a", [0, 3]), ("b", [1]), ("c", [2])])

    def test_suma_de_unicos(self):
        self.assertEqual(e.suma_de_unicos([1, 2, 2, 3]), 4)
        self.assertEqual(e.suma_de_unicos([]), 0)

    def test_interseccion_multiple(self):
        self.assertEqual(e.interseccion_multiple([1, 2, 2, 3, 2], [2, 2, 4, 1]), [1, 2, 2])

    def test_ordenar_por_frecuencia(self):
        self.assertEqual(e.ordenar_por_frecuencia([3, 1, 1, 2, 3, 1]), [1, 3, 2])

    def test_subcadena_sin_repetir(self):
        self.assertEqual(e.subcadena_sin_repetir("abcabcbb"), 3)
        self.assertEqual(e.subcadena_sin_repetir("pwwkew"), 3)
        self.assertEqual(e.subcadena_sin_repetir(""), 0)

    def test_contar_inversiones(self):
        self.assertEqual(e.contar_inversiones([3, 1, 2]), 2)
        self.assertEqual(e.contar_inversiones([1, 1]), 0)

    def test_suma_maxima_contigua(self):
        self.assertEqual(e.suma_maxima_contigua([-2, 1, -3, 4, -1, 2, 1, -5, 4]), 6)
        self.assertEqual(e.suma_maxima_contigua([-3, -1]), -1)
        self.assertEqual(e.suma_maxima_contigua([]), 0)

    def test_repetidos_distintos(self):
        self.assertEqual(e.repetidos_distintos([1, 2, 1, 3, 2, 1]), 2)

    def test_cuadrados_ordenados(self):
        self.assertEqual(e.cuadrados_ordenados([-3, 1, 2]), [1, 4, 9])

    def test_mayoritario(self):
        self.assertEqual(e.mayoritario([2, 1, 2]), 2)
        self.assertIsNone(e.mayoritario([1, 2]))
        self.assertIsNone(e.mayoritario([]))

    def test_intercalar(self):
        self.assertEqual(e.intercalar([1, 2, 3], ["a", "b"]), [1, "a", 2, "b", 3])
        self.assertEqual(e.intercalar([1], ["a", "b", "c"]), [1, "a", "b", "c"])

    def test_quitar_valor(self):
        self.assertEqual(e.quitar_valor([1, 2, 1, 3], 1), [2, 3])

    def test_indice_equilibrio(self):
        self.assertEqual(e.indice_equilibrio([1, 7, 3, 6, 5, 6]), 3)
        self.assertEqual(e.indice_equilibrio([1, 2]), -1)
        self.assertEqual(e.indice_equilibrio([0]), 0)

    def test_veces_del_maximo(self):
        self.assertEqual(e.veces_del_maximo([3, 1, 3]), 2)
        self.assertEqual(e.veces_del_maximo([]), 0)

    def test_letras_mas_comunes(self):
        self.assertEqual(e.letras_mas_comunes("Hola, ala"), "a")
        self.assertEqual(e.letras_mas_comunes("abBA c"), "ab")
        self.assertEqual(e.letras_mas_comunes("123"), "")


if __name__ == "__main__":
    unittest.main()

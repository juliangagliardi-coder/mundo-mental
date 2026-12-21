"""Estrés dirigido: entradas con las que el ORIGINAL es lento, y la guarda de las entradas típicas."""
import random
import unittest

import pytest

from mundo_mental import estres
from mundo_mental.evaluador import EvaluadorAislado, InformeEvaluacion
from mundo_mental.tipos import CasoPrueba

ORIGINAL = '''
def menor_ausente(nums: list[int]) -> int:
    k = 0
    while k in nums:
        k += 1
    return k
'''
OPTIMO = '''
def menor_ausente(nums: list[int]) -> int:
    s = set(nums)
    k = 0
    while k in s:
        k += 1
    return k
'''


def _menor_ausente(nums):
    k = 0
    while k in nums:
        k += 1
    return k


def _balanceados(texto):
    solo = "".join(c for c in texto if c in "()[]{}")
    cambio = True
    while cambio:
        cambio = False
        for k in range(len(solo) - 1):
            if solo[k:k + 2] in ("()", "[]", "{}"):
                solo = solo[:k] + solo[k + 2:]
                cambio = True
                break
    return solo == ""


class TestBuscar(unittest.TestCase):
    def test_encuentra_el_camino_lento_de_una_busqueda(self):
        rng = random.Random(3)
        bases = [([rng.randint(-200, 200) for _ in range(400)],)]
        dirigidos = estres.buscar(_menor_ausente, bases, presupuesto_s=5)
        self.assertTrue(dirigidos)
        operadores = [d.split(":")[1].split(" ")[0] for d, _ in dirigidos]
        self.assertTrue({"cero_a_n", "cero_a_n_barajado"} & set(operadores), operadores)

    def test_usa_los_delimitadores_del_propio_codigo(self):
        self.assertEqual(estres.constantes_de('def f(t):\n    """Doc «x»."""\n    return t in "()[]"', "f"), "()[]")
        rng = random.Random(1)
        texto = "".join(rng.choices("abc de", k=300))
        dirigidos = estres.buscar(_balanceados, [(texto,)], constantes="()[]{}", presupuesto_s=5)
        operadores = {d.split(":")[1].split(" ")[0] for d, _ in dirigidos}
        self.assertTrue(operadores & {"anidados", "caracteres_del_codigo", "pares_seguidos"}, operadores)

    def test_respeta_las_anotaciones_y_el_tope_por_llamada(self):
        declaradas = [frozenset({"lista_enteros"})]
        for _, entrada in estres.buscar(_menor_ausente, [(list(range(-300, 300, 3)),)], declaradas=declaradas,
                                        presupuesto_s=3, tope_llamada_s=0.01):
            self.assertTrue(all(isinstance(x, int) for x in entrada[0]))

    def test_el_valor_buscado_presente_entra_aunque_no_ralentice(self):
        def ultimo(lista, x):
            e = -1
            for i in range(len(lista)):
                if lista[i] == x:
                    e = i
            return e
        rng = random.Random(5)
        dirigidos = estres.buscar(ultimo, [([rng.randint(-200, 200) for _ in range(400)], 9999)], presupuesto_s=5)
        self.assertIn("escalar_en_medio", {d.split(":")[1].split(" ")[0] for d, _ in dirigidos})
        self.assertNotIn("presente", estres.explicar([d.split(":", 1)[1] for d, _ in dirigidos]))

    def test_dos_argumentos_iguales_o_permutados(self):
        def anagrama(a, b):
            if len(a) != len(b):
                return False
            return all(a.count(c) == b.count(c) for c in a)
        rng = random.Random(2)
        bases = [("".join(rng.choices("abcdef", k=300)), "".join(rng.choices("abcdef", k=280)))]
        operadores = {d.split(":")[1].split(" ")[0] for d, _ in estres.buscar(anagrama, bases, presupuesto_s=5)}
        self.assertTrue(operadores & {"segundo_igual", "segundo_permutado"}, operadores)

    def test_sin_entradas_grandes_no_hace_nada(self):
        self.assertEqual(estres.buscar(_menor_ausente, [([1, 2, 3],)]), [])


class TestGuardaTipica(unittest.TestCase):
    def test_mucho_mas_lento_en_lo_tipico_no_es_mejora(self):
        # Peor caso 9 → 6,5 (ganancia modesta) y típico 2,5 veces más lento: no es una mejora.
        informe = InformeEvaluacion("equivalente", tiempos_original=[10.0] * 3, tiempos_candidato=[9.0] * 3,
                                    tiempos_original_tipico=[1.0] * 3, tiempos_candidato_tipico=[2.5] * 3)
        self.assertLess(informe.mejora, 0)
        informe.tiempos_candidato, informe.tiempos_candidato_tipico = [8.0] * 3, [1.5] * 3  # algo más lento: vale
        self.assertAlmostEqual(informe.mejora, 0.2)

    def test_con_una_ganancia_enorme_en_el_peor_caso_se_tolera_mas(self):
        # Peor caso: 9 → 0,3 (−97 %); típico: 1 → 2,5 (2,5 veces más lento): se adopta. Con 4,5 veces, no.
        informe = InformeEvaluacion("equivalente", tiempos_original=[10.0] * 3, tiempos_candidato=[2.8] * 3,
                                    tiempos_original_tipico=[1.0] * 3, tiempos_candidato_tipico=[2.5] * 3)
        self.assertGreater(informe.mejora_dirigida, 0.9)
        self.assertAlmostEqual(informe.mejora, 0.72)
        informe.tiempos_candidato, informe.tiempos_candidato_tipico = [4.8] * 3, [4.5] * 3
        self.assertLess(informe.mejora, 0)

    def test_sin_estres_dirigido_la_mejora_es_la_de_siempre(self):
        informe = InformeEvaluacion("equivalente", tiempos_original=[4.0] * 3, tiempos_candidato=[1.0] * 3)
        self.assertIsNone(informe.mejora_tipica)
        self.assertAlmostEqual(informe.mejora, 0.75)


@pytest.mark.lento
class TestEnElEvaluador(unittest.TestCase):
    def test_la_version_optima_se_ve_gracias_al_estres_dirigido(self):
        rng = random.Random(7)
        casos = [CasoPrueba(entrada=([rng.randint(-200, 200) for _ in range(rng.randint(0, 30))],)) for _ in range(30)]
        casos += [CasoPrueba(entrada=([rng.randint(-200, 200) for _ in range(400)],), es_estres=True)]
        # La mejora sale de tiempos reales: con el equipo cargado (otra suite, un entrenamiento) la guarda de las
        # entradas típicas, que miden microsegundos, puede dar ruido, o la evaluación pasarse del límite. Se repite
        # hasta tres veces; la última medida es la que se comprueba, con las mismas exigencias de siempre.
        for _ in range(3):
            informe = EvaluadorAislado(tiempo_limite_s=120, rondas=3, presupuesto_benchmark_s=2).evaluar(
                ORIGINAL, OPTIMO, "menor_ausente", casos)
            if informe.estado == "equivalente" and informe.estres_dirigido and informe.mejora > 0.5:
                break
        self.assertEqual(informe.estado, "equivalente", informe.resumen())
        self.assertTrue(informe.estres_dirigido)
        self.assertGreater(informe.mejora, 0.5, informe.resumen())


if __name__ == "__main__":
    unittest.main()

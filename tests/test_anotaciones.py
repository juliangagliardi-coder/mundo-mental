"""Las anotaciones de tipo del original acotan el contrato que comprueba el evaluador."""
from __future__ import annotations

import unittest
from typing import Dict, List, Optional, Sequence

import pytest

from mundo_mental.evaluador import EvaluadorAislado
from mundo_mental.sondeo import familias_declaradas, respeta_anotaciones
from mundo_mental.tipos import CasoPrueba


def _firmas(texto: str, xs: List[int], nombres: Sequence[str], d: Dict[str, int], x: float,
            o: Optional[str], libre, lista: list, opcional: int = 0):
    return None


def _mal_anotada(x):
    return x


_mal_anotada.__annotations__ = {"x": "NoExiste"}  # una anotación que no se puede resolver


ORIGINAL = '''
def invertir(texto{anotacion}):
    resultado = ""
    for c in texto:
        resultado = c + resultado
    return resultado
'''
CANDIDATO = '''
def invertir(texto{anotacion}):
    return texto[::-1]
'''


class TestFamiliasDeclaradas(unittest.TestCase):
    def test_traduce_las_anotaciones_a_familias(self):
        self.assertEqual(familias_declaradas(_firmas), [
            {"cadena"}, {"lista_enteros"}, {"lista_cadenas"}, {"diccionario"}, {"flotante", "entero"},
            {"cadena"}, None, {"lista_enteros", "lista_cadenas"},
        ])

    def test_anotaciones_irresolubles_no_restringen_nada(self):
        self.assertEqual(familias_declaradas(_mal_anotada), [])
        self.assertTrue(respeta_anotaciones((["a"],), []))

    def test_respeta_anotaciones(self):
        declaradas = familias_declaradas(_firmas)[:2]
        self.assertTrue(respeta_anotaciones(("hola", [1, 2]), declaradas))
        self.assertTrue(respeta_anotaciones(("", []), declaradas))  # la lista vacía encaja en cualquier lista
        self.assertFalse(respeta_anotaciones(([""], [1]), declaradas))


@pytest.mark.lento
class TestEvaluadorConAnotaciones(unittest.TestCase):
    def evaluar(self, anotacion):
        evaluador = EvaluadorAislado(tiempo_limite_s=60, rondas=3, presupuesto_benchmark_s=2)
        casos = [CasoPrueba(entrada=("",)), CasoPrueba(entrada=([""],))]
        return evaluador.evaluar(ORIGINAL.format(anotacion=anotacion), CANDIDATO.format(anotacion=anotacion),
                                 "invertir", casos)

    def test_sin_anotacion_el_duck_typing_del_original_cuenta_como_contrato(self):
        informe = self.evaluar("")
        self.assertEqual(informe.estado, "divergente", informe.resumen())

    def test_con_anotacion_str_las_listas_quedan_fuera_y_se_adopta(self):
        informe = self.evaluar(": str")
        self.assertTrue(informe.equivalente, informe.resumen())
        self.assertGreater(informe.casos_fuera_de_contrato, 0)


if __name__ == "__main__":
    unittest.main()


def test_estres_anidado_sin_cadenas_largas():
    """Con `list[list[int]]`, las cadenas hacen de listas interiores: el estrés no usa las de prefijo largo (480
    cadenas de ~80 caracteres eran 38 000 elementos aplanados y el original tardaba 51 s por llamada)."""
    from mundo_mental.sondeo import sondear

    def f(filas: list[list[int]], k: int) -> list:
        return [x for fila in filas for x in fila][:k]

    casos = [c for c in sondear(f, 1).casos if c.es_estres]
    assert casos
    for c in casos:
        assert sum(len(fila) for fila in c.entrada[0]) < 5000

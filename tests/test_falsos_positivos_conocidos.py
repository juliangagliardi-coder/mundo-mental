"""Falsos positivos reales que el juez aceptó alguna vez en la librería estándar: siguen rechazados.

Cada caso toma la función de la stdlib del Python en uso, le aplica el cambio que el entrenamiento propuso y comprueba que
el juez NO lo da por equivalente (con el módulo real como contexto, igual que `entrenamiento/librerias.py`).
"""
import ast
import sys
import sysconfig
import unittest
from pathlib import Path

import pytest

from mundo_mental.evaluador import EvaluadorAislado, copias_defensivas

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

STDLIB = Path(sysconfig.get_paths()["stdlib"])


def _funcion(modulo: str, nombre: str):
    texto = (STDLIB / f"{modulo}.py").read_text(encoding="utf-8")
    for nodo in ast.parse(texto).body:
        if isinstance(nodo, ast.FunctionDef) and nodo.name == nombre:
            return STDLIB / f"{modulo}.py", texto, ast.get_source_segment(texto, nodo)
    raise AssertionError(f"{modulo}.{nombre} no existe en este Python")


def _evaluar(modulo: str, nombre: str, antes: str, despues: str, **opciones):
    archivo, texto, codigo = _funcion(modulo, nombre)
    assert antes in codigo, f"el código de {modulo}.{nombre} cambió: {antes!r}"
    candidata = codigo.replace(antes, despues, 1)
    return EvaluadorAislado(tiempo_limite_s=120).evaluar(
        texto, texto.replace(codigo, candidata, 1), nombre, [], ruta_modulo=archivo, paquete="",
        comprobar_no_hasheables=True, impedir_efectos=True, **opciones)


class TestCopiasDefensivas(unittest.TestCase):
    def test_cuenta_las_formas_de_copiar_un_argumento(self):
        fuente = ("def f(a, b, c, d):\n    a = list(a)\n    b = b.copy()\n    c = c[:]\n    d = sorted(d)\n"
                  "    return a, b, c, d, a[1:], list(range(3))\n")
        self.assertEqual(copias_defensivas(fuente, "f"), 4)
        self.assertEqual(copias_defensivas("def g(x):\n    return x\n", "g"), 0)
        self.assertEqual(copias_defensivas("class A:\n    def m(s, x):\n        return list(x)\n", "A.m"), 1)


@pytest.mark.lento
class TestFalsosPositivosConocidos(unittest.TestCase):
    def test_typing_deduplicate_unhashable_con_fromkeys(self):
        # Los elementos no hashables (listas, diccionarios) son la razón de ser de la función.
        informe = _evaluar("typing", "_deduplicate_unhashable", "new_unhashable = []\n    for t in unhashable_params:\n"
                           "        if t not in new_unhashable:\n            new_unhashable.append(t)\n    return new_unhashable",
                           "return list(dict.fromkeys(unhashable_params))")
        self.assertEqual(informe.estado, "divergente", informe.resumen())

    def test_getopt_sin_la_copia_de_longopts(self):
        # Con un iterador de un solo uso, `longopts = longopts` lo agota en la primera opción larga.
        informe = _evaluar("getopt", "getopt", "longopts = list(longopts)", "longopts = longopts")
        self.assertEqual(informe.estado, "divergente", informe.resumen())
        self.assertIn("copia defensiva", informe.error)

    def test_types_resolve_bases_sin_la_copia_de_bases(self):
        # Sin la copia, la función modificaría la lista de quien la llama.
        informe = _evaluar("types", "resolve_bases", "new_bases = list(bases)", "new_bases = bases")
        self.assertEqual(informe.estado, "divergente", informe.resumen())
        self.assertIn("copia defensiva", informe.error)

    def test_operator_length_hint_real_no_se_puede_juzgar_pero_nunca_se_adopta(self):
        # `operator.py` termina con `from _operator import *`: la función que queda es la de C, no el `def`.
        informe = _evaluar("operator", "length_hint", "try:\n        return len(obj)\n    except TypeError:\n        pass",
                           "n = len(obj)\n    if n >= 0:\n        return n")
        self.assertEqual(informe.estado, "error_original", informe.resumen())

    def test_operator_length_hint_con_len_sin_guarda_y_con_iteradores(self):
        # El `def` aislado (sin el `import *` de C): `len(obj)` delante de todo rompe lo que no tiene longitud, que el
        # original sí admite (iteradores, enteros...).
        _, _, codigo = _funcion("operator", "length_hint")
        candidata = codigo.replace("try:\n        return len(obj)\n    except TypeError:\n        pass",
                                   "n = len(obj)\n    if n >= 0:\n        return n", 1)
        self.assertNotEqual(candidata, codigo)
        informe = EvaluadorAislado(tiempo_limite_s=120).evaluar(codigo, candidata, "length_hint", [],
                                                                comprobar_no_hasheables=True, impedir_efectos=True)
        self.assertEqual(informe.estado, "divergente", informe.resumen())


if __name__ == "__main__":
    unittest.main()

"""Antiunificación de moléculas: dos ideas con expresiones distintas se funden en una regla con huecos."""
import ast
import unittest

from mundo_mental.generalizacion import MoleculaGeneral, antiunificar

CONTAR_COUNT = ("v0 = {}\nfor v1 in v2:\n    if v1 not in v0:\n        v0[v1] = v2.count(v1)",
                "v0 = {}\nfor v1 in v2:\n    v0[v1] = v0.get(v1, 0) + 1")
CONTAR_LISTA = ("v0 = {}\nfor v1 in v2:\n    if v1 not in v0:\n        v0[v1] = len([v3 for v3 in v2 if v3 == v1])",
                "v0 = {}\nfor v1 in v2:\n    v0[v1] = v0.get(v1, 0) + 1")
CON_SUM = '''def f(palabras):
    res = {}
    for p in palabras:
        if p not in res:
            res[p] = sum(1 for q in palabras if q == p)
    return res'''


def _fn(codigo):
    return ast.parse(codigo).body[0]


class TestGeneralizacion(unittest.TestCase):
    def test_funde_dos_ideas_y_cubre_una_tercera_forma(self):
        g = antiunificar(*CONTAR_COUNT, *CONTAR_LISTA)
        self.assertIsNotNone(g)
        self.assertIn("h0", g.antes)
        fn = _fn(CON_SUM)
        self.assertTrue(g.aplicar(fn))
        texto = ast.unparse(fn)
        self.assertIn("res.get(p, 0) + 1", texto)
        self.assertNotIn("sum(", texto)
        espacio = {}
        exec(texto, espacio)
        self.assertEqual(espacio["f"](["a", "b", "a"]), {"a": 2, "b": 1})

    def test_un_hueco_casa_siempre_con_la_misma_expresion(self):
        g = MoleculaGeneral("v0 = h0 + h0", "v0 = 2 * h0")
        self.assertTrue(g.aplicar(_fn("def f(x):\n    y = x[1] + x[1]\n    return y")))
        self.assertFalse(g.aplicar(_fn("def f(x):\n    y = x[1] + x[2]\n    return y")))

    def test_no_generaliza_lo_que_no_comparte_estructura(self):
        self.assertIsNone(antiunificar("v0 = 1", "v0 = 2", "for v0 in v1:\n    pass", "pass"))
        self.assertIsNone(antiunificar(*CONTAR_COUNT, *CONTAR_COUNT))  # dos iguales: nada que generalizar

    def test_las_variables_se_emparejan_de_forma_biyectiva(self):
        g = MoleculaGeneral("v0 = v1 + v2", "v0 = v2 + v1")
        self.assertFalse(g.aplicar(_fn("def f(a):\n    b = a + a\n    return b")))


if __name__ == "__main__":
    unittest.main()


class TestCabeceraDeNacer(unittest.TestCase):
    def test_el_modulo_generado_por_nacer_se_puede_importar(self):
        # Regresión (16-dic): una constante acabó dentro de la cabecera y el módulo generado no habría importado,
        # apagando en silencio todas las neuronas aprendidas.
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "entrenamiento"))
        import nacer
        exec(compile(nacer.CABECERA + "\nAPRENDIDAS = {}\n", "<cabecera>", "exec"), {})


class TestReglaExpresion(unittest.TestCase):
    def test_reescribe_una_subexpresion_con_hueco(self):
        from mundo_mental.generalizacion import ReglaExpresion
        regla = ReglaExpresion("max([v0 for v1, v0 in enumerate(h0) if v0 not in h0[:v1]], default=None)",
                               "max(h0, default=None)")
        fn = _fn("def f(datos):\n    return max([x for i, x in enumerate(datos) if x not in datos[:i]], default=None)")
        self.assertTrue(regla.aplicar(fn))
        self.assertEqual(ast.unparse(fn).splitlines()[-1].strip(), "return max(datos, default=None)")
        self.assertFalse(regla.aplicar(_fn("def f(d):\n    return max(d)")))


class TestMutantes(unittest.TestCase):
    def test_un_mutante_pone_hueco_en_lo_compartido(self):
        from mundo_mental.generalizacion import mutantes_con_hueco
        antes = "v0 = []\nfor v1 in v2:\n    if v1 * 2 not in v0:\n        v0.append(v1 * 2)"
        despues = "v0 = list(dict.fromkeys((v1 * 2 for v1 in v2)))"
        mutantes = mutantes_con_hueco(antes, despues)
        self.assertTrue(mutantes)
        self.assertEqual(mutantes_con_hueco(*CONTAR_COUNT), [])  # nada compartido: ningún mutante
        for m in mutantes:  # el hueco siempre está en los dos lados
            self.assertIn("h0", m.antes)
            self.assertIn("h0", m.despues)

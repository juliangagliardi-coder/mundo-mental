"""Escalada con ediciones pequeñas: el 3B edita líneas de una versión verificada y nunca se pierde lo ganado."""
import unittest

from mundo_mental.escalada import aplicar, escalar, numerar, parsear_ediciones
from mundo_mental.modelos import ModeloGuionado
from mundo_mental.taller import Taller

LENTA = "def f(xs):\n    r = []\n    for x in xs:\n        r = r + [x * 2]\n    return r\n"


class TestMinilenguajeDeEdiciones(unittest.TestCase):
    def test_reemplazar_insertar_y_borrar_con_la_numeracion_original(self):
        e = parsear_ediciones("REPLACE 4: r.append(x * 2)\nINSERT AFTER 2: n = 0\nprosa\nDELETE 99")
        self.assertEqual([x.tipo for x in e], ["REPLACE", "INSERT AFTER", "DELETE"])
        nuevo = aplicar(LENTA, e[:2])
        self.assertIn("        r.append(x * 2)", nuevo)   # hereda la sangría de la línea 4
        self.assertIn("    n = 0", nuevo)
        self.assertIsNone(aplicar(LENTA, e))               # la línea 99 no existe
        self.assertIsNone(aplicar(LENTA, parsear_ediciones("REPLACE 3: for x in xs")))  # no compila
        self.assertTrue(numerar(LENTA).startswith(" 1| def f(xs):"))


class TestEscalada(unittest.TestCase):
    def test_acepta_lo_que_mejora_y_descarta_lo_que_rompe(self):
        respuestas = iter(["REPLACE 4: r.append(x * 3)", "REPLACE 4: r.append(x * 2)", "DELETE 2"])

        def evaluar(codigo):
            ns = {}
            exec(codigo, ns)
            try:
                equivalente = ns["f"]([1, 2]) == [2, 4]
            except NameError:  # DELETE 2 borra `r = []`
                equivalente = False
            return equivalente, (0.5 if "append" in codigo else 0.0), "" if equivalente else "distinto"

        res = escalar(LENTA, 0.0, lambda s, u: next(respuestas), evaluar, pasos=3)
        self.assertTrue(res.mejorado)
        self.assertIn("r.append(x * 2)", res.codigo)
        self.assertEqual(res.mejora, 0.5)
        self.assertEqual([p.get("aceptada", False) for p in res.pasos], [False, True, False])


class TestPulidoEnElTaller(unittest.TestCase):
    def test_desde_el_escalon_verificado_una_edicion_lo_convierte_en_exito(self):
        modulo = "def f(xs: list) -> list:\n    r = []\n    for x in xs:\n        r = r + [x * 2]\n    return r\n"
        lento = "```python\ndef f(xs):\n    import time\n    time.sleep(0.0004)\n    return [x * 2 for x in xs]\n```"
        modelo = ModeloGuionado(["1. comprehension\n2. map\n3. loop\n", lento, "INPUT: [1]", "DELETE 3"])
        entradas = [([i for i in range(n)],) for n in range(0, 200, 7)]
        res = Taller(modelo, intentos=1, criticar_plan=False, usar_recetas=False, usar_reglas=False,
                     ensamble=[(True, False, 0.7)], pasos_escalada=1).ejecutar(modulo, "f", entradas)
        self.assertTrue(res.exito, res.resumen())
        self.assertNotIn("sleep", res.codigo)
        self.assertTrue(any(p.get("papel") == "escalada" for p in res.pasos))


if __name__ == "__main__":
    unittest.main()

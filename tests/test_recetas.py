"""Recetario: el código reconoce patrones lentos en el AST y da al modelo la transformación concreta."""
import unittest

from mundo_mental.recetas import RECETAS, recetas_aplicables


def nombres(codigo: str):
    return [r.nombre for r in recetas_aplicables(codigo)]


class TestRecetas(unittest.TestCase):
    def test_concatenar_texto_en_bucle(self):
        self.assertIn("unir_al_final", nombres("def f(xs):\n    s = ''\n    for x in xs:\n        s += x\n    return s\n"))

    def test_prefijo_letra_a_letra_usa_la_receta_especifica(self):
        codigo = ("def f(a):\n    r = ''\n    for i in range(len(a)):\n        r = r + a[i]\n    return r\n")
        self.assertIn("cortar_en_vez_de_acumular", nombres(codigo))
        self.assertNotIn("unir_al_final", nombres(codigo))

    def test_pertenencia_en_lista_y_bucles_anidados(self):
        codigo = "def f(xs):\n    out = []\n    for x in xs:\n        for y in xs:\n            if y in out:\n                pass\n"
        self.assertTrue({"conjunto_para_pertenencia", "un_solo_recorrido"} <= set(nombres(codigo)))

    def test_codigo_ya_rapido_o_invalido_no_tiene_recetas(self):
        self.assertEqual(nombres("def f(xs):\n    return ','.join(xs)\n"), [])
        self.assertEqual(nombres("def f(:"), [])

    def test_cada_receta_trae_plan_y_ejemplo_de_otro_problema(self):
        for r in RECETAS:
            self.assertIn("BEFORE", r.ejemplo)
            self.assertIn("AFTER", r.ejemplo)
            self.assertIn("DIFFERENT function", r.texto())


class TestEmpujarAC(unittest.TestCase):
    def test_bucle_de_busqueda_se_lleva_a_metodos_en_c(self):
        codigo = "def f(xs, v):\n    r = -1\n    for i in range(len(xs)):\n        if xs[i] == v:\n            r = i\n    return r\n"
        self.assertEqual(nombres(codigo)[0], "empujar_a_c")

    def test_un_bucle_con_mas_trabajo_no_es_una_busqueda(self):
        codigo = "def f(xs):\n    t = 0\n    for x in xs:\n        if x == 1:\n            t += 1\n        t += 2\n    return t\n"
        self.assertNotIn("empujar_a_c", nombres(codigo))


if __name__ == "__main__":
    unittest.main()


class TestRecetaBisect(unittest.TestCase):
    def test_detecta_pares_comparados_por_orden(self):
        from mundo_mental.recetas import recetas_aplicables
        inversiones = ("def f(nums):\n    t = 0\n    for i in range(len(nums)):\n        for j in range(i + 1, len(nums)):\n"
                       "            if nums[i] > nums[j]:\n                t += 1\n    return t\n")
        self.assertIn("ordenados_con_bisect", [r.nombre for r in recetas_aplicables(inversiones)])
        iguales = inversiones.replace("nums[i] > nums[j]", "nums[i] == nums[j]")
        self.assertNotIn("ordenados_con_bisect", [r.nombre for r in recetas_aplicables(iguales)])

    def test_el_ejemplo_de_la_receta_es_correcto(self):
        import random
        from mundo_mental.recetas import RECETAS
        receta = next(r for r in RECETAS if r.nombre == "ordenados_con_bisect")
        antes, despues = receta.ejemplo.split("AFTER:\n")
        cuerpo_antes = antes.split("\n", 1)[1]
        ns = {}
        exec("def lento(xs):\n" + cuerpo_antes + "\ndef rapido(xs):\n" + despues, ns)
        rng = random.Random(4)
        for _ in range(300):
            xs = [rng.randint(-3, 3) for _ in range(rng.randint(0, 10))]
            self.assertEqual(ns["lento"](xs), ns["rapido"](xs))


def test_recetas_de_los_atascados_de_diciembre():
    from mundo_mental.recetas import recetas_aplicables
    pico = ("def pico(nums):\n    for i in range(len(nums)):\n        izq = nums[:i]\n        der = nums[i + 1:]\n"
            "        if (not izq or izq[-1] < nums[i]) and (not der or der[0] < nums[i]):\n            return i\n"
            "    return -1\n")
    nombres = [r.nombre for r in recetas_aplicables(pico)]
    assert nombres.index("indices_en_vez_de_rebanadas") < nombres.index("iterar_directo")
    pal = ("def f(t):\n    n = 0\n    for i in range(len(t)):\n        for j in range(i + 1, len(t) + 1):\n"
           "            s = t[i:j]\n            if s == s[::-1]:\n                n += 1\n    return n\n")
    assert recetas_aplicables(pal)[0].nombre == "expandir_desde_el_centro"
    assert "indices_en_vez_de_rebanadas" not in [r.nombre for r in recetas_aplicables(
        "def f(xs):\n    return [x for x in xs]\n")]

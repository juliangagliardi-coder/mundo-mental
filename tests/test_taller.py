"""Taller: papeles cortos para un modelo pequeño, con un crítico que solo puntúa con entradas ejecutables."""
import unittest

from mundo_mental.modelos import ModeloGuionado
from mundo_mental.taller import (GRAMATICA_ENTRADAS, Taller, elegir_ejemplos, lineas_cambiadas, literal_ampliado,
                                 parsear_entradas, variaciones)


class TestEnsamble(unittest.TestCase):
    def test_si_un_critico_no_rompe_prueba_el_siguiente_encuadre(self):
        tramposo = ("```python\ndef unir_con_comas(partes):\n    if partes == ['zz', 'top']:\n        return 'x'\n"
                    + BUENO_ESCALON.split("\n", 2)[2])
        modelo = ModeloGuionado(["Use join.", tramposo, "INPUT: ['nada']", "INPUT: ['zz', 'top']", BUENO_ESCALON,
                                 "INPUT: ['q']"])
        res = Taller(modelo, intentos=2, criticar_plan=False, usar_recetas=False, mejora_minima=-10,
                     ensamble=[(True, False, 0.7), (False, True, 0.9)]).ejecutar(
            MODULO_ESCALON, "unir_con_comas", ENTRADAS_ESCALON)
        self.assertTrue(res.exito, res.resumen())
        self.assertIn("Valid inputs look like this", modelo.peticiones[2]["usuario"])     # 1.º: con ejemplos
        self.assertNotIn("Valid inputs look like this", modelo.peticiones[3]["usuario"])  # 2.º: otro encuadre
        self.assertEqual(modelo.peticiones[3]["temperatura"], 0.9)
        self.assertIn("must return 'zz,top'", modelo.peticiones[4]["usuario"])


class TestEscalonVerificado(unittest.TestCase):
    def test_una_version_correcta_pero_lenta_es_el_punto_de_partida_del_siguiente_intento(self):
        lento = ("```python\ndef unir_con_comas(partes):\n    import time\n    time.sleep(0.0003)\n"
                 + BUENO_ESCALON.split("\n", 2)[2])
        modelo = ModeloGuionado(["Use join.", lento, "INPUT: ['q']", BUENO_ESCALON, "INPUT: ['r']"])
        res = Taller(modelo, intentos=2, criticar_plan=False, usar_recetas=False).ejecutar(
            MODULO_ESCALON, "unir_con_comas", ENTRADAS_ESCALON)
        segundo_obrero = modelo.peticiones[3]["usuario"]
        self.assertIn("VERIFIED CORRECT", segundo_obrero)
        self.assertIn("time.sleep(0.0003)", segundo_obrero)  # parte de la versión correcta, no del original
        self.assertTrue(any(p.get("papel") == "escalon" for p in res.pasos))

    def test_una_regla_correcta_pero_insuficiente_es_el_primer_escalon(self):
        modulo = ("def dedup(xs: list) -> list:\n    out = []\n    for x in xs:\n        if x not in out:\n"
                  "            out.append(x)\n    return out\n")
        entradas = [([i % 50 for i in range(n * 7)],) for n in range(40)]
        modelo = ModeloGuionado(["Use a set.", "```python\ndef dedup(xs: list) -> list:\n    return xs\n```"])
        res = Taller(modelo, intentos=1, criticar_plan=False, criticar_codigo=False, usar_recetas=False,
                     mejora_minima=5).ejecutar(modulo, "dedup", entradas)  # nada llega al +500 %: solo escalón
        self.assertFalse(res.exito)
        self.assertTrue(any(p.get("origen") == "regla" for p in res.pasos), res.pasos)
        obrero = next(p["usuario"] for p in modelo.peticiones if "Plan:" in p["usuario"])
        self.assertIn("VERIFIED CORRECT", obrero)
        # De una regla (escrita, neurona `_m_v<k>` o regla general `_g_v<k>`), no del original. Las candidatas ganan la medición
        # con ahorros casi idénticos (0,93-0,95): quién queda primero depende del ruido, así que valen todas.
        self.assertRegex(obrero, r"dict\.fromkeys|_out_vistos|_g_v\d|_m_v\d")


class TestMinilenguaje(unittest.TestCase):
    def test_entradas_largas_escritas_en_corto(self):
        self.assertEqual(len(literal_ampliado("'def f():\\n' + '    x = 1\\n' * 900")), 9009)
        self.assertEqual(literal_ampliado("[0] * 3 + [1]"), [0, 0, 0, 1])
        self.assertEqual(parsear_entradas("INPUT: ('ab' * 2, 1)", 2), [("abab", 1)])

    def test_solo_literales_y_con_tope(self):
        for malo in ("'a' * 10**9", "'' * 10**30", "[] * 99999999999999999999", "__import__('os')", "'a' * 999999", "[1] + 'a'", "().__class__", "x"):
            with self.assertRaises((ValueError, SyntaxError)):
                literal_ampliado(malo)


class TestDiff(unittest.TestCase):
    def test_solo_las_lineas_cambiadas(self):
        a = "def f(xs):\n    if xs[0] > 1:\n        return 1\n    return 0\n"
        b = "def f(xs):\n    if xs[0] >= 1:\n        return 1\n    return 0\n"
        self.assertEqual(lineas_cambiadas(a, b), "-     if xs[0] > 1:\n+     if xs[0] >= 1:")

    def test_reescritura_completa_o_invalida_no_da_diff(self):
        a = "def f(xs):\n" + "".join(f"    x{i} = {i}\n" for i in range(10)) + "    return 0\n"
        b = "def f(xs):\n" + "".join(f"    y{i} = {i}\n" for i in range(10)) + "    return 1\n"
        self.assertIsNone(lineas_cambiadas(a, b))
        self.assertIsNone(lineas_cambiadas(a, "def f(:"))

MODULO = '''def unir_con_comas(partes: list) -> str:
    """Une con comas; ojo: no pone coma mientras el texto acumulado siga vacío."""
    texto = ""
    for p in partes:
        if texto:
            texto += ","
        texto += str(p)
    return texto
'''

MALO = "```python\ndef unir_con_comas(partes):\n    return ','.join(str(p) for p in partes)\n```"
BUENO = ("```python\ndef unir_con_comas(partes):\n    ps = [str(p) for p in partes]\n    i = 0\n"
         "    while i < len(ps) and not ps[i]:\n        i += 1\n    return ','.join(ps[i:])\n```")
ENTRADAS = [(["a", "b"],), (["x", "y", "z"],), (["uno"],), ([],), (["a", "b", "c", "d"],)] + \
           [([f"p{i}" for i in range(n)],) for n in range(2, 30)]


class TestParsear(unittest.TestCase):
    def test_lineas_input_con_prosa_alrededor(self):
        texto = "Sure! Here are attacks:\nINPUT: ['', 'a']\n- INPUT: []\nThis one is nasty:\nINPUT: [',x', '']\n"
        self.assertEqual(parsear_entradas(texto, 1), [(["", "a"],), ([],), ([",x", ""],)])

    def test_varios_parametros_y_formas_de_llamada(self):
        texto = "INPUT: ([1, 2], 3)\nINPUT: f([4], 5)\nINPUT: [1]\nINPUT: no es python"
        self.assertEqual(parsear_entradas(texto, 2), [([1, 2], 3), ([4], 5)])

    def test_sin_duplicados_y_con_maximo(self):
        self.assertEqual(len(parsear_entradas("INPUT: 1\nINPUT: 1\nINPUT: 2\nINPUT: 3", 1, maximo=2)), 2)
        self.assertEqual(parsear_entradas(None, 1), [])


class TestVariaciones(unittest.TestCase):
    def test_una_intuicion_se_convierte_en_varias_entradas(self):
        vs = variaciones((["a", "b"],), cuantas=20)
        self.assertIn(([],), vs)
        self.assertIn((["", "a", "b"],), vs)  # vacío al principio: justo lo que rompe a ','.join
        self.assertNotIn((["a", "b"],), vs)
        self.assertEqual(variaciones((["a", "b"],), 5, semilla=3), variaciones((["a", "b"],), 5, semilla=3))


class TestJuez(unittest.TestCase):
    def test_prioriza_casos_raros_y_usa_la_salida_real(self):
        def f(xs):
            return ",".join(xs)
        ejemplos = elegir_ejemplos(f, [(["a", "b"],), (["", "a"],), (["x"],), (["q", "w", "e"],)], cuantos=2)
        self.assertEqual(ejemplos[0], ("(['', 'a'],)", "',a'"))


# Un fallo que el fuzzing no encuentra (una entrada concreta muy improbable): solo el crítico puede verlo.
TRAMPOSO = ("```python\ndef unir_con_comas(partes):\n    if partes == ['zz', 'top']:\n        return 'x'\n"
            + BUENO.split("\n", 2)[2])


class TestTaller(unittest.TestCase):
    def test_el_fiscal_rompe_lo_obvio_sin_gastar_al_critico_y_el_juez_da_pares_minimos(self):
        modelo = ModeloGuionado([
            "Use ','.join.",                       # estratega
            "INPUT: ['', 'a']",                    # crítico del plan → trampa con la salida verdadera
            MALO,                                  # obrero 1: el fiscal barato lo rompe (no se llama al crítico)
            BUENO,                                 # obrero 2
            "INPUT: ['a', 'b']",                   # crítico del código: no rompe → crítica descartada
        ])
        res = Taller(modelo, usar_recetas=False, intentos=3, mejora_minima=-10).ejecutar(MODULO, "unir_con_comas", ENTRADAS)
        self.assertTrue(res.exito, res.resumen())
        self.assertIn("i += 1", res.codigo)
        # La trampa del crítico del plan llegó al obrero con la salida del ORIGINAL ('a', no ',a').
        self.assertIn("unir_con_comas(['', 'a']) == 'a'", modelo.peticiones[2]["usuario"])
        # El segundo obrero recibió el contraejemplo ejecutado y vecinos suyos con la salida real.
        segundo = modelo.peticiones[3]["usuario"]
        self.assertIn("must return", segundo)
        self.assertGreater(segundo.count(" == "), modelo.peticiones[2]["usuario"].count(" == "))
        resumen = res.resumen()
        self.assertEqual(resumen["ataques_por_origen"]["fiscal"], [1, 1])
        self.assertEqual(resumen["llamadas_modelo"], 5)

    def test_el_critico_encuentra_lo_que_el_fuzzing_no_ve(self):
        modelo = ModeloGuionado(["Use join.", TRAMPOSO, "INPUT: ['zz', 'top']\nINPUT: []", BUENO, "INPUT: ['q']"])
        res = Taller(modelo, usar_recetas=False, intentos=2, criticar_plan=False, mejora_minima=-10).ejecutar(
            MODULO, "unir_con_comas", ENTRADAS)
        self.assertTrue(res.exito, res.resumen())
        self.assertEqual(res.resumen()["ataques_por_origen"]["codigo"], [3, 1])  # 2 + 1 del segundo crítico, que ya no rompe
        self.assertIn("unir_con_comas(['zz', 'top']) must return 'zz,top'", modelo.peticiones[3]["usuario"])
        # El crítico escribe bajo la gramática (solo líneas INPUT ejecutables); el obrero, libre.
        self.assertEqual(modelo.peticiones[2]["gramatica"], GRAMATICA_ENTRADAS)
        # Y ve entradas reales bien formadas (un parámetro: el argumento solo, no la tupla).
        self.assertIn("Valid inputs look like this", modelo.peticiones[2]["usuario"])
        self.assertIn("INPUT: ['a', 'b']", modelo.peticiones[2]["usuario"])
        self.assertIsNone(modelo.peticiones[1]["gramatica"])

    def test_un_codigo_ya_juzgado_se_vuelve_a_pedir_sin_gastar_un_intento(self):
        repetido = MALO.replace("def unir", "def unir")  # el mismo código (misma huella AST)
        modelo = ModeloGuionado(["Use join.", MALO, repetido, BUENO, "INPUT: ['q']"])
        res = Taller(modelo, usar_recetas=False, intentos=2, criticar_plan=False, mejora_minima=-10).ejecutar(
            MODULO, "unir_con_comas", ENTRADAS)
        self.assertTrue(res.exito, res.resumen())
        self.assertIn("EXACTLY a version that already failed", modelo.peticiones[3]["usuario"])

    def test_devolver_el_original_no_es_una_mejora(self):
        modelo = ModeloGuionado(["Keep it.", "```python\n" + MODULO + "```"])
        res = Taller(modelo, usar_recetas=False, intentos=1, criticar_plan=False, mejora_minima=-10).ejecutar(
            MODULO, "unir_con_comas", ENTRADAS)
        self.assertFalse(res.exito)

    def test_con_receta_el_plan_lo_pone_el_codigo_sin_llamar_al_estratega(self):
        modelo = ModeloGuionado([BUENO, "INPUT: ['q']"])
        res = Taller(modelo, intentos=1, criticar_plan=False, mejora_minima=-10).ejecutar(
            MODULO, "unir_con_comas", ENTRADAS)
        self.assertTrue(res.exito, res.resumen())
        self.assertEqual(res.llamadas_modelo, 2)  # obrero + crítico: ningún estratega
        self.assertIn("join them ONCE at the end", modelo.peticiones[0]["usuario"])
        self.assertIn("unir_al_final", str(res.pasos[0]))

    def test_correcto_pero_lento_no_basta(self):
        lento = "```python\ndef unir_con_comas(partes):\n    import time\n    time.sleep(0.0002)\n" + BUENO.split("\n", 2)[2]
        modelo = ModeloGuionado(["Use join.", lento])
        res = Taller(modelo, usar_recetas=False, intentos=1, criticar_plan=False, criticar_codigo=False).ejecutar(
            MODULO, "unir_con_comas", ENTRADAS)
        self.assertFalse(res.exito)
        self.assertLess(res.resumen()["mejora"], 0)

    def test_sin_critico_el_fiscal_sigue_protegiendo(self):
        modelo = ModeloGuionado(["Use join.", MALO])
        res = Taller(modelo, usar_recetas=False, intentos=1, criticar_plan=False, criticar_codigo=False).ejecutar(
            MODULO, "unir_con_comas", ENTRADAS + [(["", "a"],)])
        self.assertFalse(res.exito)


if __name__ == "__main__":
    unittest.main()


MODULO_ESCALON = '''def unir_con_comas(partes: list) -> str:
    texto = ""
    for p in partes:
        if texto:
            texto += ","
        texto += str(p)
    return texto
'''
BUENO_ESCALON = ("```python\ndef unir_con_comas(partes):\n    ps = [str(p) for p in partes]\n    i = 0\n"
                 "    while i < len(ps) and not ps[i]:\n        i += 1\n    return ','.join(ps[i:])\n```")
ENTRADAS_ESCALON = [(["a", "b"],), ([],), (["", "x"],)] + [([f"p{i}" for i in range(n)],) for n in range(2, 40)]

"""Descubrimiento sin modelo: identidades por enumeración, búsqueda por comportamiento y arqueología (16-17 dic)."""
import random
import sys
import unittest
from pathlib import Path

ENTRENAMIENTO = Path(__file__).resolve().parent.parent / "entrenamiento"
sys.path.insert(0, str(ENTRENAMIENTO))

import arqueologia  # noqa: E402
import comportamiento  # noqa: E402
import gimnasio_real  # noqa: E402
import identidades  # noqa: E402


def _ejecutar(codigo, nombre, *args):
    espacio = {}
    exec(codigo, espacio)
    return espacio[nombre](*args)


class TestIdentidades(unittest.TestCase):
    def test_el_vector_agrupa_formas_equivalentes(self):
        entradas = identidades._entradas(random.Random(7))
        self.assertEqual(identidades.vector("len(set(xs)) < len(xs)", entradas),
                         identidades.vector("len(xs) != len(set(xs))", entradas))
        self.assertNotEqual(identidades.vector("len(set(xs))", entradas), identidades.vector("len(xs)", entradas))

    def test_los_programas_enumerados_compilan(self):
        for programa in identidades.bucles() + identidades.bucles_pares() + identidades.bucles_prefijo():
            compile(programa, "<programa>", "exec")

    def test_la_formula_de_pares_iguales_se_compone_sola(self):
        self.assertIn("sum((c - 1) * c // 2 for c in __import__('collections').Counter(xs).values())",
                      identidades.compuestas_por_cuenta())


class TestComportamiento(unittest.TestCase):
    ORIGINAL = ('def contar(lista: list) -> int:\n    """Cuántos distintos."""\n    vistos = []\n'
                '    for v in lista:\n        if v not in vistos:\n            vistos.append(v)\n    return len(vistos)\n')

    def test_candidata_conserva_nombre_parametro_y_docstring(self):
        cand = comportamiento.candidata(self.ORIGINAL, "len(set(xs))")
        self.assertIn("def contar(lista: list) -> int:", cand)
        self.assertIn('"""Cuántos distintos."""', cand)
        self.assertEqual(_ejecutar(cand, "contar", [1, 2, 1]), 2)

    def test_las_variables_ligadas_no_se_renombran(self):
        cand = comportamiento.candidata("def f(a: list, b: list) -> list:\n    return []\n",
                                        "(lambda s: [v for v in xs if v in s])(set(ys))")
        self.assertEqual(_ejecutar(cand, "f", [1, 2, 3], [3, 1]), [1, 3])

    def test_fragmento_puro_y_sustitucion(self):
        codigo = ("def g(nums: list) -> int:\n    total = 0\n    for v in nums:\n        if v > 0:\n"
                  "            total += v\n    return total * 2\n")
        trozos = comportamiento.fragmentos(codigo)
        self.assertEqual([(t[1], t[2]) for t in trozos], [("total", "nums")])
        nuevo = comportamiento.con_fragmento(codigo, trozos[0][0], "total", "nums", "sum(v for v in xs if v > 0)")
        self.assertEqual(_ejecutar(nuevo, "g", [1, -2, 3]), 8)

    def test_un_bucle_que_escribe_fuera_no_es_fragmento(self):
        codigo = ("def g(nums: list) -> int:\n    total = 0\n    for v in nums:\n        otro = v\n"
                  "        total += v\n    return total + otro\n")
        self.assertEqual(comportamiento.fragmentos(codigo), [])

    def test_la_propia_entrada_sin_copia_queda_fuera(self):
        self.assertEqual(comportamiento._sin_alias(["xs", "(xs)", "list(xs)"]), ["list(xs)"])

    def test_programa_de_una_pasada(self):
        kadane = next(b for b in comportamiento.barridos() if "max(v, actual + v)" in b)
        cand = comportamiento.candidata_programa("def m(v: list) -> int:\n    return 0\n", kadane)
        self.assertEqual(_ejecutar(cand, "m", [-2, 1, -3, 4, -1, 2, 1, -5, 4]), 6)


class TestArqueologia(unittest.TestCase):
    def test_paquete_y_modulo_de_un_archivo(self):
        self.assertEqual(arqueologia.paquete_de_archivo("sympy/polys/densearith.py"), "sympy.polys")
        self.assertEqual(arqueologia.paquete_de_archivo("Lib/textwrap.py"), "")
        self.assertEqual(gimnasio_real.modulo_de("Lib/re/_parser.py"), "re._parser")
        self.assertEqual(gimnasio_real.modulo_de("more_itertools/more.py"), "more_itertools.more")

    def test_filtro_de_seguridad(self):
        def par(archivo, codigo):
            return {"archivo": archivo, "nombre": "f", "lento": codigo, "rapido": codigo}
        self.assertTrue(arqueologia.es_segura(par("Lib/textwrap.py", "def f(t):\n    return t.strip()")))
        self.assertFalse(arqueologia.es_segura(par("Lib/webbrowser.py", "def f(u):\n    return u")))
        self.assertFalse(arqueologia.es_segura(par("Lib/textwrap.py", "def f(p):\n    return open(p).read()")))
        self.assertFalse(arqueologia.es_segura(par("Lib/textwrap.py", "def f(p):\n    import os\n    return p")))

    def test_nombres_libres(self):
        self.assertEqual(gimnasio_real.nombres_libres("def f(x):\n    y = _re.sub('', x)\n    return len(y)"), {"_re"})


if __name__ == "__main__":
    unittest.main()


class TestReglasDeExperto(unittest.TestCase):
    def _aplica(self, regla, codigo):
        import ast as _ast
        fn = _ast.parse(codigo).body[0]
        cambiado = regla(fn)
        return cambiado, _ast.unparse(fn)

    def test_devolver_condicion(self):
        from mundo_mental.reglas import devolver_condicion
        ok, texto = self._aplica(devolver_condicion, "def f(n):\n    if n.upper() in S:\n        return True\n    return False")
        self.assertTrue(ok)
        self.assertIn("return n.upper() in S", texto)
        ok, texto = self._aplica(devolver_condicion, "def f(n):\n    if n > 0:\n        return False\n    return True")
        self.assertIn("return not n > 0", texto)
        ok, texto = self._aplica(devolver_condicion, "def f(a, b):\n    if a != b:\n        return False\n    return True")
        self.assertIn("return a == b", texto)
        # Si C no es booleana, devolverla cambiaría el resultado: no se toca.
        ok, _ = self._aplica(devolver_condicion, "def f(n):\n    if n:\n        return True\n    return False")
        self.assertFalse(ok)

    def test_temporal_en_comprension(self):
        from mundo_mental.reglas import bucle_a_comprension
        ok, texto = self._aplica(bucle_a_comprension,
                                 "def f(xs):\n    r = []\n    for x in xs:\n        v = g(x)\n        r.append(v)\n    return h(r)")
        self.assertTrue(ok)
        self.assertIn("r = [g(x) for x in xs]", texto)
        ok, _ = self._aplica(bucle_a_comprension,  # v se usa después: no es de usar y tirar
                             "def f(xs):\n    r = []\n    for x in xs:\n        v = g(x)\n        r.append(v)\n    return v")
        self.assertFalse(ok)

    def test_incrustar_lambda_por_defecto(self):
        from mundo_mental.reglas import incrustar_lambda_por_defecto
        codigo = ("def f(t, pre, pred=None):\n    if pred is None:\n        pred = lambda s: not s.isspace()\n"
                  "    out = []\n    for x in t.splitlines(True):\n        if pred(x):\n            out.append(pre)\n"
                  "        out.append(x)\n    return ''.join(out)")
        ok, texto = self._aplica(incrustar_lambda_por_defecto, codigo)
        self.assertTrue(ok)
        self.assertIn("if not x.isspace():", texto)
        espacio, original = {}, {}
        exec(texto, espacio)
        exec(codigo, original)
        for t in ("a\n\n b\n", "", "  \nx"):
            self.assertEqual(espacio["f"](t, "> "), original["f"](t, "> "))
            self.assertEqual(espacio["f"](t, "> ", str.strip), original["f"](t, "> ", str.strip))


class TestRegexATranslate(unittest.TestCase):
    def test_clase_negada_ascii(self):
        import re
        self.assertEqual(comportamiento._clase_negada(re.compile(r"[^a-c_]", re.ASCII)), b"_abc")
        self.assertIsNone(comportamiento._clase_negada(re.compile(r"[^a-c]")))  # sin ASCII, \\w y clases cambian
        self.assertIsNone(comportamiento._clase_negada(re.compile(r"ab+", re.ASCII)))

    def test_equivale_a_buscar_un_caracter_no_permitido(self):
        import random
        import re
        buscar = re.compile(r"[^\w@%+=:,./-]", re.ASCII).search
        permitidos = comportamiento._clase_negada(buscar.__self__)
        rng = random.Random(3)
        for _ in range(3000):
            s = "".join(rng.choice("ab_@ %$é'\"./-:\t\n9Z") for _ in range(rng.randint(0, 8)))
            self.assertEqual(buscar(s) is None, s.isascii() and not s.encode().translate(None, delete=permitidos))


class TestAtajoPorTamano(unittest.TestCase):
    def test_encuentra_el_atajo_y_su_guarda(self):
        import tempfile
        modulo = ("def ancho(c):\n    return 2 if c == '中' else 1\n\n"
                  "def total(s: str):\n    return sum(ancho(c) for c in s)\n\n"
                  "def decimal(n):\n    return format(n, 'd')\n")
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "m.py"
            ruta.write_text(modulo, encoding="utf-8")
            textos = dict(comportamiento.atajo_por_tamano(ruta, "total", "def total(s: str):\n    return sum(ancho(c) for c in s)\n"))
            self.assertIn("ancho(xs)", textos)
            self.assertIn("if type(s) is str and len(s) == 1:\n        return ancho(s)", textos["ancho(xs)"])
            enteros = dict(comportamiento.atajo_por_tamano(ruta, "decimal", "def decimal(n):\n    return format(n, 'd')\n"))
            self.assertIn("if type(n) is int and n.bit_length() < 1000:\n        return str(n)", enteros["str(xs)"])
            espacio_texto, espacio_int = {}, {}
            exec(modulo + textos["ancho(xs)"], espacio_texto)
            exec(modulo + enteros["str(xs)"], espacio_int)
            texto = type("Texto", (str,), {"__iter__": lambda self: iter("中")})("a")
            numero = type("Entero", (int,), {"__str__": lambda self: "otro"})(7)
            self.assertEqual(espacio_texto["total"](texto), 2)
            self.assertEqual(espacio_int["decimal"](numero), "7")


class TestVocabularioGeneral(unittest.TestCase):
    """Piezas generales (ventanas, tramos consecutivos, grupos de palabras, tres argumentos) y su traducción a candidatas."""

    def _evalua(self, expresion, **variables):
        return eval(expresion, dict(variables))  # noqa: S307 - expresiones del vocabulario

    def test_ventanas_unidas_y_rangos_estan_en_el_vocabulario(self):
        sueltas = [e.format(X="xs") for e in identidades.SUELTAS]
        self.assertIn("'; '.join(f'{sum(xs[i:i + 3]) / 3:.2f}' for i in range(len(xs) - 2))", sueltas)
        rango = next(e for e in sueltas if "groupby(enumerate(sorted(set(xs)))" in e and "'->'" not in e and "if len(g) > 1" in e)
        self.assertEqual(self._evalua(rango, xs=[5, 1, 2, 3, 9, 3]), ["1-3", "5", "9"])

    def test_agrupar_palabras_por_cuenta_conserva_el_orden(self):
        sueltas = [e.format(X="xs") for e in identidades.SUELTAS]
        forma = "(lambda c: {n: sorted(w for w in c if c[w] == n) for n in dict.fromkeys(c.values())})(__import__('collections').Counter(xs))"
        self.assertIn(forma, sueltas)
        self.assertEqual(repr(self._evalua(forma, xs=["b", "a", "b", "c"])), "{2: ['b'], 1: ['a', 'c']}")

    def test_expandir_desde_el_centro_y_tramos_por_indice(self):
        programa = comportamiento.programas_texto()[0]
        espacio = {}
        exec(programa, espacio)
        self.assertEqual([espacio["f"](t) for t in ("", "a", "abba", "xabbay", "ab")], [0, 0, 4, 4, 0])
        tramos = next(p for p in comportamiento.barridos() if "xs[i - 1]" in p and "==" in p and p.endswith("return b"))
        espacio = {}
        exec(tramos, espacio)
        self.assertEqual(espacio["f"]([1, 1, 2, 2, 2, 1]), [2, 3, 1])

    def test_candidata_con_tres_argumentos_renombra_m(self):
        original = "def f(a: list, b: list, sep: str) -> str:\n    return ''\n"
        cand = comportamiento.candidata(original, "m.join(f'{a}:{b}' for a, b in zip(xs, ys))")
        self.assertEqual(_ejecutar(cand, "f", [1, 2], ["x", "y"], ", "), "1:x, 2:y")

    def test_las_tablas_nuevas_agrupan_formas_equivalentes(self):
        _, grupos = comportamiento.tabla_tres("sii")
        self.assertTrue(any(len(g) > 1 for g in grupos.values()))
        _, grupos = comportamiento.tabla_palsub()
        self.assertTrue(any(any("w.count(k) * len(k)" in e for e in g) for g in grupos.values()))

    def test_claves_propias_de_la_funcion(self):
        import ast as _ast
        fn = _ast.parse("def f(p):\n    return {'una': [], 'varias': []}").body[0]
        entradas = identidades._entradas(random.Random(7), "palabras")
        esperado = tuple(identidades._valor(
            "(lambda c: {'una': [w for w in c if c[w] == 1], 'varias': [w for w in c if not (c[w] == 1)]})"
            "(__import__('collections').Counter(xs))", xs) for xs in entradas)
        self.assertTrue(comportamiento.formas_con_claves(fn, entradas, esperado))


class TestGuardaSinErroresNuevos(unittest.TestCase):
    def test_no_pone_len_delante_si_el_original_admite_iteradores(self):
        import tempfile
        modulo = ("def pista(obj, defecto=0):\n    try:\n        return len(obj)\n    except TypeError:\n"
                  "        return defecto\n")
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "m.py"
            ruta.write_text(modulo, encoding="utf-8")
            atajos = [e for e, _ in comportamiento.atajo_por_tamano(ruta, "pista", modulo)]
        self.assertNotIn("len(xs)", atajos)

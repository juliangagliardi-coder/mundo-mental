"""Pruebas de las propuestas, sin medir tiempos ni cargar el gimnasio real."""

import tempfile
import unittest
from pathlib import Path

from entrenamiento import mecanismos_reales as M


class _Preparar(unittest.TestCase):
    def preparar(self, mecanismo, modulo, funcion):
        with tempfile.TemporaryDirectory() as directorio:
            archivo = Path(directorio) / "ejemplo.py"
            archivo.write_text(modulo + funcion, encoding="utf-8")
            candidatas = mecanismo(archivo, "f", funcion)
        return candidatas


class TestMecanismosReales(_Preparar):
    def test_regex_por_lineas(self):
        modulo = (
            "import re\n"
            "BLANCAS = re.compile('^[ \\t]+$', re.M)\n"
            "PREFIJOS = re.compile('(^[ \\t]*)(?:[^ \\t\\n])', re.M)\n"
        )
        funcion = (
            "def f(texto):\n"
            "    limpio = BLANCAS.sub('', texto)\n"
            "    return limpio, PREFIJOS.findall(limpio)\n"
        )
        [(_, candidata)] = self.preparar(M.regex_por_lineas, modulo, funcion)
        original, nuevo = {}, {}
        exec(modulo + funcion, original)
        exec(modulo + candidata, nuevo)
        for entrada in ("", "  ", " \ta", " \t\n\tb\n", "\n\n \t", " \r\n \v", " \u2028", "a\x00"):
            with self.subTest(entrada=entrada):
                self.assertEqual(nuevo["f"](entrada), original["f"](entrada))
        entrada = "\n".join(("abc", "def"))
        self.assertIs(original["f"](entrada)[0], entrada)
        self.assertIs(nuevo["f"](entrada)[0], entrada)

    def test_regex_distinta_no_se_reescribe(self):
        modulo = "import re\nP = re.compile('^[a-z]+$', re.M)\n"
        funcion = "def f(texto):\n    return P.sub('', texto)\n"
        self.assertEqual(self.preparar(M.regex_por_lineas, modulo, funcion), [])

    def test_issubclass_con_tipos_exactos(self):
        funcion = (
            "def f(obj):\n"
            "    clase = type(obj)\n"
            "    try:\n"
            "        es_clase = issubclass(clase, type)\n"
            "    except TypeError:\n"
            "        es_clase = False\n"
            "    return es_clase\n"
        )
        [(_, candidata)] = self.preparar(M.despacho_sin_excepcion, "", funcion)
        nuevo = {}
        exec(candidata, nuevo)
        self.assertNotIn("except", candidata)
        self.assertTrue(nuevo["f"](int))
        self.assertFalse(nuevo["f"](1))
        self.assertEqual(self.preparar(M.despacho_sin_excepcion, "type = lambda x: x\n", funcion), [])
        reasignada = funcion.replace("    try:", "    clase = obj\n    try:")
        self.assertEqual(self.preparar(M.despacho_sin_excepcion, "", reasignada), [])




class TestDespachoIdentidad(unittest.TestCase):
    def test_atajo_para_los_tipos_que_se_devuelven_tal_cual(self):
        modulo = ("def _igual(x):\n    return x\n\ndef _lista(x):\n    return list(x)\n\n"
                  "D = {int: _igual, str: _igual, list: _lista}\n\n")
        funcion = "def f(x):\n    cls = type(x)\n    h = D.get(cls)\n    if h:\n        return h(x)\n    return None\n"
        with tempfile.TemporaryDirectory() as directorio:
            archivo = Path(directorio) / "m.py"
            archivo.write_text(modulo + funcion, encoding="utf-8")
            candidatas = [(r, c) for r, c in M.candidatas(archivo, "f", funcion) if "despacho por identidad" in r]
        self.assertTrue(any("consulta de tabla ligada" in r for r, _ in candidatas))
        for _, candidata in candidatas:
            self.assertIn("h is _mm_f_identidad", candidata)
            original, nuevo = {}, {}
            exec(modulo + funcion, original)
            exec(modulo + candidata, nuevo)
            for x in (3, "a", [1], 2.5, True):
                self.assertEqual(nuevo["f"](x), original["f"](x))
            lista = [1]
            self.assertIsNot(nuevo["f"](lista), lista)  # las listas siguen copiándose
            nuevo["D"][int] = original["D"][int] = lambda x: x + 1
            self.assertEqual(nuevo["f"](3), original["f"](3))
            nuevo["D"] = original["D"] = {int: lambda x: x + 2}
            self.assertEqual(nuevo["f"](3), original["f"](3))


class TestMecanismosNuevos(_Preparar):
    def funciones(self, mecanismo, modulo, codigo):
        for _, candidata in self.preparar(mecanismo, modulo, codigo):
            anterior, posterior = {}, {}
            exec(modulo + codigo, anterior)
            exec(modulo + candidata, posterior)
            yield anterior["f"], posterior["f"]

    def test_contar_conserva_iteradores_y_subclases(self):
        codigo = "def f(xs):\n    n = 0\n    for n, item in enumerate(xs, 1):\n        pass\n    return n\n"
        funciones = list(self.funciones(M.contar_secuencias, "", codigo))
        self.assertTrue(funciones)

        class Lista(list):
            def __iter__(self):
                return iter([1, 2])

        class Meta(type):
            def __eq__(self, otra):
                raise AssertionError("comparación observable")

        class Iterable(metaclass=Meta):
            def __iter__(self):
                return iter([1, 2, 3])

        for anterior, posterior in funciones:
            for x in ([], [1, 2, 3], "abc", (1, 2), {1, 2}, Lista([1]), Iterable(), range(8)):
                self.assertEqual(posterior(x), anterior(x))
            it = iter([1, 2])
            self.assertEqual(posterior(it), 2)
            self.assertEqual(list(it), [])
        self.assertFalse(self.preparar(M.contar_secuencias, "", codigo.replace("n = 0", "n = False")))

    def test_interseccion_conserva_consumo_y_excepciones(self):
        modulo = "D = frozenset('ab')\n"
        codigo = "def f(xs):\n    if D.intersection(xs):\n        return 1\n    return 0\n"
        funciones = list(self.funciones(M.interseccion_booleana, modulo, codigo))
        self.assertTrue(funciones)
        for anterior, posterior in funciones:
            for x in ("", "abd", "z", ["a"], ("x", "b")):
                self.assertEqual(posterior(x), anterior(x))
            it = iter(["a", "z"])
            self.assertEqual(posterior(it), 1)
            self.assertEqual(list(it), [])
            with self.assertRaises(TypeError):
                posterior(iter(["a", []]))
        self.assertFalse(self.preparar(M.interseccion_booleana, "D = set('ab')\n", codigo))
        funciones = list(self.funciones(M.interseccion_booleana, "D = frozenset(('ab',))\n", codigo))
        self.assertEqual(len(funciones), 1)
        for anterior, posterior in funciones:
            self.assertEqual(posterior("ab"), anterior("ab"))

    def test_regex_clase_respeta_subclases_y_flags(self):
        modulo = "import re\nBUSCAR = re.compile(r'[^\\w-]', re.ASCII).search\n"
        codigo = "def f(s):\n    return BUSCAR(s) is None\n"
        funciones = list(self.funciones(M.regex_clase, modulo, codigo))
        self.assertTrue(funciones)

        class Texto(str):
            def strip(self, *args):
                raise AssertionError("método sobreescrito")
            isascii = isalnum = encode = strip

        for anterior, posterior in funciones:
            for s in ("", "a_Z-3", "a b", "á", "\x00", Texto("abc"), Texto("a b")):
                self.assertEqual(posterior(s), anterior(s))
            with self.assertRaises(TypeError):
                posterior(b"abc")
        self.assertFalse(self.preparar(M.regex_clase, modulo.replace("re.ASCII", "re.ASCII | re.IGNORECASE"), codigo))
        falso = ("import re\nP = re.compile(r'[^\\w-]', re.ASCII)\n"
                 "def BUSCAR(s):\n    return None\nBUSCAR.__name__ = 'search'\nBUSCAR.__self__ = P\n")
        self.assertFalse(self.preparar(M.regex_clase, falso, codigo))

    def test_consulta_ligada_observa_cambios_en_tabla(self):
        codigo = "def f(x):\n    return D.get(x, 0)\n"
        [(anterior, posterior)] = self.funciones(M.ligar_consulta, "D = {1: 2}\n", codigo)
        self.assertEqual(posterior(1), anterior(1))
        posterior.__globals__["D"][1] = 3
        self.assertEqual(posterior(1), 3)
        posterior.__globals__["D"] = {1: 4}
        self.assertEqual(posterior(1), 4)

    def test_despacho_descriptor_respeta_el_manejador_real(self):
        codigo = ("def f(x):\n    cls = type(x)\n    h = D.get(cls)\n"
                  "    if h:\n        return h(x)\n    return x\n")
        funciones = list(self.funciones(M.despacho_descriptor, "D = {list: list.copy, dict: dict.copy}\n", codigo))
        self.assertEqual(len(funciones), 2)
        comparadas = []

        class Clave:
            def __hash__(self):
                return 42

            def __eq__(self, otra):
                comparadas.append(otra)
                return self is otra

        claves = [Clave() for _ in range(8)]
        diccionario = dict.fromkeys(claves)
        del diccionario[claves[0]]
        for anterior, posterior in funciones:
            for x in ([1, []], {1: []}, "abc"):
                resultado = posterior(x)
                self.assertEqual(resultado, anterior(x))
                self.assertEqual(resultado is x, anterior(x) is x)
            comparadas.clear()
            anterior(diccionario)
            esperado = comparadas[:]
            comparadas.clear()
            posterior(diccionario)
            self.assertEqual(comparadas, esperado)
            for f in (anterior, posterior):
                f.__globals__["D"][list] = lambda x: x
            x = [1]
            self.assertIs(posterior(x), x)
            for f in (anterior, posterior):
                f.__globals__["D"] = {list: None}
            self.assertIs(posterior(x), x)

    def test_unir_fragmentos_conserva_predicado_y_subclases(self):
        codigo = ("def f(texto, prefijo, predicado=None):\n    partes = []\n"
                  "    if predicado is None:\n        for linea in texto.splitlines(True):\n"
                  "            if not linea.isspace():\n                partes.append(prefijo)\n"
                  "            partes.append(linea)\n    else:\n        for linea in texto.splitlines(True):\n"
                  "            if predicado(linea):\n                partes.append(prefijo)\n"
                  "            partes.append(linea)\n    return ''.join(partes)\n")
        funciones = list(self.funciones(M.juntar_fragmentos_texto, "", codigo))
        self.assertTrue(funciones)

        class Texto(str):
            def splitlines(self, *args):
                return ["otro", "\n"]

        for anterior, posterior in funciones:
            for texto in ("", "abc", "   ", "a\r\n\t\nb\u2028c", "a\r\nb\r c\v\f\x1c\x1d\x1e\x85\u2029z",
                          "\n\r\n\x1f\t", "\x1f a", Texto("abc")):
                for prefijo in ("", "!", "\\", "\\1\\g<0>", Texto("!")):
                    for predicado in (None, lambda linea: True, lambda linea: False):
                        self.assertEqual(posterior(texto, prefijo, predicado), anterior(texto, prefijo, predicado))
        self.assertFalse(self.preparar(M.juntar_fragmentos_texto, "", codigo.replace(
            "if predicado is None:", "if partes.append('a') is None:")))

    def test_unir_generador_interno_conserva_el_contrato_del_predicado(self):
        codigo = ("def f(texto, prefijo, predicado=None):\n"
                  "    if predicado is None:\n        def predicado(linea):\n            return linea.strip()\n"
                  "    def partes():\n        for linea in texto.splitlines(True):\n"
                  "            yield prefijo + linea if predicado(linea) else linea\n"
                  "    return ''.join(partes())\n")
        [(anterior, posterior)] = self.funciones(M.unir_generador_texto, "", codigo)

        class Texto(str):
            def splitlines(self, *args):
                return ["otro", "\n"]

        def falla(linea):
            raise StopIteration(linea)

        for texto in ("", "abc", "  ", "a\r\n\t\nb\u2028c", Texto("abc")):
            for prefijo in ("", "!", "\\", Texto("!")):
                for predicado in (None, lambda linea: True, lambda linea: False):
                    esperado, obtenido = anterior(texto, prefijo, predicado), posterior(texto, prefijo, predicado)
                    self.assertEqual(obtenido, esperado)
                    self.assertEqual(obtenido is texto, esperado is texto)
        for funcion in (anterior, posterior):
            with self.assertRaises(RuntimeError):
                funcion("abc", "!", falla)
        self.assertFalse(self.preparar(M.unir_generador_texto, "", codigo.replace(
            "def predicado(linea):", "def predicado(linea) -> print('anotación'):")))

    def test_traduccion_ascii_solo_para_texto_exacto(self):
        codigo = ("def f(x):\n    seguros = b'abc'\n"
                  "    return x.isascii() and not x.encode().translate(None, delete=seguros)\n")
        funciones = list(self.funciones(M.traducir_clase_ascii, "", codigo))
        self.assertTrue(funciones)

        class Texto(str):
            def isascii(self):
                return False

        for anterior, posterior in funciones:
            for x in ("", "abc", "cab", "abd", "á", Texto("abc")):
                self.assertEqual(posterior(x), anterior(x))

    def test_match_por_defecto_conserva_callable_y_cambio_de_defaults(self):
        modulo = "import re\n"
        codigo = 'def f(s, pat=re.compile(r"\\s*(?:!\\s*)?$").match):\n    return pat(s) is not None\n'
        funciones = list(self.funciones(M.regex_por_defecto, modulo, codigo))
        self.assertTrue(funciones)
        for anterior, posterior in funciones:
            for s in ("", "!", " !\n", "\x1c", "!!", "abc", "\x1f!\x1c"):
                self.assertEqual(posterior(s), anterior(s))
            self.assertFalse(posterior("!", lambda s: None))
            posterior.__defaults__ = (lambda s: False,)
            self.assertTrue(posterior("abc"))
        with tempfile.TemporaryDirectory() as directorio:
            archivo = Path(directorio) / "ejemplo.py"
            archivo.write_text(modulo + codigo + "\ndel re\n", encoding="utf-8")
            self.assertTrue(M.regex_por_defecto(archivo, "f", codigo))

    def test_recursion_de_identidad_conserva_contenedores_derivados(self):
        modulo = "ATOMOS = frozenset((int, str))\n"
        codigo = ("def f(x):\n    if type(x) in ATOMOS:\n        return x\n"
                  "    if isinstance(x, (list, tuple)):\n        return type(x)(f(v) for v in x)\n"
                  "    return x\n")
        funciones = list(self.funciones(M.recursion_identidad, modulo, codigo))
        self.assertTrue(funciones)

        class Lista(list):
            pass

        consultas = []

        class Meta(type):
            def __hash__(self):
                consultas.append(self)
                return super().__hash__()

        class Valor(metaclass=Meta):
            pass

        for anterior, posterior in funciones:
            for x in ([1, "x", [2]], (), ([], "x"), Lista([1, 2])):
                obtenido, esperado = posterior(x), anterior(x)
                self.assertEqual(obtenido, esperado)
                self.assertIs(type(obtenido), type(esperado))
                self.assertEqual(obtenido is x, esperado is x)
            obj = [Valor()]
            consultas.clear()
            anterior(obj)
            esperado = consultas[:]
            consultas.clear()
            posterior(obj)
            self.assertEqual(consultas, esperado)
            # Una reasignación del conjunto debe seguir aplicándose en la recursión.
            class Conjunto:
                def __contains__(self, valor):
                    consultas.append(valor)
                    return False
            anterior.__globals__["ATOMOS"] = posterior.__globals__["ATOMOS"] = Conjunto()
            consultas.clear()
            anterior([1, 2])
            esperado = consultas[:]
            consultas.clear()
            posterior([1, 2])
            self.assertEqual(consultas, esperado)

    def test_fuente_experto_restaura_imports_sin_editar_archivo(self):
        from entrenamiento import ancla

        original = "def f(xs):\n    n = 0\n    for n, v in enumerate(xs, 1):\n        pass\n    return n\n"
        experto = "def f(xs):\n    n = count()\n    deque(zip(xs, n), maxlen=0)\n    return next(n)"
        with tempfile.TemporaryDirectory() as directorio:
            archivo = Path(directorio) / "ejemplo.py"
            archivo.write_text(original, encoding="utf-8")
            fuente = ancla.fuente_experto(archivo, original, experto)
            self.assertEqual(archivo.read_text(encoding="utf-8"), original)
            with ancla.contexto_experto(archivo, fuente):
                self.assertEqual(ancla.C._modulo(archivo)["f"]([1, 2]), 2)
                self.assertTrue(M.contar_secuencias(archivo, "f", experto))
            self.assertEqual(ancla.C._modulo(archivo)["f"]([1, 2]), 2)

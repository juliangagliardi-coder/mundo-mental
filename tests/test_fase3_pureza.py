"""Fase 3.5: detector de efectos y filtro de funciones puras en el triage (alcance: solo funciones puras)."""
import ast
import tempfile
import unittest
from pathlib import Path

from mundo_mental.escaner_ast import DetectorEfectos, EscanerASTIndustrial
from mundo_mental.triage_evolutivo import MotorTriageEvolutivo

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent


def efectos(codigo, es_metodo=False, es_estatica=False):
    return DetectorEfectos.analizar(ast.parse(codigo).body[0], es_metodo, es_estatica)


class TestDetectorEfectos(unittest.TestCase):
    def test_funciones_puras(self):
        self.assertEqual(efectos("def f(xs):\n    r = []\n    for x in xs:\n        r.append(x)\n    r[0] = 1\n    return sorted(r)"), [])
        self.assertEqual(efectos("def g(lista):\n    lista = sorted(lista)\n    return lista"), [])  # reasignar no es mutar

    def test_remove_y_replace_no_son_entrada_salida(self):
        # list.remove sobre una copia local y str.replace son puros (marcaban ejercicios puros como no operables).
        self.assertEqual(efectos("def f(xs, x):\n    c = list(xs)\n    c.remove(x)\n    return c"), [])
        self.assertEqual(efectos("def f(t):\n    return t.replace('a', 'b').replace(' ', '', 1)"), [])
        self.assertEqual(efectos("def f(xs, x):\n    xs.remove(x)"), ["modifica el argumento 'xs'"])
        self.assertEqual(efectos("def f(p, q):\n    p.replace(q)"), ["entrada/salida (.replace)"])  # Path.replace
        self.assertEqual(efectos("def f(p):\n    import os\n    os.remove(p)"), ["entrada/salida (os.remove)"])

    def test_detecta_cada_tipo_de_efecto(self):
        casos = {
            "def f(x):\n    print(x)": "entrada/salida (print)",
            "def f(p):\n    open(p).read()": "entrada/salida (open)",
            "def f():\n    import os\n    return os.listdir('.')": "entrada/salida (os.listdir)",
            "def f(r):\n    r.write_text('x')": "entrada/salida (.write_text)",
            "def f():\n    import random\n    return random.random()": "no determinista (random.random)",
            "def f():\n    global X\n    X = 1": "usa estado global (global/nonlocal)",
            "def f(xs):\n    yield from xs": "es un generador",
            "async def f():\n    return 1": "async (devuelve una corrutina)",
            "def f(lista):\n    lista.append(1)": "modifica el argumento 'lista'",
            "def f(d):\n    d['k'] = 1": "modifica el argumento 'd'",
            "def f(o):\n    o.attr += 1": "modifica el argumento 'o'",
            "def f(*args, **kw):\n    kw.update(a=1)": "modifica el argumento 'kw'",
            "def f(lista, x):\n    lista += [x]\n    return len(lista)": "modifica el argumento 'lista'",
            "def f(xs: list, ys):\n    xs += ys": "modifica el argumento 'xs'",
            "def f(h, x):\n    import heapq\n    heapq.heappush(h, x)": "modifica el argumento 'h'",
            "def f(a, x):\n    from bisect import insort\n    insort(a, x)": "modifica el argumento 'a'",
            "def f(ruta):\n    from pathlib import Path\n    return Path(ruta).resolve().is_file()": "lee el sistema de archivos (.is_file)",
            "def f(p):\n    return p.read_text()": "lee el sistema de archivos (.read_text)",
            "def f():\n    from pathlib import Path\n    return Path.cwd()": "lee el sistema de archivos (.cwd)",
        }
        for codigo, esperado in casos.items():
            with self.subTest(codigo=codigo):
                self.assertIn(esperado, efectos(codigo))

    def test_reasignar_un_numero_no_es_mutar_y_heappush_sobre_local_tampoco(self):
        self.assertEqual(efectos("def f(n):\n    n += 1\n    return n"), [])
        self.assertEqual(efectos("def f(xs):\n    import heapq\n    h = list(xs)\n    heapq.heapify(h)\n    return h"), [])

    def test_ser_metodo_no_es_un_efecto_del_cuerpo(self):
        # La operabilidad de los métodos la deciden es_metodo/es_estatica, no la lista de efectos.
        self.assertEqual(efectos("def m(self):\n    self.items.append(1)", es_metodo=True), [])
        self.assertEqual(efectos("def m(x):\n    return x", es_metodo=True, es_estatica=True), [])


MODULO = '''
def pura(xs):
    r = []
    for x in xs:
        if x in r:
            continue
        r.append(x)
    return r


def con_io(ruta):
    with open(ruta) as f:
        return f.read()


def muta(lista):
    lista.sort()
    return lista


class Caja:
    @staticmethod
    def estatica(a, b):
        return a + b

    def metodo(self):
        return self
'''


class TestFiltroEnTriage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        (self.raiz / "mod.py").write_text(MODULO, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_el_escaner_marca_pureza_y_operabilidad(self):
        funciones = EscanerASTIndustrial(self.raiz).escanear_archivo(self.raiz / "mod.py").funciones
        self.assertTrue(funciones["pura"].operable)
        self.assertFalse(funciones["con_io"].es_pura)
        self.assertFalse(funciones["muta"].operable)
        self.assertTrue(funciones["Caja.estatica"].es_estatica)
        self.assertTrue(funciones["Caja.estatica"].operable)
        self.assertTrue(funciones["Caja.metodo"].es_pura)  # su cuerpo no tiene efectos...
        self.assertFalse(funciones["Caja.metodo"].operable)  # ...pero usa self: fuera del alcance

    def test_por_defecto_el_triage_solo_propone_lo_operable(self):
        triage = MotorTriageEvolutivo(self.raiz)
        self.assertEqual({c.funcion for c in triage.compilar_candidatos(limite_candidatos=20)}, {"pura", "Caja.estatica"})
        todas = triage.compilar_candidatos(limite_candidatos=20, incluir_metodos=True, solo_puras=False)
        self.assertEqual({c.funcion for c in todas}, {"pura", "con_io", "muta", "Caja.estatica", "Caja.metodo"})
        con_io = next(c for c in todas if c.funcion == "con_io")
        self.assertTrue(con_io.efectos)

    def test_los_tests_nunca_son_candidatos(self):
        (self.raiz / "tests").mkdir()
        (self.raiz / "tests" / "test_mod.py").write_text("def ayuda(xs):\n    return sorted(xs)\n\n\ndef test_x():\n    assert ayuda([2, 1]) == [1, 2]\n", encoding="utf-8")
        (self.raiz / "conftest.py").write_text("def fixture_pura(x):\n    return x\n", encoding="utf-8")
        (self.raiz / "algo_test.py").write_text("def otra(x):\n    return x\n", encoding="utf-8")
        todas = MotorTriageEvolutivo(self.raiz, ".").compilar_candidatos(limite_candidatos=50, incluir_metodos=True, solo_puras=False)
        self.assertEqual({c.funcion for c in todas}, {"pura", "con_io", "muta", "Caja.estatica", "Caja.metodo"})
        for ruta, esperado in [("tests/test_a.py", True), ("test/util.py", True), ("pkg/test_b.py", True), ("conftest.py", True),
                               ("x_test.py", True), ("pkg/contest.py", False), ("pkg/testigo.py", False), ("latest/x.py", False)]:
            self.assertEqual(EscanerASTIndustrial.es_archivo_de_tests(ruta), esperado, ruta)

    def test_sobre_el_propio_paquete_todo_lo_propuesto_es_operable(self):
        triage = MotorTriageEvolutivo(RAIZ_PROYECTO)
        candidatos = triage.compilar_candidatos(limite_candidatos=30)
        self.assertTrue(candidatos)
        self.assertTrue(all(not c.efectos for c in candidatos))
        self.assertTrue(all(not c.es_metodo or "." in c.funcion for c in candidatos))


if __name__ == "__main__":
    unittest.main()

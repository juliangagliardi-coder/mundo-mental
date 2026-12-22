"""Regresiones de la exploración y verificación de la hipernova."""
import ast
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from entrenamiento import adopciones, comportamiento, despacho, deriva, medir_todo, ralentizador
from mundo_mental import reglas
from mundo_mental.adopcion import decidir, limite_inferior_bootstrap
from mundo_mental.atacante import atacar
from mundo_mental.evaluador import InformeEvaluacion, _compara, _llamar, _medir_ronda, _trabajo_evaluacion
from mundo_mental.sondeo import Sondeo, sondear
from mundo_mental.tipos import CasoPrueba


def funcion(codigo):
    espacio = {}
    exec(codigo, espacio)
    return espacio[next(n.name for n in ast.parse(codigo).body if isinstance(n, ast.FunctionDef))]


class TestDeriva(unittest.TestCase):
    CODIGO = """def f(xs: list[int]):
    local = []
    for valor in xs:
        local.append(valor)
    for i in range(len(local)):
        for j in range(i + 1, len(local)):
            if local[j] < local[i]:
                t = local[i]
                local[i] = local[j]
                local[j] = t
    return 0"""

    def test_regla_solo_para_lista_local_sin_escape(self):
        fn = ast.parse(self.CODIGO).body[0]
        self.assertTrue(reglas.eliminar_ordenacion_muerta(fn))
        candidata = funcion(ast.unparse(fn))
        for caso in ([], [5], [2, 1, 3, 1]):
            self.assertEqual(candidata(caso), funcion(self.CODIGO)(caso))
        alias = self.CODIGO.replace("    for i", "    publicar(local)\n    for i", 1)
        self.assertFalse(reglas.eliminar_ordenacion_muerta(ast.parse(alias).body[0]))

    def test_conserva_comparaciones_de_objetos(self):
        class Numero(int):
            def __lt__(self, otro):
                raise RuntimeError("observable")

        fn = ast.parse(self.CODIGO).body[0]
        self.assertTrue(reglas.eliminar_ordenacion_muerta(fn))
        with self.assertRaises(RuntimeError):
            funcion(ast.unparse(fn))([Numero(2), Numero(1)])

    def test_variantes_deterministas_con_firma_intacta(self):
        original = "def f(x: int, y=1):\n    if x < y:\n        return x\n    else:\n        return y"
        primera = list(deriva.variantes(original, "f"))
        self.assertEqual(primera, list(deriva.variantes(original, "f")))
        self.assertTrue(primera)
        self.assertEqual(len({c for _, c in primera}), len(primera))
        for _, candidata in primera:
            self.assertEqual(ast.dump(ast.parse(original).body[0].args), ast.dump(ast.parse(candidata).body[0].args))


class TestDespacho(unittest.TestCase):
    def test_rama_original_para_iteradores_y_subclases(self):
        original = "def f(xs):\n    return sum(xs)"
        rapida = "def f(xs):\n    return sum(xs) + 1"
        f = funcion(despacho.construir(original, rapida, "xs", 3, ("list",)))
        self.assertEqual(f([1, 2]), 3)
        self.assertEqual(f([1, 2, 3]), 7)  # se ejecuta la rama rápida, aún sin juzgar
        self.assertEqual(f(iter([1, 2, 3])), 6)
        self.assertEqual(f(type("Lista", (list,), {})([1, 2, 3])), 6)

    def test_no_convierte_global_en_local(self):
        original = "def f(xs):\n    return len(xs) + G"
        rapida = "def f(xs):\n    G = 1\n    return len(xs) + G"
        self.assertIsNone(despacho.construir(original, rapida, "xs", 3, ("list",)))


class TestAtacante(unittest.TestCase):
    def test_ataca_subclases_con_semantica_propia(self):
        # Solo en contrato abierto (biblioteca): con anotaciones el contrato son los tipos simples.
        original = "def f(n: int):\n    return str(int(n))"
        candidata = "def f(n: int):\n    return str(n)"
        informe = _trabajo_evaluacion(original, candidata, "f", [], None, None, 1, 1.0, 1, True, comprobar_no_hasheables=True)
        self.assertEqual(informe.estado, "divergente")
        self.assertIn("Atacante dirigido", informe.error)

        original = "def f(s: str):\n    return sum(2 if c == '中' else 1 for c in s)"
        candidata = ("def f(s: str):\n    if s.isascii() and s.isprintable():\n        return len(s)\n"
                     "    return sum(2 if c == '中' else 1 for c in s)")
        informe = _trabajo_evaluacion(original, candidata, "f", [], None, None, 1, 1.0, 1, True, comprobar_no_hasheables=True)
        self.assertEqual(informe.estado, "divergente")
        self.assertIn("Atacante dirigido", informe.error)
        candidata = candidata.replace("if s.isascii()", "if type(s) is str and s.isascii()")
        informe = _trabajo_evaluacion(original, candidata, "f", [], None, None, 1, 1.0, 1, True, comprobar_no_hasheables=True)
        self.assertTrue(informe.equivalente, informe.resumen())

    def test_muta_una_entrada_real_y_encuentra_la_divergencia(self):
        def original(x):
            return x

        def candidata(x):
            return 0 if x == 12346 else x

        caso = CasoPrueba(entrada=(12345,), descripcion="entrada real")
        entrada, intentos = atacar(original, candidata, [caso], Sondeo(), 1, _compara, _llamar)
        self.assertEqual(entrada, (12346,))
        self.assertGreater(intentos, 0)
        self.assertLessEqual(intentos, 128)

    def test_integrado_antes_de_validar_una_candidata(self):
        original = "def f(x: int):\n    return x"
        candidata = "def f(x: int):\n    return 0 if x == 12346 else x"
        caso = CasoPrueba(entrada=(12345,), descripcion="entrada real")
        informe = _trabajo_evaluacion(original, candidata, "f", [caso], None, None, 1, 1.0, 1, True)
        self.assertEqual(informe.estado, "divergente")
        self.assertEqual(informe.contraejemplo, (12346,))
        self.assertGreater(informe.casos_atacados, 0)

    def test_nacimiento_de_neuronas_tambien_usa_atacante(self):
        original = "def f(x: int):\n    return x"
        candidata = "def f(x: int):\n    return 0 if x == 12346 else x"
        with patch.object(ralentizador, "_entradas", return_value=[(12345,)] * 20):
            resultado = ralentizador.validar(candidata, original, "f")
        self.assertFalse(resultado["ok"])
        self.assertEqual(resultado["entrada"], "(12346,)")

    def test_adopcion_refutada_deja_de_contar_sin_borrar_el_historial(self):
        refutada = adopciones.refutadas()[0]
        fila = {"funcion": refutada["funcion"], "expresion": refutada["expresion"], "adoptable": True}
        otra = {**fila, "expresion": "otra forma"}
        with tempfile.TemporaryDirectory() as t:
            ruta = Path(t) / "comportamiento.jsonl"
            texto = "\n".join(map(json.dumps, (fila, otra))) + "\n"
            ruta.write_text(texto, encoding="utf-8")
            self.assertEqual([r["adoptable"] for r in adopciones.registro_vigente(ruta)], [False, True])
            self.assertEqual(ruta.read_text(encoding="utf-8"), texto)
        propias = reglas._aprendidas()
        self.assertNotIn("aprendida_95f895", propias)
        self.assertNotIn("aprendida_95f895h", propias)


class TestBootstrap(unittest.TestCase):
    def test_ronda_intercalada_conserva_poblacion_y_repeticiones(self):
        original, candidata = object(), object()
        tipicas, dirigidas = [(1,), (2,)], [(3,)]
        llamadas = []

        def medir(fn, entradas, repeticiones, copiar):
            llamadas.append((fn, entradas, repeticiones, copiar))
            return len(entradas) * repeticiones

        with patch("mundo_mental.evaluador._medir", side_effect=medir):
            totales, tiempos = _medir_ronda(original, candidata, tipicas, dirigidas, 5, True, 0)
        self.assertEqual(totales, [15, 15])
        self.assertEqual(tiempos, [10, 10])
        for fn in (original, candidata):
            for entradas in (tipicas, dirigidas):
                self.assertEqual(sum(n for f, e, n, c in llamadas if f is fn and e is entradas and c), 5)
        self.assertEqual([f for f, e, _, _ in llamadas if e is tipicas],
                         [original, candidata, candidata, original, original, candidata])

    def test_cinco_victorias_con_ruido_ya_no_bastan(self):
        informe = InformeEvaluacion("equivalente", tiempos_original=[1.] * 7,
                                    tiempos_candidato=[.5] * 5 + [1.2] * 2)
        self.assertGreaterEqual(informe.mejora, .10)
        self.assertEqual(informe.victorias, 5)
        self.assertLess(limite_inferior_bootstrap(informe), 0)
        self.assertFalse(decidir(informe).adoptar)

    def test_ahorro_consistente(self):
        informe = InformeEvaluacion("equivalente", tiempos_original=[1.] * 7,
                                    tiempos_candidato=[.5] * 6 + [1.2])
        self.assertTrue(decidir(informe).adoptar)


class TestEsqueletos(unittest.TestCase):
    def test_union_busqueda_y_deque(self):
        for tipo in ("grafo", "k"):
            for programa in comportamiento.esqueletos(tipo):
                compile(programa, "<esqueleto>", "exec")
        componentes = funcion(comportamiento.esqueletos("grafo")[0])
        self.assertEqual(componentes([(0, 1), (1, 2), (0, 2)], 4), 2)
        corta = funcion(comportamiento.esqueletos("k")[0])
        self.assertEqual(corta([-5, 1, -2], 0), 1)
        self.assertEqual(corta([-5, -1, -2], 0), 0)

    def test_sondea_aristas_de_enteros(self):
        def f(aristas: list[tuple[int, int]], n: int):
            return sum(0 <= a < n and 0 <= b < n for a, b in aristas)

        casos = sondear(f, 7).casos
        anidados = [c for c in casos if c.entrada[0] and isinstance(c.entrada[0][0], tuple)]
        self.assertGreaterEqual(len(anidados), 20)
        self.assertTrue(any(c.es_estres for c in anidados))


class TestSaturacion(unittest.TestCase):
    def test_combina_transformaciones_y_deduplica(self):
        def cambio(a, b):
            def regla(fn):
                for n in ast.walk(fn):
                    if isinstance(n, ast.Constant) and n.value == a:
                        n.value = b
                        return True
                return False
            return regla

        original = ast.parse("def f():\n    return 1").body[0]
        propias = {"aprendida_a": cambio(1, 2), "aprendida_b": cambio(2, 3), "aprendida_c": cambio(3, 1)}
        semilla = [("aprendida_a", "def f():\n    return 2")]
        variantes = reglas.saturar_neuronas(original, propias, semilla)
        self.assertEqual([(n, funcion(c)()) for n, c in variantes], [("aprendida_a+aprendida_b", 3)])


class TestMedirTodo(unittest.TestCase):
    def test_cifras_juez_respetan_el_criterio_original(self):
        with tempfile.TemporaryDirectory() as t:
            carpeta = Path(t)
            (carpeta / "precision.jsonl").write_text('{"estado":"divergente"}\n{"estado":"timeout"}\n{"estado":"equivalente"}\n', encoding="utf-8")
            self.assertEqual(medir_todo.cifras("juez", carpeta, "")["cazados"], 2)

    def test_registra_el_fallo_de_una_etapa_y_continua(self):
        llamadas = []

        class Proceso:
            def __init__(self, comando, **opciones):
                llamadas.append(comando)
                self.fallo = "pytest" in comando
                self.stdout = io.StringIO("--> ancla: 2 de 10\n--> supera la mejora registrada por el experto en 1 de 10\n")

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def wait(self):
                return int(self.fallo)

        with tempfile.TemporaryDirectory() as t, patch.object(medir_todo.subprocess, "Popen", Proceso), \
                patch.object(medir_todo.subprocess, "run") as git, contextlib.redirect_stdout(io.StringIO()):
            git.return_value.returncode = 0
            git.return_value.stdout = "abc\n"
            self.assertEqual(medir_todo.main(["--salida", t]), 1)
            informe = json.loads((Path(t) / "medicion.json").read_text(encoding="utf-8"))
            self.assertEqual(len(llamadas), 6)
            self.assertEqual(informe["etapas"]["ancla"]["cifras"]["resueltas"], 2)
            self.assertEqual(informe["etapas"]["pytest"]["estado"], "error")
            self.assertTrue((Path(t) / "medicion.md").is_file())


if __name__ == "__main__":
    unittest.main()


def test_subclases_no_se_atacan_con_anotaciones():
    """`texto[::-1]` en vez de un bucle sobre `texto` se adopta: una subclase absurda de str no es parte del contrato."""
    original = "def f(texto: str):\n    r = ''\n    for c in texto:\n        r = c + r\n    return r"
    candidata = "def f(texto: str):\n    return texto[::-1]"
    informe = _trabajo_evaluacion(original, candidata, "f", [], None, None, 1, 1.0, 1, True)
    assert informe.equivalente, informe.resumen()
    informe = _trabajo_evaluacion(original, candidata, "f", [], None, None, 1, 1.0, 1, True, comprobar_no_hasheables=True)
    assert informe.estado == "divergente"

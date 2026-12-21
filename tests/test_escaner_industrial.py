"""Suite de pruebas rigurosas para el Escáner AST y el Motor de Triage Evolutivo."""
import ast
import tempfile
import unittest
from pathlib import Path

from mundo_mental.escaner_ast import (
    AnalizadorGrafoLlamadas,
    CalculadorComplejidadCognitiva,
    DetectorAntiPatronesAlgoritmicos,
    EscanerASTIndustrial,
    SeveridadPeligro,
    VisitadorMetricasDetalladas,
)
from mundo_mental.triage_evolutivo import MotorTriageEvolutivo

CODIGO_CUADRATICO_SUCIO = '''"""Módulo sucio deliberado para testing de auditoría."""

def funcion_con_bucle_cuadratico(lista_a, lista_b):
    resultado = ""
    # Anti-patrón 1: Bucle anidado
    for elem_a in lista_a:
        for elem_b in lista_b:
            if elem_a == elem_b:
                # Anti-patrón 2: Concatenación cuadrática de strings
                resultado += str(elem_a)
    return resultado

def funcion_con_busqueda_lineal_peligrosa(items, coleccion):
    res = []
    # Anti-patrón 3: Búsqueda lineal en bucle
    for x in items:
        if x in coleccion:
            res.append(x)
    return res

def funcion_con_excepcion_ciega(datos):
    try:
        val = int(datos)
    except:
        # Anti-patrón 4: Supresión ciega de excepciones
        pass
    return 0

def funcion_con_mutable_default(x, acumulador=[]):
    # Anti-patrón 5: Mutable por defecto
    acumulador.append(x)
    return acumulador
'''

CODIGO_LIMPIO = '''"""Módulo limpio óptimo."""

def busqueda_eficiente(items, conjunto_hash):
    # O(N) limpio usando set
    resultado = []
    for x in items:
        if x in conjunto_hash:
            resultado.append(x)
    return resultado
'''


class TestEscanerIndustrial(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        self.archivo_sucio = self.raiz / "modulo_sucio.py"
        self.archivo_limpio = self.raiz / "modulo_limpio.py"

        self.archivo_sucio.write_text(CODIGO_CUADRATICO_SUCIO, encoding="utf-8")
        self.archivo_limpio.write_text(CODIGO_LIMPIO, encoding="utf-8")

        self.escaner = EscanerASTIndustrial(self.raiz)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_detector_caza_los_cinco_antipatrones_criticos(self) -> None:
        arbol = ast.parse(CODIGO_CUADRATICO_SUCIO)
        detector = DetectorAntiPatronesAlgoritmicos()
        detector.visit(arbol)

        tipos_cazados = {p.tipo for p in detector.peligros}
        self.assertIn("NESTED_LOOP_QUADRATIC", tipos_cazados)
        self.assertIn("QUADRATIC_STRING_CONCAT", tipos_cazados)
        self.assertIn("LINEAR_SEARCH_IN_LOOP", tipos_cazados)
        self.assertIn("BLIND_EXCEPTION_SUPPRESSION", tipos_cazados)
        self.assertIn("MUTABLE_DEFAULT_ARG", tipos_cazados)

        # Verificar severidades
        peligro_busqueda = next(p for p in detector.peligros if p.tipo == "LINEAR_SEARCH_IN_LOOP")
        self.assertEqual(peligro_busqueda.severidad, SeveridadPeligro.CRITICA)

    def test_calculo_metricas_halstead_con_matematica_exacta(self) -> None:
        arbol = ast.parse("def f(a, b): return (a + b) * 2")
        visitador = VisitadorMetricasDetalladas()
        visitador.visit(arbol)
        h = visitador.calcular_metricas_halstead()

        self.assertGreater(h.vocabulario_n, 0)
        self.assertGreater(h.volumen_V, 0.0)
        self.assertGreater(h.dificultad_D, 0.0)
        self.assertGreater(h.esfuerzo_E, 0.0)
        # Comprobar relación matemática formal: E = D * V
        self.assertAlmostEqual(h.esfuerzo_E, round(h.dificultad_D * h.volumen_V, 3), places=1)

    def test_complejidad_cognitiva_penaliza_anidamiento_profundo(self) -> None:
        nodo_cuadratico = next(n for n in ast.parse(CODIGO_CUADRATICO_SUCIO).body if isinstance(n, ast.FunctionDef))  # funcion_con_bucle_cuadratico
        nodo_limpio = next(n for n in ast.parse(CODIGO_LIMPIO).body if isinstance(n, ast.FunctionDef))  # busqueda_eficiente

        assert isinstance(nodo_cuadratico, ast.FunctionDef)
        assert isinstance(nodo_limpio, ast.FunctionDef)

        cognitiva_sucia = CalculadorComplejidadCognitiva.evaluar(nodo_cuadratico)
        cognitiva_limpia = CalculadorComplejidadCognitiva.evaluar(nodo_limpio)

        # El anidamiento profundo for -> for -> if debe tener una penalización mucho más alta
        self.assertGreater(cognitiva_sucia, cognitiva_limpia)
        self.assertGreaterEqual(cognitiva_sucia, 5)

    def test_grafo_llamadas_fan_in_y_fan_out(self) -> None:
        codigo_grafo = '''
def a(): pass
def b(): a()
def c(): a(); b()
'''
        arbol = ast.parse(codigo_grafo)
        grafo = AnalizadorGrafoLlamadas.construir_grafo({"mod.py": arbol})

        # 'a' es llamada por 'b' y por 'c', por tanto fan_in == 2
        self.assertEqual(grafo["a"]["fan_in"], 2)
        # 'c' llama a 'a' y a 'b', fan_out == 2
        self.assertEqual(len(grafo["c"]["fan_out"]), 2)

    def test_triage_prioriza_la_funcion_mas_peligrosa(self) -> None:
        triage = MotorTriageEvolutivo(self.raiz)
        candidatos = triage.compilar_candidatos()

        self.assertTrue(len(candidatos) > 0)
        # La función con búsqueda lineal O(N^2) o con bucle anidado debe ganar el primer puesto
        primer_candidato = candidatos[0]
        self.assertIn("modulo_sucio.py", primer_candidato.archivo)
        self.assertGreater(primer_candidato.puntuacion_triage, 25.0)

        # Comprobar generación de Orden de Trabajo formal
        orden = triage.emitir_orden_de_trabajo_formal(primer_candidato)
        self.assertTrue(orden.id_orden.startswith("ord_triage_"))
        self.assertIn(primer_candidato.funcion, orden.codigo_fuente)


if __name__ == "__main__":
    unittest.main()
"""Tests de la Fase 2: escáner con métodos/async, triage sobre el propio paquete y memoria unificada."""
import ast
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mundo_mental.autoridad import Autoridad
from mundo_mental.biblioteca_v3 import BibliotecaV3, ClaseMemoria
from mundo_mental.cirujano_ast import CirujanoAST, FuncionNoEncontradaError
from mundo_mental.corazon import Corazon
from mundo_mental.curiosidad import Curiosidad
from mundo_mental.escaner_ast import AnalizadorGrafoLlamadas, EscanerASTIndustrial
from mundo_mental.evidencia import ValidadorEvidencia
from mundo_mental.observacion import Centinela, Guardian
from mundo_mental.tipos import OrdenDeTrabajo, ResultadoExperimento
from mundo_mental.triage_evolutivo import MotorTriageEvolutivo

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent

CODIGO_CLASES = '''"""Módulo con clases, métodos y async."""

class Almacen:
    def __init__(self):
        self.items = []

    def agregar(self, x):
        self._validar(x)
        self.items.append(x)

    def _validar(self, x):
        return x is not None

    class Interna:
        def metodo(self):
            return 1


async def traer(origen):
    salida = []
    async for x in origen:
        for y in salida:
            if y == x:
                pass
        salida.append(x)
    return salida


def libre():
    return Almacen()
'''


class TestEscanerConMetodos(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        (self.raiz / "modulo.py").write_text(CODIGO_CLASES, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_analiza_metodos_clases_anidadas_y_async_con_nombre_calificado(self):
        reporte = EscanerASTIndustrial(self.raiz).escanear_archivo(self.raiz / "modulo.py")

        self.assertEqual(
            set(reporte.funciones),
            {"Almacen.__init__", "Almacen.agregar", "Almacen._validar", "Almacen.Interna.metodo", "traer", "libre"},
        )
        self.assertEqual(reporte.total_funciones, 6)
        agregar = reporte.funciones["Almacen.agregar"]
        self.assertTrue(agregar.es_metodo)
        self.assertEqual((agregar.clase, agregar.nombre_simple, agregar.nombre), ("Almacen", "agregar", "Almacen.agregar"))
        self.assertEqual(reporte.funciones["Almacen.Interna.metodo"].clase, "Almacen.Interna")
        self.assertFalse(reporte.funciones["libre"].es_metodo)
        self.assertTrue(reporte.funciones["traer"].es_async)

    def test_detecta_antipatrones_dentro_de_async_for_anidado(self):
        reporte = EscanerASTIndustrial(self.raiz).escanear_archivo(self.raiz / "modulo.py")
        tipos = {p.tipo for p in reporte.funciones["traer"].anti_patrones}
        self.assertIn("NESTED_LOOP_QUADRATIC", tipos)

    def test_grafo_resuelve_self_a_metodo_de_su_clase(self):
        grafo = AnalizadorGrafoLlamadas.construir_grafo({"modulo.py": ast.parse(CODIGO_CLASES)})

        self.assertEqual(grafo["Almacen._validar"]["fan_in"], 1)
        self.assertIn("Almacen._validar", grafo["Almacen.agregar"]["fan_out"])
        self.assertIn("Almacen", grafo["libre"]["fan_out"])  # `Almacen()` no es función: queda por nombre simple
        self.assertEqual(grafo["libre"]["fan_in"], 0)

    def test_escaneo_de_directorio_inyecta_fan_in_por_nombre_calificado(self):
        reportes = EscanerASTIndustrial(self.raiz).escanear_directorio()
        funciones = reportes["modulo.py"].funciones
        self.assertEqual(funciones["Almacen._validar"].llamadas_entrantes_fan_in, 1)
        self.assertGreater(funciones["Almacen._validar"].riesgo_mutacion, 0)

    def test_triage_incluye_metodos_y_puede_excluirlos(self):
        triage = MotorTriageEvolutivo(self.raiz)

        por_defecto = triage.compilar_candidatos(limite_candidatos=20)  # solo funciones puras operables
        self.assertEqual({c.funcion for c in por_defecto}, {"libre"})  # `traer` es async
        sin_filtro_de_pureza = triage.compilar_candidatos(limite_candidatos=20, solo_puras=False)
        self.assertEqual({c.funcion for c in sin_filtro_de_pureza}, {"traer", "libre"})

        con_metodos = triage.compilar_candidatos(limite_candidatos=20, incluir_metodos=True, solo_puras=False)
        self.assertTrue(any(c.es_metodo and c.funcion == "Almacen.agregar" for c in con_metodos))
        agregar = next(c for c in con_metodos if c.funcion == "Almacen.agregar")
        self.assertTrue(agregar.codigo_fuente.startswith("def agregar(self, x):"))  # sin indentación heredada
        self.assertTrue(next(c for c in con_metodos if c.funcion == "traer").es_async)

        sin_metodos = triage.compilar_candidatos(limite_candidatos=20, incluir_metodos=False, solo_puras=False)
        self.assertEqual({c.funcion for c in sin_metodos}, {"traer", "libre"})

    def test_triage_sobre_el_propio_paquete_lista_metodos_reales(self):
        triage = MotorTriageEvolutivo(RAIZ_PROYECTO)

        # Límite holgado: las reglas de reglas.py (funciones largas de nivel superior) llenan los primeros puestos.
        candidatos = triage.compilar_candidatos(limite_candidatos=40, incluir_metodos=True)

        total = sum(len(r.funciones) for r in triage.escaner.reportes_modulos.values())
        self.assertGreater(total, 100)  # antes del arreglo solo se veían 6 funciones de nivel superior
        metodos = [c for c in candidatos if c.es_metodo]
        self.assertTrue(metodos)
        self.assertTrue(all("." in c.funcion for c in metodos))
        self.assertNotIn("funcion_auxiliar_estable", {c.funcion for c in candidatos})


class TestComplejidadCognitivaAsyncYWith(unittest.TestCase):
    def evaluar(self, codigo):
        from mundo_mental.escaner_ast import CalculadorComplejidadCognitiva
        return CalculadorComplejidadCognitiva.evaluar(ast.parse(codigo).body[0])

    def test_el_cuerpo_de_with_y_async_with_cuenta_igual_que_sin_ellos(self):
        sin = self.evaluar("async def f(xs):\n    for x in xs:\n        if x:\n            pass\n")
        con_with = self.evaluar("def f(xs):\n    with a:\n        for x in xs:\n            if x:\n                pass\n")
        con_async = self.evaluar(
            "async def f(xs):\n    async with a:\n        for x in xs:\n            if x:\n                pass\n"
        )
        self.assertGreater(sin, 0)
        self.assertEqual(sin, con_with)
        self.assertEqual(sin, con_async)

    def test_async_for_suma_como_for(self):
        con_for = self.evaluar("def f(xs):\n    for x in xs:\n        if x:\n            pass\n")
        con_async_for = self.evaluar("async def f(xs):\n    async for x in xs:\n        if x:\n            pass\n")
        self.assertEqual(con_for, con_async_for)

    def test_match_suma_complejidad(self):
        sin_match = self.evaluar("def f(x):\n    return x\n")
        con_match = self.evaluar("def f(x):\n    match x:\n        case 1:\n            if x:\n                pass\n")
        self.assertGreater(con_match, sin_match)


class TestCirujanoConMetodos(unittest.TestCase):
    FUENTE = (
        "class A:\n"
        "    def m(self, x):\n"
        "        return x + 1\n"
        "\n"
        "    async def n(self):\n"
        "        return 2\n"
        "\n"
        "def m(x):\n"
        "    return x\n"
    )

    def test_extrae_un_metodo_por_nombre_calificado_y_un_async(self):
        self.assertEqual(
            CirujanoAST.extraer_codigo_funcion(self.FUENTE, "A.m"), "def m(self, x):\n    return x + 1\n"
        )
        self.assertIn("async def n(self)", CirujanoAST.extraer_codigo_funcion(self.FUENTE, "A.n"))

    def test_reemplaza_el_metodo_sin_tocar_la_funcion_homonima(self):
        nuevo = CirujanoAST.reemplazar_funcion_en_fuente(self.FUENTE, "A.m", "def m(self, x):\n    return x + 2\n")

        ast.parse(nuevo)
        self.assertIn("    def m(self, x):\n        return x + 2\n", nuevo)
        self.assertIn("def m(x):\n    return x\n", nuevo)

    def test_nombre_calificado_inexistente_lanza_error(self):
        for nombre in ("B.m", "A.zzz"):
            with self.assertRaises(FuncionNoEncontradaError):
                CirujanoAST.extraer_codigo_funcion(self.FUENTE, nombre)


class BaseConTmp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()


class TestValidadorEnBibliotecaV3(BaseConTmp):
    def resultado(self, **kw):
        base = dict(pregunta_id="p1", nombre="exp", estado="completado", salida=42, reproducible=True, entrada_copia={})
        base.update(kw)
        return ResultadoExperimento(**base)

    def test_la_evidencia_aprobada_queda_sellada_inmortal_e_idempotente(self):
        with BibliotecaV3.en_raiz(self.raiz) as bib:
            validador = ValidadorEvidencia(bib)

            dictamen = validador.evaluar(self.resultado(), "corroborado por B", {"a": 1}, "r", "e")
            repetido = validador.evaluar(self.resultado(), "corroborado por B", {"a": 1}, "r", "e")

            self.assertTrue(dictamen.aprobado)
            self.assertEqual(dictamen.recuerdo_id, repetido.recuerdo_id)
            self.assertEqual(bib.estado()["recuerdos"], 1)
            rec = bib.obtener(dictamen.recuerdo_id)
            self.assertEqual(rec.huella, dictamen.huella)
            self.assertEqual(rec.categoria, "laboratorio_validado")
            self.assertTrue(rec.inmortal)
            self.assertEqual(rec.metadata["concepto"], "exp")
            for _ in range(10):
                bib.cerrar_generacion()
            self.assertIsNotNone(bib.obtener(dictamen.recuerdo_id).contenido)  # no se olvida
            encontrados = bib.buscar("exp corroborado por B", k=1, categoria="laboratorio_validado")
            self.assertEqual(encontrados[0].recuerdo.identificador, dictamen.recuerdo_id)

    def test_la_evidencia_rechazada_no_escribe_nada(self):
        with BibliotecaV3.en_raiz(self.raiz) as bib:
            validador = ValidadorEvidencia(bib)
            self.assertFalse(validador.evaluar(self.resultado(estado="fallido"), "c", {}, "r", "e").aprobado)
            self.assertFalse(validador.evaluar(self.resultado(reproducible=False), "c", {}, "r", "e").aprobado)
            self.assertFalse(validador.evaluar(self.resultado(), "  ", {}, "r", "e").aprobado)
            self.assertEqual(bib.estado()["recuerdos"], 0)


class TestCorazonConBiblioteca(BaseConTmp):
    ORIGINAL = (
        "def deduplicar(lista):\n"
        "    resultado = []\n"
        "    for x in lista:\n"
        "        if x not in resultado:\n"
        "            resultado.append(x)\n"
        "    return resultado\n"
    )

    class CerebroFalso:
        def transformar_codigo(self, prompt, codigo, temperatura=0.2):
            return (
                "def deduplicar(lista):\n"
                "    vistos = set()\n"
                "    resultado = []\n"
                "    for x in lista:\n"
                "        if x not in vistos:\n"
                "            vistos.add(x)\n"
                "            resultado.append(x)\n"
                "    return resultado\n"
            )

    def preparar(self):
        modulo = self.raiz / "modulo_demo.py"
        modulo.write_text(self.ORIGINAL, encoding="utf-8")
        guardian = Guardian(self.raiz)
        autoridad = Autoridad(self.raiz, Centinela(guardian.buzon), guardian)
        corazon = Corazon(autoridad, self.CerebroFalso(), Curiosidad(self.raiz))
        orden = OrdenDeTrabajo("o1", "modulo_demo", "deduplicar", self.ORIGINAL, 1000.0, [], "demo", 0.5)
        return modulo, corazon, orden

    def test_una_optimizacion_adoptada_se_guarda_como_memoria_procedimental_y_se_recupera(self):
        modulo, corazon, orden = self.preparar()

        resultado = corazon.ejecutar_reforma_fisica(modulo, orden, [([1, 2, 2, 3, 1],), ([],)])

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco")
        guardados = corazon.biblioteca.listar(clase=ClaseMemoria.PROCEDIMENTAL, categoria="optimizacion")
        self.assertEqual(len(guardados), 1)
        self.assertEqual(guardados[0].metadata["funcion"], "deduplicar")
        self.assertIn("vistos = set()", guardados[0].contenido)

        ejemplos = corazon.ejemplos_previos(self.ORIGINAL)
        self.assertEqual(len(ejemplos), 1)
        self.assertIn("deduplicar", ejemplos[0])
        self.assertEqual(corazon.biblioteca.obtener(guardados[0].identificador).relevancia, 1.5)  # consultarla la refuerza

    def test_construir_corazon_no_crea_la_base_hasta_el_primer_uso(self):
        _, corazon, _ = self.preparar()
        self.assertFalse((self.raiz / "memoria").exists())
        corazon.biblioteca.estado()
        self.assertTrue((self.raiz / "memoria" / "biblioteca.sqlite3").is_file())

    def test_un_fallo_de_la_biblioteca_no_revierte_una_cirugia_ya_confirmada(self):
        modulo, corazon, orden = self.preparar()

        with mock.patch.object(corazon.biblioteca, "registrar", side_effect=RuntimeError("base bloqueada")):
            resultado = corazon.ejecutar_reforma_fisica(modulo, orden, [([1, 2, 2, 3, 1],), ([],)])

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco")
        self.assertIn("vistos = set()", modulo.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

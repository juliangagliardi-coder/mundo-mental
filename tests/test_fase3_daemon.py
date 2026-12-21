"""Fase 3.6/3.7: DaemonEvolutivo e integración del ciclo completo sobre un proyecto sembrado (modelo falso, sin LLM).

Criterio de la fase: el daemon completa un ciclo real sobre una función sembrada con un anti-patrón, sin prompts
específicos, y revierte correctamente un candidato malo.
"""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mundo_mental.daemon import CandadoInstancia, CandadoOcupado, ConfiguracionDaemon, DaemonEvolutivo, main
from mundo_mental.evaluador import EvaluadorAislado
from mundo_mental.modelos import ModeloGuionado

from datos_sembrado import BUENO, COLGADO, MALO, ROMPE_SUITE, SEMBRADO, TESTS_DEL_PROYECTO

class BaseProyecto(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.proyecto = Path(self.tmp.name)
        self.sembrado = self.proyecto / "sembrado.py"
        self.sembrado.write_text(SEMBRADO, encoding="utf-8")
        (self.proyecto / "tests").mkdir()
        (self.proyecto / "tests" / "test_sembrado.py").write_text(TESTS_DEL_PROYECTO, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def daemon(self, respuestas, limite=30, **config):
        self.modelo = ModeloGuionado(respuestas)
        ajustes = {"pausa_s": 0.0, "reintentos_por_reforma": 1, **config}
        return DaemonEvolutivo(
            self.proyecto,
            modelo=self.modelo,
            directorio_tests=self.proyecto / "tests",
            config=ConfiguracionDaemon(**ajustes),
            subdirectorio=".",
            evaluador=EvaluadorAislado(tiempo_limite_s=limite, rondas=5, presupuesto_benchmark_s=2),
        )

    def bitacora(self, daemon):
        return [json.loads(l) for l in daemon.archivo_bitacora.read_text(encoding="utf-8").splitlines()]


class TestCicloCompleto(BaseProyecto):
    def test_ciclo_real_adopta_un_candidato_bueno_sin_prompts_especificos(self):
        daemon = self.daemon([BUENO])

        informes = daemon.ejecutar(max_ciclos=1)

        self.assertEqual(informes[0]["funcion"], "deduplicar")  # `leer` tiene E/S: fuera del alcance
        self.assertEqual(informes[0]["resultado"], "adoptado_y_escrito_en_disco", informes)
        self.assertIn("vistos = set()", self.sembrado.read_text(encoding="utf-8"))
        prompt = self.modelo.peticiones[0]["usuario"]
        self.assertIn("LINEAR_SEARCH_IN_LOOP", prompt)  # el prompt sale de los datos del triage
        self.assertIn("'set' auxiliar", prompt)
        self.assertIn("idéntico al original", prompt)
        self.assertEqual(self.bitacora(daemon)[-1]["resultado"], "adoptado_y_escrito_en_disco")
        estado = json.loads(daemon.archivo_estado.read_text(encoding="utf-8"))
        registro = estado["sembrado.py::deduplicar"]
        self.assertTrue(registro["optimizada"])  # el código adoptado no se vuelve a reformar
        self.assertEqual(registro["intentos"], 3)  # presupuesto agotado a propósito
        self.assertEqual([r["resultado"] for r in registro["resultados"]], ["adoptado_y_escrito_en_disco"])

    def test_candidato_que_rompe_la_suite_del_proyecto_se_revierte(self):
        daemon = self.daemon([ROMPE_SUITE])

        informes = daemon.ejecutar(max_ciclos=1)

        self.assertEqual(informes[0]["resultado"], "revertido_por_regresion_global", informes)
        self.assertEqual(self.sembrado.read_text(encoding="utf-8"), SEMBRADO)
        self.assertTrue(list((self.proyecto / ".mente" / "autoridad" / "respaldos").glob("*.bak")))
        # Falla por la razón correcta (la docstring), no porque la suite no pueda ni arrancar.
        intento = json.loads(daemon.archivo_bitacora.read_text(encoding="utf-8").splitlines()[-1])
        self.assertEqual(intento["resultado"], "revertido_por_regresion_global")

    def test_la_suite_del_proyecto_arranca_con_y_sin_paquete_de_tests(self):
        guardian = self.daemon([BUENO]).corazon.autoridad.guardian
        ok, salida = guardian.ejecutar_suite_de_pruebas(self.proyecto / "tests", raiz_proyecto=self.proyecto)
        self.assertTrue(ok, salida)
        (self.proyecto / "tests" / "__init__.py").write_text("", encoding="utf-8")
        ok, salida = guardian.ejecutar_suite_de_pruebas(self.proyecto / "tests", raiz_proyecto=self.proyecto)
        self.assertTrue(ok, salida)

    def test_candidato_con_salida_distinta_se_rechaza_sin_tocar_el_archivo(self):
        informes = self.daemon([MALO]).ejecutar(max_ciclos=1)
        self.assertEqual(informes[0]["resultado"], "rechazado_por_curiosidad")
        self.assertEqual(self.sembrado.read_text(encoding="utf-8"), SEMBRADO)

    def test_candidato_con_bucle_infinito_se_corta_sin_tocar_el_archivo(self):
        informes = self.daemon([COLGADO], limite=5).ejecutar(max_ciclos=1)
        self.assertEqual(informes[0]["resultado"], "rechazado_por_curiosidad")
        self.assertEqual(self.sembrado.read_text(encoding="utf-8"), SEMBRADO)

    def test_modo_simulacion_no_escribe(self):
        informes = self.daemon([BUENO], simular=True).ejecutar(max_ciclos=1)
        self.assertEqual(informes[0]["resultado"], "simulado_adoptable")
        self.assertTrue(informes[0]["simulacion"])
        self.assertEqual(self.sembrado.read_text(encoding="utf-8"), SEMBRADO)


class TestControlDelDaemon(BaseProyecto):
    def test_el_archivo_parar_detiene_y_se_consume(self):
        daemon = self.daemon([BUENO])
        daemon.archivo_parar.write_text("", encoding="utf-8")

        informes = daemon.ejecutar(max_ciclos=3)

        self.assertEqual([i["estado"] for i in informes], ["detenido"])
        self.assertEqual(self.modelo.peticiones, [])
        self.assertEqual(self.sembrado.read_text(encoding="utf-8"), SEMBRADO)
        self.assertFalse(daemon.archivo_parar.exists())  # la próxima ejecución no se detiene sola
        self.assertEqual(daemon.ejecutar(max_ciclos=1)[0]["estado"], "reforma")

    def test_simular_no_repite_la_misma_funcion_en_cada_ciclo(self):
        # Simular no gasta presupuesto, así que sin memoria de lo ya simulado cada ciclo elegiría la misma función.
        (self.proyecto / "otra.py").write_text(
            "def pares(lista):\n    r = []\n    for x in lista:\n        if x % 2 == 0 and x not in r:\n"
            "            r.append(x)\n    return r\n",
            encoding="utf-8",
        )
        daemon = self.daemon([BUENO], simular=True)

        informes = daemon.ejecutar(max_ciclos=4)

        funciones = [i.get("funcion") for i in informes if i["estado"] == "reforma"]
        self.assertEqual(len(funciones), len(set(funciones)))  # ninguna repetida
        self.assertEqual(set(funciones), {"deduplicar", "pares"})
        self.assertEqual(informes[-1]["estado"], "sin_candidatos")

    def test_el_nucleo_de_seguridad_no_se_reforma_por_defecto(self):
        # `evaluador.py` pertenece al núcleo protegido: el daemon no debe apuntar a quien lo vigila.
        (self.proyecto / "evaluador.py").write_text("def lenta(lista):\n    r = []\n    for x in lista:\n        if x not in r:\n            r.append(x)\n    return r\n", encoding="utf-8")
        daemon = self.daemon([BUENO], simular=True)

        informes = daemon.ejecutar(max_ciclos=4)

        self.assertEqual({i.get("archivo") for i in informes if i["estado"] == "reforma"}, {"sembrado.py"})

        abierto = self.daemon([BUENO], simular=True, protegidos=frozenset())
        archivos = {i.get("archivo") for i in abierto.ejecutar(max_ciclos=4) if i["estado"] == "reforma"}
        self.assertEqual(archivos, {"sembrado.py", "evaluador.py"})

    def test_la_bitacora_guarda_el_codigo_propuesto_en_las_simulaciones(self):
        daemon = self.daemon([BUENO], simular=True)

        informe = daemon.ejecutar(max_ciclos=1)[0]

        self.assertEqual(informe["resultado"], "simulado_adoptable")
        self.assertIn("vistos = set()", informe["codigo"])
        self.assertIn("vistos = set()", self.bitacora(daemon)[-1]["codigo"])

    def test_simular_no_gasta_el_presupuesto_de_la_ejecucion_real(self):
        for _ in range(3):  # tres ejecuciones simuladas (cada una es un proceso/instancia nueva)
            simulado = self.daemon([BUENO], simular=True, max_intentos_por_funcion=1)
            self.assertEqual(simulado.ejecutar(max_ciclos=1)[0]["resultado"], "simulado_adoptable")

        real = self.daemon([BUENO], max_intentos_por_funcion=1).ejecutar(max_ciclos=1)

        self.assertEqual(real[0]["resultado"], "adoptado_y_escrito_en_disco", real)

    def test_presupuesto_por_funcion_y_reinicio_cuando_cambia_el_codigo(self):
        daemon = self.daemon([MALO], max_intentos_por_funcion=2, clasico=True)  # cuenta llamadas del camino clásico

        informes = daemon.ejecutar(max_ciclos=5)

        self.assertEqual([i["estado"] for i in informes], ["reforma", "reforma", "sin_candidatos"])
        # Ciclo 1: una petición. Ciclo 2: la mente recuerda que MALO ya se rechazó, así que al repetirlo se piden dos
        # muestras más (sin evaluarlo de nuevo): 1 + 3.
        self.assertEqual(len(self.modelo.peticiones), 4)

        # Si alguien cambia el código de la función, vuelve a tener presupuesto.
        self.sembrado.write_text(SEMBRADO.replace("resultado = []", "resultado = list()"), encoding="utf-8")
        otra_vez = daemon.ejecutar(max_ciclos=1)
        self.assertEqual(otra_vez[0]["estado"], "reforma")
        self.assertEqual(otra_vez[0]["intento"], 1)

    def test_candado_de_instancia_unica_del_sistema_operativo(self):
        ruta = self.proyecto / "candado"
        primero = CandadoInstancia(ruta)
        primero.adquirir()
        try:
            self.assertEqual(primero.ruta_pid.read_text(encoding="utf-8"), str(os.getpid()))
            with self.assertRaises(CandadoOcupado) as ctx:
                CandadoInstancia(ruta).adquirir()  # otro manejador del mismo archivo: el SO lo rechaza
            self.assertIn(str(os.getpid()), str(ctx.exception))
        finally:
            primero.liberar()
        self.assertFalse(primero.ruta_pid.exists())

        # Un archivo de candado que quedó de un cierre abrupto no bloquea: el SO ya soltó el candado.
        ruta.write_text("restos", encoding="utf-8")
        with CandadoInstancia(ruta):
            pass

    def test_dos_daemons_no_operan_a_la_vez_sobre_la_misma_mente(self):
        primero, segundo = self.daemon([BUENO]), self.daemon([BUENO])
        with primero.candado:
            with self.assertRaises(CandadoOcupado):
                segundo.ejecutar(max_ciclos=1)
        self.assertEqual(segundo.ejecutar(max_ciclos=1)[0]["estado"], "reforma")

    def test_main_en_modo_simulacion_sin_servidor_de_modelo(self):
        entorno = {"MUNDO_MENTAL_PROVEEDOR": "http", "MUNDO_MENTAL_API_URL": "http://127.0.0.1:9/v1"}
        with mock.patch.dict(os.environ, entorno):
            codigo = main(["--proyecto", str(self.proyecto), "--subdirectorio", ".", "--ciclos", "1", "--simular", "--pausa", "0", "--intentos", "1"])
        self.assertEqual(codigo, 0)
        self.assertEqual(self.sembrado.read_text(encoding="utf-8"), SEMBRADO)
        bitacora = (self.proyecto / ".mente" / "daemon" / "bitacora.jsonl").read_text(encoding="utf-8")
        self.assertIn("rechazado_por_curiosidad", bitacora)  # el modelo no respondió: no hubo candidato


if __name__ == "__main__":
    unittest.main()

"""Actividad: el registro de llamadas reales entre funciones de Mundo Mental que dibuja el visor."""
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path

import pytest

from mundo_mental import actividad
from mundo_mental.prompt_reforma import ContextoReforma, construir_prompt

pytestmark = pytest.mark.skipif(not hasattr(sys, "monitoring"), reason="sys.monitoring necesita Python 3.12+")


def _codigo(ruta: str, qualname: str):
    return types.SimpleNamespace(co_filename=ruta, co_qualname=qualname, co_name=qualname.split(".")[-1])


class TestClave(unittest.TestCase):
    def test_identificadores_como_los_del_visor(self):
        self.assertEqual(actividad.clave_de_codigo(_codigo("C:\\repo\\mundo_mental\\corazon.py", "Corazon._reformar")),
                         "mundo_mental/corazon.py::Corazon._reformar")
        # La copia congelada del entrenamiento se reconoce igual.
        self.assertEqual(actividad.clave_de_codigo(_codigo("/x/.trabajo.codigo/mundo_mental/visor/datos.py", "f")),
                         "mundo_mental/visor/datos.py::f")
        # Una función anidada cuenta como la que la contiene.
        self.assertEqual(actividad.clave_de_codigo(_codigo("/r/mundo_mental/a.py", "g.<locals>.h")), "mundo_mental/a.py::g")

    def test_fuera_del_paquete_codigo_de_modulo_y_el_propio_registro_no_cuentan(self):
        for codigo in (_codigo("/usr/lib/python3/json/__init__.py", "dumps"), _codigo("/r/mundo_mental/a.py", "<module>"),
                       _codigo("/r/mundo_mental/a.py", "<lambda>"), _codigo("/r/mundo_mental/actividad.py", "Registro.volcar")):
            self.assertIsNone(actividad.clave_de_codigo(codigo), codigo)


class TestRegistro(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.mente = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_cuenta_las_llamadas_reales_entre_funciones_del_paquete(self):
        registro = actividad.Registro(self.mente, periodo_s=60)
        self.assertTrue(registro.iniciar())
        try:
            for _ in range(5):
                construir_prompt(ContextoReforma("f", "def f():\n    return 1"))
        finally:
            registro.detener()  # vuelca lo acumulado y libera sys.monitoring
        self.assertIsNone(sys.monitoring.get_tool(sys.monitoring.PROFILER_ID))
        lineas, _ = actividad.leer(self.mente)
        total = {}
        for linea in lineas:
            for origen, destino, n in linea["llamadas"]:
                total[(origen, destino)] = total.get((origen, destino), 0) + n
        self.assertEqual(total[("mundo_mental/prompt_reforma.py::construir_prompt", "mundo_mental/prompt_reforma.py::_construir")], 5)
        # Llamada desde fuera del paquete (este test): sin origen.
        self.assertEqual(total[("", "mundo_mental/prompt_reforma.py::construir_prompt")], 5)

    def test_guarda_muestras_de_los_argumentos_reales_y_se_pueden_leer(self):
        from mundo_mental.taller import literal_ampliado

        registro = actividad.Registro(self.mente, periodo_s=60)
        self.assertTrue(registro.iniciar())
        try:
            for i in range(5):
                literal_ampliado(f"[{i}] * 2")
        finally:
            registro.detener()
        reales = actividad.entradas_reales(self.mente, "mundo_mental\\taller.py", "literal_ampliado")
        self.assertEqual(reales[:3], [("[0] * 2",), ("[1] * 2",), ("[2] * 2",)])  # las 3 primeras llamadas

    def test_solo_literales_pequenos_y_nunca_se_ejecuta_nada_del_archivo(self):
        self.assertEqual(actividad.argumentos_literales((["a", ""], 3)), "(['a', ''], 3)")
        self.assertIsNone(actividad.argumentos_literales((object(),)))
        self.assertIsNone(actividad.argumentos_literales(("x" * 5000,)))
        ruta = self.mente / actividad.ARCHIVO_ENTRADAS
        ruta.write_text(json.dumps({"funcion": "mundo_mental/a.py::f", "args": ["(['a'], 1)", "__import__('os')"]})
                        + "\n", encoding="utf-8")
        self.assertEqual(actividad.entradas_reales(self.mente, "mundo_mental\\a.py", "f"), [(["a"], 1)])

    def test_sin_llamadas_no_escribe_nada(self):
        actividad.Registro(self.mente).volcar()
        self.assertFalse((self.mente / actividad.ARCHIVO).exists())

    def test_se_puede_desactivar(self):
        anterior = os.environ.get("MUNDO_MENTAL_ACTIVIDAD")
        os.environ["MUNDO_MENTAL_ACTIVIDAD"] = "0"
        try:
            self.assertIsNone(actividad.iniciar(self.mente))
        finally:
            if anterior is None:
                del os.environ["MUNDO_MENTAL_ACTIVIDAD"]
            else:
                os.environ["MUNDO_MENTAL_ACTIVIDAD"] = anterior

    def test_el_visor_suma_la_actividad_de_cada_mente(self):
        from mundo_mental.visor.datos import FuenteDatos, Mente, RaizCodigo

        ruta = self.mente / actividad.ARCHIVO
        lineas = [{"t": 10.0, "pid": 1, "llamadas": [["a", "b", 2], ["", "b", 1]]},
                  {"t": 11.0, "pid": 2, "llamadas": [["a", "b", 3]]}]
        ruta.write_text("".join(json.dumps(x) + "\n" for x in lineas), encoding="utf-8")
        datos = FuenteDatos([RaizCodigo("proyecto", self.mente)], [Mente("principal", self.mente)])
        llamadas, cursores, frescura = datos.actividad({"principal": {"firma": "", "pos": 0}})
        self.assertEqual(llamadas, [["a", "b", 5], ["", "b", 1]])
        self.assertEqual(frescura, {"principal": 11.0})
        # La siguiente lectura solo trae lo nuevo.
        self.assertEqual(datos.actividad(cursores)[0], [])


if __name__ == "__main__":
    unittest.main()

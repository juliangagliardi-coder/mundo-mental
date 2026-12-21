"""Configuración compartida de pytest.

Los tests que lanzan subprocesos (evaluador aislado, daemon, CLI) se marcan como `lento`:
    pytest -m "not lento"     # ciclo rápido de desarrollo
    pytest                    # todo
`python -m unittest discover -s tests` sigue funcionando para los tests escritos como `unittest.TestCase`.
"""
import os

import pytest

# El cirujano determinista (mundo_mental/reglas.py) resuelve sin modelo muchas de las funciones sembradas en los tests,
# que existen para probar el camino del modelo. Se desactiva para toda la suite (también en los subprocesos, que
# heredan el entorno); los tests de las reglas lo activan explícitamente.
os.environ["MUNDO_MENTAL_REGLAS"] = "0"

MODULOS_LENTOS = {"test_fase3_evaluador", "test_fase3_daemon", "test_fase3_corazon", "test_fase4_integracion"}
CLASES_LENTAS = {"TestTierra", "TestArrancarTierra", "TestCorazonConBiblioteca", "TestModeloHTTP"}


def pytest_collection_modifyitems(items):
    for item in items:
        modulo = item.module.__name__.split(".")[-1]
        clase = item.cls.__name__ if item.cls is not None else ""
        if modulo in MODULOS_LENTOS or clase in CLASES_LENTAS or "tierra" in item.name:
            item.add_marker(pytest.mark.lento)

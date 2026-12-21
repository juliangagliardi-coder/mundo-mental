"""Fábrica de datos: extraer funciones válidas de respuestas de modelos (sin llamar a ninguno)."""
import importlib.util
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "entrenamiento"))
_spec = importlib.util.spec_from_file_location("fabrica_datos", RAIZ / "entrenamiento" / "fabrica_datos.py")
fab = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fab)


def test_extrae_solo_funciones_que_compilan():
    texto = ("Claro, aquí tienes:\n```python\ndef buena(x: int) -> int:\n    return x + 1\n\n\n"
             "def rota(x:\n    return\n\n\ndef otra(s: str) -> str:\n    return s[::-1]\n```\nFin.")
    f = fab.funciones_de_respuesta(texto)
    assert set(f) == {"buena", "otra"}
    assert "return x + 1" in f["buena"]


def test_sin_bloque_de_codigo_tambien_sirve():
    assert list(fab.funciones_de_respuesta("def f():\n    return 1\nTexto suelto")) == ["f"]

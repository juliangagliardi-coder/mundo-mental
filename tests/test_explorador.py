"""Explorador v0: rasgos de tamaño fijo y un clasificador que aprende un patrón obvio."""
import importlib.util
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("explorador", RAIZ / "entrenamiento" / "explorador.py")
ex = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)

LISTA = "def f(a, b):\n    r = []\n    for x in a:\n        if x in b:\n            r.append(x)\n    return r\n"
CUENTA = "def f(a):\n    r = {}\n    for x in a:\n        r[x] = a.count(x)\n    return r\n"


def test_rasgos_tamano_fijo_y_distinguen_dentro_del_bucle():
    v1, v2 = ex.rasgos(LISTA), ex.rasgos(CUENTA)
    assert v1.shape == v2.shape and not np.allclose(v1, v2)


def test_validar_aprende_dos_patrones_separables():
    codigos, etiquetas, origenes = [], [], []
    for i in range(12):
        codigos += [LISTA.replace("f(", f"f{i}("), CUENTA.replace("f(", f"g{i}(")]
        etiquetas += ["conjunto_para_pertenencia", "counter_para_count"]
        origenes += [f"f{i}", f"g{i}"]
    r = ex.validar(codigos, etiquetas, origenes)
    assert r["top1"] == 1.0 and r["mayoritaria"] <= 0.5


def test_etiqueta_real():
    assert ex.etiqueta_real({"nuevo": ["set", ".add"]}) == "conjunto_para_pertenencia"
    assert ex.etiqueta_real({"nuevo": ["import:Counter", "set"]}) == "counter_para_count"
    assert ex.etiqueta_real({"nuevo": []}) == ""

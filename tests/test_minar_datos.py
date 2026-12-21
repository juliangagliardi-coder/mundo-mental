"""Minero de pares (antes, después) de los entrenamientos."""
import importlib.util
import json
import sqlite3
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("minar_datos", RAIZ / "entrenamiento" / "minar_datos.py")
minar = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(minar)

ANTES = 'def f(lista, x):\n    """Doc."""\n    return [y for y in lista if y in x]\n'
DESPUES = 'def f(lista, x):\n    s = set(x)\n    return [y for y in lista if y in s]\n'


def test_normalizar_ignora_docstring_y_formato():
    assert minar.normalizar(ANTES) == minar.normalizar('def f(lista,x):\n  return [y for y in lista if y in x]')
    assert minar.normalizar("def (") is None


def test_analizar_marca_lo_nuevo_y_los_rasgos():
    p = minar.analizar({"funcion": "f", "antes": ANTES, "despues": DESPUES})
    assert "set" in p["nuevo"]
    assert p["rasgos"]["in"] == 1 and p["rasgos"]["comprensiones"] == 1


def _mente(tmp_path, pares):
    mente = tmp_path / ".mente"
    (mente / "memoria").mkdir(parents=True)
    con = sqlite3.connect(mente / "memoria" / "biblioteca.sqlite3")
    con.execute("create table recuerdos (clase, categoria, contenido, metadata)")
    for antes, despues in pares:
        con.execute("insert into recuerdos values ('procedimental','optimizacion',?,?)",
                    (despues, json.dumps({"codigo_previo": antes, "funcion": "f", "mejora": "0.5"})))
    con.commit()
    con.close()
    return mente


def test_minar_deduplica_y_descarta_pares_sin_cambio(tmp_path):
    mente = _mente(tmp_path, [(ANTES, DESPUES), (ANTES, DESPUES), (ANTES, ANTES)])
    pares = minar.minar([mente])
    assert len(pares) == 1 and pares[0]["mejora"] == 0.5
    assert "Pares únicos: 1" in minar.informe(pares)

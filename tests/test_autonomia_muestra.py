"""La muestra de autonomía es fija por nombres: no depende del orden ni del tamaño de los gimnasios."""
import json
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "entrenamiento"))
sys.path.insert(0, str(RAIZ))

import autonomia  # noqa: E402
from condiciones import ejercicios  # noqa: E402


def test_muestra_versionada_tiene_80_nombres_distintos_y_existen():
    nombres = json.loads(autonomia.MUESTRA.read_text(encoding="utf-8"))["funciones"]
    assert len(nombres) == 80 and len(set(nombres)) == 80
    assert [m[1] for m in autonomia.muestra_fija(ejercicios())] == nombres


def test_el_orden_de_la_lista_no_cambia_la_muestra():
    lista = ejercicios()
    assert [m[1] for m in autonomia.muestra_fija(list(reversed(lista)))] == [m[1] for m in autonomia.muestra_fija(lista)]


def test_falta_un_nombre_falla_con_mensaje_claro():
    lista = [e for e in ejercicios() if e[1] != autonomia.json.loads(autonomia.MUESTRA.read_text(encoding="utf-8"))["funciones"][0]]
    with pytest.raises(SystemExit, match="ya no están en los gimnasios"):
        autonomia.muestra_fija(lista)

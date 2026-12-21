"""Contratos de funciones pequeñas que una "optimización" rompió sin que nada lo notara (noviembre de 2026).

Cada test fija un comportamiento que las propuestas simuladas cambiaban: orden de aparición, no evaluar código,
rechazar bool como número.
"""
import pytest

from mundo_mental import actividad, biblioteca_v3, estres


def test_constantes_de_respeta_el_orden_de_aparicion():
    fuente = "def f(x):\n    \"\"\"doc zz\"\"\"\n    return [']', '(', 'b', 'a(']\n"
    assert estres.constantes_de(fuente, "f") == "](ba"


def test_argumentos_literales_no_evalua_codigo_y_exige_ida_y_vuelta():
    class Raro:
        def __repr__(self):
            return "__import__('os').getcwd()"

    assert actividad.argumentos_literales((Raro(),)) is None
    assert actividad.argumentos_literales((1, "a", [2, 3], {"k": (4,)})) == "(1, 'a', [2, 3], {'k': (4,)})"
    assert actividad.argumentos_literales((float("nan"),)) is None  # nan != nan: no se reconstruye igual
    profundo = [[[[[1]]]]]
    assert actividad.argumentos_literales((profundo,)) is None


@pytest.mark.parametrize("valor", [True, False])
def test_entero_y_real_rechazan_bool(valor):
    with pytest.raises(ValueError):
        biblioteca_v3._entero(valor, "x", 0, 10)
    with pytest.raises(ValueError):
        biblioteca_v3._real(valor, "x", 0.0, 10.0)
    assert biblioteca_v3._entero(3, "x", 0, 10) == 3
    assert biblioteca_v3._real(3, "x", 0.0, 10.0) == 3.0


def test_es_coleccion_reconoce_comprensiones_y_constructores():
    import ast

    from mundo_mental.escaner_ast import DetectorEfectos
    for codigo in ("[x for x in y]", "{x for x in y}", "{k: 1 for k in y}", "list(y)", "set()", "dict()",
                   "tuple(y)", "sorted(y)", "[]", "()", "{}"):
        assert DetectorEfectos._es_coleccion(ast.parse(codigo, mode="eval").body), codigo
    for codigo in ("x", "f(y)", "1", "y.copy()"):
        assert not DetectorEfectos._es_coleccion(ast.parse(codigo, mode="eval").body), codigo


def test_describir_tolera_casos_sin_descripcion_de_texto():
    from types import SimpleNamespace

    casos = [SimpleNamespace(descripcion=None), SimpleNamespace(), SimpleNamespace(descripcion=estres.PREFIJO + ":ab")]
    assert estres.describir(casos) == ["ab"]

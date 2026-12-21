"""Ralentizador: las inversas producen código distinto, y la validación acepta solo lo equivalente y más lento."""
import importlib.util
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("ralentizador", RAIZ / "entrenamiento" / "ralentizador.py")
r = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r)

RAPIDA = '''def comunes(a: list, b: list) -> list:
    """Elementos de a que están en b."""
    sb = set(b)
    salida = []
    for x in a:
        if x in sb:
            salida.append(x)
    return salida
'''


def test_set_a_lista_y_meter_invariante():
    vs = dict(r.variantes(RAPIDA))
    assert "sb = list(b)" in vs["set_a_lista"]
    assert "if x in set(b)" in vs["meter_invariante"]


def test_inversas_de_counter_get_deque_cache():
    codigo = ("@lru_cache(None)\ndef f(xs, d, k):\n    q = deque(xs)\n    q.appendleft(1)\n    q.popleft()\n"
              "    return Counter(xs), d.get(k, 0)\n")
    vs = dict(r.variantes(codigo))
    assert ".count(_k)" in vs["counter_a_count"]
    assert "d.items()" in vs["get_a_busqueda"]
    assert "pop(0)" in vs["deque_a_lista"] and "insert(0, 1)" in vs["deque_a_lista"]
    assert "lru_cache" not in vs["quitar_cache"]


def test_join_y_bisect_inversos_son_equivalentes():
    codigo = ("def f(xs: list[str], orden: list[int], x: int) -> tuple:\n    import bisect\n"
              "    return ', '.join(xs), bisect.bisect_left(orden, x), bisect.bisect_right(orden, x)\n")
    vs = dict(r.variantes(codigo))
    ns_r, ns_j, ns_b = {}, {}, {}
    exec(codigo, ns_r)
    exec(vs["join_a_suma"], ns_j)
    exec(vs["bisect_a_lineal"], ns_b)
    for xs, orden, x in [([], [], 0), (["a"], [1], 1), (["a", "b", ""], [1, 2, 2, 5], 2), (["x"] * 3, [0, 3], 9)]:
        esperado = ns_r["f"](xs, orden, x)
        assert ns_j["f"](xs, orden, x) == esperado and ns_b["f"](xs, orden, x) == esperado
    try:
        ns_j["f"](["a", 1], [], 0)
    except TypeError:
        pass
    else:
        raise AssertionError("join con un no-texto debe lanzar TypeError, como el original")


def test_validar_acepta_equivalente_y_lento():
    lento = dict(r.variantes(RAPIDA))["meter_invariante"]
    for _ in range(3):  # la medición de lentitud puede fallar una vez con la CPU ocupada por otro proceso
        res = r.validar(RAPIDA, lento, "comunes")
        if res["ok"]:
            break
    assert res["ok"], res
    assert res["factor"] >= r.FACTOR_MINIMO and len(res["ejemplos"]) >= 3


def test_validar_rechaza_lo_que_cambia_el_resultado():
    roto = RAPIDA.replace("if x in sb", "if x not in sb")
    assert r.validar(RAPIDA, roto, "comunes")["motivo"] == "distinto"


def test_renombrar_respeta_la_recursion():
    codigo = "def fib(n):\n    return n if n < 2 else fib(n - 1) + fib(n - 2)\n"
    assert "fib_x(n - 1)" in r._renombrar(codigo, "fib_x")

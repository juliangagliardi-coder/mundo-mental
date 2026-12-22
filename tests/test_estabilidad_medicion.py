"""Medición estable (fila 4): test secuencial, mejor trozo por ronda y entorno de medida restaurable."""
import math
import random
import sys
from unittest.mock import patch

from mundo_mental import evaluador as ev
from mundo_mental.adopcion import decidir
from mundo_mental.evaluador import InformeEvaluacion


def _informe(originales, candidatas):
    return InformeEvaluacion("equivalente", tiempos_original=list(originales), tiempos_candidato=list(candidatas))


def test_limites_son_deterministas_y_ordenados():
    o = [1.0 + 0.01 * i for i in range(9)]
    c = [0.8 + 0.01 * i for i in range(9)]
    a = ev.limites_ahorro(o, c)
    assert a == ev.limites_ahorro(o, c)
    assert a[0] <= a[1]


def test_limites_none_con_serie_corta_o_invalida():
    assert ev.limites_ahorro([1.0, 1.0], [0.5, 0.5]) is None
    assert ev.limites_ahorro([1.0, 1.0, 0.0], [0.5, 0.5, 0.5]) is None
    assert ev.limites_ahorro([1.0] * 3, [0.5] * 4) is None


def test_ganancia_clara_o_nula_no_es_indecisa():
    assert not ev.resultado_indeciso([1.0] * 9, [0.5] * 9)
    assert not ev.resultado_indeciso([1.0] * 9, [1.0] * 9)


def test_ahorro_pegado_al_umbral_es_indeciso():
    rng = random.Random(1)
    o = [1.0] * 9
    c = [0.90 + rng.uniform(-0.03, 0.03) for _ in range(9)]
    assert ev.resultado_indeciso(o, c)


def test_serie_corta_no_se_da_por_indecisa():
    assert not ev.resultado_indeciso([1.0] * 4, [0.9] * 4)


def test_ronda_emparejada_escala_a_las_repeticiones():
    llamadas = {"o": 0, "c": 0}

    def fn_o(x):
        llamadas["o"] += 1

    def fn_c(x):
        llamadas["c"] += 1

    (to, do), (tc, dc) = ev._ronda_emparejada(fn_o, fn_c, [(1,)], [], 40, False, 0)
    assert llamadas["o"] == llamadas["c"] == 40  # 4 trozos de 10 por función
    assert do == dc == 0.0 and to > 0 and tc > 0 and math.isfinite(to)


def test_ronda_con_una_repeticion_no_trocea():
    n = []
    ev._ronda_emparejada(lambda x: n.append(1), lambda x: n.append(2), [(1,)], [(2,)], 1, False, 1)
    assert sorted(n) == [1, 1, 2, 2]  # tipica + dirigida de cada función, una vez


def test_ronda_conserva_un_par_real_si_los_minimos_caen_en_trozos_distintos():
    # A/B: 1,8; B/A: 2,3. El segundo par tiene menor coste conjunto.
    # Los mínimos independientes 1 y 2 nunca convivieron en un par.
    with patch.object(ev, "_medir", side_effect=[1.0, 8.0, 2.0, 3.0]):
        o, c = ev._ronda_emparejada(lambda x: x, lambda x: x, [(1,)], [], 2, False, 0, trozos=2)
    assert o == (6.0, 0.0) and c == (4.0, 0.0)


def test_entorno_de_medida_restaura_prioridad_y_afinidad():
    if sys.platform != "win32":
        with ev._entorno_de_medida():
            pass
        return
    import ctypes
    k = ctypes.windll.kernel32
    k.GetCurrentProcess.restype = ctypes.c_void_p
    h = ctypes.c_void_p(k.GetCurrentProcess())
    k.GetPriorityClass.argtypes = [ctypes.c_void_p]
    antes = k.GetPriorityClass(h)
    with ev._entorno_de_medida():
        assert k.GetPriorityClass(h) in (0x80, antes)
    assert k.GetPriorityClass(h) == antes


def test_adopcion_exige_que_el_limite_inferior_llegue_al_minimo():
    # mediana 12 % pero ruido: el límite inferior del 95 % queda por debajo del 10 %: no se adopta.
    o = [1.0] * 7
    c = [0.88, 0.80, 0.97, 0.88, 0.70, 0.99, 0.88]
    informe = _informe(o, c)
    d = decidir(informe)
    assert d.mejora >= 0.10 and d.ahorro_inferior < 0.10 and not d.adoptar
    # el mismo ahorro con serie limpia sí se adopta
    assert decidir(_informe(o, [0.86] * 7)).adoptar

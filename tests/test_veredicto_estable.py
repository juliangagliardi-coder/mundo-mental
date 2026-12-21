"""Veredicto estable: la misma función, el mismo veredicto, sin cambiar los umbrales del criterio."""
import random

from mundo_mental.adopcion import Complejidad, MAX_PROCESOS, veredicto_estable
from mundo_mental.evaluador import InformeEvaluacion


def informe(ahorro, razon_tipica=None, dirigida=0.55, rondas=7, ruido=0.0, rng=None):
    """Informe sintético: una parte típica (original 1, candidato `razon_tipica`) y otra dirigida (original 3)."""
    rng = rng or random.Random(0)
    o, c, to, tc = [], [], [], []
    for _ in range(rondas):
        jitter = 1 + rng.gauss(0, ruido)
        if razon_tipica is None:
            o.append(1.0)
            c.append((1 - ahorro) * jitter)
        else:
            to.append(1.0)
            tc.append(razon_tipica * jitter)
            o.append(1.0 + 3.0)
            c.append(razon_tipica * jitter + 3.0 * (1 - dirigida))
    return InformeEvaluacion("equivalente", tiempos_original=o, tiempos_candidato=c, tiempos_original_tipico=to,
                             tiempos_candidato_tipico=tc)


def secuencia(generador):
    llamadas = []

    def evaluar():
        llamadas.append(1)
        return generador(len(llamadas))
    return evaluar, llamadas


def test_ganancia_clara_se_decide_con_una_sola_evaluacion():
    evaluar, llamadas = secuencia(lambda i: informe(0.6))
    d = veredicto_estable(evaluar)
    assert d.adoptar and len(llamadas) == 1


def test_sin_ganancia_se_rechaza_con_una_sola_evaluacion():
    evaluar, llamadas = secuencia(lambda i: informe(0.0))
    d = veredicto_estable(evaluar)
    assert not d.adoptar and len(llamadas) == 1


def test_una_evaluacion_no_equivalente_rechaza_de_inmediato():
    evaluar, llamadas = secuencia(lambda i: InformeEvaluacion("divergente", error="x"))
    d = veredicto_estable(evaluar)
    assert not d.adoptar and len(llamadas) == 1


def test_menos_complejo_sin_perder_se_adopta():
    evaluar, _ = secuencia(lambda i: informe(0.0))
    d = veredicto_estable(evaluar, complejidad_original=Complejidad(5, 5), complejidad_candidato=Complejidad(1, 1))
    assert d.adoptar


def test_lo_tipico_cerca_del_limite_da_siempre_el_mismo_veredicto():
    # La razón típica verdadera es 1,92 (límite 2,0) y varía entre procesos con desviación 0,11: una medición votaba al
    # azar; con el intervalo entre procesos el veredicto es el mismo en todas las corridas.
    veredictos = set()
    for semilla in range(30):
        rng = random.Random(semilla)
        evaluar, llamadas = secuencia(lambda i: informe(0.0, razon_tipica=rng.gauss(1.92, 0.11), rng=rng))
        d = veredicto_estable(evaluar)
        veredictos.add(d.adoptar)
        assert len(llamadas) <= MAX_PROCESOS
    assert veredictos == {True}


def test_lo_tipico_claramente_peor_se_rechaza_siempre():
    for semilla in range(10):
        rng = random.Random(semilla)
        evaluar, _ = secuencia(lambda i: informe(0.0, razon_tipica=rng.gauss(2.5, 0.11), rng=rng))
        assert not veredicto_estable(evaluar).adoptar


def test_ahorro_algo_por_debajo_del_umbral_nunca_se_adopta_y_algo_por_encima_siempre():
    for verdadero, esperado in ((0.07, False), (0.14, True)):
        for semilla in range(30):
            rng = random.Random(semilla)
            evaluar, _ = secuencia(lambda i: informe(rng.gauss(verdadero, 0.03), ruido=0.01, rng=rng))
            assert veredicto_estable(evaluar).adoptar is esperado


def test_agotados_los_procesos_decide_la_media_y_lo_dice():
    rng = random.Random(3)
    evaluar, llamadas = secuencia(lambda i: informe(rng.gauss(0.10, 0.03), ruido=0.01, rng=rng))
    d = veredicto_estable(evaluar, max_procesos=4)
    assert len(llamadas) <= 4
    assert "media" in d.motivo or "Confirmado" in d.motivo or "Rechazado" in d.motivo

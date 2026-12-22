"""Una neurona (o regla general) que cambia el resultado en algún sitio de los gimnasios no nace."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "entrenamiento"))
sys.path.insert(0, str(RAIZ))

from mundo_mental.generalizacion import MoleculaGeneral  # noqa: E402
from mundo_mental.moleculas import Molecula  # noqa: E402

MALA = ("v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)",
        "v0 = set()\nfor v1 in v2:\n    if v1 not in v0:\n        v0.add(v1)")  # aprendida_b9664d: devuelve un set


def test_una_neurona_que_cambia_el_resultado_no_nace():
    import nacer
    motivo = nacer.refutacion_en_sitios(Molecula(*MALA))
    assert motivo is not None and "divergente" in motivo


def test_una_regla_general_que_cambia_el_resultado_no_nace():
    import generalizar
    motivo = generalizar.refutacion_en_sitios(MoleculaGeneral(*MALA))
    assert motivo is not None and "divergente" in motivo


def test_sin_sitios_no_hay_nada_que_refutar():
    import nacer
    assert nacer.refutacion_en_sitios(Molecula("v0 = 17\nv1 = 19\nv2 = v0 * v1 * 23 + 29", "v2 = 17 * 19 * 23 + 29")) is None

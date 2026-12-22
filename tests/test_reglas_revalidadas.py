"""Las reglas refutadas por la revalidación con el juez de v1.0 están retiradas y no pueden volver a nacer."""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "entrenamiento"))
sys.path.insert(0, str(RAIZ))

RETIRADAS = ["aprendida_b9664d", "aprendida_95ffaf", "aprendida_914815", "aprendida_914815h", "aprendida_beeb43",
             "aprendida_beeb43h", "aprendida_c3840a", "aprendida_c3840ah", "aprendida_43f98eh", "aprendida_3df4de",
             "aprendida_8c3239", "aprendida_24b503", "aprendida_7114ba", "aprendida_7114bah", "aprendida_27dbfa",
             "aprendida_27dbfah", "aprendida_531277", "aprendida_43f98e", "aprendida_88e612", "aprendida_be1695",
             "aprendida_be1695h", "aprendida_53bbb8"]


def test_neuronas_refutadas_no_estan_vivas_y_figuran_como_muertas():
    from condiciones import neuronas
    vivas = set(neuronas())
    muertas = set(json.loads((RAIZ / "mundo_mental" / "neuronas_muertas.json").read_text(encoding="utf-8")))
    assert not vivas & set(RETIRADAS)
    assert set(RETIRADAS) <= muertas


def test_revalidar_reglas_huella_distingue_regla_funcion_y_codigo():
    import revalidar_reglas as rr
    a = rr.huella("neurona", "r1", "f", "x", "y")
    assert a == rr.huella("neurona", "r1", "f", "x", "y")
    assert len({a, rr.huella("general", "r1", "f", "x", "y"), rr.huella("neurona", "r2", "f", "x", "y"),
                rr.huella("neurona", "r1", "g", "x", "y"), rr.huella("neurona", "r1", "f", "x", "z")}) == 5

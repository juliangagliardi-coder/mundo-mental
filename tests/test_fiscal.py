"""Pruebas rápidas del fiscal, sin PyTorch ni Kaggle."""

import json
import random

import numpy as np

from entrenamiento.modelo_propio.preparar_fiscal import leer_pares, repartir
from mundo_mental import fiscal
from mundo_mental.sondeo import casos_por_categoria, sondear


def test_sin_pesos_o_con_pesos_ilegibles(tmp_path, monkeypatch):
    ruta = tmp_path / "fiscal.npz"
    monkeypatch.setattr(fiscal, "PESOS", ruta)
    assert fiscal.predecir("pass", "pass") == (None, {})
    ruta.write_bytes(b"npz incompleto")
    assert fiscal.predecir("pass", "return 1") == (None, {})


def test_inferencia_lee_ambas_cabezas_numpy(tmp_path, monkeypatch):
    ruta = tmp_path / "fiscal.npz"
    monkeypatch.setattr(fiscal, "PESOS", ruta)
    n = len(fiscal.CATEGORIAS)
    np.savez(
        ruta,
        _config=[fiscal.L_ORIGINAL, fiscal.L_DIFF, 0, 1],
        _categorias=fiscal.CATEGORIAS,
        **{
            "emb.weight": np.zeros((259, 2), dtype=np.float32),
            "pos.weight": np.zeros((fiscal.L_ORIGINAL + fiscal.L_DIFF + 2, 2), dtype=np.float32),
            "seg.weight": np.zeros((2, 2), dtype=np.float32),
            "ln.weight": np.ones(2, dtype=np.float32),
            "ln.bias": np.zeros(2, dtype=np.float32),
            "divergencia.weight": np.zeros((1, 2), dtype=np.float32),
            "divergencia.bias": np.array([np.log(3)]),
            "categorias.weight": np.zeros((n, 2), dtype=np.float32),
            "categorias.bias": np.array([0] * (n - 1) + [np.log(3)]),
        },
    )
    p, categorias = fiscal.predecir("def f(): return 'á'", "def f(): return 'a'")
    assert np.isclose(p, .75)
    assert tuple(categorias) == fiscal.CATEGORIAS
    assert categorias["vacia"] == .5
    assert np.isclose(categorias["otro"], .75)


def test_preparar_filtra_y_agrupa_por_funcion(tmp_path):
    ruta = tmp_path / "pares.jsonl"
    base = {"original": "á" * 300, "candidata": "pass"}
    filas = [
        dict(base, funcion="a", estado="equivalente"),
        dict(base, funcion="a", estado="divergente", categorias=["vacia", "unicode"]),
        dict(base, funcion="b", estado="divergente"),
        dict(base, funcion="c", estado="bateria_insuficiente"),
    ]
    ruta.write_text("\n".join(map(json.dumps, filas)), encoding="utf-8")
    a, b, c = pares = leer_pares(ruta)
    assert repartir(pares, 5, 0) == 2
    assert a["pliegue"] == b["pliegue"] != c["pliegue"]
    assert a["categorias"] == [0] * len(fiscal.CATEGORIAS)
    assert b["categorias"] == [int(e in {"vacia", "unicode"}) for e in fiscal.CATEGORIAS]
    assert not c["categorias_conocidas"]
    assert len(b["original"].encode("utf-8")) <= fiscal.L_ORIGINAL
    assert len(b["diff"].encode("utf-8")) <= fiscal.L_DIFF
    assert b["diff"].startswith("--- original\n+++ candidata\n")
    assert b["diff"].endswith("+pass")


def test_casos_por_categoria():
    rng = random.Random(7)
    assert casos_por_categoria(("lista_enteros",), ["vacia"], rng) == [([],)]
    assert casos_por_categoria(("cadena",), ["un_elemento"], rng) == [("a",)]
    assert casos_por_categoria(("lista_enteros",), ["no_hasheable"], rng) == [([[1], [2], [1]],)]
    assert ("aaa", "aa") in casos_por_categoria(("cadena", "cadena"), ["solapado"], rng)
    assert casos_por_categoria(("cadena",), {"espacios": .1, "mayusculas": .9}, rng)[0] == ("aBcD",)
    assert len(casos_por_categoria(("lista_cadenas",), ["grande"], rng)[0][0]) > 200


def test_sondear_sin_pistas_conserva_la_bateria():
    def contar(texto: str) -> int:
        return len(texto)

    normal = sondear(contar, 7)
    assert sondear(contar, 7, pistas=None) == normal
    guiado = sondear(contar, 7, pistas={"mayusculas": .9})
    assert guiado.asignaciones == normal.asignaciones
    assert guiado.casos[0].entrada == ("aBcD",)
    assert guiado.casos[1:] == normal.casos

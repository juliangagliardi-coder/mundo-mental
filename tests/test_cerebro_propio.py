import json

import numpy as np

from mundo_mental import cerebro_propio as cp


def _pesos_al_azar(carpeta, d=16, capas=2, largo=cp.L_CODIGO + cp.L_CAMBIO + cp.L_DEF + 3):
    r = np.random.default_rng(0)
    w = {"emb.weight": r.normal(size=(260, d)), "pos.weight": r.normal(size=(largo, d)) * .1,
         "seg.weight": r.normal(size=(3, d)), "ln.weight": np.ones(d), "ln.bias": np.zeros(d),
         "cabeza.weight": r.normal(size=(1, d)), "cabeza.bias": np.zeros(1)}
    for i in range(capas):
        p = f"bloques.{i}."
        w |= {p + "ln1.weight": np.ones(d), p + "ln1.bias": np.zeros(d), p + "ln2.weight": np.ones(d),
              p + "ln2.bias": np.zeros(d), p + "qkv.weight": r.normal(size=(3 * d, d)) * .2,
              p + "qkv.bias": np.zeros(3 * d), p + "proj.weight": r.normal(size=(d, d)) * .2,
              p + "proj.bias": np.zeros(d), p + "ff1.weight": r.normal(size=(4 * d, d)) * .2,
              p + "ff1.bias": np.zeros(4 * d), p + "ff2.weight": r.normal(size=(d, 4 * d)) * .2,
              p + "ff2.bias": np.zeros(d)}
    np.savez(carpeta / "cerebro_v1_s0.npz", **{k: v.astype(np.float32) for k, v in w.items()})
    (carpeta / "jugadas.json").write_text(json.dumps({"a": "regla a", "b": "regla b"}), encoding="utf-8")


def test_sin_pesos_deja_el_orden_fijo(tmp_path, monkeypatch):
    monkeypatch.setattr(cp, "_EXPLORADOR", cp.Explorador(tmp_path))
    ops = [("a", "def f(): return 1"), ("b", "def f(): return 2")]
    assert cp.ordenar("def f(): return 0", ops) == ops


def test_ordena_por_probabilidad_y_el_relleno_no_cambia_nada(tmp_path, monkeypatch):
    _pesos_al_azar(tmp_path)
    e = cp.Explorador(tmp_path)
    monkeypatch.setattr(cp, "_EXPLORADOR", e)
    codigo = "def f(x):\n    return x + 1\n"
    ops = [("a", "def f(x):\n    return 1 + x\n"), ("b+a", "def f(x):\n    return x - -1\n"),
           ("nueva", "def f(x):\n    return (x + 1)\n")]
    p = e.probabilidades(codigo, ops)
    assert len(p) == 3 and all(0 < q < 1 for q in p)
    salida = cp.ordenar(codigo, ops)
    assert sorted(salida) == sorted(ops) and salida[0] == ops[int(np.argmax(p))]
    # una sola opción (sin relleno) da lo mismo que en el lote (con relleno)
    assert abs(e._calcular(codigo, ops[:1])[0] - p[0]) < 1e-5


def test_cache_en_disco_reutiliza_y_se_separa_por_modelo(tmp_path, monkeypatch):
    _pesos_al_azar(tmp_path)
    e = cp.Explorador(tmp_path)
    codigo = "def f(x):\n    return x + 1\n"
    ops = [("a", "def f(x):\n    return 1 + x\n"), ("b", "def f(x):\n    return x - -1\n")]
    p = e.probabilidades(codigo, ops)
    llamadas = []
    monkeypatch.setattr(cp.Explorador, "_calcular", lambda self, c, o: llamadas.append(o) or [0.5] * len(o))
    otro = cp.Explorador(tmp_path)  # otro proceso, mismos pesos: lee de disco
    assert otro.probabilidades(codigo, ops) == p and not llamadas
    assert otro.probabilidades(codigo, ops + [("a", "def f(x):\n    return x+1\n")])[2] == 0.5
    assert len(llamadas) == 1 and len(llamadas[0]) == 1  # solo se calcula la que faltaba
    otro.huella = "pesos nuevos"
    assert otro.probabilidades(codigo, ops) == [0.5, 0.5]  # otro modelo no hereda respuestas

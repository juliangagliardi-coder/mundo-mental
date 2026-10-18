from visor_claro import estado_tareas, serie_legible, tarjetas_experimentos, titular


def _datos(**cambios):
    derivado = {
        "adoptadas_n": 3, "vistas_n": 5, "pendientes": ["a", "b"], "atasco": None,
        "serie_adoptadas": [0, 1, 1, 3],
        "tareas": [
            {"id": "x", "estado": "adoptada", "ciclos_intentada": 1},
            {"id": "a", "estado": "pendiente", "ciclos_intentada": 4},
            {"id": "z", "estado": None, "ciclos_intentada": 0},
        ],
        "nodos": {
            "Tierra": {"datos": False, "detalle": []},
            "Curiosidad": {"datos": True, "detalle": ["2 ciclos"]},
        },
    }
    derivado.update(cambios)
    return {"hay_mente": True, "derivado": derivado}


def test_titular_con_pendientes():
    assert titular(_datos()) == "Tierra ha aprendido 3 de 5 tareas; 2 siguen sin resolverse."


def test_titular_sin_mente_y_sin_registro():
    assert "no hay una mente" in titular({"hay_mente": False})
    assert "no hay registro" in titular(_datos(adoptadas_n=None))


def test_titular_con_atasco():
    t = titular(_datos(atasco={"tareas": ["a"], "ciclos": 4, "desde": 0}))
    assert "4 ciclos seguidos atascada en: a" in t


def test_serie_legible():
    assert serie_legible(_datos())[-1] == {"ciclo": 4, "aprendidas": 3, "nuevas": 2}


def test_estado_tareas():
    assert [f["estado"] for f in estado_tareas(_datos())] == ["Aprendida", "Sin resolver (intentos: 4)", "Sin dato"]


def test_tarjetas_ponen_primero_las_activas():
    assert [t["nombre"] for t in tarjetas_experimentos(_datos())] == ["Curiosidad", "Tierra"]

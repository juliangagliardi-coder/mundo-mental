from mundo_mental.tareas_usuario import TareasUsuario

DOBLE = dict(
    id="doble", enunciado="Devuelve el doble de un numero.", funcion="doble(n)",
    visibles="assert doble(2) == 4", ocultas="assert doble(0) == 0\nassert doble(-3) == -6",
)
REF = "def doble(n):\n    return n * 2"


def test_agrega_y_lista(tmp_path):
    t = TareasUsuario(tmp_path / "t.json")
    assert t.agregar(**DOBLE, referencia=REF)["ok"]
    assert [x.id for x in t.tareas()] == ["doble"]


def test_rechaza_referencia_incorrecta(tmp_path):
    t = TareasUsuario(tmp_path / "t.json")
    r = t.agregar(**DOBLE, referencia="def doble(n):\n    return n + 2")
    assert not r["ok"] and t.listar() == []


def test_rechaza_repetidas_y_ids_malos(tmp_path):
    t = TareasUsuario(tmp_path / "t.json")
    assert t.agregar(**DOBLE)["ok"]
    assert not t.agregar(**DOBLE)["ok"]
    assert not t.agregar(**{**DOBLE, "id": "Mal Id"})["ok"]
    assert not t.agregar(**{**DOBLE, "id": "otro"}, ids_existentes=("otro",))["ok"]


def test_eliminar(tmp_path):
    t = TareasUsuario(tmp_path / "t.json")
    t.agregar(**DOBLE)
    assert t.eliminar("doble") and not t.eliminar("doble")

import pytest

from mundo_mental.buzon import Buzon


def test_enviar_y_pendientes(tmp_path):
    b = Buzon(tmp_path)
    id_ = b.enviar("hola Tierra")
    assert [m["id"] for m in b.pendientes()] == [id_]


def test_responder_mueve_a_salida(tmp_path):
    b = Buzon(tmp_path)
    id_ = b.enviar("como estas")
    b.responder(id_, "bien")
    assert b.pendientes() == []
    assert b.conversacion() == [{"id": id_, "usuario": "como estas", "tierra": "bien"}]


def test_rechaza_vacio_y_largo(tmp_path):
    b = Buzon(tmp_path)
    with pytest.raises(ValueError):
        b.enviar("   ")
    with pytest.raises(ValueError):
        b.enviar("x" * 2001)


def test_conversacion_muestra_pendientes(tmp_path):
    b = Buzon(tmp_path)
    id_ = b.enviar("ahi?")
    assert b.conversacion() == [{"id": id_, "usuario": "ahi?", "tierra": None}]

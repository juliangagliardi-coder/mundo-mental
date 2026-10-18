import pytest

from mundo_mental.atencion_buzon import PROMPT, AtencionBuzon


class BuzonFalso:
    def __init__(self, n):
        self.cola = [{"id": str(i), "texto": f"mensaje {i}"} for i in range(n)]
        self.respuestas = {}

    def pendientes(self):
        return [m for m in self.cola if m["id"] not in self.respuestas]

    def responder(self, id_, texto):
        self.respuestas[id_] = texto


class Razonador:
    def __init__(self, texto="hola", falla=False):
        self.texto, self.falla, self.recibidas = texto, falla, []

    def responder(self, instruccion, contexto=""):
        self.recibidas.append(instruccion)
        if self.falla:
            raise RuntimeError("caido")
        return self.texto


def test_responde_y_usa_el_prompt():
    b, r = BuzonFalso(1), Razonador(" Hola ")
    assert AtencionBuzon(b, r).atender() == 1
    assert b.respuestas == {"0": "Hola"}
    assert r.recibidas[0].startswith(PROMPT) and r.recibidas[0].endswith("mensaje 0")


def test_respeta_el_maximo_por_ciclo():
    b = BuzonFalso(5)
    a = AtencionBuzon(b, Razonador(), max_por_ciclo=2)
    assert a.atender() == 2 and len(b.respuestas) == 2
    assert a.atender() == 2 and len(b.respuestas) == 4


def test_respuesta_vacia_deja_el_mensaje_pendiente():
    b = BuzonFalso(1)
    a = AtencionBuzon(b, Razonador(""))
    assert a.atender() == 0 and not b.respuestas and a.sin_respuesta == 1


def test_un_error_del_modelo_no_rompe_el_ciclo():
    b = BuzonFalso(1)
    a = AtencionBuzon(b, Razonador(falla=True))
    assert a.atender() == 0 and not b.respuestas


def test_maximo_invalido():
    with pytest.raises(ValueError):
        AtencionBuzon(BuzonFalso(0), Razonador(), max_por_ciclo=0)

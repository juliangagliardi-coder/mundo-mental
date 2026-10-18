import json

from mundo_mental.api_buzon import manejar
from mundo_mental.conversacion import crear_respondedor
from mundo_mental.ensenanza import guardar_borrador, normalizar_id, proponer_borrador
from visor_pestanas import JS_FUNCIONES, agregar_pestanas


class Falso:
    def __init__(self, texto="", error=""):
        self.texto, self.ultimo_error = texto, error

    def responder(self, instruccion, contexto=""):
        return self.texto


BORRADOR = {"enunciado": "Doble de n.", "funcion": "doble(n)", "visibles": "assert doble(2) == 4",
            "ocultas": "assert doble(0) == 0", "referencia": "def doble(n):\n    return n * 2"}


class Buzon:
    def __init__(self):
        self.enviados = []

    def enviar(self, texto):
        if not texto.strip():
            raise ValueError("vacio")
        self.enviados.append(texto)
        return "1"

    def conversacion(self):
        return [{"id": "1", "usuario": "hola", "tierra": None}]


class Tareas:
    def __init__(self):
        self.guardadas = []

    def agregar(self, **datos):
        self.guardadas.append(datos)
        return {"ok": True, "motivo": "Tarea guardada."}


def test_respondedor_usa_el_modelo_o_explica():
    assert crear_respondedor(Falso(" Hola "))("hey") == "Hola"
    assert "red" in crear_respondedor(Falso("", "red"))("hey")


def test_normalizar_id():
    assert normalizar_id("Ajedrez: Movimientos!") == "ajedrez_movimientos"


def test_borrador_valido_con_texto_extra_alrededor():
    r = proponer_borrador(Falso("Claro:\n```json\n" + json.dumps(BORRADOR) + "\n```"), "Doble", "duplica")
    assert r["ok"] and r["borrador"]["id"] == "doble" and r["borrador"]["funcion"] == "doble(n)"


def test_borrador_rechaza_respuestas_malas():
    assert not proponer_borrador(Falso(""), "doble", "x")["ok"]
    assert not proponer_borrador(Falso("no es json"), "doble", "x")["ok"]
    assert not proponer_borrador(Falso(json.dumps({"enunciado": "a"})), "doble", "x")["ok"]
    assert not proponer_borrador(Falso("{}"), "", "x")["ok"]


def test_guardar_pasa_por_agregar():
    t = Tareas()
    assert guardar_borrador(t, {**BORRADOR, "id": "doble"})["ok"]
    assert t.guardadas[0]["id"] == "doble"


def test_api_rutas():
    b, t = Buzon(), Tareas()
    assert manejar("GET", "/api/conversacion", b"", b, t, Falso())[0] == 200
    assert manejar("POST", "/api/buzon", b'{"texto": "hola"}', b, t, Falso()) == (200, {"ok": True, "id": "1"})
    assert manejar("POST", "/api/buzon", b'{"texto": " "}', b, t, Falso())[0] == 400
    assert manejar("POST", "/api/buzon", b"no json", b, t, Falso())[0] == 400
    assert manejar("POST", "/api/buzon", b"x" * 20001, b, t, Falso())[0] == 413
    assert manejar("GET", "/otra", b"", b, t, Falso())[0] == 404
    cuerpo = json.dumps({"nombre": "doble", "reglas": "duplica"}).encode()
    assert manejar("POST", "/api/ensenar/proponer", cuerpo, b, t, Falso(json.dumps(BORRADOR)))[0] == 200
    assert manejar("POST", "/api/ensenar/proponer", cuerpo, b, t, Falso(""))[0] == 422
    assert manejar("POST", "/api/ensenar/guardar", json.dumps({**BORRADOR, "id": "doble"}).encode(), b, t, Falso())[0] == 200


PAGINA = 'a const PESTANAS=[["resumen","Resumen"],["x","X"]]; b const RENDER={resumen:rResumen,x:y}; c'


def test_agregar_pestanas_con_anclas_exactas():
    s = agregar_pestanas(PAGINA)
    assert s is not None
    assert '["conversar","Conversar"]' in s and "resumen:rResumenClaro" in s
    assert s.index("function rConversar") < s.index("const RENDER={")


def test_sin_anclas_o_con_anclas_repetidas_no_toca_la_pagina():
    assert agregar_pestanas("nada") is None
    assert agregar_pestanas(PAGINA + PAGINA) is None


def test_js_sin_html_inseguro():
    assert "innerHTML" not in JS_FUNCIONES and "insertAdjacentHTML" not in JS_FUNCIONES

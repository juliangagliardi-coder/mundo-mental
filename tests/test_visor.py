"""El visor: datos (estructura, estado, eventos) y servidor local con sus protecciones."""
import http.client
import json
import re
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

import pytest

from mundo_mental import pulso
from mundo_mental.visor import Visor, crear_servidor
from mundo_mental.visor.servidor import DIR_WEB, Tarea

MODULO = '''def doble(x):
    return x * 2


def cuadruple(x):
    return doble(doble(x))
'''


class _Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        (self.raiz / "paquete").mkdir()
        (self.raiz / "paquete" / "calculo.py").write_text(MODULO, encoding="utf-8")
        self.visor = Visor(self.raiz, "paquete", con_gimnasio=False)

    def tearDown(self):
        self.visor.tarea.detener()
        self.tmp.cleanup()


class TestDatos(_Base):
    def test_estructura_funciones_y_grafo_de_llamadas(self):
        e = self.visor.datos.estructura()
        nombres = [f["nombre"] for f in e["funciones"]]
        self.assertEqual(nombres, ["doble", "cuadruple"])
        self.assertEqual(e["aristas"], [[1, 0]])  # cuadruple llama a doble
        self.assertTrue(all(f["operable"] and f["archivo"] == "paquete/calculo.py" for f in e["funciones"]))
        self.assertEqual(self.visor.datos.codigo_funcion("paquete/calculo.py::doble")["codigo"], "def doble(x):\n    return x * 2")
        self.assertIsNone(self.visor.datos.codigo_funcion("no::existe"))

    def test_la_estructura_se_recalcula_cuando_cambia_el_codigo(self):
        datos = self.visor.datos
        primera = datos.estructura()
        self.assertIs(datos.estructura(), primera)  # cacheada
        (self.raiz / "paquete" / "calculo.py").write_text(MODULO + "\n\ndef triple(x):\n    return x * 3\n", encoding="utf-8")
        datos._ultima_comprobacion = 0
        segunda = datos.estructura()
        self.assertEqual(segunda["revision"], primera["revision"] + 1)
        self.assertEqual(len(segunda["funciones"]), 3)

    def test_el_ritmo_de_luz_sale_del_flujo_de_control_del_codigo(self):
        from mundo_mental.visor.datos import firma_de_luz

        bucle = firma_de_luz("    def suma(self, xs, inicio=0):\n        total = inicio\n        for x in xs:\n"
                             "            total += x\n        return total\n")  # sangrada, como un método
        self.assertEqual(len(bucle["ritmo"]), 16)
        self.assertEqual(bucle["parametros"], 2)  # sin `self`
        self.assertEqual(bucle["bucles"], 1)
        self.assertIn(15, bucle["ritmo"])  # el bucle es el pulso más fuerte
        self.assertEqual([v for v in bucle["ritmo"] if v], [3, 15, 3, 12])  # asignación, bucle, +=, retorno, en orden
        simple = firma_de_luz("def f(x):\n    return g(x)\n")
        self.assertNotEqual(simple["ritmo"], bucle["ritmo"])
        self.assertEqual(firma_de_luz("esto no es python (")["ritmo"], [0] * 16)
        e = self.visor.datos.estructura()
        self.assertTrue(all(len(f["ritmo"]) == 16 and f["lineas"] >= 1 for f in e["funciones"]))

    def test_cada_funcion_lleva_una_huella_que_cambia_solo_si_cambia_su_codigo(self):
        # El visor compara las huellas entre revisiones para enseñar qué función cambió (destello y propagación).
        datos = self.visor.datos
        antes = {f["nombre"]: f["huella"] for f in datos.estructura()["funciones"]}
        self.assertNotEqual(antes["doble"], antes["cuadruple"])
        (self.raiz / "paquete" / "calculo.py").write_text(MODULO.replace("x * 2", "x + x"), encoding="utf-8")
        datos._ultima_comprobacion = 0
        despues = {f["nombre"]: f["huella"] for f in datos.estructura()["funciones"]}
        self.assertNotEqual(antes["doble"], despues["doble"])
        self.assertEqual(antes["cuadruple"], despues["cuadruple"])

    def test_estado_y_eventos_de_una_mente_vacia_y_con_pulso(self):
        estado = self.visor.datos.estado()
        self.assertEqual([m["nombre"] for m in estado["mentes"]], ["principal"])
        self.assertEqual(estado["mentes"][0]["recuerdos"], [])
        self.assertEqual(self.visor.datos.eventos(None)[0], [])

        pulso.emitir(self.visor.mente, "reforma_inicio", funcion="doble")
        eventos, cursores = self.visor.datos.eventos(None)
        self.assertEqual([(e["tipo"], e["mente"]) for e in eventos], [("reforma_inicio", "principal")])
        self.assertEqual(self.visor.datos.eventos(cursores)[0], [])
        pulso.emitir(self.visor.mente, "reforma_fin", funcion="doble", resultado="rechazado_sin_mejora")
        self.assertEqual([e["tipo"] for e in self.visor.datos.eventos(cursores)[0]], ["reforma_fin"])

    def test_no_se_simula_lo_que_queda_fuera_de_alcance(self):
        (self.raiz / "paquete" / "efectos.py").write_text("def escribe(ruta):\n    open(ruta, 'w').write('x')\n", encoding="utf-8")
        self.visor.datos._ultima_comprobacion = 0
        f = next(f for f in self.visor.datos.estructura()["funciones"] if f["nombre"] == "escribe")
        self.assertFalse(f["operable"])
        codigo, respuesta = self.visor.accion({"accion": "simular", "id": f["id"]})
        self.assertEqual(codigo, 400)
        self.assertIn("fuera del alcance", respuesta["error"])

    def test_el_fondo_usa_codigo_real(self):
        fragmentos = self.visor.datos.codigo_de_fondo(4)
        self.assertTrue(fragmentos)
        self.assertTrue(all("paquete/calculo.py" in f for f in fragmentos))

    def test_con_gimnasio_hay_dos_raices_y_la_mente_de_entrenamiento(self):
        visor = Visor(self.raiz, "paquete")
        self.assertEqual([r.nombre for r in visor.datos.raices][:2], ["proyecto", "gimnasio"])
        self.assertTrue(all(r.nombre == "gimnasio" for r in visor.datos.raices[1:]))  # básico, difícil y amplio
        self.assertEqual([m.nombre for m in visor.datos.mentes], ["principal", "entrenamiento"])
        ejercicios = [f for f in visor.datos.estructura()["funciones"] if f["raiz"] == "gimnasio"]
        self.assertIn("deduplicar", [f["nombre"] for f in ejercicios])
        self.assertFalse(any("tests/" in f["archivo"] or f["nombre"].startswith("Test") for f in ejercicios))  # sin tests
        self.assertEqual(visor.accion({"accion": "simular", "id": ejercicios[0]["id"]})[0], 400)  # solo el proyecto


class TestServidor(_Base):
    def setUp(self):
        super().setUp()
        self.servidor = crear_servidor(self.visor, 0)
        self.puerto = self.servidor.server_address[1]
        threading.Thread(target=self.servidor.serve_forever, daemon=True).start()

    def tearDown(self):
        self.servidor.shutdown()
        self.servidor.server_close()
        super().tearDown()

    def pedir(self, metodo, ruta, cuerpo=None, cabeceras=None):
        con = http.client.HTTPConnection("127.0.0.1", self.puerto, timeout=10)
        try:
            datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
            con.request(metodo, ruta, body=datos, headers=cabeceras or {})
            r = con.getresponse()
            return r.status, r.getheader("Content-Type") or "", r.read()
        finally:
            con.close()

    def json(self, ruta):
        estado, _, cuerpo = self.pedir("GET", ruta)
        self.assertEqual(estado, 200, cuerpo)
        return json.loads(cuerpo)

    def test_pagina_y_archivos_estaticos(self):
        estado, tipo, cuerpo = self.pedir("GET", "/")
        self.assertEqual(estado, 200)
        self.assertIn("text/html", tipo)
        self.assertIn(self.visor.token.encode(), cuerpo)
        self.assertNotIn(b"__TOKEN__", cuerpo)
        for nombre in ("app.js", "cerebro.js", "render.js", "sonido.js", "estilo.css"):
            self.assertTrue((DIR_WEB / nombre).is_file())
            self.assertIn(f"/web/{nombre}".encode() if nombre in ("app.js", "estilo.css") else b"", cuerpo)
            self.assertEqual(self.pedir("GET", f"/web/{nombre}")[0], 200)
        self.assertIn("javascript", self.pedir("GET", "/web/app.js")[1])

    def test_no_se_puede_salir_de_la_carpeta_web(self):
        for ruta in ("/web/../servidor.py", "/web/..%2Fservidor.py", "/web/no_existe.js", "/web/", "/otra"):
            self.assertEqual(self.pedir("GET", ruta)[0], 404, ruta)

    def test_api_de_lectura(self):
        self.assertEqual(len(self.json("/api/estructura")["funciones"]), 2)
        estado = self.json("/api/estado")
        self.assertEqual(estado["mentes"][0]["nombre"], "principal")
        self.assertFalse(estado["tarea"]["activa"])
        self.assertEqual(estado["acciones"], {"entrenar": False, "simular": True, "entrenando_fuera": False})

        pulso.emitir(self.visor.mente, "alarma", mensaje="prueba")
        r = self.json("/api/eventos?c=null")
        self.assertEqual([e["tipo"] for e in r["eventos"]], ["alarma"])
        from urllib.parse import quote
        self.assertEqual(self.json("/api/eventos?c=" + quote(json.dumps(r["cursores"])))["eventos"], [])
        self.assertEqual(self.json("/api/eventos?c=esto-no-es-json")["eventos"][0]["tipo"], "alarma")  # cursor roto: desde el principio

        self.assertIn("return x * 2", self.json("/api/funcion?id=paquete/calculo.py::doble")["codigo"])
        self.assertEqual(self.pedir("GET", "/api/funcion?id=nada")[0], 404)
        self.assertTrue(self.json("/api/codigo")["fragmentos"])

    def test_solo_atiende_a_un_host_local(self):
        self.assertEqual(self.pedir("GET", "/api/estado", cabeceras={"Host": "sitio-malo.example"})[0], 403)
        self.assertEqual(self.pedir("GET", "/api/estado", cabeceras={"Host": f"localhost:{self.puerto}"})[0], 200)

    def test_las_acciones_exigen_el_token(self):
        cab = {"Content-Type": "application/json"}
        self.assertEqual(self.pedir("POST", "/api/accion", {"accion": "detener"}, cab)[0], 403)
        self.assertEqual(self.pedir("POST", "/api/accion", {"accion": "detener"}, {**cab, "X-Token": "otro"})[0], 403)
        bueno = {**cab, "X-Token": self.visor.token}
        estado, _, cuerpo = self.pedir("POST", "/api/accion", {"accion": "detener"}, bueno)
        self.assertEqual((estado, json.loads(cuerpo)), (200, {"ok": False}))  # no había nada que detener
        self.assertEqual(self.pedir("POST", "/api/accion", {"accion": "borrar_todo"}, bueno)[0], 400)
        self.assertEqual(self.pedir("POST", "/api/accion", {"accion": "entrenar"}, bueno)[0], 400)  # este visor no tiene gimnasio
        self.assertEqual(self.pedir("POST", "/api/accion", {"accion": "simular", "id": "no::existe"}, bueno)[0], 400)
        self.assertEqual(self.pedir("POST", "/api/otra", {"accion": "detener"}, bueno)[0], 404)
        self.assertEqual(self.pedir("POST", "/api/accion", {"accion": "detener"}, {**bueno, "Host": "sitio-malo.example"})[0], 403)


@pytest.mark.lento
class TestTarea(unittest.TestCase):
    def test_una_sola_tarea_a_la_vez_y_se_puede_detener(self):
        with tempfile.TemporaryDirectory() as tmp:
            tarea = Tarea(Path(tmp) / "visor")
            self.assertFalse(tarea.estado()["activa"])
            ok, _ = tarea.lanzar("dormir", [sys.executable, "-c", "import time; print('hola', flush=True); time.sleep(30)"], Path(tmp))
            self.assertTrue(ok)
            self.assertFalse(tarea.lanzar("otra", [sys.executable, "-c", "pass"], Path(tmp))[0])
            limite = time.time() + 10
            while "hola" not in tarea.estado()["cola"] and time.time() < limite:
                time.sleep(0.1)
            self.assertIn("hola", tarea.estado()["cola"])
            self.assertTrue(tarea.detener())
            limite = time.time() + 10
            while tarea.activa() and time.time() < limite:
                time.sleep(0.1)
            self.assertFalse(tarea.activa())
            self.assertFalse(tarea.detener())


def _solo_codigo(fuente: str) -> str:
    """El JavaScript sin cadenas, plantillas (con sus `${...}` anidados), comentarios ni expresiones regulares."""
    salida, i, n = [], 0, len(fuente)
    pila = []  # profundidad de llaves al abrir cada `${` de una plantilla
    llaves = 0
    previo = ""  # último carácter significativo (para distinguir una regex de una división)
    barra = chr(92)
    while i < n:
        c = fuente[i]
        if fuente.startswith("//", i):
            fin = fuente.find(chr(10), i)
            i = n if fin < 0 else fin
            continue
        if fuente.startswith("/*", i):
            i = fuente.find("*/", i + 2) + 2
            continue
        if c in ("'", '"'):
            j = i + 1
            while j < n and fuente[j] != c:
                j += 2 if fuente[j] == barra else 1
            i = j + 1
            salida.append('""')
            previo = '"'
            continue
        if c == "`" or (c == "}" and pila and pila[-1] == llaves):
            if c == "}":
                pila.pop()
            j = i + 1
            while j < n and fuente[j] != "`" and not fuente.startswith("${", j):
                j += 2 if fuente[j] == barra else 1
            if fuente.startswith("${", j):
                pila.append(llaves)
                i = j + 2
                salida.append(" (")
            else:
                i = j + 1
                salida.append('""')
            previo = '"'
            continue
        if c == "/" and (previo == "" or previo in "(,=:[!&|?{};+-*%<>~^"):
            j, clase = i + 1, False
            while j < n and (fuente[j] != "/" or clase):
                if fuente[j] == barra:
                    j += 1
                elif fuente[j] == "[":
                    clase = True
                elif fuente[j] == "]":
                    clase = False
                j += 1
            j += 1
            while j < n and fuente[j].isalpha():
                j += 1
            i = j
            salida.append("RE")
            previo = "e"
            continue
        if c == "{":
            llaves += 1
        elif c == "}":
            llaves -= 1
        if not c.isspace():
            previo = c
        salida.append(c)
        i += 1
    return "".join(salida)


_NOMBRE = r"[A-Za-z_$][\w$]*"
_GLOBALES = {"if", "for", "while", "switch", "return", "catch", "function", "typeof", "new", "await", "async", "super",
             "setTimeout", "setInterval", "clearInterval", "clearTimeout", "requestAnimationFrame", "fetch",
             "encodeURIComponent", "parseInt", "parseFloat", "isNaN", "isFinite", "structuredClone"}


def _llamadas_sin_definir(fuente: str) -> set:
    codigo = _solo_codigo(fuente)
    definidas = set(re.findall(rf"\bfunction\s*\*?\s*({_NOMBRE})", codigo))
    definidas |= set(re.findall(rf"\b(?:const|let|var|class)\s+({_NOMBRE})", codigo))
    for grupo in re.findall(r"\b(?:const|let|var)\s*[\[{]([^\]}=]*)[\]}]\s*=", codigo):
        definidas |= {n.split(":")[-1].strip() for n in grupo.split(",")}
    for grupo in re.findall(r"\bimport\s*\{([^}]*)\}", codigo):
        definidas |= {n.strip().split(" as ")[-1].strip() for n in grupo.split(",")}
    definidas |= set(re.findall(rf"^\s*(?:async\s+)?({_NOMBRE})\s*\([^()]*\)\s*\{{", codigo, re.M))  # métodos
    parametros = re.findall(r"\(([^()]*)\)\s*=>", codigo) + re.findall(r"\bfunction\s*[\w$]*\s*\(([^()]*)\)", codigo)
    for grupo in parametros:
        definidas |= {re.split(r"[=\s]", n.strip().lstrip("{[").rstrip("}]"))[0] for n in grupo.split(",")}
    definidas |= set(re.findall(rf"({_NOMBRE})\s*=>", codigo))
    llamadas = set(re.findall(rf"(?<![.\w$])({_NOMBRE})\s*\(", codigo))
    return {n for n in llamadas - definidas - _GLOBALES if not n[0].isupper()}


class TestJavascript(unittest.TestCase):
    def test_el_javascript_del_visor_no_llama_a_funciones_inexistentes(self):
        # Un borrado accidental (buscarFuncion) dejó el panel de actividad vacío sin que fallara ningún test.
        for nombre in ("app.js", "cerebro.js", "render.js", "sonido.js"):
            with self.subTest(nombre):
                self.assertEqual(_llamadas_sin_definir((DIR_WEB / nombre).read_text(encoding="utf-8")), set())

    def test_el_chequeo_detecta_una_funcion_que_falta(self):
        fuente = "const f = (x) => g(x);\nfunction h() { return `${f(1)} y ${k(2)}`; }\nconst r = /a(b)/g;"
        self.assertEqual(_llamadas_sin_definir(fuente), {"g", "k"})


if __name__ == "__main__":
    unittest.main()

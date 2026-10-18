# -*- coding: utf-8 -*-
import json, tempfile, threading, unittest, urllib.error, urllib.request
from pathlib import Path
import visor_vivo as V
import visor_vivo_completo as C

HAY_VISOR = C.cargar_visor_completo() is not None


class Parche(unittest.TestCase):
    def test_sin_anclas_no_se_parchea(self):
        self.assertIsNone(C.parchear("<html>otra pagina</html>"))

    def test_login_y_js_sin_innerhtml_ni_internet(self):
        for texto in (C.PAGINA_LOGIN, C.JS_VIVO):
            for malo in ("innerHTML", "outerHTML", "insertAdjacentHTML", "eval(", "document.write", "http://", "https://"):
                self.assertNotIn(malo, texto)

    def test_no_contiene_la_clave(self):
        self.assertNotIn("1006", C.PAGINA_LOGIN + C.JS_VIVO)


@unittest.skipUnless(HAY_VISOR, "faltan visor_mundo_mental.py y visor_pagina.py")
class Completo(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.raiz = Path(self.d.name) / ".mente"
        (self.raiz / "identidades").mkdir(parents=True)
        (self.raiz / "identidades" / "tierra.json").write_text(json.dumps({"nucleo": {"nombre": "Tierra"}, "estado_interno": "sereno"}))
        self.clave = Path(self.d.name) / "clave.json"
        V.guardar_clave(self.clave, "1006")
        import socket
        s = socket.socket(); s.bind(("127.0.0.1", 0)); self.puerto = s.getsockname()[1]; s.close()
        self.srv = V.crear_servidor(self.raiz, self.clave, self.puerto, ["python", "-c", "pass"], self.d.name)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def tearDown(self):
        self.srv.shutdown(); self.srv.server_close(); self.d.cleanup()

    def pedir(self, ruta, cuerpo=None, cookie=None):
        req = urllib.request.Request(f"http://127.0.0.1:{self.puerto}{ruta}", data=json.dumps(cuerpo).encode() if cuerpo is not None else None)
        if cookie:
            req.add_header("Cookie", cookie)
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, r.read().decode(), r.headers
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode(), e.headers

    def entrar(self):
        return self.pedir("/api/entrar", {"clave": "1006"})[2]["Set-Cookie"].split(";")[0]

    def test_sin_sesion_solo_se_ve_la_entrada(self):
        self.assertTrue(self.srv.completo)
        _, cuerpo, _ = self.pedir("/")
        self.assertIn("Escribe la clave", cuerpo)
        self.assertNotIn("palacio", cuerpo)
        self.assertEqual(self.pedir("/datos.json")[0], 401)

    def test_con_sesion_hay_8_pestanas_y_datos_en_vivo(self):
        c = self.entrar()
        _, pagina, _ = self.pedir("/", cookie=c)
        for pestana in ("En vivo", "El palacio", "Línea de tiempo", "Cómo se lee esto"):
            self.assertIn(pestana, pagina)
        _, cuerpo, _ = self.pedir("/datos.json", cookie=c)
        datos = json.loads(cuerpo)
        self.assertEqual(datos["vivo"]["aspectos"][0]["nombre"], "Tierra")
        self.assertIn("derivado", datos)


if __name__ == "__main__":
    unittest.main()

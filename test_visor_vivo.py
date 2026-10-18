# -*- coding: utf-8 -*-
import json, sys, tempfile, threading, time, unittest, urllib.request, urllib.error
from pathlib import Path
import visor_vivo as V
from visor_vivo_pagina import PAGINA

STUB = "import sys,time,pathlib\nr=pathlib.Path(sys.argv[1])\nr.mkdir(exist_ok=True)\n(r/'arranco').write_text('1')\nwhile not (r/'PARAR').exists(): time.sleep(0.05)\n"

class Base(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.raiz = Path(self.d.name) / ".mente"
        self.clave = Path(self.d.name) / "s" / "clave.json"; V.guardar_clave(self.clave, "1006")
        stub = Path(self.d.name) / "stub.py"; stub.write_text(STUB)
        self.srv = V.crear_servidor(self.raiz, self.clave, 0, [sys.executable, str(stub), str(self.raiz)], self.d.name)
        self.puerto = self.srv.server_address[1]
        self.srv.RequestHandlerClass = V.hacer_manejador(self.raiz, self.srv.sesiones, self.srv.tierra, self.puerto)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
    def tearDown(self):
        self.srv.tierra.parar(); time.sleep(0.2); self.srv.shutdown(); self.srv.server_close(); self.d.cleanup()
    def pedir(self, ruta, cuerpo=None, cookie=None, host=None, origen=None, metodo=None):
        req = urllib.request.Request(f"http://127.0.0.1:{self.puerto}{ruta}", method=metodo or ("POST" if cuerpo is not None else "GET"),
                                     data=json.dumps(cuerpo).encode() if cuerpo is not None else None)
        req.add_header("Host", host or f"127.0.0.1:{self.puerto}")
        if cookie: req.add_header("Cookie", cookie)
        if origen: req.add_header("Origin", origen)
        try:
            with urllib.request.urlopen(req) as r: return r.status, json.loads(r.read() or b"{}"), r.headers
        except urllib.error.HTTPError as e:
            try: cuerpo = json.loads(e.read() or b"{}")
            except ValueError: cuerpo = {}
            return e.code, cuerpo, e.headers
    def entrar(self):
        c, _, cab = self.pedir("/api/entrar", {"clave": "1006"}); self.assertEqual(c, 200)
        return cab["Set-Cookie"].split(";")[0]

class Acceso(Base):
    def test_sin_sesion_no_hay_datos(self):
        self.assertEqual(self.pedir("/api/estado")[0], 401)
    def test_clave_correcta_da_sesion_y_datos(self):
        c = self.entrar(); self.assertEqual(self.pedir("/api/estado", cookie=c)[0], 200)
    def test_clave_incorrecta(self):
        self.assertEqual(self.pedir("/api/entrar", {"clave": "0000"})[0], 401)
    def test_bloqueo_tras_cinco_fallos_incluso_con_clave_buena(self):
        for _ in range(5): self.pedir("/api/entrar", {"clave": "x"})
        self.assertEqual(self.pedir("/api/entrar", {"clave": "1006"})[0], 429)
    def test_host_ajeno_rechazado(self):
        self.assertEqual(self.pedir("/", host="evil.com")[0], 403)
    def test_origen_ajeno_rechazado(self):
        self.assertEqual(self.pedir("/api/entrar", {"clave": "1006"}, origen="http://evil.com")[0], 403)
    def test_solo_get_y_post(self):
        self.assertEqual(self.pedir("/api/estado", metodo="DELETE")[0], 405)
    def test_clave_no_se_guarda_en_claro(self):
        self.assertNotIn("1006", self.clave.read_text())
    def test_sesion_caduca(self):
        t = [0.0]; s = V.Sesiones(self.clave, lambda: t[0]); tok, _ = s.entrar("1006")
        self.assertTrue(s.valida(tok)); t[0] = V.SESION_S + 1; self.assertFalse(s.valida(tok))
    def test_salir_cierra_sesion(self):
        c = self.entrar(); self.pedir("/api/salir", {}, cookie=c); self.assertEqual(self.pedir("/api/estado", cookie=c)[0], 401)

class Datos(Base):
    def test_sin_carpeta_no_inventa(self):
        c = self.entrar(); _, d, _ = self.pedir("/api/estado", cookie=c)
        self.assertFalse(d["existe"]); self.assertEqual(d["aspectos"], []); self.assertIsNone(d["motor"])
    def test_lee_aspectos_y_actividad_y_no_escribe(self):
        (self.raiz / "identidades").mkdir(parents=True); (self.raiz / "autobiografias").mkdir()
        (self.raiz / "identidades" / "tierra.json").write_text(json.dumps({"nucleo": {"nombre": "Tierra", "proposito": "p"},
            "estado_interno": "sereno", "necesidades": {"coherencia": 0.7}, "disposiciones": {"apertura": 0.5},
            "compromisos": [{"descripcion": "cuidar", "activo": True}], "atendidos": 3, "ignorados": 1}))
        (self.raiz / "autobiografias" / "tierra.jsonl").write_text(
            json.dumps({"momento": "2026-10-18T10:00:00+00:00", "aspecto": "Tierra", "tipo": "x", "relato": "Pense algo"}) + "\nbasura\n")
        (self.raiz / "motor.json").write_text(json.dumps({"estado": "despierto", "ciclo": 7, "latidos_totales": 7}))
        antes = {p: p.stat().st_mtime_ns for p in self.raiz.rglob("*") if p.is_file()}
        c = self.entrar(); _, d, _ = self.pedir("/api/estado", cookie=c)
        self.assertEqual(d["aspectos"][0]["nombre"], "Tierra"); self.assertEqual(d["aspectos"][0]["atendidos"], 3)
        self.assertEqual(d["motor"]["ciclo"], 7); self.assertEqual(d["actividad"][-1]["relato"], "Pense algo")
        self.assertEqual(antes, {p: p.stat().st_mtime_ns for p in self.raiz.rglob("*") if p.is_file()})

class Lanzar(Base):
    def test_lanzar_y_parar_con_parar(self):
        c = self.entrar(); self.assertEqual(self.pedir("/api/tierra/lanzar", {}, cookie=c)[1]["resultado"], "lanzada")
        for _ in range(60):
            if (self.raiz / "arranco").exists(): break
            time.sleep(0.05)
        self.assertTrue((self.raiz / "arranco").exists())
        self.assertEqual(self.pedir("/api/tierra/lanzar", {}, cookie=c)[1]["resultado"], "ya_corriendo")
        self.pedir("/api/tierra/parar", {}, cookie=c)
        self.srv.tierra.proceso.wait(timeout=5); self.assertFalse(self.srv.tierra.corriendo())
    def test_lanzar_exige_sesion(self):
        self.assertEqual(self.pedir("/api/tierra/lanzar", {})[0], 401)
    def test_forzar(self):
        c = self.entrar(); self.pedir("/api/tierra/lanzar", {}, cookie=c)
        self.assertEqual(self.pedir("/api/tierra/forzar", {}, cookie=c)[1]["resultado"], "terminada")

class Pagina(unittest.TestCase):
    def test_sin_innerhtml_ni_eval_ni_internet(self):
        for malo in ("innerHTML", "outerHTML", "insertAdjacentHTML", "eval(", "document.write", "http://", "https://"):
            self.assertNotIn(malo, PAGINA)
    def test_no_contiene_la_clave(self):
        self.assertNotIn("1006", PAGINA)

if __name__ == "__main__":
    unittest.main()

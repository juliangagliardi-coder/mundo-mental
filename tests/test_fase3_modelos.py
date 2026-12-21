"""Fase 3.1: capa de modelos (interfaz única, adaptadores, configuración y extracción de código)."""
import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from mundo_mental.modelos import (
    MODELO_HTTP_POR_DEFECTO,
    ModeloCodigo,
    ModeloGuionado,
    ModeloHTTP,
    ModeloLocalGGUF,
    adaptar_modelo,
    crear_modelo,
    extraer_codigo,
)


class TestExtraerCodigo(unittest.TestCase):
    def test_bloque_python_con_texto_alrededor(self):
        texto = "Claro, aquí está:\n```python\ndef f(x):\n    return x\n```\nEspero que sirva."
        self.assertEqual(extraer_codigo(texto), "def f(x):\n    return x")

    def test_prefiere_el_bloque_que_define_una_funcion(self):
        texto = "```\npip install algo\n```\ny el código:\n```py\ndef g():\n    return 1\n```"
        self.assertEqual(extraer_codigo(texto), "def g():\n    return 1")

    def test_codigo_sin_bloque_se_devuelve_tal_cual(self):
        self.assertEqual(extraer_codigo("def h():\n    return 2\n"), "def h():\n    return 2")

    def test_texto_sin_bloque_y_con_prosa_empieza_en_el_def(self):
        texto = "Esta es la versión optimizada:\ndef h(xs):\n    return sorted(xs)"
        self.assertEqual(extraer_codigo(texto), "def h(xs):\n    return sorted(xs)")

    def test_respuesta_vacia(self):
        self.assertIsNone(extraer_codigo(None))
        self.assertIsNone(extraer_codigo("   "))


class TestModelosSinRed(unittest.TestCase):
    def test_modelo_guionado_cumple_la_interfaz_y_registra_peticiones(self):
        modelo = ModeloGuionado(["uno", "dos"])
        self.assertIsInstance(modelo, ModeloCodigo)
        self.assertEqual([modelo.generar("s", "u") for _ in range(3)], ["uno", "dos", "dos"])
        self.assertEqual(modelo.peticiones[0]["usuario"], "u")

    def test_adaptar_envuelve_cerebros_antiguos(self):
        class Antiguo:
            def transformar_codigo(self, prompt, codigo, temperatura=0.1):
                return f"def f():\n    return {temperatura}"

        modelo = adaptar_modelo(Antiguo())
        self.assertEqual(modelo.generar("s", "u", 0.3), "def f():\n    return 0.3")
        guionado = ModeloGuionado(["x"])
        self.assertIs(adaptar_modelo(guionado), guionado)
        with self.assertRaises(TypeError):
            adaptar_modelo(object())

    def test_gguf_recibe_la_respuesta_en_streaming_token_a_token(self):
        class LlamaFalso:
            def __init__(self):
                self.argumentos = None

            def create_chat_completion(self, **argumentos):
                self.argumentos = argumentos
                trozos = [{"choices": [{"delta": {"role": "assistant"}}]}]
                trozos += [{"choices": [{"delta": {"content": t}}]} for t in ("def f", "():\n", "    return 1")]
                return iter(trozos + [{"choices": [{"delta": {}, "finish_reason": "stop"}]}])

        modelo = ModeloLocalGGUF("x.gguf")
        modelo._llm = LlamaFalso()
        self.assertEqual(modelo.generar("s", "u"), "def f():\n    return 1")
        self.assertTrue(modelo._llm.argumentos["stream"])

    def test_gguf_inexistente_falla_al_usarse_no_al_crearse(self):
        modelo = ModeloLocalGGUF("no/existe.gguf")
        with self.assertRaises((FileNotFoundError, RuntimeError)):
            modelo.generar("s", "u")


class TestCrearModelo(unittest.TestCase):
    def test_por_defecto_es_http_con_qwen_3b_si_no_hay_gguf(self):
        modelo = crear_modelo(entorno={"MUNDO_MENTAL_GGUF": "no/existe.gguf"})
        self.assertIsInstance(modelo, ModeloHTTP)
        self.assertEqual(modelo.config.modelo, MODELO_HTTP_POR_DEFECTO)
        self.assertEqual(modelo.config.url_base, "http://127.0.0.1:11434/v1")

    def test_el_entorno_manda_sobre_la_configuracion(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "config.json").write_text(
                json.dumps({"modelo": {"proveedor": "http", "modelo": "desde-config", "url": "http://x:1/v1"}}),
                encoding="utf-8",
            )
            desde_config = crear_modelo(tmp, entorno={})
            self.assertEqual((desde_config.config.modelo, desde_config.config.url_base), ("desde-config", "http://x:1/v1"))
            desde_entorno = crear_modelo(tmp, entorno={"MUNDO_MENTAL_MODELO": "desde-entorno"})
            self.assertEqual(desde_entorno.config.modelo, "desde-entorno")

    def test_configuracion_en_formato_plano(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "config.json").write_text(
                json.dumps({"proveedor": "http", "modelo": "qwen2.5-coder:3b", "url": "http://y:2/v1"}), encoding="utf-8"
            )
            modelo = crear_modelo(tmp, entorno={})
            self.assertEqual((modelo.config.modelo, modelo.config.url_base), ("qwen2.5-coder:3b", "http://y:2/v1"))

    def test_el_gguf_del_repositorio_sirve_para_otros_proyectos_y_carpetas(self):
        import os
        from unittest import mock

        from mundo_mental import modelos

        with tempfile.TemporaryDirectory() as repo, tempfile.TemporaryDirectory() as otro, \
                tempfile.TemporaryDirectory() as cwd:
            gguf = Path(repo) / modelos.RUTA_GGUF_POR_DEFECTO
            gguf.parent.mkdir(parents=True)
            gguf.write_bytes(b"falso")
            anterior = os.getcwd()
            os.chdir(cwd)
            try:
                with mock.patch.object(modelos, "RAIZ_REPOSITORIO", Path(repo)):
                    modelo = crear_modelo(entorno={}, raiz_proyecto=otro)
            finally:
                os.chdir(anterior)
            self.assertIsInstance(modelo, ModeloLocalGGUF)
            self.assertEqual(modelo.ruta, gguf)

    def test_proveedor_gguf_explicito_y_proveedor_desconocido(self):
        self.assertIsInstance(crear_modelo(entorno={"MUNDO_MENTAL_PROVEEDOR": "gguf"}), ModeloLocalGGUF)
        with self.assertRaises(ValueError):
            crear_modelo(entorno={"MUNDO_MENTAL_PROVEEDOR": "telepatia"})


class _ServidorFalso(BaseHTTPRequestHandler):
    recibidos: list = []

    def do_POST(self):  # noqa: N802 (nombre impuesto por http.server)
        cuerpo = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        _ServidorFalso.recibidos.append({"ruta": self.path, "cuerpo": cuerpo, "auth": self.headers.get("Authorization")})
        respuesta = {"choices": [{"message": {"content": "```python\ndef f():\n    return 42\n```"}}]}
        datos = json.dumps(respuesta).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def log_message(self, *args):
        pass


class TestModeloHTTP(unittest.TestCase):
    def test_habla_la_api_de_chat_de_openai(self):
        servidor = HTTPServer(("127.0.0.1", 0), _ServidorFalso)
        hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
        hilo.start()
        try:
            url = f"http://127.0.0.1:{servidor.server_address[1]}/v1"
            modelo = ModeloHTTP(url, "qwen-prueba", api_key="clave-falsa")

            texto = modelo.generar("sistema", "usuario", temperatura=0.4)

            self.assertEqual(extraer_codigo(texto), "def f():\n    return 42")
            peticion = _ServidorFalso.recibidos[-1]
            self.assertEqual(peticion["ruta"], "/v1/chat/completions")
            self.assertEqual(peticion["cuerpo"]["model"], "qwen-prueba")
            self.assertEqual(peticion["cuerpo"]["temperature"], 0.4)
            self.assertEqual([m["role"] for m in peticion["cuerpo"]["messages"]], ["system", "user"])
            self.assertEqual(peticion["auth"], "Bearer clave-falsa")
        finally:
            servidor.shutdown()
            servidor.server_close()

    def test_un_error_http_incluye_el_motivo_que_explica_el_servidor(self):
        class Roto(BaseHTTPRequestHandler):
            def do_POST(self):  # noqa: N802
                # Leer la petición antes de responder: si el socket se cierra con datos sin leer, Windows puede
                # mandar un RST y el cliente ve «conexión reiniciada» en vez del 500 (el test fallaba a veces).
                self.rfile.read(int(self.headers.get("Content-Length") or 0))
                cuerpo = json.dumps({"error": {"message": "llama-server binary not found"}}).encode()
                self.send_response(500)
                self.send_header("Content-Length", str(len(cuerpo)))
                self.end_headers()
                self.wfile.write(cuerpo)

            def log_message(self, *args):
                pass

        servidor = HTTPServer(("127.0.0.1", 0), Roto)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        try:
            modelo = ModeloHTTP(f"http://127.0.0.1:{servidor.server_address[1]}/v1", "x")
            self.assertIsNone(modelo.generar("s", "u"))
            self.assertIn("500", modelo.ultimo_error)
            self.assertIn("llama-server binary not found", modelo.ultimo_error)
        finally:
            servidor.shutdown()
            servidor.server_close()

    def test_servidor_caido_devuelve_none_y_guarda_el_error(self):
        modelo = ModeloHTTP("http://127.0.0.1:9/v1", "x", timeout=2)
        self.assertIsNone(modelo.generar("s", "u"))
        self.assertIsNotNone(modelo.ultimo_error)


if __name__ == "__main__":
    unittest.main()

"""Servidor local del visor: sirve la página del cerebro 3D y una API JSON de solo lectura (más tres acciones).

Seguridad: escucha solo en 127.0.0.1, rechaza peticiones cuyo `Host` no sea local (DNS rebinding) y las acciones
(POST) exigen el token que va incrustado en la página, para que otra web abierta en el navegador no pueda lanzarlas.
Las acciones solo arrancan comandos del propio Mundo Mental: una reforma en simulación (no escribe nada) o una ronda
de entrenamiento (escribe solo en la copia de trabajo del gimnasio).
"""
from __future__ import annotations

import json
import logging
import os
import secrets
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import parse_qs, urlparse

from mundo_mental.visor.datos import FuenteDatos, Mente, RaizCodigo

_SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # Windows: sin consola fugaz (el entrenamiento corre con pythonw)

logger = logging.getLogger(__name__)

DIR_WEB = Path(__file__).resolve().parent / "web"
RAIZ_REPOSITORIO = Path(__file__).resolve().parent.parent.parent
TIPOS = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".json": "application/json; charset=utf-8"}
HOSTS_LOCALES = ("127.0.0.1", "localhost", "[::1]")


class Tarea:
    """Como mucho un comando en marcha lanzado desde el visor."""

    def __init__(self, dir_registro: Path):
        self.dir_registro = dir_registro
        self._candado = threading.Lock()
        self._proceso: Optional[subprocess.Popen] = None
        self.nombre = ""
        self.inicio = 0.0
        self.registro: Optional[Path] = None

    def activa(self) -> bool:
        return self._proceso is not None and self._proceso.poll() is None

    def estado(self) -> Dict[str, Any]:
        cola = ""
        if self.registro and self.registro.is_file():
            try:
                cola = self.registro.read_text(encoding="utf-8", errors="replace")[-4000:]  # cabe una ronda entera del entrenamiento
            except OSError:
                pass
        return {
            "activa": self.activa(), "nombre": self.nombre,
            "segundos": round(time.time() - self.inicio) if self.inicio else 0,
            "codigo_salida": None if self._proceso is None else self._proceso.poll(),
            "cola": cola,
        }

    def lanzar(self, nombre: str, orden: List[str], cwd: Path) -> Tuple[bool, str]:
        with self._candado:
            if self.activa():
                return False, f"Ya hay una tarea en marcha: {self.nombre}"
            self.dir_registro.mkdir(parents=True, exist_ok=True)
            self.registro = self.dir_registro / "tarea.log"
            entorno = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
            banderas = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            with open(self.registro, "w", encoding="utf-8") as salida:
                self._proceso = subprocess.Popen(
                    orden, cwd=cwd, env=entorno, stdout=salida, stderr=subprocess.STDOUT,
                    stdin=subprocess.DEVNULL, creationflags=banderas,
                )
            self.nombre, self.inicio = nombre, time.time()
            return True, nombre

    def detener(self) -> bool:
        with self._candado:
            if not self.activa():
                return False
            pid = self._proceso.pid  # type: ignore[union-attr]
            if os.name == "nt":  # la tarea lanza subprocesos (evaluador, modelo): hay que cortar el árbol entero
                subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, check=False, creationflags=_SIN_VENTANA)
            else:
                self._proceso.terminate()  # type: ignore[union-attr]
            return True


class Visor:
    """Estado compartido del servidor: datos, token y la tarea en marcha."""

    def __init__(
        self,
        proyecto: str | Path,
        subdirectorio: str = "mundo_mental",
        mente: Optional[str | Path] = None,
        con_gimnasio: bool = True,
    ):
        self.proyecto = Path(proyecto).resolve()
        self.subdirectorio = subdirectorio if (self.proyecto / subdirectorio).is_dir() else "."
        self.mente = Path(mente).resolve() if mente else self.proyecto / ".mente"
        raices = [RaizCodigo("proyecto", self.proyecto, self.subdirectorio)]
        mentes = [Mente("principal", self.mente)]
        self.entrenador = RAIZ_REPOSITORIO / "entrenamiento" / "entrenar.py"
        gimnasio = RAIZ_REPOSITORIO / "entrenamiento" / "gimnasio"
        if con_gimnasio and gimnasio.is_dir() and self.entrenador.is_file():
            raices.append(RaizCodigo("gimnasio", gimnasio, ".", prefijo="gimnasio/"))
            # Los otros gimnasios del modo intensivo también son neuronas (misma raíz lógica: el entrenamiento).
            for extra in ("gimnasio_dificil", "gimnasio_amplio", "gimnasio_ciego", "gimnasio_sintetico", "gimnasio_humano",
                          "gimnasio_real", "gimnasio_vivo"):
                carpeta = RAIZ_REPOSITORIO / "entrenamiento" / extra
                if (carpeta / "ejercicios.py").is_file():
                    raices.append(RaizCodigo("gimnasio", carpeta, ".", prefijo=f"{extra}/"))
            mente_gimnasio = RAIZ_REPOSITORIO / "entrenamiento" / ".mente"
            if mente_gimnasio.resolve() != self.mente:
                mentes.append(Mente("entrenamiento", mente_gimnasio))
        else:
            self.entrenador = Path()
        self.datos = FuenteDatos(raices, mentes)
        self.token = secrets.token_urlsafe(24)
        self.tarea = Tarea(self.mente / "visor")

    def accion(self, cuerpo: Dict[str, Any]) -> Tuple[int, Dict[str, Any]]:
        accion = cuerpo.get("accion")
        if accion == "detener":
            return 200, {"ok": self.tarea.detener()}
        if accion == "simular":
            funcion = next((f for f in self.datos.estructura()["funciones"] if f["id"] == cuerpo.get("id")), None)
            if funcion is None or funcion["raiz"] != "proyecto":
                return 400, {"ok": False, "error": "Función desconocida (solo se simulan funciones del proyecto)."}
            if not funcion["operable"]:
                return 400, {"ok": False, "error": f"'{funcion['nombre']}' queda fuera del alcance (solo funciones puras)."}
            orden = [sys.executable, "-m", "mundo_mental", "-v", "evolucionar", funcion["nombre"],
                     "--archivo", funcion["archivo"], "--proyecto", str(self.proyecto),
                     "--subdirectorio", self.subdirectorio, "--mente", str(self.mente),
                     "--simular", "--incluir-nucleo"]  # en simulación no se escribe nada: el núcleo también se puede probar
            ok, mensaje = self.tarea.lanzar(f"Simulación de {funcion['nombre']}", orden, RAIZ_REPOSITORIO)
            return (200 if ok else 409), {"ok": ok, "mensaje": mensaje}
        if accion == "entrenar":
            if not self.entrenador.is_file():
                return 400, {"ok": False, "error": "Este visor no tiene gimnasio de entrenamiento."}
            try:
                rondas = max(0, min(50, int(cuerpo.get("rondas", 1))))  # 0 = sin fin (hasta Detener)
            except (TypeError, ValueError):
                rondas = 1
            try:
                horas = max(0.0, min(24.0, float(cuerpo.get("horas", 0))))  # > 0: modo intensivo por tiempo
            except (TypeError, ValueError):
                horas = 0.0
            if self.entrenando_fuera():
                return 409, {"ok": False, "error": "Ya hay un entrenamiento en marcha (lanzado fuera del visor)."}
            if horas:
                orden = [sys.executable, "-u", str(self.entrenador), "--horas", f"{horas:g}"]
                nombre = f"Entrenamiento intensivo ({horas:g} h)"
            else:
                orden = [sys.executable, "-u", str(self.entrenador), "--rondas", str(rondas)]
                nombre = "Entrenamiento sin fin" if rondas == 0 else f"Entrenamiento ({rondas} ronda{'s' if rondas > 1 else ''})"
            ok, mensaje = self.tarea.lanzar(nombre, orden, RAIZ_REPOSITORIO)
            return (200 if ok else 409), {"ok": ok, "mensaje": mensaje}
        return 400, {"ok": False, "error": f"Acción desconocida: {accion!r}"}

    def entrenando_fuera(self) -> bool:
        """¿Hay un entrenamiento con el candado de la mente del gimnasio que no es la tarea de este visor?"""
        if not self.entrenador.is_file() or self.tarea.activa():
            return False
        from mundo_mental.daemon import CandadoInstancia  # perezoso: el daemon importa medio paquete

        return CandadoInstancia(self.entrenador.parent / ".mente" / "entrenamiento.candado").esta_ocupado()


def _curva() -> Dict[str, Any]:
    """Curva de aprendizaje del gimnasio vivo (medida sobre el conjunto ciego), tal como la dejó `gimnasio_vivo.py`."""
    carpeta = str(RAIZ_REPOSITORIO / "entrenamiento")
    try:
        if carpeta not in sys.path:
            sys.path.insert(0, carpeta)
        import gimnasio_vivo as gv
        curva = gv.leer_curva()
        return {"curva": curva[-30:], "veredicto": gv.veredicto(curva), "ejercicios": len(gv.leer_fuente())}
    except Exception:  # noqa: BLE001 - sin gimnasio vivo el visor sigue igual
        return {"curva": [], "veredicto": "", "ejercicios": 0}


def _manejador(visor: Visor):
    class Manejador(BaseHTTPRequestHandler):
        server_version = "MundoMentalVisor/1"
        protocol_version = "HTTP/1.1"

        def log_message(self, formato: str, *args: Any) -> None:  # silencio: una petición por segundo
            logger.debug("%s - %s", self.address_string(), formato % args)

        # ---- utilidades ----
        def _host_local(self) -> bool:
            host = self.headers.get("Host") or ""
            host = host.split("]")[0] + "]" if host.startswith("[") else host.rsplit(":", 1)[0]
            return host in HOSTS_LOCALES

        def _enviar(self, codigo: int, cuerpo: bytes, tipo: str, cache: bool = False) -> None:
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(cuerpo)))
            self.send_header("Cache-Control", "max-age=3600" if cache else "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(cuerpo)

        def _json(self, codigo: int, dato: Any) -> None:
            self._enviar(codigo, json.dumps(dato, ensure_ascii=False, default=str).encode("utf-8"), TIPOS[".json"])

        # ---- GET ----
        def do_GET(self) -> None:  # noqa: N802
            if not self._host_local():
                return self._json(403, {"error": "Solo se atiende a 127.0.0.1"})
            url = urlparse(self.path)
            ruta, consulta = url.path, parse_qs(url.query)
            try:
                if ruta in ("/", "/index.html"):
                    html = (DIR_WEB / "index.html").read_text(encoding="utf-8").replace("__TOKEN__", visor.token)
                    return self._enviar(200, html.encode("utf-8"), TIPOS[".html"])
                if ruta.startswith("/web/"):
                    return self._estatico(ruta[len("/web/"):])
                if ruta == "/api/estructura":
                    return self._json(200, visor.datos.estructura())
                if ruta == "/api/estado":
                    estado = visor.datos.estado()
                    estado["tarea"] = visor.tarea.estado()
                    estado["acciones"] = {"entrenar": visor.entrenador.is_file(), "simular": True,
                                          "entrenando_fuera": visor.entrenando_fuera()}
                    return self._json(200, estado)
                if ruta == "/api/eventos":
                    try:
                        cursores = json.loads(consulta.get("c", ["null"])[0])
                    except ValueError:
                        cursores = None
                    previos = cursores if isinstance(cursores, dict) else {}
                    eventos, nuevos = visor.datos.eventos({k: v for k, v in previos.items() if k != "actividad"})
                    llamadas, nuevos["actividad"], frescura = visor.datos.actividad(previos.get("actividad"))
                    return self._json(200, {"eventos": eventos, "cursores": nuevos, "tarea": visor.tarea.estado(),
                                            "actividad": llamadas, "actividad_t": frescura})
                if ruta == "/api/curva":
                    return self._json(200, _curva())
                if ruta == "/api/codigo":
                    return self._json(200, {"fragmentos": visor.datos.codigo_de_fondo()})
                if ruta == "/api/funcion":
                    dato = visor.datos.codigo_funcion(consulta.get("id", [""])[0])
                    return self._json(200 if dato else 404, dato or {"error": "No existe"})
                return self._json(404, {"error": "No existe"})
            except (BrokenPipeError, ConnectionError):
                return None
            except Exception as err:  # noqa: BLE001
                logger.exception("Error atendiendo %s", ruta)
                return self._json(500, {"error": f"{type(err).__name__}: {err}"})

        do_HEAD = do_GET  # noqa: N815

        def _estatico(self, nombre: str) -> None:
            # Solo archivos que existen directamente en la carpeta web: nada de rutas con `..` ni subcarpetas.
            permitidos = {p.name: p for p in DIR_WEB.iterdir() if p.is_file()}
            archivo = permitidos.get(nombre)
            if archivo is None or archivo.suffix not in TIPOS:
                return self._json(404, {"error": "No existe"})
            self._enviar(200, archivo.read_bytes(), TIPOS[archivo.suffix])

        # ---- POST ----
        def do_POST(self) -> None:  # noqa: N802
            if not self._host_local():
                return self._json(403, {"error": "Solo se atiende a 127.0.0.1"})
            if not secrets.compare_digest(self.headers.get("X-Token") or "", visor.token):
                return self._json(403, {"error": "Token incorrecto"})
            if urlparse(self.path).path != "/api/accion":
                return self._json(404, {"error": "No existe"})
            try:
                largo = min(int(self.headers.get("Content-Length") or 0), 10_000)
                cuerpo = json.loads(self.rfile.read(largo) or b"{}")
                if not isinstance(cuerpo, dict):
                    raise ValueError("se esperaba un objeto")
            except ValueError as err:
                return self._json(400, {"error": f"JSON inválido: {err}"})
            codigo, respuesta = visor.accion(cuerpo)
            return self._json(codigo, respuesta)

    return Manejador


def crear_servidor(visor: Visor, puerto: int = 8765) -> ThreadingHTTPServer:
    """Servidor en 127.0.0.1 (puerto 0 = uno libre). Si el puerto pedido está ocupado, prueba los 20 siguientes."""
    ultimo_error: Optional[OSError] = None
    for candidato in ([0] if puerto == 0 else range(puerto, puerto + 20)):
        try:
            servidor = ThreadingHTTPServer(("127.0.0.1", candidato), _manejador(visor))
            servidor.daemon_threads = True
            return servidor
        except OSError as err:
            ultimo_error = err
    raise OSError(f"No hay puerto libre a partir del {puerto}: {ultimo_error}")


def servir(
    proyecto: str | Path,
    subdirectorio: str = "mundo_mental",
    mente: Optional[str | Path] = None,
    puerto: int = 8765,
    abrir: bool = True,
) -> int:
    visor = Visor(proyecto, subdirectorio, mente)
    servidor = crear_servidor(visor, puerto)
    url = f"http://127.0.0.1:{servidor.server_address[1]}/"
    print(f"Visor de Mundo Mental en {url}  (Ctrl+C para cerrar)", flush=True)
    if abrir:
        import webbrowser
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nVisor cerrado.")
    finally:
        visor.tarea.detener()
        servidor.server_close()
    return 0

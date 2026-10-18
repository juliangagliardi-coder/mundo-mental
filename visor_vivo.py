# -*- coding: utf-8 -*-
"""Visor vivo de Mundo Mental: entrada con clave, Aspectos en vivo, lanzar/parar Tierra.

Uso:
  python visor_vivo.py --crear-clave        (guarda la huella scrypt de la clave en .visor_secretos/, fuera de git)
  python visor_vivo.py --raiz .mente        (abre http://127.0.0.1:8765)

Si visor_mundo_mental.py y visor_pagina.py estan junto a este archivo, se sirve el visor completo (7 pestanas mas
"En vivo"). Si ademas esta visor_pestanas.py, se anaden Conversar, Ensenar y Proyectos. Si no, se sirve el visor basico.

Reglas: solo 127.0.0.1, clave obligatoria, bloqueo tras 5 fallos, cookie de sesion, comprobacion de Host/Origin,
la pagina nunca asigna HTML con datos (todo con textContent) y el visor solo escribe PARAR, su propio registro y el
buzon de mensajes para Tierra.
"""
from __future__ import annotations

import argparse, getpass, hashlib, hmac, json, os, secrets, subprocess, sys, threading, time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from visor_vivo_completo import PAGINA_LOGIN, cargar_visor_completo
from visor_vivo_pagina import PAGINA

try:
    from visor_pestanas import RUTAS_POST, Extras, agregar_pestanas
except ImportError:
    RUTAS_POST, Extras, agregar_pestanas = (), None, None

PUERTO = 8765
MAX_FALLOS, BLOQUEO_S, SESION_S = 5, 900, 8 * 3600
COLA_BYTES = 262144
LIMITE_CUERPO, LIMITE_ENSENAR = 4096, 20000
SCRYPT = dict(n=2 ** 14, r=8, p=1, dklen=32)
CSP = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
       "connect-src 'self'; base-uri 'none'; form-action 'none'")


def huella(clave: str, sal: bytes) -> str:
    return hashlib.scrypt(clave.encode("utf-8"), salt=sal, **SCRYPT).hex()


def guardar_clave(ruta: Path, clave: str) -> None:
    if not clave:
        raise ValueError("La clave no puede estar vacia")
    sal = secrets.token_bytes(16)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps({"sal": sal.hex(), "huella": huella(clave, sal)}), encoding="utf-8")


def leer_json(ruta: Path) -> Any:
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def cola_jsonl(ruta: Path, n: int) -> list[dict[str, Any]]:
    try:
        with ruta.open("rb") as f:
            f.seek(0, os.SEEK_END)
            tam = f.tell()
            f.seek(max(0, tam - COLA_BYTES))
            bruto = f.read().decode("utf-8", errors="replace")
    except OSError:
        return []
    filas = []
    for linea in bruto.splitlines()[-(n + 1):]:
        try:
            x = json.loads(linea)
            if isinstance(x, dict):
                filas.append(x)
        except ValueError:
            continue
    return filas[-n:]


class Sesiones:
    def __init__(self, ruta_clave: Path, reloj=time.monotonic):
        self.ruta_clave, self.reloj = Path(ruta_clave), reloj
        self.tokens: dict[str, float] = {}
        self.fallos, self.bloqueado_hasta = 0, 0.0
        self.cerrojo = threading.Lock()

    def entrar(self, clave: str) -> tuple[str | None, str]:
        with self.cerrojo:
            ahora = self.reloj()
            if ahora < self.bloqueado_hasta:
                return None, "bloqueado"
            datos = leer_json(self.ruta_clave)
            if not isinstance(datos, dict) or "sal" not in datos or "huella" not in datos:
                return None, "sin_clave"
            esperado = datos["huella"]
            dado = huella(clave, bytes.fromhex(datos["sal"]))
            if not hmac.compare_digest(esperado, dado):
                self.fallos += 1
                if self.fallos >= MAX_FALLOS:
                    self.fallos, self.bloqueado_hasta = 0, ahora + BLOQUEO_S
                    return None, "bloqueado"
                return None, "incorrecta"
            self.fallos = 0
            token = secrets.token_urlsafe(32)
            self.tokens[token] = ahora + SESION_S
            return token, "ok"

    def valida(self, token: str | None) -> bool:
        with self.cerrojo:
            caduca = self.tokens.get(token or "")
            if caduca is None:
                return False
            if self.reloj() > caduca:
                del self.tokens[token]
                return False
            return True

    def salir(self, token: str | None) -> None:
        with self.cerrojo:
            self.tokens.pop(token or "", None)


class Tierra:
    """Lanza y para el proceso de Tierra. Los parametros salen del servidor, nunca del navegador."""

    def __init__(self, raiz: Path, comando: list[str] | None = None, cwd: str | Path = "."):
        self.raiz, self.cwd = Path(raiz), Path(cwd)
        self.comando = comando or [sys.executable, "arrancar_tierra.py", "--raiz", str(self.raiz)]
        self.proceso: subprocess.Popen | None = None
        self.cerrojo = threading.Lock()

    def corriendo(self) -> bool:
        return self.proceso is not None and self.proceso.poll() is None

    def lanzar(self, sin_modelo: bool = False) -> str:
        with self.cerrojo:
            if self.corriendo():
                return "ya_corriendo"
            self.raiz.mkdir(parents=True, exist_ok=True)
            (self.raiz / "PARAR").unlink(missing_ok=True)
            orden = list(self.comando) + (["--sin-modelo"] if sin_modelo else [])
            registro = (self.raiz / "visor_tierra.log").open("ab")
            try:
                self.proceso = subprocess.Popen(orden, cwd=self.cwd, stdout=registro, stderr=subprocess.STDOUT,
                                                stdin=subprocess.DEVNULL)
            finally:
                registro.close()
            return "lanzada"

    def parar(self) -> str:
        with self.cerrojo:
            self.raiz.mkdir(parents=True, exist_ok=True)
            (self.raiz / "PARAR").write_text("parar desde el visor\n", encoding="utf-8")
            return "parada_pedida"

    def forzar(self) -> str:
        with self.cerrojo:
            if not self.corriendo():
                return "no_corre"
            self.proceso.terminate()
            return "terminada"


def foto(raiz: Path, tierra: Tierra, n_actividad: int = 80) -> dict[str, Any]:
    raiz = Path(raiz)
    aspectos, actividad = [], []
    for ruta in sorted((raiz / "identidades").glob("*.json")) if (raiz / "identidades").is_dir() else []:
        d = leer_json(ruta)
        if not isinstance(d, dict):
            continue
        nucleo = d.get("nucleo") or {}
        nombre = str(nucleo.get("nombre") or ruta.stem)
        diario = cola_jsonl(raiz / "autobiografias" / f"{ruta.stem}.jsonl", 12)
        aspectos.append({"nombre": nombre, "esencia": nucleo.get("esencia"), "proposito": nucleo.get("proposito"),
                         "estado_interno": d.get("estado_interno"), "necesidades": d.get("necesidades") or {},
                         "disposiciones": d.get("disposiciones") or {}, "atendidos": d.get("atendidos"),
                         "ignorados": d.get("ignorados"),
                         "compromisos": [c.get("descripcion") for c in d.get("compromisos", [])
                                         if isinstance(c, dict) and c.get("activo")][:5],
                         "diario": diario[-5:]})
        actividad += [{**e, "fuente": "aspecto"} for e in diario]
    for sub in ("", "trabajo"):
        base = raiz / sub if sub else raiz
        for e in cola_jsonl(base / "autoridad" / "registro.jsonl", 30):
            actividad.append({**e, "fuente": "autoridad", "aspecto": e.get("actor")})
    actividad = [a for a in actividad if isinstance(a.get("momento"), str)]
    actividad.sort(key=lambda a: a["momento"])
    ciclos = cola_jsonl(raiz / "trabajo" / "ciclos.jsonl", 10)
    return {"momento": time.time(), "existe": raiz.is_dir(), "raiz": str(raiz),
            "motor": leer_json(raiz / "motor.json"),
            "tierra": {"lanzada_por_visor": tierra.corriendo(), "parar_pedido": (raiz / "PARAR").exists()},
            "aspectos": aspectos, "actividad": actividad[-n_actividad:], "ciclos": ciclos}


class DatosCompletos:
    """Datos del visor de 7 pestanas mas la foto en vivo; se recalculan como mucho una vez por segundo."""

    def __init__(self, construir, raiz: Path, tierra: Tierra):
        self.construir, self.raiz, self.tierra = construir, Path(raiz), tierra
        self.cache, self.hora, self.cerrojo = b"", 0.0, threading.Lock()

    def json(self) -> bytes:
        with self.cerrojo:
            if not self.cache or time.monotonic() - self.hora > 1.0:
                datos = self.construir(self.raiz)
                datos["vivo"] = foto(self.raiz, self.tierra)
                self.cache = json.dumps(datos, ensure_ascii=False).encode("utf-8")
                self.hora = time.monotonic()
            return self.cache


def hacer_manejador(raiz: Path, sesiones: Sesiones, tierra: Tierra, puerto: int, completo=None, extras=None):
    hosts = {f"127.0.0.1:{puerto}", f"localhost:{puerto}"}
    datos_completos = DatosCompletos(completo[0], raiz, tierra) if completo else None

    class Manejador(BaseHTTPRequestHandler):
        server_version = "VisorVivo"

        def log_message(self, *a): pass

        def _enviar(self, codigo, cuerpo: bytes, tipo="application/json; charset=utf-8", extra=None):
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(cuerpo)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(cuerpo)

        def _json(self, codigo, obj, extra=None):
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False).encode("utf-8"), extra=extra)

        def _token(self):
            for parte in (self.headers.get("Cookie") or "").split(";"):
                k, _, v = parte.strip().partition("=")
                if k == "sesion":
                    return v
            return None

        def _host_ok(self):
            if self.headers.get("Host") not in hosts:
                self._json(HTTPStatus.FORBIDDEN, {"error": "host"})
                return False
            return True

        def _origen_ok(self):
            origen = self.headers.get("Origin")
            if origen is not None and origen not in {f"http://{h}" for h in hosts}:
                self._json(HTTPStatus.FORBIDDEN, {"error": "origen"})
                return False
            return True

        def do_GET(self):
            if not self._host_ok():
                return
            ruta = self.path.split("?")[0]
            if ruta == "/":
                if completo is None:
                    pagina = PAGINA
                else:
                    pagina = completo[1] if sesiones.valida(self._token()) else PAGINA_LOGIN
                return self._enviar(200, pagina.encode("utf-8"), "text/html; charset=utf-8",
                                    {"Content-Security-Policy": CSP})
            if ruta == "/datos.json" and datos_completos is not None:
                if not sesiones.valida(self._token()):
                    return self._json(HTTPStatus.UNAUTHORIZED, {"error": "sin_sesion"})
                return self._enviar(200, datos_completos.json())
            if ruta == "/api/conversacion" and extras is not None:
                if not sesiones.valida(self._token()):
                    return self._json(HTTPStatus.UNAUTHORIZED, {"error": "sin_sesion"})
                return self._json(*extras.manejar("GET", ruta, b""))
            if ruta == "/api/estado":
                if not sesiones.valida(self._token()):
                    return self._json(HTTPStatus.UNAUTHORIZED, {"error": "sin_sesion"})
                return self._json(200, foto(raiz, tierra))
            self._json(HTTPStatus.NOT_FOUND, {"error": "no_existe"})

        def do_POST(self):
            if not (self._host_ok() and self._origen_ok()):
                return
            ruta = self.path.split("?")[0]
            limite = LIMITE_ENSENAR if ruta.startswith("/api/ensenar") or ruta == "/api/buzon" else LIMITE_CUERPO
            try:
                largo = int(self.headers.get("Content-Length") or 0)
                cuerpo = json.loads(self.rfile.read(min(largo, limite)) or b"{}")
                if not isinstance(cuerpo, dict):
                    raise ValueError
            except ValueError:
                return self._json(HTTPStatus.BAD_REQUEST, {"error": "json"})
            if ruta == "/api/entrar":
                token, motivo = sesiones.entrar(str(cuerpo.get("clave", ""))[:200])
                if token is None:
                    codigo = HTTPStatus.TOO_MANY_REQUESTS if motivo == "bloqueado" else HTTPStatus.UNAUTHORIZED
                    return self._json(codigo, {"error": motivo})
                return self._json(200, {"ok": True}, {
                    "Set-Cookie": f"sesion={token}; HttpOnly; SameSite=Strict; Path=/; Max-Age={SESION_S}"})
            if not sesiones.valida(self._token()):
                return self._json(HTTPStatus.UNAUTHORIZED, {"error": "sin_sesion"})
            if extras is not None and ruta in RUTAS_POST:
                return self._json(*extras.manejar("POST", ruta, json.dumps(cuerpo, ensure_ascii=False).encode("utf-8")))
            acciones = {"/api/tierra/lanzar": lambda: tierra.lanzar(bool(cuerpo.get("sin_modelo"))),
                        "/api/tierra/parar": tierra.parar, "/api/tierra/forzar": tierra.forzar}
            if ruta == "/api/salir":
                sesiones.salir(self._token())
                return self._json(200, {"ok": True})
            if ruta in acciones:
                return self._json(200, {"resultado": acciones[ruta]()})
            self._json(HTTPStatus.NOT_FOUND, {"error": "no_existe"})

        def do_PUT(self): self._json(HTTPStatus.METHOD_NOT_ALLOWED, {"error": "metodo"})
        do_DELETE = do_PATCH = do_PUT

    return Manejador


def crear_servidor(raiz, ruta_clave, puerto=PUERTO, comando=None, cwd=".", reloj=time.monotonic, completo="auto"):
    raiz = Path(raiz)
    if completo == "auto":
        completo = cargar_visor_completo()
    extras = None
    if completo is not None and agregar_pestanas is not None:
        pagina = agregar_pestanas(completo[1])
        if pagina is not None:
            completo, extras = (completo[0], pagina), Extras(raiz)
    sesiones, tierra = Sesiones(Path(ruta_clave), reloj), Tierra(raiz, comando, cwd)
    srv = ThreadingHTTPServer(("127.0.0.1", puerto), hacer_manejador(raiz, sesiones, tierra, puerto, completo, extras))
    srv.sesiones, srv.tierra, srv.completo = sesiones, tierra, completo is not None
    srv.pestanas_extra = extras is not None
    return srv


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Visor vivo de Mundo Mental")
    ap.add_argument("--raiz", default=".mente")
    ap.add_argument("--puerto", type=int, default=PUERTO)
    ap.add_argument("--clave-archivo", default=".visor_secretos/clave.json")
    ap.add_argument("--crear-clave", action="store_true")
    a = ap.parse_args(argv)
    if a.crear_clave:
        c1, c2 = getpass.getpass("Clave nueva: "), getpass.getpass("Repite la clave: ")
        if c1 != c2:
            print("No coinciden."); return 1
        guardar_clave(Path(a.clave_archivo), c1)
        print(f"Huella guardada en {a.clave_archivo} (no se sube a git).")
        return 0
    if not Path(a.clave_archivo).exists():
        print("Falta la clave. Ejecuta primero: python visor_vivo.py --crear-clave"); return 1
    srv = crear_servidor(a.raiz, a.clave_archivo, a.puerto)
    modo = "visor completo, con las 7 pestanas" if srv.completo else "visor basico: faltan visor_mundo_mental.py y visor_pagina.py"
    if srv.pestanas_extra:
        modo += " + Conversar, Ensenar y Proyectos"
    print(f"Visor vivo en http://127.0.0.1:{a.puerto}  [{modo}]  (Ctrl+C para cerrar)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())

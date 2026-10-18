'''Servidor del laboratorio de Tierra: escenario en vivo, aprendizaje y chat. Solo escucha en 127.0.0.1.'''
from __future__ import annotations

import argparse
import json
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .aprender_auto import Registro
from .buzon import Buzon
from .escenario import Escenario
from .razonador import ConfigRazonador, RazonadorHTTP
from .ruta_estudio import RutaEstudio, rutas

MAX = 8192
WEB = Path(__file__).with_name('web')
PAG = {'/': 'visor_lab.html', '/intentos': 'intentos.html'}
HOST = {'127.0.0.1', 'localhost'}
Q = chr(39)
CSP = f'default-src {Q}none{Q}; script-src {Q}unsafe-inline{Q}; style-src {Q}unsafe-inline{Q}; connect-src {Q}self{Q}'


class Lab:
    def __init__(self, raiz: str | Path = '.mente'):
        self.buzon = Buzon(raiz)
        self.ruta = RutaEstudio(raiz)
        self.reg = Registro(raiz)
        self._raz: Any = None
        self.esc = Escenario(self._modelo)

    def _modelo(self) -> Any:
        if self._raz is None:
            c = ConfigRazonador.desde_entorno()
            if c is None:
                raise ValueError('Faltan MUNDO_MENTAL_API_KEY y MUNDO_MENTAL_MODELO en la terminal del servidor.')
            self._raz = RazonadorHTTP(replace(c, tiempo_max=240.0, max_tokens=80), max_llamadas=10 ** 9)
        return self._raz

    def estado(self) -> dict[str, Any]:
        activas = self.ruta._leer()['activas']
        return {'secciones': [{**self.ruta.avance(c), 'activa': c in activas} for c in sorted(rutas())]}

    def intentos(self) -> dict[str, Any]:
        return {'intentos': self.reg.ultimos(80)}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a: Any) -> None:
        pass

    def out(self, c: int, b: bytes, t: str) -> None:
        self.send_response(c)
        self.send_header('Content-Type', t)
        self.send_header('Content-Length', str(len(b)))
        self.send_header('Content-Security-Policy', CSP)
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(b)

    def js(self, c: int, d: Any) -> None:
        self.out(c, json.dumps(d, ensure_ascii=False).encode(), 'application/json; charset=utf-8')

    def good(self) -> bool:
        return (self.headers.get('Host') or '').rsplit(':', 1)[0] in HOST

    def body(self) -> dict[str, Any]:
        n = int(self.headers.get('Content-Length') or 0)
        if n > MAX:
            raise ValueError('Cuerpo demasiado grande')
        d = json.loads(self.rfile.read(n) or b'{}')
        if not isinstance(d, dict):
            raise ValueError('Se esperaba JSON')
        return d

    def do_GET(self) -> None:
        if not self.good():
            return self.js(403, {'error': 'host no permitido'})
        u, lab = urlparse(self.path), self.server.lab  # type: ignore[attr-defined]
        if u.path in PAG:
            try:
                return self.out(200, (WEB / PAG[u.path]).read_bytes(), 'text/html; charset=utf-8')
            except OSError:
                return self.js(404, {'error': 'pagina ausente'})
        if u.path == '/api/estado':
            return self.js(200, lab.estado())
        if u.path == '/api/intentos':
            return self.js(200, lab.intentos())
        if u.path == '/api/en_vivo':
            return self.js(200, lab.esc.estado())
        if u.path == '/api/chat':
            return self.js(200, {'chat': lab.buzon.conversacion(50)})
        self.js(404, {'error': 'no existe'})

    def do_POST(self) -> None:
        if not self.good():
            return self.js(403, {'error': 'host no permitido'})
        lab = self.server.lab  # type: ignore[attr-defined]
        try:
            d = self.body()
            if self.path == '/api/chat':
                return self.js(200, {'id': lab.buzon.enviar(str(d.get('texto', '')))})
            if self.path == '/api/activar':
                return self.js(200, {'activas': lab.ruta.activar(str(d.get('categoria', '')), bool(d.get('activa', True)))})
            if self.path == '/api/en_vivo/dibujar':
                lab.esc.dibujar(str(d.get('tema', '')))
                return self.js(200, {'ok': True})
            if self.path == '/api/en_vivo/partida':
                lab.esc.partida(str(d.get('color', 'blancas')))
                return self.js(200, {'ok': True})
            if self.path == '/api/en_vivo/parar':
                lab.esc.parar()
                return self.js(200, {'ok': True})
            self.js(404, {'error': 'no existe'})
        except (ValueError, KeyError) as e:
            self.js(400, {'error': str(e).strip(Q)[:220]})


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('--raiz', default='.mente')
    p.add_argument('--puerto', type=int, default=8765)
    a = p.parse_args()
    x = ThreadingHTTPServer(('127.0.0.1', a.puerto), H)
    x.lab = Lab(a.raiz)  # type: ignore[attr-defined]
    print(f'Laboratorio en http://127.0.0.1:{a.puerto}')
    try:
        x.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()

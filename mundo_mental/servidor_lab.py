'''Servidor del laboratorio de Tierra (nuevo, independiente de cualquier visor anterior).

Solo escucha en 127.0.0.1. Usa el Buzon para chatear con Tierra y RutaEstudio para el progreso.
Paginas: / (laboratorio) y /intentos (intentos del aprendizaje automatico).
Ejecutar:  python -m mundo_mental.servidor_lab --raiz .mente --puerto 8765
'''

from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from .aprender_auto import Registro
from .buzon import Buzon
from .entrenamientos import buscar
from .ruta_estudio import RutaEstudio, enunciado, rutas

MAX_CUERPO = 8192
WEB = Path(__file__).with_name('web')
PAGINAS = {'/': 'visor_lab.html', '/intentos': 'intentos.html'}
HOSTS = {'127.0.0.1', 'localhost'}
Q = chr(39)
CSP = f'default-src {Q}none{Q}; script-src {Q}unsafe-inline{Q}; style-src {Q}unsafe-inline{Q}; connect-src {Q}self{Q}'


class Laboratorio:
    def __init__(self, raiz: str | Path = '.mente'):
        self.buzon = Buzon(raiz)
        self.ruta = RutaEstudio(raiz)
        self.registro = Registro(raiz)

    def estado(self) -> dict[str, Any]:
        activas = self.ruta._leer()['activas']
        secciones = [{**self.ruta.avance(c), 'activa': c in activas, 'siguiente': self.ruta.siguiente(c)}
                     for c in sorted(rutas())]
        return {'secciones': secciones}

    def intentos(self) -> dict[str, Any]:
        return {'intentos': self.registro.ultimos(60), 'avance': self.ruta.avance('programacion')}

    def asignar(self, id_: str) -> dict[str, Any]:
        texto = enunciado(id_)
        self.buzon.enviar(f'Estudia esto y cuentame que aprendiste: {texto}'[:2000])
        return {'id': id_, 'enunciado': texto}

    def elegir(self) -> dict[str, Any]:
        id_ = self.ruta.elegir_ia()
        return self.asignar(id_) if id_ else {'id': None, 'enunciado': 'No queda nada pendiente.'}


class Manejador(BaseHTTPRequestHandler):
    server_version = 'LabTierra/2'

    def log_message(self, formato: str, *args: Any) -> None:
        pass

    def _responder(self, codigo: int, cuerpo: bytes, tipo: str) -> None:
        self.send_response(codigo)
        self.send_header('Content-Type', tipo)
        self.send_header('Content-Length', str(len(cuerpo)))
        self.send_header('Content-Security-Policy', CSP)
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(cuerpo)

    def _json(self, codigo: int, datos: Any) -> None:
        self._responder(codigo, json.dumps(datos, ensure_ascii=False).encode('utf-8'), 'application/json; charset=utf-8')

    def _host_valido(self) -> bool:
        return (self.headers.get('Host') or '').rsplit(':', 1)[0] in HOSTS

    def _cuerpo(self) -> dict[str, Any]:
        largo = int(self.headers.get('Content-Length') or 0)
        if largo > MAX_CUERPO:
            raise ValueError('Cuerpo demasiado grande')
        datos = json.loads(self.rfile.read(largo) or b'{}')
        if not isinstance(datos, dict):
            raise ValueError('Se esperaba un objeto JSON')
        return datos

    def do_GET(self) -> None:
        if not self._host_valido():
            return self._json(403, {'error': 'host no permitido'})
        url, lab = urlparse(self.path), self.server.lab  # type: ignore[attr-defined]
        if url.path in PAGINAS:
            try:
                return self._responder(200, (WEB / PAGINAS[url.path]).read_bytes(), 'text/html; charset=utf-8')
            except OSError:
                return self._json(404, {'error': 'falta ' + PAGINAS[url.path]})
        if url.path == '/api/estado':
            return self._json(200, lab.estado())
        if url.path == '/api/intentos':
            return self._json(200, lab.intentos())
        if url.path == '/api/chat':
            return self._json(200, {'chat': lab.buzon.conversacion(50)})
        if url.path == '/api/catalogo':
            q = parse_qs(url.query)
            lista = buscar((q.get('q') or [''])[0], (q.get('cat') or [''])[0])[:200]
            return self._json(200, {'total': len(lista), 'items': [
                {k: e[k] for k in ('id', 'categoria', 'subcategoria', 'nombre', 'verificable')} for e in lista]})
        self._json(404, {'error': 'no existe'})

    def do_POST(self) -> None:
        if not self._host_valido():
            return self._json(403, {'error': 'host no permitido'})
        lab = self.server.lab  # type: ignore[attr-defined]
        try:
            d = self._cuerpo()
            if self.path == '/api/chat':
                return self._json(200, {'id': lab.buzon.enviar(str(d.get('texto', '')))})
            if self.path == '/api/activar':
                return self._json(200, {'activas': lab.ruta.activar(str(d.get('categoria', '')), bool(d.get('activa', True)))})
            if self.path == '/api/marcar':
                lab.ruta.marcar(str(d.get('id', '')), bool(d.get('ok')))
                return self._json(200, {'ok': True})
            if self.path == '/api/asignar':
                return self._json(200, lab.asignar(str(d.get('id', ''))))
            if self.path == '/api/elegir':
                return self._json(200, lab.elegir())
            self._json(404, {'error': 'no existe'})
        except (ValueError, KeyError) as error:
            self._json(400, {'error': str(error)[:200]})


def main() -> None:
    p = argparse.ArgumentParser(description='Servidor del laboratorio de Tierra')
    p.add_argument('--raiz', default='.mente')
    p.add_argument('--puerto', type=int, default=8765)
    a = p.parse_args()
    servidor = ThreadingHTTPServer(('127.0.0.1', a.puerto), Manejador)
    servidor.lab = Laboratorio(a.raiz)  # type: ignore[attr-defined]
    print(f'Laboratorio en http://127.0.0.1:{a.puerto}')
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()

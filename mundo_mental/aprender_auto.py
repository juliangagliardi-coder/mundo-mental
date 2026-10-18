'''Aprendizaje automatico de programacion.

Tierra recibe un reto concreto, escribe codigo, el Verificador lo ejecuta contra pruebas assert y se marca
hecho o fallo solo. Si falla, se le devuelve el error exacto y reintenta (3 intentos por defecto).
Si el modelo no responde (red caida), NO se marca fallo: se reintenta mas tarde.
Cada intento queda en <raiz>/control/intentos.jsonl para verlo en http://127.0.0.1:8765/intentos

Ejecutar:  python -m mundo_mental.aprender_auto --raiz .mente
Parar: Ctrl+C o crear el archivo PARAR dentro de la raiz.
'''

from __future__ import annotations

import argparse
import json
import time
from dataclasses import replace
from pathlib import Path
from typing import Any

from .razonador import ConfigRazonador, RazonadorHTTP
from .retos_programacion import RETOS
from .ruta_estudio import RutaEstudio, rutas
from .verificador import Verificador

NL = chr(10)
FENCE = chr(96) * 3
INTENTOS = 3
LENGUAJES_BLOQUE = ('python', 'py', 'python3')


def tema_de(id_: str) -> str:
    return id_.rsplit('.', 1)[-1]


def extraer_codigo(texto: str) -> str:
    partes = texto.split(FENCE)
    if len(partes) < 3:
        return texto.strip()
    bloques = []
    for bloque in partes[1::2]:
        primera = bloque.split(NL, 1)[0].strip().lower()
        if primera in LENGUAJES_BLOQUE:
            bloque = bloque.split(NL, 1)[1] if NL in bloque else ''
        bloques.append(bloque.strip())
    return max(bloques, key=len) if bloques else ''


class Registro:
    def __init__(self, raiz: str | Path = '.mente'):
        self.ruta = Path(raiz) / 'control' / 'intentos.jsonl'

    def anotar(self, dato: dict[str, Any]) -> None:
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        with self.ruta.open('a', encoding='utf-8') as f:
            f.write(json.dumps({'t': time.time(), **dato}, ensure_ascii=False) + NL)

    def ultimos(self, n: int = 40) -> list[dict[str, Any]]:
        try:
            lineas = self.ruta.read_text(encoding='utf-8').splitlines()[-max(1, n):]
        except OSError:
            return []
        salida = []
        for linea in reversed(lineas):
            try:
                d = json.loads(linea)
            except ValueError:
                continue
            if isinstance(d, dict):
                salida.append(d)
        return salida


def _instruccion(texto: str) -> str:
    return (f'Escribe en Python {texto}' + NL + 'Responde SOLO con un bloque ' + FENCE + 'python con el codigo, '
            'sin print, sin input y sin explicaciones. Solo puedes importar modulos estandar como re, json, '
            'datetime, heapq, collections, dataclasses o math.')


class Autoaprendiz:
    def __init__(self, razonador: Any, raiz: str | Path = '.mente', verificador: Verificador | None = None,
                 intentos: int = INTENTOS):
        self.razonador = razonador
        self.ruta = RutaEstudio(raiz)
        self.registro = Registro(raiz)
        self.verificador = verificador or Verificador(tiempo_max=5.0)
        self.intentos = max(1, int(intentos))
        self.vistos: set[str] = set()

    def pendientes(self) -> list[str]:
        hechos = self.ruta._leer()['hechos']
        niveles = rutas()['programacion']
        ids = [i for n in sorted(niveles) for i in niveles[n] if tema_de(i) in RETOS]
        nuevos = [i for i in ids if i not in hechos]
        fallos = [i for i in ids if hechos.get(i) is False and i not in self.vistos]
        return nuevos + fallos

    def resolver(self, id_: str) -> bool | None:
        tema = tema_de(id_)
        nombre, texto, pruebas = RETOS[tema]
        base = {'id': id_, 'tema': tema.replace('_', ' '), 'reto': nombre, 'maximo': self.intentos}
        aviso = ''
        for n in range(1, self.intentos + 1):
            crudo = str(self.razonador.responder(_instruccion(texto) + aviso)).strip()
            if not crudo:
                motivo = getattr(self.razonador, 'ultimo_error', '') or 'sin_respuesta'
                self.registro.anotar({**base, 'intento': n, 'ok': None, 'motivo': 'modelo_' + motivo,
                                      'detalle': 'El modelo no respondio; no cuenta como fallo.', 'codigo': ''})
                return None
            codigo = extraer_codigo(crudo)
            r = self.verificador.verificar(codigo, pruebas)
            self.registro.anotar({**base, 'intento': n, 'ok': r.ok, 'motivo': r.motivo, 'detalle': r.detalle,
                                  'codigo': codigo, 'duracion': round(r.duracion, 3)})
            if r.ok:
                self.ruta.marcar(id_, True)
                return True
            aviso = (NL + NL + 'Tu intento anterior:' + NL + FENCE + 'python' + NL + codigo + NL + FENCE + NL +
                     f'Fallo ({r.motivo}): {r.detalle}' + NL +
                     'Corrigelo y responde otra vez solo con el bloque de codigo.')
        self.ruta.marcar(id_, False)
        return False

    def paso(self) -> tuple[str, bool | None] | None:
        pendientes = self.pendientes()
        if not pendientes:
            return None
        id_ = pendientes[0]
        self.vistos.add(id_)
        return id_, self.resolver(id_)


def main() -> None:
    p = argparse.ArgumentParser(description='Tierra aprende programacion sola')
    p.add_argument('--raiz', default='.mente')
    p.add_argument('--pausa', type=float, default=2.0)
    p.add_argument('--intentos', type=int, default=INTENTOS)
    a = p.parse_args()
    config = ConfigRazonador.desde_entorno()
    if config is None:
        print('Faltan MUNDO_MENTAL_API_KEY o MUNDO_MENTAL_MODELO. Pon las variables y vuelve a lanzar.')
        return
    config = replace(config, tiempo_max=240.0, max_tokens=700)
    auto = Autoaprendiz(RazonadorHTTP(config, max_llamadas=10 ** 9), a.raiz, intentos=a.intentos)
    raiz = Path(a.raiz)
    print('Tierra aprende sola. Ver en http://127.0.0.1:8765/intentos. Ctrl+C o archivo PARAR para detener.')
    try:
        while not (raiz / 'PARAR').exists():
            r = auto.paso()
            if r is None:
                print('Nada pendiente en programacion. Espero 30 s...')
                time.sleep(30)
            elif r[1] is None:
                print(f'{r[0]}: el modelo no respondio. Reintento en 20 s...')
                time.sleep(20)
            else:
                print(f'{r[0]}: ' + ('HECHO' if r[1] else 'FALLO'))
                time.sleep(max(0.0, a.pausa))
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()

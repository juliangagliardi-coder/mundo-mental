'''Escenario en vivo: Tierra actua y la web solo mira.

Dibujo: Tierra recibe el lienzo con lo ya dibujado y anade UNA forma por turno.
Partida: Tierra juega una partida entera con python-chess; solo puede elegir entre jugadas legales.
Si no elige una legal, se cuenta como error suyo y se juega una al azar (queda visible).
'''

from __future__ import annotations

import json
import random
import threading
import time
from typing import Any, Callable

NL = chr(10)
MAX_FORMAS = 24
MAX_PLIES = 160
RUIDO = '.,;:()[]*"' + chr(39) + chr(96)

COLORES = {'rojo': '#d63c3c', 'azul': '#2f6fd6', 'verde': '#3a9d4a', 'amarillo': '#f1c232', 'naranja': '#e8872b',
           'marron': '#8a5a2b', 'negro': '#222222', 'blanco': '#ffffff', 'gris': '#999999', 'cielo': '#9ad0f5',
           'rosa': '#f08fb4', 'morado': '#8a5cc2'}
NUM = {'circulo': 3, 'rect': 4, 'elipse': 4, 'linea': 4, 'triangulo': 6}
ALIAS = {'rectangulo': 'rect', 'cuadrado': 'rect', 'circle': 'circulo', 'ellipse': 'elipse', 'line': 'linea',
         'triangle': 'triangulo', 'rect.': 'rect'}
FORMAS = ('circulo x y radio color | rect x y ancho alto color | elipse x y rx ry color | '
          'linea x1 y1 x2 y2 color | triangulo x1 y1 x2 y2 x3 y3 color')


def _color(trozos: list[str]) -> tuple[str, str]:
    for t in trozos:
        if t in COLORES:
            return t, COLORES[t]
        if len(t) == 7 and t[0] == '#' and all(c in '0123456789abcdef' for c in t[1:]):
            return t, t
    return 'gris', COLORES['gris']


def parse_forma(texto: str) -> dict[str, Any] | None:
    for linea in texto.splitlines():
        trozos = [t.strip(RUIDO + '-') for t in linea.lower().replace(',', ' ').replace('(', ' ').replace(')', ' ').split()]
        trozos = [t for t in trozos if t]
        if not trozos:
            continue
        nombre = ALIAS.get(trozos[0], trozos[0])
        if nombre not in NUM:
            continue
        n, nums = NUM[nombre], []
        for t in trozos[1:1 + n]:
            try:
                nums.append(max(0, min(200, int(float(t)))))
            except ValueError:
                break
        if len(nums) != n:
            continue
        nom_color, hex_color = _color(trozos[1 + n:])
        return {'f': nombre, 'a': nums, 'color': hex_color, 'txt': ' '.join([nombre, *map(str, nums), nom_color])}
    return None


def _n(texto: str) -> str:
    return texto.strip().lower().replace('+', '').replace('#', '').replace('!', '').replace('?', '')


class Escenario:
    def __init__(self, modelo: Callable[[], Any]):
        self._modelo = modelo
        self._lock = threading.Lock()
        self._uso_modelo = threading.Lock()
        self._evento = threading.Event()
        self._sesion = 0
        self._estado: dict[str, Any] = {'tipo': None, 'v': 0, 'sesion': 0, 'estado': 'libre', 'registro': []}

    def estado(self) -> dict[str, Any]:
        with self._lock:
            return json.loads(json.dumps(self._estado))

    def _set(self, sesion: int, **cambios: Any) -> None:
        with self._lock:
            if sesion == self._sesion:
                self._estado.update(cambios)
                self._estado['v'] += 1

    def _add(self, sesion: int, clave: str, valor: Any) -> None:
        with self._lock:
            if sesion == self._sesion:
                self._estado[clave].append(valor)
                self._estado['v'] += 1

    def _log(self, sesion: int, texto: str) -> None:
        with self._lock:
            if sesion == self._sesion:
                reg = self._estado['registro']
                reg.append({'t': time.time(), 'texto': texto})
                del reg[:-60]
                self._estado['v'] += 1

    def _empezar(self, objetivo: Callable[..., None], inicial: dict[str, Any], *args: Any) -> None:
        self._evento.set()
        evento = threading.Event()
        with self._lock:
            self._sesion += 1
            sesion = self._sesion
            self._estado = {**inicial, 'v': self._estado['v'] + 1, 'sesion': sesion, 'registro': []}
            self._evento = evento
        threading.Thread(target=objetivo, args=(sesion, evento, *args), daemon=True).start()

    def parar(self) -> None:
        self._evento.set()
        with self._lock:
            self._estado['estado'] = 'parado'
            self._estado['v'] += 1

    def _preguntar(self, evento: threading.Event, prompt: str) -> str | None:
        with self._uso_modelo:
            if evento.is_set():
                return None
            return str(self._modelo().responder(prompt)).strip()

    def dibujar(self, tema: str) -> None:
        tema = ' '.join(tema.split())[:60]
        if len(tema) < 2:
            raise ValueError('Escribe que quieres que dibuje.')
        self._empezar(self._hilo_dibujo, {'tipo': 'dibujo', 'tema': tema, 'formas': [], 'estado': 'pensando', 'paso': 0}, tema)

    def partida(self, color: str) -> None:
        if color not in ('blancas', 'negras'):
            raise ValueError('Color no valido.')
        try:
            import chess  # noqa: F401
        except ImportError:
            raise ValueError('Falta python-chess: ejecuta  python -m pip install -e .  y reinicia el servidor.')
        self._empezar(self._hilo_partida, {'tipo': 'partida', 'color': color, 'fen': chess_inicio(), 'jugadas': [],
                                           'ultima': [], 'ilegales': 0, 'resultado': None, 'estado': 'pensando'}, color)

    def _hilo_dibujo(self, sesion: int, evento: threading.Event, tema: str) -> None:
        formas: list[str] = []
        malas = 0
        try:
            for paso in range(1, MAX_FORMAS + 1):
                if evento.is_set():
                    return
                self._set(sesion, estado='pensando', paso=paso)
                self._log(sesion, f'Paso {paso}: pienso que forma anadir...')
                hechas = NL.join(formas) if formas else 'ninguna todavia'
                prompt = (f'Estas dibujando: {tema}. Lienzo cuadrado de 200x200 (0,0 es arriba a la izquierda).' + NL +
                          'Formas ya dibujadas:' + NL + hechas + NL + NL +
                          'Formas permitidas (una por linea, numeros enteros de 0 a 200): ' + FORMAS + NL +
                          'Colores: ' + ' '.join(COLORES) + NL +
                          'Empieza por el fondo (por ejemplo: rect 0 0 200 200 cielo) y pon primero lo grande y despues los detalles.' + NL +
                          'Responde SOLO con UNA forma nueva, o con la palabra FIN si el dibujo ya esta completo.')
                crudo = self._preguntar(evento, prompt)
                if evento.is_set():
                    return
                if not crudo:
                    malas += 1
                    self._log(sesion, 'El modelo no respondio.')
                    if malas >= 3:
                        self._set(sesion, estado='error', mensaje='El modelo no responde. Esta encendido llama-server?')
                        return
                    continue
                forma = parse_forma(crudo)
                if forma is None:
                    if crudo.upper().startswith('FIN') and len(formas) >= 3:
                        break
                    malas += 1
                    self._log(sesion, 'No entendi su respuesta: ' + crudo[:80].replace(NL, ' '))
                    if malas >= 4:
                        break
                    continue
                malas = 0
                formas.append(forma['txt'])
                self._add(sesion, 'formas', forma)
                self._log(sesion, 'Dibuja: ' + forma['txt'])
            self._set(sesion, estado='terminado')
            self._log(sesion, f'Dibujo terminado con {len(formas)} formas.')
        except Exception as error:  # noqa: BLE001
            self._set(sesion, estado='error', mensaje=str(error)[:200])

    def _hilo_partida(self, sesion: int, evento: threading.Event, color: str) -> None:
        import chess
        tablero = chess.Board()
        tierra = chess.WHITE if color == 'blancas' else chess.BLACK
        ilegales = 0
        try:
            while not tablero.is_game_over() and len(tablero.move_stack) < MAX_PLIES:
                if evento.is_set():
                    return
                mueve_tierra = tablero.turn == tierra
                nota = ''
                if mueve_tierra:
                    self._set(sesion, estado='pensando')
                    sans = {tablero.san(m): m for m in tablero.legal_moves}
                    claves = {}
                    for san, m in sans.items():
                        claves[_n(san)] = m
                        claves[m.uci()] = m
                    elegida = None
                    aviso = ''
                    for intento in range(2):
                        prompt = (f'Juegas al ajedrez con las {color}. Tablero (mayusculas blancas, minusculas negras):' + NL +
                                  str(tablero) + NL + 'Jugadas legales: ' + ', '.join(sorted(sans)) + NL +
                                  'Elige UNA jugada de la lista y respondela sola, sin explicaciones.' + aviso)
                        crudo = self._preguntar(evento, prompt)
                        if evento.is_set():
                            return
                        if not crudo:
                            self._set(sesion, estado='error', mensaje='El modelo no responde. Esta encendido llama-server?')
                            return
                        for ficha in crudo[:300].split():
                            m = claves.get(_n(ficha.strip(RUIDO)))
                            if m:
                                elegida = m
                                break
                        if elegida:
                            break
                        aviso = NL + 'Esa respuesta no esta en la lista. Responde exactamente con una de: ' + ', '.join(sorted(sans))
                    if elegida is None:
                        ilegales += 1
                        elegida = random.choice(list(tablero.legal_moves))
                        nota = 'azar (no eligio jugada legal)'
                        self._set(sesion, ilegales=ilegales)
                        self._log(sesion, 'Tierra no eligio una jugada legal: se juega una al azar.')
                    quien = 'Tierra'
                else:
                    self._set(sesion, estado='rival')
                    time.sleep(0.8)
                    elegida = _rival(tablero)
                    quien = 'Rival'
                san = tablero.san(elegida)
                numero = len(tablero.move_stack) + 1
                a, b = chess.square_name(elegida.from_square), chess.square_name(elegida.to_square)
                tablero.push(elegida)
                self._set(sesion, fen=tablero.fen(), ultima=[a, b])
                self._add(sesion, 'jugadas', {'n': numero, 'quien': quien, 'san': san, 'nota': nota})
                if mueve_tierra:
                    self._log(sesion, 'Tierra juega ' + san + (' (' + nota + ')' if nota else ''))
            if tablero.is_checkmate():
                ganador = 'blancas' if tablero.turn == chess.BLACK else 'negras'
                resultado = 'Jaque mate: ganan las ' + ganador + (' (Tierra)' if ganador == color else ' (el rival)')
            elif tablero.is_game_over():
                resultado = 'Tablas (' + tablero.result() + ')'
            else:
                resultado = 'Partida cortada a las ' + str(MAX_PLIES) + ' jugadas'
            self._set(sesion, estado='terminado', resultado=resultado)
            self._log(sesion, resultado)
        except Exception as error:  # noqa: BLE001
            self._set(sesion, estado='error', mensaje=str(error)[:200])


def chess_inicio() -> str:
    return 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'


def _rival(tablero: Any) -> Any:
    movs = list(tablero.legal_moves)
    for m in movs:
        tablero.push(m)
        mate = tablero.is_checkmate()
        tablero.pop()
        if mate:
            return m
    return random.choice(movs)

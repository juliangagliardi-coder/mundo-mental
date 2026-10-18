'''Manifestos visuales y simulaciones reproducibles del laboratorio.

No decide si Tierra sabe algo: solo ofrece una presentacion grafica y una actividad medible.
La politica es deliberadamente estricta: las tareas creativas y conceptuales quedan EN_REVISION,
nunca HECHAS solo porque un modelo escribio una respuesta.
'''

from __future__ import annotations

import math
from typing import Any

from .entrenamientos import por_id

VERIFICABLES_DIRECTOS = {'programacion', 'ajedrez', 'matematicas', 'puzzles', 'juegos_mesa'}

MODOS = {
    'programacion': ('editor', 'Codigo y pruebas automatizadas'),
    'ajedrez': ('tablero', 'Tablero, partidas y analisis legal'),
    'matematicas': ('ecuacion', 'Ecuaciones, pasos y grafica'),
    'puzzles': ('puzzle', 'Tablero y solucionador'),
    'juegos_mesa': ('juego', 'Partida y reglas'),
    'ciencia': ('experimento', 'Experimento reproducible'),
    'dibujo': ('lienzo', 'Lienzo, SVG y galeria'),
    'musica': ('ritmo', 'Secuenciador y teoria'),
    'lenguaje': ('texto', 'Texto, tarjetas y revision'),
    'escritura': ('texto', 'Escritorio y revision'),
    'mente': ('mapa', 'Mapa de razonamiento'),
}


def politica(id_: str) -> str:
    e = por_id(id_)
    if not e:
        return 'desconocido'
    if e['categoria'] in VERIFICABLES_DIRECTOS and e['verificable']:
        return 'automatico'
    return 'revision'


def actividad(id_: str) -> dict[str, Any]:
    e = por_id(id_)
    if not e:
        raise KeyError('No existe el entrenamiento ' + id_)
    modo, titulo = MODOS.get(e['categoria'], ('texto', 'Actividad'))
    return {'id': id_, 'categoria': e['categoria'], 'subcategoria': e['subcategoria'],
            'nombre': e['nombre'], 'modo': modo, 'titulo': titulo, 'politica': politica(id_),
            'instruccion': e['plantilla'].format(tema=e['nombre'], nivel='2 (facil)')}


def experimento(temperatura: float = 20.0, masa: float = 1.0, fuerza: float = 10.0) -> dict[str, Any]:
    '''Movimiento rectilineo ideal F=ma; devuelve 31 puntos para dibujar x(t).'''
    masa = max(.1, min(10.0, float(masa)))
    fuerza = max(-50.0, min(50.0, float(fuerza)))
    temperatura = max(-20.0, min(80.0, float(temperatura)))
    a = fuerza / masa
    puntos = []
    for n in range(31):
        t = n / 5
        puntos.append({'t': round(t, 2), 'x': round(.5 * a * t * t, 3), 'v': round(a * t, 3)})
    return {'modelo': 'Movimiento rectilineo uniformemente acelerado', 'temperatura_c': temperatura,
            'masa_kg': masa, 'fuerza_n': fuerza, 'aceleracion': round(a, 3), 'puntos': puntos,
            'nota': 'Modelo ideal: ignora rozamiento. La temperatura se muestra como condicion del experimento.'}


def funcion_cuadratica(a: float = 1, b: float = 0, c: float = 0) -> dict[str, Any]:
    a, b, c = (max(-8, min(8, float(x))) for x in (a, b, c))
    puntos = [{'x': round(-8 + n * .2, 2), 'y': round(a * (-8 + n * .2) ** 2 + b * (-8 + n * .2) + c, 3)}
              for n in range(81)]
    disc = b * b - 4 * a * c
    raices = [] if abs(a) < 1e-9 else ([] if disc < 0 else
             [round((-b + s * math.sqrt(disc)) / (2 * a), 4) for s in (-1, 1)])
    return {'a': a, 'b': b, 'c': c, 'puntos': puntos, 'raices': raices,
            'formula': f'y = {a:g}x^2 {b:+g}x {c:+g}'}

'''Problemas de ajedrez verificables: mate en 1. Cada uno tiene FEN y las jugadas que dan mate.
Se acepta notacion algebraica (Qh4, Qxf7) o de coordenadas (d8h4). Se ignoran + # ! ? x y guiones.
'''

PROBLEMAS = {
    'ajedrez.mate1.pasillo_a': {'nombre': 'Mate del pasillo (columna a)', 'fen': '6k1/5ppp/8/8/8/8/8/R3K3 w - - 0 1',
                                'soluciones': ['a1a8', 'Ra8']},
    'ajedrez.mate1.pasillo_d': {'nombre': 'Mate del pasillo (columna d)', 'fen': '6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1',
                                'soluciones': ['d1d8', 'Rd8']},
    'ajedrez.mate1.loco': {'nombre': 'Mate del loco', 'fen': 'rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq - 0 2',
                           'soluciones': ['d8h4', 'Qh4']},
    'ajedrez.mate1.pastor': {'nombre': 'Mate del pastor', 'fen': 'r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4',
                             'soluciones': ['h5f7', 'Qxf7']},
    'ajedrez.mate1.ahogado': {'nombre': 'Mate ahogado con caballo', 'fen': '6rk/6pp/8/6N1/8/8/8/6K1 w - - 0 1',
                              'soluciones': ['g5f7', 'Nf7']},
    'ajedrez.mate1.escalera': {'nombre': 'Mate de la escalera', 'fen': '7k/R7/1R6/8/8/8/8/6K1 w - - 0 1',
                               'soluciones': ['b6b8', 'Rb8']},
    'ajedrez.mate1.dama_rey': {'nombre': 'Mate de dama y rey', 'fen': 'k7/8/1K6/8/8/8/8/7Q w - - 0 1',
                               'soluciones': ['h1h8', 'Qh8', 'h1b7', 'Qb7']},
}

NL = chr(10)
LIMPIAR = '+#!?x- '
RUIDO = '.,;:()[]*"' + chr(39)


def _norm(texto: str) -> str:
    return ''.join(c for c in texto.strip().lower() if c not in LIMPIAR)


def es_solucion(id_: str, texto: str) -> bool:
    buenas = {_norm(s) for s in PROBLEMAS[id_]['soluciones']}
    for ficha in texto[:400].split():
        if _norm(ficha.strip(RUIDO)) in buenas:
            return True
    return False


def turno(fen: str) -> str:
    return 'blancas' if fen.split()[1] == 'w' else 'negras'


def fen_a_texto(fen: str) -> str:
    salida = []
    for i, fila in enumerate(fen.split()[0].split('/')):
        linea = ''
        for c in fila:
            linea += '. ' * int(c) if c.isdigit() else c + ' '
        salida.append(str(8 - i) + ' ' + linea.rstrip())
    salida.append('  a b c d e f g h')
    return NL.join(salida)


def instruccion_ajedrez(id_: str) -> str:
    fen = PROBLEMAS[id_]['fen']
    return (f'Problema de ajedrez: mate en 1 para las {turno(fen)}.' + NL + fen_a_texto(fen) + NL +
            'Mayusculas son piezas blancas y minusculas negras. FEN: ' + fen + NL +
            'Responde en UNA sola linea con la jugada y nada mas. Ejemplos de formato: Qh4 o e2e4.')

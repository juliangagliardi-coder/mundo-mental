"""Plugin de pytest: contrato automático de una propuesta del proyecto.

Los tests corren con la función propuesta; este plugin hace que cada llamada real ejecute además la versión ORIGINAL
(sobre los mismos argumentos: solo se proponen funciones puras) y anota cualquier diferencia: otro resultado, o una excepción en uno solo de
los dos. Si hubo alguna, la sesión falla aunque ningún test lo comprobase. Nació porque en diciembre de 2026 dos
propuestas (`_es_coleccion`, `describir`) quitaban casos límite que ningún test miraba.

Lo configura `_mm_sombra.json` junto a este archivo: {"modulo", "funcion" ("Clase.metodo" vale), "original"}.
Solo compara resultados "planos" (números, textos, contenedores, nodos AST); con otros objetos no hay forma fiable.
"""
import ast
import functools
import importlib
import inspect
import json
import re
import textwrap
import threading
from pathlib import Path

DIVERGENCIAS = []
_SIMPLES = (type(None), bool, int, float, complex, str, bytes)
_dentro = threading.local()


def _plano(x, prof=0) -> bool:
    if prof > 40:
        return False
    if isinstance(x, _SIMPLES) or isinstance(x, ast.AST):
        return True
    if isinstance(x, (list, tuple, set, frozenset)):
        return all(_plano(e, prof + 1) for e in x)
    if isinstance(x, dict):
        return all(_plano(k, prof + 1) and _plano(v, prof + 1) for k, v in x.items())
    return False


def _clave(x):
    """Forma comparable: los nodos AST se comparan por estructura y los float por repr (nan == nan)."""
    if isinstance(x, ast.AST):
        return ("ast", ast.dump(x))
    if isinstance(x, float):
        return ("float", repr(x))
    if isinstance(x, (list, tuple)):
        return (type(x).__name__, [_clave(e) for e in x])
    if isinstance(x, (set, frozenset)):
        return (type(x).__name__, sorted(repr(_clave(e)) for e in x))
    if isinstance(x, dict):
        return ("dict", [(_clave(k), _clave(v)) for k, v in x.items()])
    return (type(x).__name__, x)


def _anotar(texto: str) -> None:
    if len(DIVERGENCIAS) < 5:
        DIVERGENCIAS.append(texto)


def pytest_configure(config):
    datos = json.loads(Path(__file__).with_name("_mm_sombra.json").read_text(encoding="utf-8"))
    fuente = textwrap.dedent(datos["original"])
    # Fuera de su clase, `super()` y los nombres `__x` no funcionarían igual: no se puede comparar.
    if "super()" in fuente or "__class__" in fuente or re.search(r"\.__[A-Za-z]\w*(?<!__)\b", fuente):
        return
    modulo = importlib.import_module(datos["modulo"])
    partes = datos["funcion"].split(".")
    dueno = modulo
    for p in partes[:-1]:
        dueno = getattr(dueno, p)
    nombre = partes[-1]
    crudo = inspect.getattr_static(dueno, nombre)
    envoltorio = type(crudo) if isinstance(crudo, (staticmethod, classmethod)) else None
    propuesta = crudo.__func__ if envoltorio else crudo
    espacio = dict(vars(modulo))
    try:
        exec(compile(fuente, "<original>", "exec"), espacio)
    except Exception:
        return
    original = espacio[nombre]

    @functools.wraps(propuesta)
    def sombra(*args, **kwargs):
        if getattr(_dentro, "activo", False):  # llamadas recursivas: solo la propuesta (si no, crecería exponencialmente)
            return propuesta(*args, **kwargs)
        # Las funciones del proyecto que se proponen son puras: el original corre sobre los MISMOS argumentos (una copia
        # cambiaría los id() que algunas devuelven). Un iterador se gastaría: entonces no se compara.
        if any(hasattr(x, "__next__") for x in (*args, *kwargs.values())):
            return propuesta(*args, **kwargs)
        _dentro.activo = True
        try:
            try:
                esperado, error = original(*args, **kwargs), None
            except Exception as e:
                esperado, error = None, e
            try:
                obtenido = propuesta(*args, **kwargs)
            except Exception as e:
                if error is None or type(e) is not type(error):
                    _anotar(f"{datos['funcion']}: la propuesta lanza {type(e).__name__} y el original "
                            + (f"lanza {type(error).__name__}" if error else f"devuelve {esperado!r:.80}"))
                raise
            if error is not None:
                _anotar(f"{datos['funcion']}: el original lanza {type(error).__name__} y la propuesta devuelve "
                        f"{obtenido!r:.80}")
            elif _plano(esperado) and _plano(obtenido) and _clave(esperado) != _clave(obtenido):
                _anotar(f"{datos['funcion']}: el original devuelve {esperado!r:.80} y la propuesta {obtenido!r:.80}")
            return obtenido
        finally:
            _dentro.activo = False

    setattr(dueno, nombre, envoltorio(sombra) if envoltorio else sombra)


def pytest_sessionfinish(session, exitstatus):
    if DIVERGENCIAS:
        informe = session.config.pluginmanager.get_plugin("terminalreporter")
        for d in DIVERGENCIAS:
            if informe:
                informe.write_line(f"SOMBRA {d}")
        session.exitstatus = 1

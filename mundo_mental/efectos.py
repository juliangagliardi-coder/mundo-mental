"""Impide efectos externos accidentales durante el sondeo de bibliotecas."""

import os
import sys
from contextlib import contextmanager
from contextvars import ContextVar


class EfectoExterno(BaseException):
    """Interrumpe el sondeo aunque el código probado capture Exception."""


_activa = ContextVar("impedir_efectos_externos", default=False)
_eventos = frozenset({
    "os.system", "os.spawn", "os.exec", "os.posix_spawn", "os.startfile", "os.startfile/2",
    "subprocess.Popen", "_winapi.CreateProcess", "os.fork", "os.forkpty",
    "os.remove", "os.rename", "os.mkdir", "os.rmdir", "os.chmod", "os.utime",
    "os.link", "os.symlink", "os.truncate",
})
_escritura = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND


def _auditar(evento, args):
    if _activa.get() and (evento in _eventos or evento.startswith("socket.")
                         or evento == "open" and args[2] & _escritura):
        raise EfectoExterno(evento)


sys.addaudithook(_auditar)


@contextmanager
def impedir_efectos():
    """Bloquea los eventos auditados de escritura, red y creación de procesos."""
    token = _activa.set(True)
    no_escribir_pyc = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        yield
    finally:
        sys.dont_write_bytecode = no_escribir_pyc
        _activa.reset(token)


@contextmanager
def pausar_efectos():
    """Suspende el bloqueo para el propio andamiaje del juez (caché del estrés dirigido, directorio temporal).
    Sin esto, `tempfile.gettempdir()` crea un fichero de prueba y toda candidata salía como `efecto_externo`."""
    token = _activa.set(False)
    try:
        yield
    finally:
        _activa.reset(token)

"""Actividad: las llamadas reales entre funciones de Mundo Mental, mientras ocurren (`<mente>/actividad.jsonl`).

El visor dibuja un impulso por cada llamada que de verdad ha ocurrido: nada de tráfico simulado. Para saberlo, los
procesos de Mundo Mental (`evolucionar`, `daemon`, `visor`) registran con `sys.monitoring` (Python 3.12+, de bajo
coste) cada vez que empieza una función del paquete y qué función del paquete la llamó. Cada medio segundo se
escribe una línea con lo acumulado:

    {"t": <epoch>, "pid": <proceso>, "llamadas": [["<origen>", "<destino>", n], ...]}

`origen` y `destino` son identificadores como los del visor (`mundo_mental/corazon.py::Corazon._reformar`); `origen`
es "" cuando a la función la llamó código de fuera del paquete. Las funciones anidadas cuentan como la función que las
contiene.

Qué NO se instrumenta: el subproceso del evaluador (mide tiempos: registrar llamadas falsearía el benchmark) ni los
tests que lanza el Guardián. Son procesos aparte que no pasan por la CLI. Como el pulso, esto es solo observabilidad:
si algo falla, no hace nada y nunca rompe el ciclo.
"""
from __future__ import annotations

import atexit
import json
import os
import sys
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from mundo_mental import pulso

ARCHIVO = "actividad.jsonl"
ARCHIVO_ANTERIOR = "actividad.1.jsonl"
MAX_BYTES = 3_000_000
PERIODO_S = 0.5
MAX_ARISTAS_POR_LINEA = 600
PAQUETE = "mundo_mental"
_SIN_CLAVE = object()
# Entradas reales: muestras de los argumentos con que se llama de verdad a cada función (solo literales pequeños),
# para que el daemon optimice para el uso real y no solo para entradas aleatorias.
ARCHIVO_ENTRADAS = "entradas_reales.jsonl"
MUESTRAS_POR_FUNCION = 12
MAX_BYTES_ENTRADAS = 2_000_000


def clave_de_codigo(codigo: Any, paquete: str = PAQUETE) -> Optional[str]:
    """`<paquete>/<ruta>.py::<Clase.funcion>` para el código de una función del paquete; None para el resto.

    Funciona también con la copia congelada del entrenamiento (`.../.trabajo.codigo/mundo_mental/x.py`).
    """
    ruta = str(getattr(codigo, "co_filename", "")).replace("\\", "/")
    marca = f"/{paquete}/"
    pos = ruta.rfind(marca)
    if pos < 0 or not ruta.endswith(".py") or ruta.endswith(f"/{paquete}/actividad.py"):
        return None  # fuera del paquete, o el propio registro (no se observa a sí mismo)
    nombre = getattr(codigo, "co_qualname", getattr(codigo, "co_name", ""))
    nombre = nombre.split(".<locals>", 1)[0]  # una función anidada o una lambda cuentan como la que la contiene
    if not nombre or nombre.startswith("<"):  # código de módulo, lambdas sueltas...
        return None
    return f"{ruta[pos + 1:]}::{nombre}"


class Registro:
    """Cuenta las llamadas entre funciones del paquete y las vuelca cada `PERIODO_S` segundos al diario."""

    def __init__(self, raiz_mente: str | Path, paquete: str = PAQUETE, periodo_s: float = PERIODO_S):
        self.raiz = Path(raiz_mente)
        self.paquete = paquete
        self.periodo_s = periodo_s
        self._cuentas: Dict[Tuple[str, str], int] = {}
        self._claves: Dict[Any, Optional[str]] = {}
        self._herramienta: Optional[int] = None
        self._llamadas_por_funcion: Dict[str, int] = {}
        self._muestras: Dict[str, List[str]] = {}       # pendientes de escribir
        self._guardadas: Dict[str, int] = {}            # cuántas lleva cada función en este proceso
        self._parar = threading.Event()
        self._hilo: Optional[threading.Thread] = None

    # ---- monitorización

    def _clave(self, codigo: Any) -> Optional[str]:
        clave = self._claves.get(codigo, _SIN_CLAVE)
        if clave is _SIN_CLAVE:
            clave = clave_de_codigo(codigo, self.paquete)
            self._claves[codigo] = clave
        return clave  # type: ignore[return-value]

    def _al_empezar(self, codigo: Any, _desplazamiento: int) -> Any:
        destino = self._clave(codigo)
        if destino is None:
            return sys.monitoring.DISABLE  # código ajeno: ese punto no vuelve a avisar (coste casi nulo)
        origen = ""
        try:
            marco = sys._getframe(2)  # 0: este método, 1: la función que empieza, 2: quien la llamó
            for _ in range(4):  # si llama algo intermedio de fuera (functools, threading...), la del paquete de antes
                if marco is None:
                    break
                clave = self._clave(marco.f_code)
                if clave is not None:
                    origen = clave
                    break
                marco = marco.f_back
        except ValueError:
            pass
        if origen == destino:
            return None  # recursión o una función anidada llamada por la suya: no es una conexión
        self._muestrear(destino)
        par = (origen, destino)
        cuentas = self._cuentas
        cuentas[par] = cuentas.get(par, 0) + 1
        return None

    def _muestrear(self, destino: str) -> None:
        """Guarda los argumentos de algunas llamadas: las 3 primeras de cada función y luego 1 de cada 50."""
        n = self._llamadas_por_funcion.get(destino, 0) + 1
        self._llamadas_por_funcion[destino] = n
        if (n > 3 and n % 50) or self._guardadas.get(destino, 0) >= MUESTRAS_POR_FUNCION:
            return
        try:
            marco = sys._getframe(2)  # 0: _muestrear, 1: _al_empezar, 2: la función que empieza
            codigo = marco.f_code
            nombres = codigo.co_varnames[:codigo.co_argcount]
            args = tuple(marco.f_locals[x] for x in nombres if x not in ("self", "cls"))
            texto = argumentos_literales(args)
        except Exception:  # noqa: BLE001 - observabilidad: nunca rompe nada
            return
        if texto is None:
            return
        lista = self._muestras.setdefault(destino, [])
        if texto not in lista:
            lista.append(texto)
            self._guardadas[destino] = self._guardadas.get(destino, 0) + 1

    def iniciar(self) -> bool:
        monitor = getattr(sys, "monitoring", None)
        if monitor is None:
            return False
        for herramienta in (monitor.PROFILER_ID, 4, 3, 1):
            if monitor.get_tool(herramienta) is None:
                break
        else:
            return False  # todas ocupadas (un depurador, una cobertura...): no se registra nada
        monitor.use_tool_id(herramienta, "mundo-mental-actividad")
        monitor.register_callback(herramienta, monitor.events.PY_START, self._al_empezar)
        monitor.set_events(herramienta, monitor.events.PY_START)
        self._herramienta = herramienta
        self._hilo = threading.Thread(target=self._bucle, name="actividad", daemon=True)
        self._hilo.start()
        atexit.register(self.detener)
        return True

    def detener(self) -> None:
        if self._herramienta is not None:
            monitor = sys.monitoring
            try:
                monitor.set_events(self._herramienta, 0)
                monitor.register_callback(self._herramienta, monitor.events.PY_START, None)
                monitor.free_tool_id(self._herramienta)
            except ValueError:
                pass
            self._herramienta = None
        self._parar.set()
        self.volcar()

    # ---- volcado al diario

    def _bucle(self) -> None:
        while not self._parar.wait(self.periodo_s):
            self.volcar()

    def volcar(self) -> None:
        self._volcar_entradas()
        cuentas, self._cuentas = self._cuentas, {}
        if not cuentas:
            return
        llamadas = sorted(([o, d, n] for (o, d), n in cuentas.items()), key=lambda x: -x[2])[:MAX_ARISTAS_POR_LINEA]
        try:
            self.raiz.mkdir(parents=True, exist_ok=True)
            ruta = self.raiz / ARCHIVO
            try:
                if ruta.stat().st_size > MAX_BYTES:
                    os.replace(ruta, self.raiz / ARCHIVO_ANTERIOR)
            except OSError:
                pass
            linea = json.dumps({"t": round(time.time(), 3), "pid": os.getpid(), "llamadas": llamadas}, ensure_ascii=False)
            with open(ruta, "a", encoding="utf-8") as f:
                f.write(linea + "\n")
        except Exception:  # noqa: BLE001 - observabilidad: nunca debe romper nada
            return


    def _volcar_entradas(self) -> None:
        muestras, self._muestras = self._muestras, {}
        if not muestras:
            return
        try:
            self.raiz.mkdir(parents=True, exist_ok=True)
            ruta = self.raiz / ARCHIVO_ENTRADAS
            if ruta.exists() and ruta.stat().st_size > MAX_BYTES_ENTRADAS:
                return  # ya hay de sobra: no crece sin límite
            with open(ruta, "a", encoding="utf-8") as f:
                for funcion, lista in muestras.items():
                    f.write(json.dumps({"funcion": funcion, "args": lista}, ensure_ascii=False) + "\n")
        except Exception:  # noqa: BLE001
            return


def argumentos_literales(args: Tuple[Any, ...], maximo: int = 400) -> Optional[str]:
    """`repr(args)` si son literales pequeños que se pueden reconstruir exactamente; None si no (objetos, enormes)."""
    import ast as _ast

    def pequeno(v: Any, profundidad: int = 0) -> bool:
        if profundidad > 3:
            return False
        if v is None or isinstance(v, (bool, int, float, str, bytes)):
            return not isinstance(v, (str, bytes)) or len(v) <= maximo
        if isinstance(v, (list, tuple, set, frozenset)):
            return len(v) <= 60 and all(pequeno(x, profundidad + 1) for x in v)
        if isinstance(v, dict):
            return len(v) <= 40 and all(pequeno(k, profundidad + 1) and pequeno(x, profundidad + 1) for k, x in v.items())
        return False

    if not args or not pequeno(args):
        return None
    texto = repr(args)
    if len(texto) > maximo:
        return None
    try:
        return texto if _ast.literal_eval(texto) == args else None
    except (ValueError, SyntaxError, MemoryError, RecursionError):
        return None


def entradas_reales(raiz_mente: str | Path, archivo: str, funcion: str, limite: int = 20) -> List[Tuple[Any, ...]]:
    """Argumentos reales registrados para `funcion` del archivo (ruta relativa, cualquier separador), sin repetir."""
    import ast as _ast

    ruta_rel = str(archivo).replace("\\", "/")
    if ruta_rel.startswith("./"):
        ruta_rel = ruta_rel[2:]
    clave = f"{ruta_rel}::{funcion}"
    salida: List[Tuple[Any, ...]] = []
    try:
        lineas = (Path(raiz_mente) / ARCHIVO_ENTRADAS).read_text(encoding="utf-8").splitlines()
    except OSError:
        return salida
    for linea in lineas:
        try:
            fila = json.loads(linea)
        except ValueError:
            continue
        if fila.get("funcion") != clave:
            continue
        for texto in fila.get("args") or []:
            try:
                valor = _ast.literal_eval(texto)  # solo literales: nunca se ejecuta nada del archivo
            except (ValueError, SyntaxError, MemoryError, RecursionError):
                continue
            if isinstance(valor, tuple) and valor not in salida:
                salida.append(valor)
                if len(salida) >= limite:
                    return salida
    return salida


_activo: Optional[Registro] = None


def iniciar(raiz_mente: str | Path) -> Optional[Registro]:
    """Empieza a registrar la actividad de este proceso en `<raiz_mente>/actividad.jsonl` (uno por proceso).

    Se desactiva con la variable de entorno `MUNDO_MENTAL_ACTIVIDAD=0`.
    """
    global _activo
    if _activo is not None or os.environ.get("MUNDO_MENTAL_ACTIVIDAD", "1") == "0":
        return _activo
    registro = Registro(raiz_mente)
    try:
        if registro.iniciar():
            _activo = registro
    except Exception:  # noqa: BLE001
        return None
    return _activo


def leer(raiz_mente: str | Path, cursor: Optional[Dict[str, Any]] = None, limite: int = 120
         ) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Líneas nuevas del diario de actividad desde `cursor` (None = las últimas `limite`), como `pulso.leer`."""
    return pulso.leer(raiz_mente, cursor, limite=limite, archivo=ARCHIVO)

"""Evaluación aislada de candidatos: un subproceso por candidato, con el módulo completo y límite de tiempo.

El trabajador carga el módulo dos veces desde texto (el original y el modificado), de modo que oráculo y candidato
tienen sus imports, constantes y funciones auxiliares. Dentro del trabajador se comparan todos los casos, se reduce
el contraejemplo si hay divergencia y se mide el rendimiento. El proceso padre solo impone el límite de tiempo.

Importante: es aislamiento de proceso, NO un sandbox de seguridad. El código evaluado puede leer y escribir
archivos o usar la red; un bucle infinito o un fallo duro, en cambio, no afectan al proceso principal.
"""
from __future__ import annotations

import ast
import contextlib
import copy
import gc
import math
import os
import multiprocessing as mp
import pickle
import queue
import statistics
import sys
import time
import traceback
import types
import zlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from mundo_mental import estres
from mundo_mental.sondeo import SONDEO_NO_HASHEABLE, encaja, familia_de, respeta_anotaciones, sondear
from mundo_mental.tipos import CasoPrueba

LIMITE_REPR = 2000
# Un candidato puede ser algo más lento con las entradas típicas si gana mucho en el peor caso (estrés dirigido),
# pero no más de esto: más del doble de lento que el original en lo típico cuenta como empeorar.
TOLERANCIA_TIPICA = 1.0
# Salvo que la ganancia en el peor caso sea enorme (≥ 80 %, un cambio de algoritmo): entonces se admite hasta el
# triple. Pasó con `menor_ausente`: `set(nums)` es 2,3 veces más lento cuando el 0 no está (microsegundos) y ahorra
# 25 ms cuando sí; con la guarda fija, ni la regla ni el modelo podían adoptarlo.
TOLERANCIA_TIPICA_SI_GRAN_GANANCIA = 2.0
ESTRES_DIRIGIDO = True
ENTRADA_REAL = "entrada real"  # descripción de los casos grabados de los tests reales de un proyecto


def _repr(valor: Any) -> str:
    try:
        texto = repr(valor)
    except Exception as err:  # repr roto en un objeto del usuario
        texto = f"<repr falló: {type(err).__name__}>"
    return texto if len(texto) <= LIMITE_REPR else texto[: LIMITE_REPR - 3] + "..."


LIMITE_RESUMEN = 240  # por valor, en el resumen que se le da al modelo


def _acotar(texto: Optional[str]) -> str:
    texto = texto or ""
    return texto if len(texto) <= LIMITE_RESUMEN else texto[: LIMITE_RESUMEN - 3] + "..."


# ---------------------------------------------------------------------------------------------
# Ejecución genérica en subproceso
# ---------------------------------------------------------------------------------------------

def _puente(cola: Any, destino: Callable[..., Any], argumentos: Tuple[Any, ...]) -> None:
    """Corre en el hijo: ejecuta `destino` y devuelve ("valor", r) o ("error", texto) por la cola."""
    try:
        resultado = destino(*argumentos)
        pickle.dumps(resultado)  # si no se puede enviar, que falle aquí y no en el hilo de la cola
        cola.put(("valor", resultado))
    except BaseException as err:  # noqa: BLE001 - en el hijo se informa de todo, incluso SystemExit
        cola.put(("error", f"{type(err).__name__}: {err}\n{traceback.format_exc(limit=5)}"))


# Memoria máxima de un subproceso de evaluación (16-dic: una función de sympy con una entrada enorme pidió 21 GB, Windows
# se quedó sin memoria virtual y se cayeron el escritorio y otras aplicaciones). Se puede cambiar con
# MM_LIMITE_MEMORIA_MB; sin `psutil` no se vigila.
LIMITE_MEMORIA_MB = int(os.environ.get("MM_LIMITE_MEMORIA_MB", "1500"))


def _vigia_memoria(pid: Optional[int]) -> Optional[Callable[[], bool]]:
    """Función que dice si el proceso `pid` ya pasó del límite de memoria (privada), o None si no se puede vigilar."""
    try:
        import psutil
        proceso = psutil.Process(pid)
    except Exception:  # noqa: BLE001 - sin psutil o sin proceso: no se vigila
        return None

    def excedido() -> bool:
        try:
            info = proceso.memory_info()
            return getattr(info, "private", info.rss) > LIMITE_MEMORIA_MB * 1024 * 1024
        except Exception:  # noqa: BLE001 - el proceso acaba de terminar
            return False

    return excedido


def ejecutar_en_subproceso(
    destino: Callable[..., Any], argumentos: Tuple[Any, ...], tiempo_limite_s: float
) -> Tuple[str, Any]:
    """Ejecuta `destino(*argumentos)` en un proceso nuevo (`spawn`).

    Devuelve ("ok", valor), ("error", texto), ("timeout", None) o ("crash", código_de_salida).
    `destino` debe ser una función de nivel superior de un módulo importable.
    """
    try:
        # Comprobar antes de crear el proceso: si `start()` falla al serializar, en Windows deja un hijo huérfano.
        pickle.dumps((destino, argumentos))
    except Exception as err:
        return "error", f"Argumentos no serializables para el subproceso: {type(err).__name__}: {err}"
    contexto = mp.get_context("spawn")
    cola = contexto.Queue()
    proceso = contexto.Process(target=_puente, args=(cola, destino, argumentos), daemon=True)
    try:
        proceso.start()
    except Exception as err:
        if proceso.pid is not None:
            proceso.kill()
        cola.close()
        return "error", f"No se pudo lanzar el subproceso: {type(err).__name__}: {err}"

    limite = time.monotonic() + tiempo_limite_s
    vigia = _vigia_memoria(proceso.pid)
    try:
        while True:
            try:
                tipo, valor = cola.get(timeout=0.05)
                return ("ok", valor) if tipo == "valor" else ("error", valor)
            except queue.Empty:
                pass
            if not proceso.is_alive():
                try:  # pudo terminar justo después de escribir en la cola
                    tipo, valor = cola.get(timeout=0.5)
                    return ("ok", valor) if tipo == "valor" else ("error", valor)
                except queue.Empty:
                    return "crash", proceso.exitcode
            if time.monotonic() >= limite:
                return "timeout", None
            if vigia is not None and vigia():
                return "error", (f"MemoryError: el subproceso pasó de {LIMITE_MEMORIA_MB} MB y se detuvo "
                                 "(una entrada enorme no puede dejar sin memoria al equipo)")
    finally:
        if proceso.is_alive():
            proceso.terminate()
            proceso.join(timeout=2)
            if proceso.is_alive():
                proceso.kill()
                proceso.join(timeout=2)
        cola.close()


# ---------------------------------------------------------------------------------------------
# Informe
# ---------------------------------------------------------------------------------------------

@dataclass
class InformeEvaluacion:
    """Resultado de comparar un candidato con el original.

    `estado`: equivalente | divergente | bateria_insuficiente | error_original | error_candidato |
    efecto_externo | timeout | crash.
    """

    estado: str
    casos_evaluados: int = 0
    casos_ambos_lanzan: int = 0
    contraejemplo: Optional[Tuple[Any, ...]] = None
    contraejemplo_repr: Optional[str] = None
    salida_esperada: Optional[str] = None
    salida_obtenida: Optional[str] = None
    error: Optional[str] = None
    tiempos_original: List[float] = field(default_factory=list)
    tiempos_candidato: List[float] = field(default_factory=list)
    repeticiones: int = 0
    casos_benchmark: int = 0
    duracion_s: float = 0.0
    casos_sondeados: int = 0          # casos añadidos tras sondear qué tipos acepta el original
    casos_fuera_de_contrato: int = 0  # casos de la batería con tipos que el original no acepta de verdad
    asignaciones_compatibles: int = 0
    # Solo con `solo_validar`: unas pocas llamadas reales al original, (argumentos, resultado) en `repr`, para
    # enseñarle al modelo el comportamiento exacto (casos límite incluidos) antes de su primer intento.
    ejemplos: List[Tuple[str, str]] = field(default_factory=list)
    # Estrés dirigido (ver `estres.py`): con qué entradas es lento el original y el tiempo solo de las típicas.
    estres_dirigido: List[str] = field(default_factory=list)
    tiempos_original_tipico: List[float] = field(default_factory=list)
    tiempos_candidato_tipico: List[float] = field(default_factory=list)
    casos_atacados: int = 0  # mutaciones dirigidas de las entradas válidas, antes de adoptar

    @property
    def equivalente(self) -> bool:
        return self.estado == "equivalente"

    @property
    def mediana_original(self) -> float:
        return statistics.median(self.tiempos_original) if self.tiempos_original else 0.0

    @property
    def mediana_candidato(self) -> float:
        return statistics.median(self.tiempos_candidato) if self.tiempos_candidato else 0.0

    @property
    def mejora(self) -> float:
        """Fracción de tiempo ahorrada por el candidato (0.25 = 25 % más rápido; negativa si es más lento)."""
        if not self.mediana_original:
            return 0.0
        total = 1.0 - self.mediana_candidato / self.mediana_original
        tipica = self.mejora_tipica
        if tipica is not None:
            dirigida = self.mejora_dirigida
            tolerancia = TOLERANCIA_TIPICA_SI_GRAN_GANANCIA if dirigida is not None and dirigida >= 0.8                 else TOLERANCIA_TIPICA
            if tipica < -tolerancia:
                return min(total, tipica)  # gana en el peor caso pero empeora demasiado lo normal: no es una mejora
        return total

    @property
    def mejora_dirigida(self) -> Optional[float]:
        """Mejora solo con las entradas del estrés dirigido (None si no las hubo)."""
        if self.mejora_tipica is None:
            return None
        o = statistics.median(t - u for t, u in zip(self.tiempos_original, self.tiempos_original_tipico))
        c = statistics.median(t - u for t, u in zip(self.tiempos_candidato, self.tiempos_candidato_tipico))
        return 1.0 - c / o if o > 0 else None

    @property
    def mejora_tipica(self) -> Optional[float]:
        """Mejora solo con las entradas típicas (None si no hubo estrés dirigido en el benchmark)."""
        if not self.tiempos_original_tipico or len(self.tiempos_original_tipico) != len(self.tiempos_original):
            return None
        o = statistics.median(self.tiempos_original_tipico)
        return 1.0 - statistics.median(self.tiempos_candidato_tipico) / o if o else None

    @property
    def victorias(self) -> int:
        """Rondas en las que el candidato fue más rápido que el original."""
        return sum(1 for o, c in zip(self.tiempos_original, self.tiempos_candidato) if c < o)

    def resumen(self) -> str:
        if self.estado == "divergente" and self.contraejemplo_repr is None and self.error:
            return f"divergente: {self.error}"
        if self.estado == "divergente":
            # Acotado: este texto va al prompt de un modelo con contexto limitado (4096 tokens en el 3B).
            return (
                f"Resultado distinto para la entrada {_acotar(self.contraejemplo_repr)}: se esperaba "
                f"{_acotar(self.salida_esperada)} y el candidato dio {_acotar(self.salida_obtenida)}."
                + (f" {self.error}" if self.error else "")
            )
        if self.estado == "equivalente":
            return (
                f"Equivalente en {self.casos_evaluados} casos; mediana {self.mediana_candidato * 1e3:.3f} ms frente a "
                f"{self.mediana_original * 1e3:.3f} ms del original ({self.mejora:+.1%}), gana {self.victorias}/"
                f"{len(self.tiempos_original)} rondas ({self.casos_sondeados} casos sondeados)."
                + (f" Con entradas típicas: {self.mejora_tipica:+.1%}." if self.mejora_tipica is not None else "")
            )
        return f"{self.estado}: {self.error or ''}".strip()


# ---------------------------------------------------------------------------------------------
# Trabajo dentro del subproceso
# ---------------------------------------------------------------------------------------------

def paquete_de(ruta_modulo: Optional[str | Path]) -> Optional[str]:
    """Paquete al que pertenece un archivo (subiendo mientras haya `__init__.py`), o None si es suelto."""
    if ruta_modulo is None:
        return None
    partes: List[str] = []
    carpeta = Path(ruta_modulo).resolve().parent
    while (carpeta / "__init__.py").is_file():
        partes.insert(0, carpeta.name)
        carpeta = carpeta.parent
    return ".".join(partes) or None


def _cargar_modulo(fuente: str, ruta: Optional[str], paquete: Optional[str], etiqueta: str) -> types.ModuleType:
    nombre = f"{paquete}.__mm_{etiqueta}__" if paquete else f"__mm_{etiqueta}__"
    modulo = types.ModuleType(nombre)
    modulo.__file__ = ruta or f"<{etiqueta}>"
    modulo.__package__ = paquete or ""
    sys.modules[nombre] = modulo  # dataclasses, pickle y similares buscan el módulo aquí
    exec(compile(fuente, modulo.__file__, "exec"), modulo.__dict__)
    return modulo


def _resolver(modulo: types.ModuleType, nombre_calificado: str) -> Callable[..., Any]:
    objeto: Any = modulo
    for parte in nombre_calificado.split("."):
        objeto = getattr(objeto, parte)
    if not callable(objeto):
        raise TypeError(f"'{nombre_calificado}' no es invocable")
    return objeto


def _llamar(fn: Callable[..., Any], args: Tuple[Any, ...]) -> Tuple[str, Any, Any]:
    """("ok", resultado, args_tras_la_llamada) o ("exc", tipo_excepción, mensaje)."""
    copia = copy.deepcopy(args)
    try:
        return "ok", fn(*copia), copia
    except Exception as err:
        return "exc", type(err).__name__, str(err)


def _estructura(valor: Any, profundidad: int = 0) -> Any:
    """Forma comparable de un valor: los objetos de clases propias pasan a (nombre de clase, atributos).

    Hace falta porque el módulo se carga dos veces: una instancia de una clase del módulo original y otra de la
    copia candidata nunca son `==` por identidad, aunque representen lo mismo.
    """
    if profundidad > 20:
        return _repr(valor)
    siguiente = profundidad + 1
    if isinstance(valor, (list, tuple)):
        return (type(valor).__name__, [_estructura(v, siguiente) for v in valor])
    if isinstance(valor, dict):
        # En orden de inserción: el orden de las claves de un dict es observable (ver `_misma_forma`).
        return (type(valor).__name__, [(_repr(k), _estructura(v, siguiente)) for k, v in valor.items()])
    if isinstance(valor, (set, frozenset)):
        return (type(valor).__name__, sorted(_repr(_estructura(v, siguiente)) for v in valor))
    if hasattr(valor, "__dict__") and not isinstance(valor, type) and type(valor).__module__ != "builtins":
        return (type(valor).__qualname__, _estructura(vars(valor), siguiente))
    return valor


def _misma_forma(a: Any, b: Any, profundidad: int = 0) -> bool:
    """Lo que `==` no mira y sí es observable: el tipo exacto (`1` frente a `1.0` o `True`, lista frente a tupla) y
    el orden de las claves de un dict (iterarlo, imprimirlo o serializarlo lo muestra).

    Visto en el entrenamiento: `{x: lista.count(x) for x in set(lista)}` pasó por equivalente al original (que
    conserva el orden de primera aparición) porque `{'b': 2, 'a': 1} == {'a': 1, 'b': 2}`; la suite lo tumbó después.
    """
    if profundidad > 60:
        return True  # estructuras muy profundas: basta con la igualdad
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        claves_a, claves_b = list(a), list(b)
        return claves_a == claves_b and all(
            _misma_forma(ka, kb, profundidad + 1) and _misma_forma(a[ka], b[kb], profundidad + 1)
            for ka, kb in zip(claves_a, claves_b))
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(_misma_forma(x, y, profundidad + 1) for x, y in zip(a, b))
    if isinstance(a, (set, frozenset)):
        if len(a) != len(b):
            return False
        elementos_b = {v: v for v in b}
        return all(v in elementos_b and _misma_forma(v, elementos_b[v], profundidad + 1) for v in a)
    return True


def _iguales(a: Any, b: Any) -> bool:
    try:
        if a == b:
            return _misma_forma(a, b)
    except Exception:
        return False
    if _repr(a) == _repr(b):  # p. ej. NaN, que no es igual a sí mismo
        return True
    try:
        return _estructura(a) == _estructura(b)
    except Exception:
        return False


def _compara(
    fn_o: Callable[..., Any], fn_c: Callable[..., Any], args: Tuple[Any, ...], tolerante: bool = False
) -> Optional[Tuple[str, str, Optional[str]]]:
    """None si el caso coincide; si no, (esperado, obtenido, detalle).

    `tolerante`: para entradas fuera del contrato (tipos que el original no acepta de verdad) solo cuentan las
    diferencias entre dos resultados normales; que uno lance y el otro no, no.
    """
    ro, rc = _llamar(fn_o, args), _llamar(fn_c, args)
    if ro[0] == "exc":
        if rc[0] == "exc" or tolerante:
            return None  # ambos rechazan la entrada: coinciden (no se exige el mismo tipo de excepción)
        return f"una excepción ({ro[1]})", _repr(rc[1]), None
    if rc[0] == "exc":
        if tolerante:
            return None
        return _repr(ro[1]), f"una excepción ({rc[1]}: {rc[2]})", None
    if not _iguales(ro[1], rc[1]):
        return _repr(ro[1]), _repr(rc[1]), None
    if not _iguales(ro[2], rc[2]):
        return _repr(ro[1]), _repr(rc[1]), "Además, modifica los argumentos de entrada de forma distinta al original."
    if _alias(ro) != _alias(rc):
        # Devolver la propia entrada en vez de una copia (o al revés): quien modifique el resultado modificará también
        # la entrada. No se ve comparando valores (17-dic: nació una neurona `return lista` por esto).
        return _repr(ro[1]), _repr(rc[1]), "Devuelve el mismo objeto que recibió como argumento (sin copia), y el original no."
    return None


def _alias(resultado: Tuple[str, Any, Any]) -> bool:
    """¿El resultado es (por identidad) uno de los argumentos mutables con que se llamó?"""
    valor, args = resultado[1], resultado[2]
    return isinstance(valor, (list, dict, set, bytearray)) and any(valor is a for a in args)


def _ejemplos_io(fn: Callable[..., Any], casos: List[CasoPrueba], cuantos: int = 6, largo_max: int = 70) -> List[Tuple[str, str]]:
    """Unas pocas llamadas reales al original, cortas y distintas entre sí, como (argumentos, resultado) en `repr`.

    Se eligen entre las entradas pequeñas (ahí están las cadenas vacías, los repetidos y las listas de un elemento,
    que es donde fallan los candidatos) y repartidas, no solo las más cortas.
    """
    def interes(valor: Any) -> int:
        """Puntos por lo que suele romper a los candidatos: repetidos, vacíos, ceros, opuestos."""
        puntos = 0
        if isinstance(valor, (list, tuple, str)):
            elementos = list(valor)
            try:
                if len(set(map(_repr, elementos))) < len(elementos):
                    puntos += 2  # repetidos
            except Exception:  # noqa: BLE001
                pass
            if any(e in ("", 0) or (isinstance(e, (list, str)) and not e) for e in elementos):
                puntos += 2  # elementos vacíos o cero
            if any(isinstance(e, (int, float)) and not isinstance(e, bool) and e and -e in elementos for e in elementos):
                puntos += 1  # un valor y su opuesto
            if len(elementos) >= 3:
                puntos += 1
        return puntos

    vistos: set = set()
    filas: List[Tuple[int, int, str, str]] = []
    for caso in casos:
        if caso.es_estres:
            continue
        args = ", ".join(_repr(a) for a in caso.entrada)
        if args in vistos or len(args) > largo_max:
            continue
        vistos.add(args)
        resultado = _llamar(fn, caso.entrada)
        if resultado[0] != "ok":
            continue
        salida = _repr(resultado[1])
        if len(salida) <= largo_max:
            forma = tuple(familia_de(a) for a in caso.entrada)
            filas.append((-sum(interes(a) for a in caso.entrada), len(args), args, salida, forma))
    if not filas:
        return []
    # El caso más corto (el borde trivial); luego el más «interesante» de cada combinación de tipos (una lista de
    # cadenas con '' no debe quedar tapada por diez listas de enteros) y después el resto. Nunca dos con la misma salida.
    elegidos = [min(filas, key=lambda f: f[1])]
    salidas = {elegidos[0][3]}
    formas = {elegidos[0][4]} if elegidos[0][0] < 0 else set()
    ordenadas = sorted(filas)
    for por_forma in (True, False):
        for fila in ordenadas:
            if len(elegidos) >= cuantos:
                break
            if fila[3] in salidas or fila in elegidos or (por_forma and fila[4] in formas):
                continue
            elegidos.append(fila)
            salidas.add(fila[3])
            formas.add(fila[4])
    return [(f[2], f[3]) for f in elegidos]


def _reducir(fn_o: Callable[..., Any], fn_c: Callable[..., Any], args: Tuple[Any, ...]) -> Tuple[Any, ...]:
    """Contraejemplo mínimo (delta debugging). Si la reducción falla o deja de divergir, el original."""
    try:
        from mundo_mental.curiosidad import ReductorContraejemplos

        reducido, _ = ReductorContraejemplos.reducir_entrada_falla(
            fn_c, fn_o, args, discrepa=lambda a: _compara(fn_o, fn_c, a) is not None)
        return reducido if _compara(fn_o, fn_c, reducido) is not None else args
    except Exception:
        return args


# ---------------------------------------------------------------------------------------------
# Medición estable (fila 4 de OBJETIVOS_V1.md): mismo veredicto en cada corrida, sin bajar el listón
# ---------------------------------------------------------------------------------------------

TROZOS_POR_RONDA = 4          # se conserva el par de trozos con menor tiempo conjunto
RONDAS_MAXIMAS = 41           # tope de rondas si el resultado sigue indeciso (sigue acotado por el presupuesto de tiempo)
UMBRALES_DE_DECISION = (0.10, -0.02)  # donde el criterio de adopción cambia de veredicto (ver `adopcion.CriterioAdopcion`)


@contextlib.contextmanager
def _entorno_de_medida():
    """Prioridad alta y un solo procesador mientras se cronometra, para que otros procesos y las migraciones entre
    núcleos no ensucien los tiempos. Es un mejor esfuerzo: si el sistema no lo permite, se mide igual. Se restaura al salir."""
    restaurar: List[Callable[[], None]] = []
    try:
        if sys.platform == "win32":
            import ctypes

            kernel = ctypes.windll.kernel32
            kernel.GetCurrentProcess.restype = ctypes.c_void_p
            proceso = ctypes.c_void_p(kernel.GetCurrentProcess())
            kernel.GetPriorityClass.argtypes = [ctypes.c_void_p]
            kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
            kernel.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
            kernel.GetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_size_t),
                                                      ctypes.POINTER(ctypes.c_size_t)]
            prioridad = kernel.GetPriorityClass(proceso)
            if prioridad and kernel.SetPriorityClass(proceso, 0x80):  # HIGH_PRIORITY_CLASS
                restaurar.append(lambda: kernel.SetPriorityClass(proceso, prioridad))
            propio, sistema = ctypes.c_size_t(), ctypes.c_size_t()
            if kernel.GetProcessAffinityMask(proceso, ctypes.byref(propio), ctypes.byref(sistema)) and propio.value:
                ultimo = 1 << (propio.value.bit_length() - 1)  # el último procesador: el primero atiende más interrupciones
                if kernel.SetProcessAffinityMask(proceso, ultimo):
                    restaurar.append(lambda: kernel.SetProcessAffinityMask(proceso, propio.value))
        elif hasattr(os, "sched_setaffinity"):
            antes = os.sched_getaffinity(0)
            os.sched_setaffinity(0, {max(antes)})
            restaurar.append(lambda: os.sched_setaffinity(0, antes))
    except Exception:  # noqa: BLE001 - sin permisos o sin soporte: se mide sin afinar
        pass
    try:
        yield
    finally:
        for deshacer in reversed(restaurar):
            try:
                deshacer()
            except Exception:  # noqa: BLE001
                pass


def limites_ahorro(originales: Sequence[float], candidatas: Sequence[float], remuestras: int = 1024) -> Optional[Tuple[float, float]]:
    """(inferior, superior) al 90 % (bilateral) de la mediana del ahorro relativo por ronda, remuestreando pares.
    Semilla fija: la misma serie de tiempos da siempre los mismos límites."""
    import random

    if len(originales) != len(candidatas) or len(originales) < 3:
        return None
    if any(not math.isfinite(t) or t <= 0 for t in (*originales, *candidatas)):
        return None
    ahorros = [1 - c / o for o, c in zip(originales, candidatas)]
    rng = random.Random(2026)
    n = len(ahorros)
    muestras = sorted(statistics.median(rng.choices(ahorros, k=n)) for _ in range(remuestras))
    return muestras[int(0.05 * remuestras)], muestras[min(remuestras - 1, int(0.95 * remuestras))]


def resultado_indeciso(originales: Sequence[float], candidatas: Sequence[float]) -> bool:
    """¿Cabe todavía el veredicto contrario? Sí si el intervalo del ahorro contiene algún umbral del criterio de
    adopción: hacen falta más rondas antes de decidir (test secuencial). Una serie corta no se da por indecisa."""
    limites = limites_ahorro(originales, candidatas)
    if limites is None or len(originales) < 5:
        return False
    inferior, superior = limites
    return any(inferior < umbral < superior for umbral in UMBRALES_DE_DECISION)


def _ronda_emparejada(fn_o: Callable[..., Any], fn_c: Callable[..., Any], tipicas: Sequence[Tuple[Any, ...]],
                      dirigidas: Sequence[Tuple[Any, ...]], repeticiones: int, copiar: bool, ronda: int,
                      trozos: int = TROZOS_POR_RONDA) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """((típico, dirigido) del original, (típico, dirigido) del candidato) de una ronda de `repeticiones` pasadas.

    Cada función se mide en `trozos` trozos cortos, alternando quién va primero. Se escala el par adyacente con menor
    tiempo total: tomar los mínimos por separado puede mezclar estados de carga distintos en un mismo par."""
    trozos = max(1, min(trozos, repeticiones))
    por_trozo = max(1, repeticiones // trozos)
    mejor = None
    coste_mejor = math.inf
    funciones = (fn_o, fn_c)
    for k in range(trozos):
        par = [(0.0, 0.0), (0.0, 0.0)]
        for i in ((0, 1) if (ronda + k) % 2 == 0 else (1, 0)):
            fn = funciones[i]
            par[i] = (_medir(fn, tipicas, por_trozo, copiar),
                      _medir(fn, dirigidas, por_trozo, copiar) if dirigidas else 0.0)
        coste = sum(sum(tiempos) for tiempos in par)
        if mejor is None or coste < coste_mejor:
            mejor, coste_mejor = par, coste
    escala = repeticiones / por_trozo
    o, c = mejor
    return ((o[0] * escala, o[1] * escala), (c[0] * escala, c[1] * escala))


def _medir(fn: Callable[..., Any], entradas: Sequence[Tuple[Any, ...]], repeticiones: int, copiar: bool) -> float:
    if not copiar:
        inicio = time.perf_counter()
        for _ in range(repeticiones):
            for args in entradas:
                fn(*args)
        return time.perf_counter() - inicio
    total = 0.0
    for _ in range(repeticiones):
        for args in entradas:
            copia = copy.deepcopy(args)  # la copia no cuenta en el tiempo
            inicio = time.perf_counter()
            fn(*copia)
            total += time.perf_counter() - inicio
    return total


def _medir_ronda(fn_o, fn_c, tipicas, dirigidas, repeticiones, copiar, ronda):
    """Intercala bloques del mismo tamaño para reducir la deriva de tiempo de pared.

    Cada función recibe exactamente las mismas repeticiones y entradas de la
    ronda. Los tiempos se suman antes de formar el par del bootstrap.
    """
    totales = [0.0, 0.0]
    tiempos_tipicos = [0.0, 0.0]
    funciones = (fn_o, fn_c)
    bloque = math.ceil(repeticiones / 4)
    for b, inicio in enumerate(range(0, repeticiones, bloque)):
        cantidad = min(bloque, repeticiones - inicio)
        orden = (0, 1) if (ronda + b) % 2 == 0 else (1, 0)
        for i in orden:
            tiempo = _medir(funciones[i], tipicas, cantidad, copiar)
            tiempos_tipicos[i] += tiempo
            totales[i] += tiempo + (_medir(funciones[i], dirigidas, cantidad, copiar) if dirigidas else 0.0)
    return totales, tiempos_tipicos


def _pistas_fiscal(fn_o: Callable, fn_c: Callable) -> Dict[str, float]:
    """Categorías de entrada que el fiscal cree que delatan la divergencia. Solo ordena el sondeo: el veredicto
    sigue saliendo de ejecutar; sin pesos, o si no hay fuente, devuelve {} y todo queda como antes.
    Apagado salvo MUNDO_FISCAL=1: medido el 17-dic, mismos mutantes cazados (192/236) y un 22 % más lento."""
    if os.environ.get("MUNDO_FISCAL", "0") == "0":
        return {}
    try:
        import inspect
        from mundo_mental import fiscal
        p, categorias = fiscal.predecir(inspect.getsource(fn_o), inspect.getsource(fn_c))
    except Exception:
        return {}
    return categorias if p is not None and p >= 0.2 else {}


_COPIAS_DEFENSIVAS = frozenset({"list", "tuple", "set", "frozenset", "dict", "sorted", "bytes", "bytearray"})


def copias_defensivas(fuente: str, nombre_funcion: str) -> int:
    """Cuántas copias de un nombre hay en la función (`list(x)`, `sorted(x)`, `x.copy()`, `x[:]`, `copy.copy(x)`)."""
    objetivo = nombre_funcion.rsplit(".", 1)[-1]
    try:
        arbol = ast.parse(fuente)
    except SyntaxError:
        return 0
    funcion = next((n for n in ast.walk(arbol) if isinstance(n, ast.FunctionDef) and n.name == objetivo), None)
    if funcion is None:
        return 0
    total = 0
    for n in ast.walk(funcion):
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name) and f.id in _COPIAS_DEFENSIVAS and len(n.args) == 1 and isinstance(n.args[0], ast.Name):
                total += 1
            elif isinstance(f, ast.Attribute) and f.attr == "copy" and not n.args and isinstance(f.value, ast.Name):
                total += 1
            elif (isinstance(f, ast.Attribute) and f.attr in ("copy", "deepcopy") and isinstance(f.value, ast.Name)
                  and f.value.id == "copy" and len(n.args) == 1 and isinstance(n.args[0], ast.Name)):
                total += 1
        elif (isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name) and isinstance(n.slice, ast.Slice)
              and n.slice.lower is None and n.slice.upper is None and n.slice.step is None):
            total += 1
    return total


def _trabajo_evaluacion(
    fuente_original: str,
    fuente_candidata: str,
    nombre_funcion: str,
    casos: List[CasoPrueba],
    ruta_modulo: Optional[str],
    paquete: Optional[str],
    rondas: int,
    presupuesto_benchmark_s: float,
    minimo_casos_validos: int = 1,
    solo_validar: bool = False,
    comprobar_no_hasheables: bool = False,
    usar_cache_estres: bool = True,
) -> InformeEvaluacion:
    """Corre en el subproceso. Ver `EvaluadorAislado.evaluar`."""
    try:
        fn_o = _resolver(_cargar_modulo(fuente_original, ruta_modulo, paquete, "original"), nombre_funcion)
    except Exception as err:
        return InformeEvaluacion("error_original", error=f"{type(err).__name__}: {err}")
    try:
        fn_c = _resolver(_cargar_modulo(fuente_candidata, ruta_modulo, paquete, "candidato"), nombre_funcion)
    except Exception as err:
        return InformeEvaluacion("error_candidato", error=f"{type(err).__name__}: {err}")

    for etiqueta, funcion in (("error_original", fn_o), ("error_candidato", fn_c)):
        if isinstance(funcion, types.BuiltinFunctionType):
            # Un `from _operator import *` al final del módulo sustituye el `def` por la versión en C (operator.length_hint):
            # lo que se ejecutaría no es el código del candidato, y comparar dos copias de la misma función en C no prueba nada.
            return InformeEvaluacion(etiqueta, error=f"`{nombre_funcion}` queda sustituida por una función en C al cargar "
                                                     "el módulo: no se puede evaluar el código fuente.")
    if comprobar_no_hasheables and copias_defensivas(fuente_candidata, nombre_funcion) < copias_defensivas(
            fuente_original, nombre_funcion):
        # Contrato abierto (biblioteca): el original tolera iteradores de un solo uso y no modifica los argumentos de quien
        # llama gracias a su copia (getopt: `longopts = list(longopts)`; types.resolve_bases: `list(bases)`). Quitarla
        # cambia el comportamiento con entradas que ninguna batería genera, así que no se adopta.
        return InformeEvaluacion(
            "divergente", error="El candidato elimina una copia defensiva del original: con iteradores de un solo uso "
                                "o argumentos que se modifican se comporta distinto.")

    informe = InformeEvaluacion("equivalente")
    validos: List[CasoPrueba] = []
    muta = False
    # Sondeo: qué tipos de entrada acepta de verdad el original. Sus casos van primero; los de la batería que no
    # encajan con ninguna combinación aceptada son «ruido» (el original funciona por casualidad) y se comparan
    # con tolerancia. Sin combinaciones compatibles (p. ej. objetos propios) todo se compara de forma estricta.
    sondeo = sondear(fn_o, zlib.crc32(nombre_funcion.encode("utf-8")), pistas=_pistas_fiscal(fn_o, fn_c))
    informe.casos_sondeados = len(sondeo.casos)
    informe.asignaciones_compatibles = len(sondeo.asignaciones)
    casos = list(sondeo.casos) + list(casos)
    if ESTRES_DIRIGIDO:
        # Entradas con las que el original es lento: en la equivalencia (al final: los contraejemplos de siempre,
        # más legibles, salen antes) y en el benchmark, junto a las típicas.
        bases = [c.entrada for c in casos if c.es_estres and respeta_anotaciones(c.entrada, sondeo.declaradas)]
        try:
            semilla = zlib.crc32(nombre_funcion.encode("utf-8"))
            if usar_cache_estres:
                dirigidos = estres.buscar_con_cache(fn_o, bases, fuente_original, nombre_funcion, sondeo.declaradas,
                                                    semilla=semilla)
            else:
                dirigidos = estres.buscar(fn_o, bases, estres.constantes_de(fuente_original, nombre_funcion),
                                         sondeo.declaradas, semilla=semilla)
        except Exception:  # la búsqueda es una ayuda: si falla, se mide como siempre
            dirigidos = []
        informe.estres_dirigido = [d[len(estres.PREFIJO) + 1:] for d, _ in dirigidos]
        casos = casos + [CasoPrueba(entrada=e, es_estres=True, descripcion=d) for d, e in dirigidos]
    for caso in casos:
        # Una entrada real (grabada de los tests del proyecto) es el contrato por definición: no se filtra por la
        # anotación ni por las familias que entiende el sondeo (objetos propios, como los dominios de sympy).
        real = caso.descripcion == ENTRADA_REAL
        if not real and not respeta_anotaciones(caso.entrada, sondeo.declaradas):
            # Viola la anotación de tipo del original (`texto: str` con una lista): no es parte del contrato.
            informe.casos_fuera_de_contrato += 1
            continue
        informe.casos_evaluados += 1
        fuera = (not real and bool(sondeo.asignaciones) and caso.descripcion != "sondeo"
                 and not encaja(caso.entrada, sondeo.asignaciones))
        informe.casos_fuera_de_contrato += int(fuera)
        comprobar_frontera = comprobar_no_hasheables and caso.descripcion == SONDEO_NO_HASHEABLE
        diferencia = _compara(fn_o, fn_c, caso.entrada, tolerante=fuera and not comprobar_frontera)
        if diferencia is not None:
            minimo = _reducir(fn_o, fn_c, caso.entrada)
            esperado, obtenido, detalle = _compara(fn_o, fn_c, minimo) or diferencia
            informe.estado = "divergente"
            informe.contraejemplo = minimo if _serializable(minimo) else None
            informe.contraejemplo_repr = _repr(minimo)
            informe.salida_esperada, informe.salida_obtenida, informe.error = esperado, obtenido, detalle
            return informe
        resultado = _llamar(fn_o, caso.entrada)
        if resultado[0] == "exc":
            informe.casos_ambos_lanzan += 1
            continue
        if fuera:
            continue  # no cuenta como evidencia: el original lo acepta por casualidad
        validos.append(caso)
        muta = muta or not _iguales(resultado[2], caso.entrada)

    if informe.casos_evaluados and not validos:
        return InformeEvaluacion(
            "error_original", casos_evaluados=informe.casos_evaluados,
            error="El original lanza una excepción con todas las entradas de la batería.",
        )
    if len(validos) < minimo_casos_validos:
        # Con tan pocas entradas que el original acepte, coincidir no demuestra nada: no se puede adoptar.
        return InformeEvaluacion(
            "bateria_insuficiente", casos_evaluados=informe.casos_evaluados,
            casos_ambos_lanzan=informe.casos_ambos_lanzan,
            error=(f"Solo {len(validos)} entradas válidas para el original (mínimo {minimo_casos_validos}); "
                   "hacen falta entradas de ejemplo para probar esta función."),
        )
    # La búsqueda de divergencias añade evidencia de corrección. Sus entradas no cambian la población
    # del benchmark ni cuentan para el mínimo de casos válidos.
    from mundo_mental.atacante import atacar, atacar_subclases

    # Subclases con métodos sobrescritos (str con `__iter__` propio...): solo en contrato abierto (biblioteca). Con
    # anotaciones de tipo el contrato son los tipos simples; si no, `texto[::-1]` por un bucle sobre `texto` jamás se
    # adoptaría porque una subclase absurda de str itera distinto.
    contraejemplo, informe.casos_atacados = (atacar_subclases(fn_o, fn_c, validos, sondeo, _compara, _llamar)
                                             if comprobar_no_hasheables else (None, 0))
    if contraejemplo is None:
        contraejemplo, ataques = atacar(fn_o, fn_c, validos, sondeo,
            zlib.crc32(nombre_funcion.encode("utf-8")), _compara, _llamar)
        informe.casos_atacados += ataques
    if contraejemplo is not None:
        diferencia = _compara(fn_o, fn_c, contraejemplo)
        if diferencia is None:
            informe.estado = "error_original"
            informe.error = "La divergencia del atacante no se pudo reproducir."
            return informe
        minimo = _reducir(fn_o, fn_c, contraejemplo)
        esperado, obtenido, detalle = _compara(fn_o, fn_c, minimo) or diferencia
        informe.estado = "divergente"
        informe.contraejemplo = minimo if _serializable(minimo) else None
        informe.contraejemplo_repr = _repr(minimo)
        informe.salida_esperada, informe.salida_obtenida = esperado, obtenido
        informe.error = "Atacante dirigido." + (f" {detalle}" if detalle else "")
        return informe
    if solo_validar:
        informe.ejemplos = _ejemplos_io(fn_o, validos)
        return informe  # la batería es suficiente; no se mide el rendimiento

    # Benchmark: casos de estrés (entradas grandes) si los hay; rondas alternadas para repartir el ruido.
    dirigidas = [c.entrada for c in validos if c.descripcion.startswith(estres.PREFIJO)]
    tipicas = [c.entrada for c in validos if c.es_estres and not c.descripcion.startswith(estres.PREFIJO)]
    if not tipicas:
        tipicas = [c.entrada for c in validos if not c.descripcion.startswith(estres.PREFIJO)]
    if not muta:
        tipicas = [copy.deepcopy(e) for e in tipicas]
        dirigidas = [copy.deepcopy(e) for e in dirigidas]
    entradas = tipicas + dirigidas
    try:
        gc_activo = gc.isenabled()
        gc.disable()
        try:
            with _entorno_de_medida():
                # Calentamiento de las dos funciones (cachés, caminos de código, asignación de memoria) antes de cronometrar.
                _medir(fn_c, entradas, 1, muta)
                # Mínimo de tres pasadas: una interrumpida por el planificador inflaría la calibración y dejaría demasiado pocas llamadas.
                una_pasada = max(min(_medir(fn_o, entradas, 1, muta) for _ in range(3)), 1e-7)
                repeticiones = max(1, min(10_000, math.ceil(0.08 / una_pasada)))  # objetivo de 80 ms por ronda
                coste_ronda = 2 * una_pasada * repeticiones
                rondas = max(3, min(rondas, int(presupuesto_benchmark_s / coste_ronda))) if coste_ronda else rondas
                # Test secuencial: si el intervalo del ahorro aún contiene un umbral del criterio de adopción, se añaden
                # rondas (hasta RONDAS_MAXIMAS y mientras quede presupuesto) antes de dejar que `decidir` vote.
                maximas = max(rondas, min(RONDAS_MAXIMAS, int(presupuesto_benchmark_s / coste_ronda))) if coste_ronda else rondas
                inicio_benchmark = time.perf_counter()
                r = 0
                while r < rondas or (r < maximas and time.perf_counter() - inicio_benchmark < presupuesto_benchmark_s
                                     and resultado_indeciso(informe.tiempos_original, informe.tiempos_candidato)):
                    (to, do), (tc, dc) = _ronda_emparejada(fn_o, fn_c, tipicas, dirigidas, repeticiones, muta, r)
                    informe.tiempos_original.append(to + do)
                    informe.tiempos_candidato.append(tc + dc)
                    if dirigidas and tipicas:
                        informe.tiempos_original_tipico.append(to)
                        informe.tiempos_candidato_tipico.append(tc)
                    r += 1
        finally:
            if gc_activo:
                gc.enable()
    except Exception as err:
        return InformeEvaluacion("crash", casos_evaluados=informe.casos_evaluados, error=f"Fallo en el benchmark: {err}")
    informe.repeticiones = repeticiones
    informe.casos_benchmark = len(entradas)
    return informe


def _evaluar_pruebas(codigo: str, nombre_funcion: str, pruebas: List[Tuple[str, Any, Any]]) -> Tuple[bool, str]:
    """Ejecuta `codigo` y lo contrasta con `pruebas` [(etiqueta, entrada, esperado)]. Para `TierraViva`.

    Vive aquí (módulo ligero) para que el subproceso no tenga que importar `tierra` y todas sus dependencias.
    """
    import re

    # Un único espacio de nombres: con globales y locales separados, las funciones auxiliares no se ven entre sí.
    entorno: dict = {"re": re}
    try:
        exec(codigo, entorno)
    except Exception as e:
        return False, f"Excepción de importación: {e}"

    fn = entorno.get(nombre_funcion)
    if not callable(fn):
        return False, f"Función '{nombre_funcion}' no encontrada."

    contadores: Dict[str, int] = {}
    for etiqueta, entrada, esperado in pruebas:
        contadores[etiqueta] = n = contadores.get(etiqueta, 0) + 1
        try:
            if fn(*entrada) != esperado:
                return False, f"Fallo en prueba {etiqueta} #{n}"
        except Exception as e:
            return False, f"Excepción en prueba {etiqueta} #{n}: {type(e).__name__}: {e}"
    return True, "OK"


def _serializable(valor: Any) -> bool:
    try:
        pickle.dumps(valor)
        return True
    except Exception:
        return False


def _evaluacion_sin_efectos(*argumentos) -> InformeEvaluacion:
    from mundo_mental.efectos import EfectoExterno, impedir_efectos

    try:
        with impedir_efectos():
            # La caché del propio juez necesita escribir en disco. Con auditoría se ejecuta la misma búsqueda
            # sin caché; la protección sigue activa mientras se ejecutan original y candidato.
            return _trabajo_evaluacion(*argumentos, usar_cache_estres=False)
    except EfectoExterno as error:
        return InformeEvaluacion("efecto_externo", error=str(error))


# ---------------------------------------------------------------------------------------------
# API pública
# ---------------------------------------------------------------------------------------------

class EvaluadorAislado:
    """Compara un candidato con el original en un subproceso con límite de tiempo global."""

    def __init__(
        self,
        tiempo_limite_s: float = 60.0,
        rondas: int = 7,
        presupuesto_benchmark_s: float = 10.0,
        minimo_casos_validos: int = 20,
        reintento_por_tiempo: float = 1.0,
    ):
        """`minimo_casos_validos`: entradas que el original debe aceptar para que la equivalencia cuente.
        `reintento_por_tiempo` > 1: si se agota el tiempo, se repite una vez con el límite multiplicado. Los originales
        más lentos (cúbicos) son los que más ganan y los que antes se pasan del límite cuando el equipo va cargado."""
        self.reintento_por_tiempo = reintento_por_tiempo
        self.tiempo_limite_s = tiempo_limite_s
        self.rondas = rondas
        self.presupuesto_benchmark_s = presupuesto_benchmark_s
        self.minimo_casos_validos = minimo_casos_validos

    def evaluar(
        self,
        fuente_original: str,
        fuente_candidata: str,
        nombre_funcion: str,
        casos: List[CasoPrueba],
        ruta_modulo: Optional[str | Path] = None,
        paquete: Optional[str] = None,
        solo_validar: bool = False,
        *,
        comprobar_no_hasheables: bool = False,
        impedir_efectos: bool = False,
    ) -> InformeEvaluacion:
        """`fuente_*`: el módulo completo, antes y después de sustituir la función.

        `nombre_funcion` puede ser calificado (`Clase.metodo_estatico`). `paquete` permite imports relativos
        (por defecto se deduce de `ruta_modulo`). Con `solo_validar` se comprueba únicamente que la batería es
        utilizable (estados `bateria_insuficiente`/`error_original` si no) sin medir rendimiento: sirve para
        descartar una función ANTES de gastar llamadas al modelo.
        `comprobar_no_hasheables` exige equivalencia con elementos no hashables en las secuencias sin tipo declarado.
        `impedir_efectos` activa las comprobaciones de auditoría de procesos, escritura y red dentro del subproceso.
        """
        ruta = str(Path(ruta_modulo).resolve()) if ruta_modulo is not None else None
        paquete = paquete if paquete is not None else paquete_de(ruta)
        inicio = time.perf_counter()
        argumentos = (fuente_original, fuente_candidata, nombre_funcion, list(casos), ruta, paquete,
                      self.rondas, self.presupuesto_benchmark_s, self.minimo_casos_validos, solo_validar,
                      comprobar_no_hasheables)
        trabajo = _evaluacion_sin_efectos if impedir_efectos else _trabajo_evaluacion
        estado, valor = ejecutar_en_subproceso(trabajo, argumentos, self.tiempo_limite_s)
        if estado == "timeout" and self.reintento_por_tiempo > 1 and not solo_validar:
            estado, valor = ejecutar_en_subproceso(trabajo, argumentos,
                                                   self.tiempo_limite_s * self.reintento_por_tiempo)
        if estado == "ok":
            informe = valor
        elif estado == "timeout":
            informe = InformeEvaluacion("timeout", error=f"La evaluación superó el límite de {self.tiempo_limite_s:.0f} s (¿bucle infinito?).")
        elif estado == "error":
            informe = InformeEvaluacion("crash", error=str(valor))
        else:
            informe = InformeEvaluacion("crash", error=f"El proceso de evaluación terminó de forma anómala (código {valor}).")
        informe.duracion_s = time.perf_counter() - inicio
        return informe

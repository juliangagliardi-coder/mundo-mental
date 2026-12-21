"""Curiosidad 3.0: Kernel industrial de verificación adversaria, aislamiento de procesos, fuzzing y shrinking."""
from __future__ import annotations

import ast
import copy
import math
import multiprocessing as mp
import os
import queue
import random
import textwrap
import time
import traceback
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from mundo_mental.tipos import (
    CasoPrueba,
    Pregunta,
    ResultadoExperimento,
    VeredictoCuriosidad,
)


class CategoriaTipo(Enum):
    ENTERO = "entero"
    FLOTANTE = "flotante"
    CADENA = "cadena"
    BOOLEANO = "booleano"
    LISTA_ENTEROS = "lista_enteros"
    LISTA_CADENAS = "lista_cadenas"
    LISTA_DICCIONARIOS = "lista_diccionarios"
    DICCIONARIO = "diccionario"
    DESCONOCIDO = "desconocido"


@dataclass(frozen=True)
class MetricasComplejidadAST:
    bucles_anidados_max: int
    total_bucles: int
    condicionales: int
    llamadas_funciones: Tuple[str, ...]
    operadores_comparacion: Tuple[str, ...]
    retornos: int
    complejidad_ciclomatica_aparente: int


@dataclass
class ReporteFallaReducida:
    entrada_original: Tuple[Any, ...]
    entrada_minima: Tuple[Any, ...]
    iteraciones_reduccion: int
    error: str
    salida_candidato: Any
    salida_oraculo: Any


class ErrorSandbox(Exception):
    """Excepción lanzada cuando la ejecución en sandbox viola límites de tiempo o memoria."""
    pass


class TimeoutEjecucionError(ErrorSandbox):
    """Lanzada cuando una función supera el tiempo máximo permitido de CPU."""
    pass


class CrashProcesoError(ErrorSandbox):
    """Lanzada cuando el subproceso del sandbox se cierra anormalmente."""
    pass


# =====================================================================
# AISLADOR DE PROCESOS (SANDBOX OUT-OF-PROCESS CON HARD TIMEOUT)
# =====================================================================

def _trabajador_sandbox(
    cola_resultado: mp.Queue,
    codigo_funcion: str,
    nombre_funcion: str,
    argumentos: Tuple[Any, ...]
) -> None:
    """Función de nivel superior para ejecutarse en un proceso hijo aislado."""
    entorno: Dict[str, Any] = {}
    try:
        # Aislamiento de proceso, no de seguridad: el código tiene todos los builtins (puede abrir archivos, etc.)
        exec(codigo_funcion, {"__builtins__": __builtins__}, entorno)
        fn = entorno.get(nombre_funcion)
        if not callable(fn):
            cola_resultado.put(("ERROR", f"Función '{nombre_funcion}' no definida o no ejecutable.", None))
            return

        inicio = time.perf_counter()
        retorno = fn(*argumentos)
        duracion = time.perf_counter() - inicio
        cola_resultado.put(("EXITO", retorno, duracion))
    except Exception as e:
        tb = traceback.format_exc()
        cola_resultado.put(("EXCEPCION", f"{type(e).__name__}: {str(e)}\n{tb}", None))


class SandboxProceso:
    """Garantiza aislamiento total: bucles infinitos o fugas de memoria no cuelgan el núcleo."""

    @staticmethod
    def ejecutar_con_limite(
        codigo_funcion: str,
        nombre_funcion: str,
        argumentos: Tuple[Any, ...],
        tiempo_limite_s: float = 1.5
    ) -> Tuple[bool, Any, Optional[str], float]:
        """Ejecuta una función en un proceso hijo con terminación forzada por timeout.

        Retorna:
            Tuple[exito: bool, resultado: Any, error: Optional[str], duracion_s: float]
        """
        cola: mp.Queue = mp.Queue()
        proceso = mp.Process(
            target=_trabajador_sandbox,
            args=(cola, codigo_funcion, nombre_funcion, copy.deepcopy(argumentos)),
            daemon=True
        )

        inicio = time.perf_counter()
        proceso.start()
        proceso.join(timeout=tiempo_limite_s)

        if proceso.is_alive():
            proceso.terminate()
            proceso.join(timeout=0.2)
            if proceso.is_alive():
                # En sistemas Unix o Windows donde terminate tarde, forzar kill
                try:
                    os.kill(proceso.pid, 9)
                except (OSError, ProcessLookupError):
                    pass
            duracion = time.perf_counter() - inicio
            return False, None, f"TimeoutEjecucionError: Superó el límite de {tiempo_limite_s:.2f}s de CPU.", duracion

        duracion = time.perf_counter() - inicio

        try:
            estado, valor, dur_interna = cola.get_nowait()
            if estado == "EXITO":
                return True, valor, None, (dur_interna if dur_interna is not None else duracion)
            return False, None, valor, duracion
        except queue.Empty:
            codigo_salida = proceso.exitcode
            return False, None, f"CrashProcesoError: El proceso terminó anormalmente con código {codigo_salida}.", duracion


# =====================================================================
# ANALIZADOR SINTÁCTICO DE TIPOS Y ESTRUCTURA DE CÓDIGO
# =====================================================================

class AnalizadorTiposAST:
    """Deduce los tipos esperados y la estructura de control mediante análisis de AST."""

    @classmethod
    def analizar_metadatos_funcion(cls, codigo_fuente: str, nombre_funcion: str) -> Dict[str, Any]:
        arbol = ast.parse(codigo_fuente)
        nodo_fn: Optional[ast.FunctionDef] = None

        for n in ast.walk(arbol):
            if isinstance(n, ast.FunctionDef) and n.name == nombre_funcion:
                nodo_fn = n
                break

        if not nodo_fn:
            return {"encontrada": False}

        tipos_argumentos: Dict[str, CategoriaTipo] = {}
        for arg in nodo_fn.args.args:
            nombre_arg = arg.arg
            categoria = CategoriaTipo.DESCONOCIDO

            # Inferencia por anotación de tipo explícita
            if arg.annotation:
                categoria = cls._deducir_de_anotacion(arg.annotation)
            # Inferencia heurística por nombre si no hay anotación
            if categoria == CategoriaTipo.DESCONOCIDO:
                categoria = cls._deducir_por_nombre(nombre_arg)

            tipos_argumentos[nombre_arg] = categoria

        return {
            "encontrada": True,
            "argumentos": list(tipos_argumentos.keys()),
            "tipos_argumentos": tipos_argumentos,
            "complejidad": cls._medir_complejidad(nodo_fn),
        }

    @staticmethod
    def _deducir_de_anotacion(nodo_anotacion: ast.AST) -> CategoriaTipo:
        if isinstance(nodo_anotacion, ast.Name):
            id_tipo = nodo_anotacion.id.lower()
            if id_tipo in ("int", "integer"):
                return CategoriaTipo.ENTERO
            if id_tipo in ("float", "double"):
                return CategoriaTipo.FLOTANTE
            if id_tipo in ("str", "string"):
                return CategoriaTipo.CADENA
            if id_tipo in ("bool", "boolean"):
                return CategoriaTipo.BOOLEANO
            if id_tipo in ("list", "sequence", "iterable"):
                return CategoriaTipo.LISTA_ENTEROS
            if id_tipo in ("dict", "mapping"):
                return CategoriaTipo.DICCIONARIO

        if isinstance(nodo_anotacion, ast.Subscript):
            base = getattr(nodo_anotacion.value, "id", "").lower()
            if base in ("list", "sequence"):
                sub = getattr(nodo_anotacion.slice, "id", "").lower()
                if sub in ("int",):
                    return CategoriaTipo.LISTA_ENTEROS
                if sub in ("str",):
                    return CategoriaTipo.LISTA_CADENAS
                if sub in ("dict",):
                    return CategoriaTipo.LISTA_DICCIONARIOS
        return CategoriaTipo.DESCONOCIDO

    @staticmethod
    def _deducir_por_nombre(nombre: str) -> CategoriaTipo:
        nombre_l = nombre.lower()
        if any(p in nombre_l for p in ("num", "cant", "k", "n", "limite", "umbral", "pos", "idx")):
            return CategoriaTipo.ENTERO
        if any(p in nombre_l for p in ("lista", "array", "elementos", "items", "nums", "valores")):
            return CategoriaTipo.LISTA_ENTEROS
        if any(p in nombre_l for p in ("texto", "cadena", "palabra", "nombre", "s", "str")):
            return CategoriaTipo.CADENA
        if any(p in nombre_l for p in ("eventos", "registros", "filas", "documentos")):
            return CategoriaTipo.LISTA_DICCIONARIOS
        if any(p in nombre_l for p in ("mapa", "tabla", "dict", "info")):
            return CategoriaTipo.DICCIONARIO
        return CategoriaTipo.DESCONOCIDO

    @staticmethod
    def _medir_complejidad(nodo_fn: ast.FunctionDef) -> MetricasComplejidadAST:
        total_bucles = 0
        condicionales = 0
        retornos = 0
        llamadas: List[str] = []
        comparadores: List[str] = []

        def calcular_profundidad_bucles(nodo: ast.AST, actual: int) -> int:
            max_p = actual
            for hijo in ast.iter_child_nodes(nodo):
                p = actual + 1 if isinstance(hijo, (ast.For, ast.While)) else actual
                max_p = max(max_p, calcular_profundidad_bucles(hijo, p))
            return max_p

        max_bucles = calcular_profundidad_bucles(nodo_fn, 0)

        for n in ast.walk(nodo_fn):
            if isinstance(n, (ast.For, ast.While)):
                total_bucles += 1
            elif isinstance(n, (ast.If, ast.IfExp)):
                condicionales += 1
            elif isinstance(n, ast.Return):
                retornos += 1
            elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
                llamadas.append(n.func.id)
            elif isinstance(n, ast.Compare):
                for op in n.ops:
                    comparadores.append(type(op).__name__)

        complejidad_aparente = 1 + condicionales + total_bucles
        return MetricasComplejidadAST(
            bucles_anidados_max=max_bucles,
            total_bucles=total_bucles,
            condicionales=condicionales,
            llamadas_funciones=tuple(set(llamadas)),
            operadores_comparacion=tuple(set(comparadores)),
            retornos=retornos,
            complejidad_ciclomatica_aparente=complejidad_aparente
        )


# =====================================================================
# GENERADOR CAÓTICO Y ADVERSARIO DE DATOS (FUZZER)
# =====================================================================

_NOMBRES_DE_CODIGO = frozenset({"fuente", "codigo", "codigo_fuente", "source", "src", "code", "texto_python"})

_FUENTES_DE_MUESTRA = (
    "def f(x):\n    return x\n",
    "def suma(self, a: int, b=2, *args, c, **kw):\n    \"\"\"Doc ()[]{}.\"\"\"\n    total = 0\n"
    "    for i in range(a):\n        if i % 2:\n            total += i\n        while total > 10:\n"
    "            total -= 3\n    return total + len('()[]')\n",
    "async def g(cls, /, p, *, q=None):\n    async for x in p:\n        await q(x)\n    return [y for y in p if y]\n",
    "class A:\n    def m(self, n):\n        def interna(k):\n            return k * 2\n"
    "        return sum(interna(i) for i in range(n))\n",
    "    def indentada(a):\n        return {'k': a, \"s\": \"<>\"}\n",
    "x = 1\n",
    "def roto(:\n    pass\n",
    "",
)


_NOMBRES_DE_FUNCION = frozenset({"nombre", "nombre_funcion", "funcion", "name", "qualname"})


def _nombre_de_funcion_en(fuente: str) -> str:
    """El nombre (a veces con clase delante, `A.m`) de una función de `fuente`; '' si no hay ninguna."""
    try:
        arbol = ast.parse(textwrap.dedent(fuente))
    except (SyntaxError, ValueError):
        return ""
    nombres = [n.name for n in ast.walk(arbol) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    if not nombres:
        return ""
    nombre = random.choice(nombres)
    return f"Clase.{nombre}" if random.random() < 0.2 else nombre


def _fuentes_python(oraculo: Optional[str]) -> List[str]:
    """Trozos de Python variados (y el propio código de la función y sus vecinas) para parámetros que son código."""
    fuentes = list(_FUENTES_DE_MUESTRA)
    if oraculo:
        fuentes.append(oraculo)
        try:
            fuentes += [ast.get_source_segment(oraculo, n) or "" for n in ast.walk(ast.parse(oraculo))
                        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))][:20]
        except SyntaxError:
            pass
    return fuentes


class GeneradorEstrategiasFuzzing:
    """Genera datos sintéticos con distribuciones no uniformes para activar casos límite."""

    FRONTERAS_ENTEROS = (
        0, 1, -1, 2, -2,
        2**7 - 1, -2**7,
        2**15 - 1, -2**15,
        2**31 - 1, -2**31,
        2**63 - 1, -2**63,
        1000000, -1000000
    )

    FRONTERAS_CADENAS = (
        "", " ", "   ", "\t", "\n", "\r\n", "\0", "\\", "\"", "\'",
        "a", "aa", "aba", "z" * 256,
        "0", "-1", "1234567890",
        "!@#$%^&*()_+{}[]|:;<>?,./~`",
        "áéíóúñÁÉÍÓÚÑüÜ", "你好世界", "🚀⚡🧠"
    )

    @classmethod
    def generar_entero(cls) -> int:
        r = random.random()
        if r < 0.35:
            return random.choice(cls.FRONTERAS_ENTEROS)
        if r < 0.70:
            return random.randint(-150, 150)
        return random.randint(-100000, 100000)

    @classmethod
    def generar_cadena(cls) -> str:
        r = random.random()
        if r < 0.40:
            return random.choice(cls.FRONTERAS_CADENAS)
        longitud = random.randint(1, 40)
        caracteres = "abcdefghijklmnopqrstuvwxyz0123456789_-"
        return "".join(random.choices(caracteres, k=longitud))

    @classmethod
    def generar_diccionario_evento(cls, indice: int) -> Dict[str, Any]:
        return {
            "id": f"id_{random.randint(0, 35)}",
            "prioridad": random.choice([0, 1, 2, 5, 10, -1]),
            "activo": random.choice([True, False]),
            "payload": f"data_{indice}",
            "metrica": random.uniform(-1.0, 1.0)
        }

    @classmethod
    def sintetizar_valor_por_tipo(cls, tipo: CategoriaTipo, semillero: Optional[Any] = None) -> Any:
        if tipo == CategoriaTipo.ENTERO:
            # bool es subclase de int: un candidato que olvida `isinstance(x, bool)` debe poder delatarse.
            return random.choice((True, False)) if random.random() < 0.05 else cls.generar_entero()
        if tipo == CategoriaTipo.CADENA:
            return cls.generar_cadena()
        if tipo == CategoriaTipo.BOOLEANO:
            return random.choice([True, False])
        if tipo == CategoriaTipo.FLOTANTE:
            return random.choice([0.0, -0.0, 1.0, -1.0, 1e-7, math.pi])
        if tipo == CategoriaTipo.LISTA_ENTEROS:
            n = random.randint(0, 80)
            return [cls.generar_entero() for _ in range(n)]
        if tipo == CategoriaTipo.LISTA_CADENAS:
            n = random.randint(0, 50)
            return [cls.generar_cadena() for _ in range(n)]
        if tipo == CategoriaTipo.LISTA_DICCIONARIOS:
            n = random.randint(0, 60)
            return [cls.generar_diccionario_evento(i) for i in range(n)]
        if tipo == CategoriaTipo.DICCIONARIO:
            return {f"k_{i}": cls.generar_entero() for i in range(random.randint(0, 10))}

        # Si el tipo es desconocido, mutamos sobre el semillero
        if semillero is not None:
            return cls.mutar_objeto(semillero)
        return random.choice([0, "", [], {}, False])

    @classmethod
    def mutar_objeto(cls, obj: Any) -> Any:
        """Aplica perturbaciones semánticas a un objeto existente."""
        if isinstance(obj, bool):
            return not obj
        if isinstance(obj, int):
            return random.choice([obj + 1, obj - 1, -obj, 0, obj * 2])
        if isinstance(obj, float):
            return random.choice([obj + 0.1, -obj, 0.0, obj * 1.5])
        if isinstance(obj, str):
            if not obj:
                return "a"
            return random.choice(["", obj[::-1], obj + obj, obj.upper(), obj.strip()])
        if isinstance(obj, list):
            copia = list(obj)
            if not copia:
                return [cls.generar_entero()]
            operacion = random.random()
            if operacion < 0.25:
                return []  # Vaciar
            if operacion < 0.50:
                random.shuffle(copia)
                return copia
            if operacion < 0.75:
                # Duplicación masiva
                return copia + [random.choice(copia) for _ in range(len(copia))]
            # Mutar elementos internos
            idx = random.randint(0, len(copia) - 1)
            copia[idx] = cls.mutar_objeto(copia[idx])
            return copia
        if isinstance(obj, dict):
            copia_d = copy.deepcopy(obj)
            if not copia_d:
                return {"id": "init_0", "val": 1}
            clave = random.choice(list(copia_d.keys()))
            copia_d[clave] = cls.mutar_objeto(copia_d[clave])
            return copia_d
        return obj


# =====================================================================
# ALGORITMO DELTA DEBUGGING (MINIMIZADOR DE CONTRAEJEMPLOS / SHRINKER)
# =====================================================================

class ReductorContraejemplos:
    """Implementa Delta Debugging (ddmin) para encontrar la entrada mínima reproducible."""

    @classmethod
    def reducir_entrada_falla(
        cls,
        fn_candidato: Callable,
        fn_oraculo: Callable,
        args_originales: Tuple[Any, ...],
        discrepa: Optional[Callable[[Tuple[Any, ...]], bool]] = None,
    ) -> Tuple[Tuple[Any, ...], int]:
        """Reduce listas y cadenas al tamaño mínimo que siga manifestando la discrepancia.

        `discrepa(args)`: el criterio de discrepancia. Por defecto `!=`; el evaluador pasa el suyo, que también mira
        el tipo exacto y el orden de las claves (con `!=` no se podía reducir un fallo de orden y el contraejemplo
        de 300 elementos acabó desbordando el contexto del modelo).
        """
        args_actuales = list(args_originales)
        iteraciones = 0
        if discrepa is None:
            def discrepa(args: Tuple[Any, ...]) -> bool:
                return cls._es_discrepancia(fn_candidato, fn_oraculo, args)

        for i, arg in enumerate(args_actuales):
            if isinstance(arg, list) and len(arg) > 1:
                arg_reducido, iters = cls._ddmin_lista(
                    lista_inicial=arg,
                    predicado_falla=lambda sublista: discrepa(
                        tuple(args_actuales[:i] + [sublista] + args_actuales[i+1:])
                    )
                )
                args_actuales[i] = arg_reducido
                iteraciones += iters
            elif isinstance(arg, str) and len(arg) > 1:
                arg_reducido, iters = cls._ddmin_cadena(
                    cadena_inicial=arg,
                    predicado_falla=lambda subcad: discrepa(
                        tuple(args_actuales[:i] + [subcad] + args_actuales[i+1:])
                    )
                )
                args_actuales[i] = arg_reducido
                iteraciones += iters

        return tuple(args_actuales), iteraciones

    @staticmethod
    def _es_discrepancia(fn_candidato: Callable, fn_oraculo: Callable, args: Tuple[Any, ...]) -> bool:
        try:
            esperado = fn_oraculo(*copy.deepcopy(args))
        except Exception:
            return False  # Si el oráculo falla en la entrada mínima, no es válido para comparar

        try:
            obtenido = fn_candidato(*copy.deepcopy(args))
            return obtenido != esperado
        except Exception:
            # Si el candidato lanza una excepción mientras el oráculo no, la falla persiste
            return True

    @classmethod
    def _ddmin_lista(cls, lista_inicial: List[Any], predicado_falla: Callable[[List[Any]], bool]) -> Tuple[List[Any], int]:
        n = 2
        actual = list(lista_inicial)
        iteraciones = 0

        while len(actual) >= 2:
            iteraciones += 1
            tam_chunk = math.ceil(len(actual) / n)
            particiones = [actual[i : i + tam_chunk] for i in range(0, len(actual), tam_chunk)]
            reduccion_encontrada = False

            # 1. Probar cada partición individualmente
            for parte in particiones:
                if len(parte) < len(actual) and predicado_falla(parte):
                    actual = parte
                    n = 2
                    reduccion_encontrada = True
                    break

            if reduccion_encontrada:
                continue

            # 2. Probar el complemento de cada partición (quitar un trozo)
            for parte in particiones:
                complemento = [x for x in actual if x not in parte]
                if complemento and len(complemento) < len(actual) and predicado_falla(complemento):
                    actual = complemento
                    n = max(n - 1, 2)
                    reduccion_encontrada = True
                    break

            if reduccion_encontrada:
                continue

            # Si no hay reducción a este nivel, duplicamos granularidad
            if n < len(actual):
                n = min(len(actual), n * 2)
            else:
                break

        return actual, iteraciones

    @classmethod
    def _ddmin_cadena(cls, cadena_inicial: str, predicado_falla: Callable[[str], bool]) -> Tuple[str, int]:
        lista_chars = list(cadena_inicial)
        lista_reducida, iters = cls._ddmin_lista(
            lista_chars,
            lambda sub: predicado_falla("".join(sub))
        )
        return "".join(lista_reducida), iters


# =====================================================================
# VERIFICADOR FORMAL DE INVARIANTES MATEMÁTICAS
# =====================================================================

class VerificadorInvariantes:
    """Valida leyes matemáticas que toda función algorítmica legítima debe obedecer."""

    @staticmethod
    def verificar_idempotencia_si_aplica(fn: Callable, entrada: Any) -> Tuple[bool, str]:
        """Si f(x) devuelve el mismo tipo que x, comprueba si f(f(x)) == f(x)."""
        try:
            primera = fn(copy.deepcopy(entrada))
            if type(primera) is type(entrada):
                segunda = fn(copy.deepcopy(primera))
                if segunda != primera:
                    return False, f"Violación de idempotencia: f(x) != f(f(x)). f(x)={primera}, f(f(x))={segunda}"
        except Exception as e:
            return False, f"Fallo en prueba de idempotencia: {e}"
        return True, "OK"

    @staticmethod
    def verificar_conservacion_de_elementos(salida: Any, entrada: Any) -> Tuple[bool, str]:
        """Comprueba que no se inventaron elementos que no existían en la entrada original."""
        if isinstance(entrada, list) and isinstance(salida, list):
            if entrada and isinstance(entrada[0], dict) and salida and isinstance(salida[0], dict):
                ids_entrada = {r["id"] for r in entrada if "id" in r}
                ids_salida = {r["id"] for r in salida if "id" in r}
                if not ids_salida.issubset(ids_entrada):
                    inventados = ids_salida - ids_entrada
                    return False, f"Violación de conservación: La función inventó IDs inexistentes: {inventados}"
            elif entrada and not isinstance(entrada[0], dict) and salida and not isinstance(salida[0], dict):
                try:
                    set_in = set(entrada)
                    set_out = set(salida)
                    if not set_out.issubset(set_in):
                        return False, "Violación de conservación: La salida contiene valores que no estaban en la entrada."
                except TypeError:
                    pass
        return True, "OK"


# =====================================================================
# MOTOR FISCAL Y DE JUICIO DE CURIOSIDAD 3.0
# =====================================================================

class Curiosidad:
    """Fiscal epistemológico y árbitro de validación empírica de Mundo Mental."""

    def __init__(self, raiz: str | Path, buzon_alarmas: Any = None):
        self.raiz = Path(raiz)
        self.buzon = buzon_alarmas
        self.laboratorio_resultados: List[ResultadoExperimento] = []
        self.preguntas_activas: List[Pregunta] = []
        # Persisten en `<raiz>/contraejemplos.json`: cada `evolucionar` es un proceso nuevo y, sin disco, lo que rompió
        # a un candidato se olvidaba en la ejecución siguiente (los ataques certeros del crítico, también).
        self.contraejemplos_historicos: Dict[str, List[Tuple[Any, ...]]] = self._leer_contraejemplos()
        self.reportes_shrinking: List[ReporteFallaReducida] = []

    ARCHIVO_CONTRAEJEMPLOS = "contraejemplos.json"

    def _leer_contraejemplos(self) -> Dict[str, List[Tuple[Any, ...]]]:
        import ast as _ast
        import json as _json
        ruta = self.raiz / self.ARCHIVO_CONTRAEJEMPLOS
        try:
            crudo = _json.loads(ruta.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        salida: Dict[str, List[Tuple[Any, ...]]] = {}
        for nombre, lista in crudo.items() if isinstance(crudo, dict) else []:
            for texto in lista if isinstance(lista, list) else []:
                try:
                    valor = _ast.literal_eval(texto)  # solo literales: nunca se ejecuta nada del archivo
                except (ValueError, SyntaxError, MemoryError, RecursionError):
                    continue
                if isinstance(valor, tuple):
                    salida.setdefault(nombre, []).append(valor)
        return salida

    def _guardar_contraejemplos(self) -> None:
        import ast as _ast
        import json as _json
        datos = {}
        for nombre, lista in self.contraejemplos_historicos.items():
            textos = []
            for ce in lista:
                texto = repr(ce)
                try:
                    if len(texto) <= 2000 and _ast.literal_eval(texto) == ce:
                        textos.append(texto)
                except (ValueError, SyntaxError, MemoryError, RecursionError):
                    continue
            if textos:
                datos[nombre] = textos
        try:
            self.raiz.mkdir(parents=True, exist_ok=True)
            (self.raiz / self.ARCHIVO_CONTRAEJEMPLOS).write_text(_json.dumps(datos, ensure_ascii=False, indent=1),
                                                                 encoding="utf-8")
        except OSError:
            pass  # sin disco se sigue funcionando: solo se pierde la memoria entre ejecuciones

    def generar_bateria_adversaria(
        self,
        nombre_funcion: str,
        entradas_semilla: List[Tuple[Any, ...]],
        volumen_fuzz: int = 150,
        codigo_fuente_oraculo: Optional[str] = None
    ) -> List[CasoPrueba]:
        """Genera un asedio de pruebas combinando inferencia AST, tipos sintetizados y fuzzing."""
        casos_totales: List[Tuple[Any, ...]] = list(entradas_semilla)

        # 1. Recuperar contraejemplos históricos que tumbaron a candidatos anteriores
        if nombre_funcion in self.contraejemplos_historicos:
            for ce in self.contraejemplos_historicos[nombre_funcion]:
                if ce not in casos_totales:
                    casos_totales.insert(0, ce)

        # 2. Análisis sintáctico para síntesis de tipos dirigida
        tipos_esperados: List[CategoriaTipo] = []
        if codigo_fuente_oraculo:
            meta = AnalizadorTiposAST.analizar_metadatos_funcion(codigo_fuente_oraculo, nombre_funcion)
            if meta.get("encontrada"):
                dict_tipos = meta["tipos_argumentos"]
                tipos_esperados = [dict_tipos[arg] for arg in meta["argumentos"]]

        # Un texto que se llama `fuente`/`codigo` es código Python: con cadenas al azar la función nunca pasaría del
        # `ast.parse` y cualquier candidato parecería equivalente (pasó en noviembre con `firma_de_luz`).
        de_codigo = [meta["argumentos"][i] in _NOMBRES_DE_CODIGO and t == CategoriaTipo.CADENA
                     for i, t in enumerate(tipos_esperados)] if tipos_esperados else []
        fuentes = _fuentes_python(codigo_fuente_oraculo) if any(de_codigo) else []
        # Si además recibe el nombre de una función, que sea una de las que hay en ese código (si no, solo se probaría
        # el caso "no encontrada").
        de_nombre = [any(de_codigo) and meta["argumentos"][i] in _NOMBRES_DE_FUNCION and t == CategoriaTipo.CADENA
                     for i, t in enumerate(tipos_esperados)] if tipos_esperados else []

        # 3. Fuzzing caótico guiado por tipos y mutación
        for _ in range(volumen_fuzz):
            if tipos_esperados and random.random() < 0.60:
                # Síntesis guiada por categorías descubiertas en AST
                fuente = random.choice(fuentes) if fuentes and random.random() < 0.8 else None
                caso_sintetizado = tuple(
                    fuente if de_codigo[i] and fuente is not None
                    else _nombre_de_funcion_en(fuente) if de_nombre[i] and fuente is not None and random.random() < 0.8
                    else GeneradorEstrategiasFuzzing.sintetizar_valor_por_tipo(t)
                    for i, t in enumerate(tipos_esperados)
                )
                casos_totales.append(caso_sintetizado)
            else:
                # Mutación caótica a partir de semillas
                base = random.choice(entradas_semilla) if entradas_semilla else ([],)
                caso_mutado = tuple(GeneradorEstrategiasFuzzing.mutar_objeto(copy.deepcopy(x)) for x in base)
                casos_totales.append(caso_mutado)

        # 4. Envolver en estructuras de CasoPrueba
        bateria: List[CasoPrueba] = []
        for c in casos_totales:
            rep = str(c)
            bateria.append(CasoPrueba(
                entrada=c,
                es_estres=len(rep) > 150 or len(c) > 10,
                descripcion="prueba_adversaria_fuzz"
            ))
        return bateria

    def fiscalizar_candidato(
        self,
        fn_candidato: Callable,
        fn_oraculo: Callable,
        nombre_funcion: str,
        bateria: List[CasoPrueba],
        tiempo_limite_caso_s: float = 1.0
    ) -> VeredictoCuriosidad:
        """Somete al candidato a evaluación destructiva contra el oráculo con Delta Debugging si falla."""
        evaluados = 0

        for caso in bateria:
            evaluados += 1
            args = caso.entrada

            # 1. Ejecución del oráculo de referencia
            try:
                args_oraculo = copy.deepcopy(args)
                salida_oraculo = fn_oraculo(*args_oraculo)
            except Exception:
                # Si el oráculo de referencia no acepta la entrada extrema generada por el fuzzer, se descarta el caso
                continue

            # 2. Ejecución de la función candidata
            try:
                args_candidato = copy.deepcopy(args)
                salida_candidato = fn_candidato(*args_candidato)
            except Exception as e_candidato:
                error_msg = f"{type(e_candidato).__name__}: {e_candidato}"
                
                # Activar Shrinking: reducir el contraejemplo al mínimo
                args_minimos, iters = ReductorContraejemplos.reducir_entrada_falla(
                    fn_candidato, fn_oraculo, args
                )
                self._anotar_contraejemplo(nombre_funcion, args_minimos)
                self.reportes_shrinking.append(ReporteFallaReducida(
                    entrada_original=args,
                    entrada_minima=args_minimos,
                    iteraciones_reduccion=iters,
                    error=error_msg,
                    salida_candidato=None,
                    salida_oraculo=salida_oraculo
                ))

                return VeredictoCuriosidad(
                    pasa=False,
                    casos_evaluados=evaluados,
                    contraejemplo=args_minimos,
                    salida_candidato=None,
                    salida_oraculo=salida_oraculo,
                    error=f"{error_msg} (Caso mínimo reducido tras {iters} pasos: {args_minimos})",
                    falla_por_regresion=True
                )

            # 3. Comprobación de equivalencia lógica
            if salida_candidato != salida_oraculo:
                # Activar Shrinking
                args_minimos, iters = ReductorContraejemplos.reducir_entrada_falla(
                    fn_candidato, fn_oraculo, args
                )
                self._anotar_contraejemplo(nombre_funcion, args_minimos)

                error_discrepancia = (
                    f"Discrepancia lógica:\n"
                    f"Entrada mínima reducida : {str(args_minimos)[:70]}\n"
                    f"Salida obtenida         : {repr(salida_candidato)[:50]}\n"
                    f"Salida esperada         : {repr(salida_oraculo)[:50]}"
                )
                self.reportes_shrinking.append(ReporteFallaReducida(
                    entrada_original=args,
                    entrada_minima=args_minimos,
                    iteraciones_reduccion=iters,
                    error=error_discrepancia,
                    salida_candidato=salida_candidato,
                    salida_oraculo=salida_oraculo
                ))

                return VeredictoCuriosidad(
                    pasa=False,
                    casos_evaluados=evaluados,
                    contraejemplo=args_minimos,
                    salida_candidato=salida_candidato,
                    salida_oraculo=salida_oraculo,
                    error=error_discrepancia,
                    falla_por_regresion=True
                )

            # 4. Verificación de invariantes de conservación
            invariante_ok, motivo_inv = VerificadorInvariantes.verificar_conservacion_de_elementos(
                salida=salida_candidato, entrada=args[0] if args else None
            )
            if not invariante_ok:
                self._anotar_contraejemplo(nombre_funcion, args)
                return VeredictoCuriosidad(
                    pasa=False,
                    casos_evaluados=evaluados,
                    contraejemplo=args,
                    salida_candidato=salida_candidato,
                    salida_oraculo=salida_oraculo,
                    error=motivo_inv,
                    falla_por_regresion=True
                )

        return VeredictoCuriosidad(pasa=True, casos_evaluados=evaluados)

    def _anotar_contraejemplo(self, nombre_funcion: str, contraejemplo: Tuple[Any, ...]) -> None:
        if nombre_funcion not in self.contraejemplos_historicos:
            self.contraejemplos_historicos[nombre_funcion] = []
        if len(self.contraejemplos_historicos[nombre_funcion]) < 30:
            if contraejemplo not in self.contraejemplos_historicos[nombre_funcion]:
                self.contraejemplos_historicos[nombre_funcion].append(contraejemplo)
                self._guardar_contraejemplos()

    def experimentar(
        self,
        pregunta: Pregunta,
        nombre_experimento: str,
        entrada: Dict[str, Any],
        funcion_experimento: Callable[[Dict[str, Any]], Any],
        supervisar: Optional[Callable[[Dict[str, Any]], bool]] = None
    ) -> ResultadoExperimento:
        """Ejecuta experimentos en memoria sobre copias profundas sin modificar entradas."""
        if supervisar and not supervisar(entrada):
            res = ResultadoExperimento(
                pregunta_id=pregunta.id,
                nombre=nombre_experimento,
                estado="detenido",
                salida=None,
                reproducible=False,
                entrada_copia=copy.deepcopy(entrada),
                error="Supervisión bloqueó la ejecución."
            )
            self.laboratorio_resultados.append(res)
            return res

        entrada_trabajo = copy.deepcopy(entrada)
        try:
            salida1 = funcion_experimento(entrada_trabajo)
            salida2 = funcion_experimento(copy.deepcopy(entrada))
            reproducible = (salida1 == salida2)

            res = ResultadoExperimento(
                pregunta_id=pregunta.id,
                nombre=nombre_experimento,
                estado="completado",
                salida=salida1,
                reproducible=reproducible,
                entrada_copia=entrada_trabajo,
                error=None
            )
        except Exception as err:
            res = ResultadoExperimento(
                pregunta_id=pregunta.id,
                nombre=nombre_experimento,
                estado="fallido",
                salida=None,
                reproducible=False,
                entrada_copia=entrada_trabajo,
                error=str(err)
            )

        self.laboratorio_resultados.append(res)
        return res

    def observar_conceptos(self, metricas_conceptos: Dict[str, Dict[str, float]]) -> List[Pregunta]:
        preguntas: List[Pregunta] = []
        for concepto, datos in metricas_conceptos.items():
            fiabilidad = datos.get("fiabilidad", 1.0)
            ejemplos = datos.get("ejemplos_unicos", 10)
            if fiabilidad < 0.65 or ejemplos <= 3:
                prio = round((1.0 - fiabilidad) * 0.7 + (1.0 / max(1, ejemplos)) * 0.3, 3)
                preguntas.append(Pregunta(
                    id=f"prg_{concepto}_{len(preguntas)+1}",
                    texto=f"Investigar límites de falla, invariantes y robustez en '{concepto}'",
                    prioridad=prio,
                    contexto={"concepto": concepto, "fiabilidad": fiabilidad, "ejemplos": ejemplos}
                ))
        preguntas.sort(key=lambda p: p.prioridad, reverse=True)
        self.preguntas_activas = preguntas
        return preguntas
# Alias de compatibilidad
GeneradorEntradasAdversarias = GeneradorEstrategiasFuzzing

"""Motor de análisis estático profundo, métricas de Halstead, complejidad cognitiva y detección de anti-patrones."""
from __future__ import annotations

import ast
import math
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, FrozenSet, Iterator, List, Optional, Set, Tuple


class SeveridadPeligro(Enum):
    INFO = "INFO"
    BAJA = "BAJA"
    MEDIA = "MEDIA"
    ALTA = "ALTA"
    CRITICA = "CRITICA"


@dataclass(frozen=True)
class MetricasHalstead:
    operadores_unicos_n1: int
    operandos_unicos_n2: int
    total_operadores_N1: int
    total_operandos_N2: int
    vocabulario_n: int
    longitud_N: int
    volumen_V: float
    dificultad_D: float
    esfuerzo_E: float
    tiempo_segundos_T: float
    bugs_estimados_B: float

    @classmethod
    def vacio(cls) -> MetricasHalstead:
        return cls(0, 0, 0, 0, 0, 0, 0.0, 0.0, 0.0, 0.0, 0.0)


@dataclass(frozen=True)
class AntiPatronDetectado:
    tipo: str
    descripcion: str
    linea: int
    columna: int
    severidad: SeveridadPeligro
    impacto_algoritmico: str
    sugerencia_refactor: str


@dataclass
class MetricasFuncion:
    nombre: str
    archivo: str
    linea_inicio: int
    linea_fin: int
    total_lineas: int
    argumentos: List[str]
    complejidad_ciclomatica: int
    complejidad_cognitiva: int
    metricas_halstead: MetricasHalstead
    anti_patrones: List[AntiPatronDetectado] = field(default_factory=list)
    llamadas_salientes_fan_out: Set[str] = field(default_factory=set)
    llamadas_entrantes_fan_in: int = 0
    riesgo_mutacion: float = 0.0
    # `nombre` es el nombre calificado (`Clase.metodo` o `funcion`); es la clave en reportes, grafo y triage.
    nombre_simple: str = ""
    clase: Optional[str] = None
    es_async: bool = False
    es_estatica: bool = False
    # Motivos por los que no es una función pura (vacío = pura). Ver `DetectorEfectos`.
    efectos: List[str] = field(default_factory=list)

    @property
    def es_metodo(self) -> bool:
        return self.clase is not None

    @property
    def es_pura(self) -> bool:
        return not self.efectos

    @property
    def operable(self) -> bool:
        """Dentro del alcance del ciclo evolutivo: pura y, si está en una clase, `@staticmethod`."""
        return self.es_pura and (self.clase is None or self.es_estatica)


FuncionDef = (ast.FunctionDef, ast.AsyncFunctionDef)


def recolectar_funciones(cuerpo: List[ast.stmt], prefijo: str = "") -> Iterator[Tuple[str, Optional[str], ast.AST]]:
    """Recorre funciones de nivel superior, `async def` y métodos (de clases anidadas también).

    Produce (nombre calificado, clase que la contiene o None, nodo). No desciende a funciones anidadas en funciones.
    """
    for nodo in cuerpo:
        if isinstance(nodo, FuncionDef):
            yield prefijo + nodo.name, (prefijo[:-1] or None), nodo
        elif isinstance(nodo, ast.ClassDef):
            yield from recolectar_funciones(nodo.body, f"{prefijo}{nodo.name}.")


@dataclass
class ReporteModuloAST:
    ruta_archivo: str
    total_lineas: int
    total_funciones: int
    funciones: Dict[str, MetricasFuncion] = field(default_factory=dict)
    grafo_llamadas_locales: Dict[str, Set[str]] = field(default_factory=dict)
    anti_patrones_globales: List[AntiPatronDetectado] = field(default_factory=list)
    complejidad_promedio: float = 0.0


# =====================================================================
# VISITADOR MATEMÁTICO DE HALSTEAD Y MCCABE
# =====================================================================

class VisitadorMetricasDetalladas(ast.NodeVisitor):
    """Extrae operadores, operandos y bifurcaciones ciclomáticas exactas."""

    OPERADORES_VALIDOS: FrozenSet[str] = frozenset({
        "Add", "Sub", "Mult", "MatMult", "Div", "Mod", "Pow", "LShift", "RShift",
        "BitOr", "BitXor", "BitAnd", "FloorDiv", "And", "Or", "Not", "Invert",
        "UAdd", "USub", "Eq", "NotEq", "Lt", "LtE", "Gt", "GtE", "Is", "IsNot",
        "In", "NotIn", "Assign", "AugAssign", "Return", "Yield", "YieldFrom",
        "If", "For", "While", "Try", "With", "Assert", "Raise", "Pass", "Break", "Continue"
    })

    def __init__(self) -> None:
        self.operadores: List[str] = []
        self.operandos: List[str] = []
        self.complejidad_ciclomatica: int = 1
        self.llamadas: Set[str] = set()

    def visit_BinOp(self, node: ast.BinOp) -> None:
        self.operadores.append(type(node.op).__name__)
        self.generic_visit(node)

    def visit_UnaryOp(self, node: ast.UnaryOp) -> None:
        self.operadores.append(type(node.op).__name__)
        self.generic_visit(node)

    def visit_BoolOp(self, node: ast.BoolOp) -> None:
        op_name = type(node.op).__name__
        for _ in range(len(node.values) - 1):
            self.operadores.append(op_name)
            self.complejidad_ciclomatica += 1
        self.generic_visit(node)

    def visit_Compare(self, node: ast.Compare) -> None:
        for op in node.ops:
            self.operadores.append(type(op).__name__)
            self.complejidad_ciclomatica += 1
        self.complejidad_ciclomatica -= 1  # Base de la comparación simple
        self.generic_visit(node)

    def visit_If(self, node: ast.If) -> None:
        self.operadores.append("If")
        self.complejidad_ciclomatica += 1
        self.generic_visit(node)

    def visit_IfExp(self, node: ast.IfExp) -> None:
        self.operadores.append("IfExp")
        self.complejidad_ciclomatica += 1
        self.generic_visit(node)

    def visit_For(self, node: ast.For) -> None:
        self.operadores.append("For")
        self.complejidad_ciclomatica += 1
        self.generic_visit(node)

    visit_AsyncFor = visit_For

    def visit_While(self, node: ast.While) -> None:
        self.operadores.append("While")
        self.complejidad_ciclomatica += 1
        self.generic_visit(node)

    def visit_Try(self, node: ast.Try) -> None:
        self.operadores.append("Try")
        for _ in node.handlers:
            self.complejidad_ciclomatica += 1
        self.generic_visit(node)

    def visit_Assert(self, node: ast.Assert) -> None:
        self.operadores.append("Assert")
        self.complejidad_ciclomatica += 1
        self.generic_visit(node)

    def visit_Name(self, node: ast.Name) -> None:
        self.operandos.append(node.id)
        self.generic_visit(node)

    def visit_Constant(self, node: ast.Constant) -> None:
        self.operandos.append(str(node.value))
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        self.operadores.append("Call")
        if isinstance(node.func, ast.Name):
            self.llamadas.add(node.func.id)
        elif isinstance(node.func, ast.Attribute):
            self.llamadas.add(node.func.attr)
        self.generic_visit(node)

    def calcular_metricas_halstead(self) -> MetricasHalstead:
        if not self.operadores and not self.operandos:
            return MetricasHalstead.vacio()

        n1 = len(set(self.operadores))
        n2 = len(set(self.operandos))
        N1 = len(self.operadores)
        N2 = len(self.operandos)

        vocabulario = n1 + n2
        longitud = N1 + N2

        if vocabulario <= 1:
            return MetricasHalstead(n1, n2, N1, N2, vocabulario, longitud, 0.0, 0.0, 0.0, 0.0, 0.0)

        volumen = longitud * math.log2(vocabulario)
        dificultad = (n1 / 2.0) * (N2 / float(n2)) if n2 > 0 else 0.0
        esfuerzo = dificultad * volumen
        tiempo = esfuerzo / 18.0
        bugs = (volumen ** (2.0 / 3.0)) / 3000.0 if volumen > 0 else 0.0

        return MetricasHalstead(
            operadores_unicos_n1=n1,
            operandos_unicos_n2=n2,
            total_operadores_N1=N1,
            total_operandos_N2=N2,
            vocabulario_n=vocabulario,
            longitud_N=longitud,
            volumen_V=round(volumen, 3),
            dificultad_D=round(dificultad, 3),
            esfuerzo_E=round(esfuerzo, 3),
            tiempo_segundos_T=round(tiempo, 4),
            bugs_estimados_B=round(bugs, 4)
        )


# =====================================================================
# CALCULADOR DE COMPLEJIDAD COGNITIVA (SONARQUBE SPECIFICATION)
# =====================================================================

class CalculadorComplejidadCognitiva:
    """Calcula la complejidad cognitiva penalizando el anidamiento estructural profundo."""

    @classmethod
    def evaluar(cls, nodo_funcion: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
        return cls._evaluar_recursivo(nodo_funcion.body, nivel_anidamiento=0)

    @classmethod
    def _evaluar_recursivo(cls, sentencias: List[ast.stmt], nivel_anidamiento: int) -> int:
        puntuacion = 0
        for s in sentencias:
            if isinstance(s, (ast.If, ast.IfExp)):
                puntuacion += 1 + nivel_anidamiento
                puntuacion += cls._evaluar_recursivo(s.body, nivel_anidamiento + 1)
                if hasattr(s, "orelse") and s.orelse:
                    if len(s.orelse) == 1 and isinstance(s.orelse[0], ast.If):
                        # elif no incrementa el nivel de anidamiento, solo suma 1
                        puntuacion += 1
                        puntuacion += cls._evaluar_recursivo(s.orelse[0].body, nivel_anidamiento + 1)
                    else:
                        puntuacion += 1
                        puntuacion += cls._evaluar_recursivo(s.orelse, nivel_anidamiento + 1)

            elif isinstance(s, (ast.For, ast.AsyncFor, ast.While)):
                puntuacion += 1 + nivel_anidamiento
                puntuacion += cls._evaluar_recursivo(s.body, nivel_anidamiento + 1)
                if hasattr(s, "orelse") and s.orelse:
                    puntuacion += 1
                    puntuacion += cls._evaluar_recursivo(s.orelse, nivel_anidamiento + 1)

            elif isinstance(s, (ast.With, ast.AsyncWith)):
                # `with` no suma ni anida, pero su cuerpo cuenta al mismo nivel.
                puntuacion += cls._evaluar_recursivo(s.body, nivel_anidamiento)

            elif isinstance(s, ast.Match):
                puntuacion += 1 + nivel_anidamiento
                for caso in s.cases:
                    puntuacion += cls._evaluar_recursivo(caso.body, nivel_anidamiento + 1)

            elif isinstance(s, ast.Try):
                for handler in s.handlers:
                    puntuacion += 1 + nivel_anidamiento
                    puntuacion += cls._evaluar_recursivo(handler.body, nivel_anidamiento + 1)
                puntuacion += cls._evaluar_recursivo(s.body, nivel_anidamiento)
                if s.orelse:
                    puntuacion += cls._evaluar_recursivo(s.orelse, nivel_anidamiento)
                if s.finalbody:
                    puntuacion += cls._evaluar_recursivo(s.finalbody, nivel_anidamiento)

            elif isinstance(s, (ast.Break, ast.Continue)):
                puntuacion += 1

            elif isinstance(s, ast.Expr) and isinstance(s.value, ast.Call):
                # Recursión directa incrementa complejidad cognitiva
                if isinstance(s.value.func, ast.Name) and hasattr(s, "name") and s.value.func.id == getattr(s, "name", None):
                    puntuacion += 2 + nivel_anidamiento

        return puntuacion


# =====================================================================
# DETECTOR FORMAL DE ANTI-PATRONES ALGORÍTMICOS
# =====================================================================

class DetectorAntiPatronesAlgoritmicos(ast.NodeVisitor):
    """Escanea el árbol sintáctico buscando ineficiencias conocidas y trampas de rendimiento."""

    def __init__(self) -> None:
        self.peligros: List[AntiPatronDetectado] = []
        self._profundidad_bucles: int = 0
        self._en_bucle: bool = False
        self._variables_listas: Set[str] = set()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        # 1. Detector de mutable por defecto en argumentos
        for default in node.args.defaults + [d for d in node.args.kw_defaults if d]:
            if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                self.peligros.append(AntiPatronDetectado(
                    tipo="MUTABLE_DEFAULT_ARG",
                    descripcion=f"Argumento con valor por defecto mutable ({type(default).__name__}).",
                    linea=node.lineno,
                    columna=node.col_offset,
                    severidad=SeveridadPeligro.MEDIA,
                    impacto_algoritmico="Estado compartido oculto entre llamadas sucesivas.",
                    sugerencia_refactor="Usa None como valor por defecto y asigna una nueva instancia dentro."
                ))

        # 2. Detección de código muerto posterior a Return incondicional
        retorno_encontrado = False
        for s in node.body:
            if retorno_encontrado:
                self.peligros.append(AntiPatronDetectado(
                    tipo="DEAD_CODE_POST_RETURN",
                    descripcion="Instrucciones inalcanzables detectadas después de una sentencia 'return'.",
                    linea=s.lineno,
                    columna=s.col_offset,
                    severidad=SeveridadPeligro.BAJA,
                    impacto_algoritmico="Código muerto que ensucia el AST y confunde al optimizador.",
                    sugerencia_refactor="Elimina las instrucciones huérfanas posteriores al retorno."
                ))
                break
            if isinstance(s, (ast.Return, ast.Raise)):
                retorno_encontrado = True

        self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_For(self, node: ast.For) -> None:
        self._profundidad_bucles += 1
        anterior_en_bucle = self._en_bucle
        self._en_bucle = True

        if self._profundidad_bucles >= 2:
            self.peligros.append(AntiPatronDetectado(
                tipo="NESTED_LOOP_QUADRATIC",
                descripcion=f"Bucle anidado detectado (profundidad={self._profundidad_bucles}).",
                linea=node.lineno,
                columna=node.col_offset,
                severidad=SeveridadPeligro.ALTA,
                impacto_algoritmico=f"Complejidad temporal O(N^{self._profundidad_bucles}) que destruye el rendimiento.",
                sugerencia_refactor="Reemplaza la iteración interna por una búsqueda en un set o dict auxiliar, conservando el orden y los duplicados del resultado."
            ))

        self.generic_visit(node)
        self._profundidad_bucles -= 1
        self._en_bucle = anterior_en_bucle

    visit_AsyncFor = visit_For

    def visit_While(self, node: ast.While) -> None:
        self._profundidad_bucles += 1
        anterior_en_bucle = self._en_bucle
        self._en_bucle = True

        if self._profundidad_bucles >= 2:
            self.peligros.append(AntiPatronDetectado(
                tipo="NESTED_LOOP_QUADRATIC",
                descripcion=f"Bucle anidado 'while' detectado (profundidad={self._profundidad_bucles}).",
                linea=node.lineno,
                columna=node.col_offset,
                severidad=SeveridadPeligro.ALTA,
                impacto_algoritmico=f"Complejidad temporal O(N^{self._profundidad_bucles}).",
                sugerencia_refactor="Revisa la condición de parada o desacopla la iteración externa."
            ))

        self.generic_visit(node)
        self._profundidad_bucles -= 1
        self._en_bucle = anterior_en_bucle

    def visit_Assign(self, node: ast.Assign) -> None:
        # Recordar variables que son listas por cómo se crean: `x = []`, `x = [...]`, `x = list(...)`.
        es_lista = isinstance(node.value, (ast.List, ast.ListComp)) or (
            isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name) and node.value.func.id == "list"
        )
        for objetivo in node.targets:
            if isinstance(objetivo, ast.Name):
                if es_lista:
                    self._variables_listas.add(objetivo.id)
                else:
                    self._variables_listas.discard(objetivo.id)
        self.generic_visit(node)

    def _parece_lista(self, nombre: str) -> bool:
        if nombre in self._variables_listas:
            return True
        bajo = nombre.lower()
        if any(h in bajo for h in ('set', 'conjunto', 'dict', 'mapa', 'vistos', 'seen', 'hash')):
            return False
        return any(s in bajo for s in ('list', 'coleccion', 'items', 'array', 'elementos', 'registros'))

    def visit_Compare(self, node: ast.Compare) -> None:
        # Detectar 'x in lista' dentro de un bucle (anti-patrón O(N^2))
        if self._en_bucle:
            for op, comparator in zip(node.ops, node.comparators):
                if isinstance(op, (ast.In, ast.NotIn)):
                    # Si el comparador es una lista literal o una variable identificada como colección secuencial
                    if isinstance(comparator, (ast.List, ast.Tuple)) or (isinstance(comparator, ast.Name) and self._parece_lista(comparator.id)):
                        self.peligros.append(AntiPatronDetectado(
                            tipo="LINEAR_SEARCH_IN_LOOP",
                            descripcion="Comprobación de membresía 'in' sobre lista/tupla dentro de un bucle.",
                            linea=node.lineno,
                            columna=node.col_offset,
                            severidad=SeveridadPeligro.CRITICA,
                            impacto_algoritmico="Escaneo lineal repetido O(N) por cada iteración -> O(N^2) total.",
                            sugerencia_refactor="Comprueba la membresía en un 'set' auxiliar (O(1)) y conserva la lista si el resultado depende del orden o de los duplicados."
                        ))

        self.generic_visit(node)

    def visit_AugAssign(self, node: ast.AugAssign) -> None:
        # Detectar concatenación cuadrática de strings en bucles: s += char
        if self._en_bucle and isinstance(node.op, ast.Add):
            if isinstance(node.target, ast.Name):
                self.peligros.append(AntiPatronDetectado(
                    tipo="QUADRATIC_STRING_CONCAT",
                    descripcion=f"Concatenación de cadenas acumulativa con '+=' sobre '{node.target.id}' en bucle.",
                    linea=node.lineno,
                    columna=node.col_offset,
                    severidad=SeveridadPeligro.MEDIA,
                    impacto_algoritmico="Reasignación continua de memoria inmutable O(N^2).",
                    sugerencia_refactor="Usa una lista de fragmentos y únelos al final con ''.join(lista), respetando exactamente cuándo el original añade cada separador."
                ))
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        # Detectar captura silenciosa o ciega: except: pass
        if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
            self.peligros.append(AntiPatronDetectado(
                tipo="BLIND_EXCEPTION_SUPPRESSION",
                descripcion="Supresión ciega de excepciones con bloque 'except: pass'.",
                linea=node.lineno,
                columna=node.col_offset,
                severidad=SeveridadPeligro.ALTA,
                impacto_algoritmico="Enmascara bugs, corrupción de memoria y fallos de lógica.",
                sugerencia_refactor="Captura tipos de excepción específicos y regístralos en el Guardián."
            ))
        self.generic_visit(node)


# =====================================================================
# DETECTOR DE EFECTOS (¿ES UNA FUNCIÓN PURA?)
# =====================================================================

class DetectorEfectos:
    """Heurística estática: lista los motivos por los que una función no es pura (o no se puede evaluar).

    Busca estado global, E/S, no determinismo, mutación de argumentos, generadores, `async` y uso de `self`.
    Es conservadora pero no infalible: no ve efectos ocultos dentro de las funciones a las que llama.
    """

    LLAMADAS_ES = {"print", "open", "input", "exec", "eval", "compile", "__import__", "setattr", "delattr", "breakpoint"}
    MODULOS_ES = {"os", "sys", "subprocess", "shutil", "socket", "requests", "urllib", "http", "sqlite3", "logging"}
    MODULOS_NO_DETERMINISTAS = {"random", "time", "datetime", "uuid", "secrets"}
    # `remove` no está: `lista.remove(x)` es una mutación (METODOS_MUTADORES), y el borrado de archivos llega por
    # `os.remove` (módulo de E/S) o `Path.unlink`. `replace` solo es E/S con un argumento (`Path.replace(destino)`):
    # `texto.replace(a, b)` lleva dos o tres y es puro (antes ambos marcaban ejercicios puros como no operables).
    METODOS_ES = {"write", "write_text", "write_bytes", "unlink", "mkdir", "rmdir", "rename", "replace",
                  "touch", "send", "sendall", "commit", "execute"}
    # Lecturas del sistema de archivos: el resultado depende del disco y del directorio actual, no solo de los
    # argumentos (`paquete_de` con `Path.is_file()`/`resolve()` pasaba por pura y el evaluador la vio divergir).
    METODOS_LECTURA = {"read_text", "read_bytes", "is_file", "is_dir", "exists", "iterdir", "glob", "rglob", "stat",
                       "lstat", "resolve", "absolute", "samefile", "readlink", "expanduser", "owner", "is_symlink",
                       "cwd", "home"}
    METODOS_MUTADORES = {"append","extend", "insert", "pop", "remove", "clear", "sort", "reverse", "update", "add",
                         "discard", "setdefault", "popitem"}
    # Funciones de módulo que modifican su primer argumento en el sitio.
    FUNCIONES_MUTADORAS = {"heappush", "heappop", "heapify", "heapreplace", "heappushpop", "insort", "insort_left", "insort_right"}
    MODULOS_MUTADORES = {"heapq", "bisect"}

    @classmethod
    def analizar(cls, nodo: ast.FunctionDef | ast.AsyncFunctionDef, es_metodo: bool = False, es_estatica: bool = False) -> List[str]:
        """Efectos del cuerpo de la función. Ser un método con `self` no es un efecto: eso lo deciden
        `MetricasFuncion.es_metodo`/`es_estatica` (ver `operable`)."""
        efectos: Set[str] = set()
        if isinstance(nodo, ast.AsyncFunctionDef):
            efectos.add("async (devuelve una corrutina)")
        argumentos = nodo.args.posonlyargs + nodo.args.args + nodo.args.kwonlyargs
        parametros = [a.arg for a in argumentos] + [a.arg for a in (nodo.args.vararg, nodo.args.kwarg) if a is not None]
        excluidos = {"self", "cls"} if es_metodo and not es_estatica else set()
        propios = set(parametros) - excluidos
        anotados_coleccion = {
            a.arg for a in argumentos
            if a.annotation is not None and cls._nombre_base(a.annotation) in {"list", "List", "dict", "Dict", "set", "Set", "bytearray"}
        }

        for sub in ast.walk(nodo):  # incluye funciones anidadas: sus efectos también cuentan
            if isinstance(sub, (ast.Global, ast.Nonlocal)):
                efectos.add("usa estado global (global/nonlocal)")
            elif isinstance(sub, (ast.Yield, ast.YieldFrom)):
                efectos.add("es un generador")
            elif isinstance(sub, ast.Call):
                func = sub.func
                primer = sub.args[0] if sub.args else None
                mutadora = (isinstance(func, ast.Name) and func.id in cls.FUNCIONES_MUTADORAS) or (
                    isinstance(func, ast.Attribute) and func.attr in cls.FUNCIONES_MUTADORAS
                    and cls._nombre_base(func.value) in cls.MODULOS_MUTADORES
                )
                if mutadora and isinstance(primer, ast.Name) and primer.id in propios:
                    efectos.add(f"modifica el argumento '{primer.id}'")
                elif isinstance(func, ast.Name) and func.id in cls.LLAMADAS_ES:
                    efectos.add(f"entrada/salida ({func.id})")
                elif isinstance(func, ast.Attribute):
                    base = cls._nombre_base(func.value)
                    if base in cls.MODULOS_ES:
                        efectos.add(f"entrada/salida ({base}.{func.attr})")
                    elif base in cls.MODULOS_NO_DETERMINISTAS:
                        efectos.add(f"no determinista ({base}.{func.attr})")
                    elif func.attr in cls.METODOS_ES and not (func.attr == "replace" and len(sub.args) + len(sub.keywords) >= 2):
                        efectos.add(f"entrada/salida (.{func.attr})")
                    elif func.attr in cls.METODOS_LECTURA:
                        efectos.add(f"lee el sistema de archivos (.{func.attr})")
                    elif func.attr in cls.METODOS_MUTADORES and isinstance(func.value, ast.Name) and func.value.id in propios:
                        efectos.add(f"modifica el argumento '{func.value.id}'")
            elif isinstance(sub, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Delete)):
                objetivos = sub.targets if isinstance(sub, (ast.Assign, ast.Delete)) else [sub.target]
                # `lista += [x]` sobre el propio parámetro muta la lista en el sitio (con un int solo reasigna).
                if (
                    isinstance(sub, ast.AugAssign) and isinstance(sub.target, ast.Name) and sub.target.id in propios
                    and (sub.target.id in anotados_coleccion or cls._es_coleccion(sub.value))
                ):
                    efectos.add(f"modifica el argumento '{sub.target.id}'")
                for objetivo in objetivos:
                    if isinstance(objetivo, (ast.Subscript, ast.Attribute)):
                        base = cls._nombre_base(objetivo.value)
                        if base in propios:
                            efectos.add(f"modifica el argumento '{base}'")
        return sorted(efectos)

    @staticmethod
    def _es_coleccion(valor: ast.AST) -> bool:
        if isinstance(valor, (ast.List, ast.ListComp, ast.Set, ast.SetComp, ast.Dict, ast.DictComp, ast.Tuple)):
            return True
        return isinstance(valor, ast.Call) and isinstance(valor.func, ast.Name) and valor.func.id in {"list", "set", "dict", "tuple", "sorted"}

    @staticmethod
    def _nombre_base(nodo: ast.AST) -> Optional[str]:
        while isinstance(nodo, (ast.Attribute, ast.Subscript, ast.Call)):
            nodo = nodo.func if isinstance(nodo, ast.Call) else nodo.value
        return nodo.id if isinstance(nodo, ast.Name) else None


# =====================================================================
# ANALIZADOR TOPOLÓGICO Y GRAFO DE LLAMADAS (CALL GRAPH)
# =====================================================================

class AnalizadorGrafoLlamadas:
    """Calcula dependencias internas y el factor Fan-In / Fan-Out de las funciones del proyecto."""

    @staticmethod
    def construir_grafo(modulos: Dict[str, ast.AST]) -> Dict[str, Dict[str, Any]]:
        """Grafo de llamadas con claves calificadas (`Clase.metodo`).

        Resolución heurística, sin tipos: `self.x()`/`cls.x()` apunta a `ClaseActual.x` si existe; `x()` a funciones
        de nivel superior llamadas `x`; `obj.x()` a todo método `x` del proyecto (sobreestima el fan-in si hay
        métodos homónimos). Las llamadas sin destino conocido (builtins, librerías) se conservan por nombre simple.
        """
        todas_las_funciones: Set[str] = set()
        clase_de: Dict[str, Optional[str]] = {}
        simple_de_nivel_superior: Dict[str, Set[str]] = defaultdict(set)
        simple_de_cualquiera: Dict[str, Set[str]] = defaultdict(set)
        crudas: Dict[str, List[Tuple[str, str]]] = defaultdict(list)

        for arbol in modulos.values():
            for calificado, clase, nodo in recolectar_funciones(arbol.body):  # type: ignore[attr-defined]
                todas_las_funciones.add(calificado)
                clase_de[calificado] = clase
                simple_de_cualquiera[nodo.name].add(calificado)  # type: ignore[attr-defined]
                if clase is None:
                    simple_de_nivel_superior[nodo.name].add(calificado)  # type: ignore[attr-defined]
                for sub in ast.walk(nodo):
                    if not isinstance(sub, ast.Call):
                        continue
                    if isinstance(sub.func, ast.Name):
                        crudas[calificado].append(("nombre", sub.func.id))
                    elif isinstance(sub.func, ast.Attribute):
                        es_self = isinstance(sub.func.value, ast.Name) and sub.func.value.id in ("self", "cls")
                        crudas[calificado].append(("self" if es_self else "atributo", sub.func.attr))

        grafo: Dict[str, Set[str]] = defaultdict(set)
        for origen, llamadas in crudas.items():
            for tipo, nombre in llamadas:
                destinos: Set[str] = set()
                if tipo == "nombre":
                    destinos = simple_de_nivel_superior.get(nombre, set())
                elif tipo == "self" and clase_de.get(origen) and f"{clase_de[origen]}.{nombre}" in todas_las_funciones:
                    destinos = {f"{clase_de[origen]}.{nombre}"}
                else:
                    destinos = simple_de_cualquiera.get(nombre, set())
                grafo[origen].update(destinos or {nombre})

        metricas_grafo: Dict[str, Dict[str, Any]] = {}
        for fn in todas_las_funciones:
            fan_out = grafo.get(fn, set())
            fan_in = sum(1 for origen, destinos in grafo.items() if fn in destinos and origen != fn)
            metricas_grafo[fn] = {
                "fan_in": fan_in,
                "fan_out": list(fan_out),
                "es_hoja": len(fan_out) == 0,
                "es_critica": fan_in >= 3
            }

        return metricas_grafo


# =====================================================================
# ESCÁNER COMPILADOR PRINCIPAL DE CÓDIGO FUENTE
# =====================================================================

class EscanerASTIndustrial:
    """Motor integral de auditoría estática, cálculo de riesgos y selección de objetivos para Corazón."""

    def __init__(self, raiz_proyecto: str | Path):
        self.raiz = Path(raiz_proyecto).resolve()
        self.reportes_modulos: Dict[str, ReporteModuloAST] = {}
        self.grafo_llamadas_global: Dict[str, Dict[str, Any]] = {}

    def escanear_archivo(self, ruta_archivo: Path) -> Optional[ReporteModuloAST]:
        ruta = Path(ruta_archivo).resolve()
        if not ruta.is_file() or ruta.suffix != ".py":
            return None

        contenido = ruta.read_text(encoding="utf-8-sig", errors="replace")
        try:
            arbol = ast.parse(contenido)
        except SyntaxError:
            return None

        lineas = contenido.splitlines()
        reporte = ReporteModuloAST(
            ruta_archivo=str(ruta.relative_to(self.raiz)),
            total_lineas=len(lineas),
            total_funciones=0
        )

        detector = DetectorAntiPatronesAlgoritmicos()
        detector.visit(arbol)
        reporte.anti_patrones_globales = list(detector.peligros)

        for calificado, clase, nodo in recolectar_funciones(arbol.body):
            reporte.total_funciones += 1
            reporte.funciones[calificado] = self._analizar_nodo_funcion(
                nodo, str(reporte.ruta_archivo), lineas, nombre=calificado, clase=clase  # type: ignore[arg-type]
            )

        if reporte.funciones:
            complejidades = [f.complejidad_ciclomatica for f in reporte.funciones.values()]
            reporte.complejidad_promedio = round(sum(complejidades) / len(complejidades), 2)

        self.reportes_modulos[reporte.ruta_archivo] = reporte
        return reporte

    # Carpetas que nunca se escanean: control de versiones, cachés, entornos virtuales, dependencias y builds.
    CARPETAS_IGNORADAS = frozenset({
        ".git", "__pycache__", ".mente", "modelos", ".venv", "venv", "env", ".env", "node_modules", "site-packages",
        "build", "dist", ".tox", ".nox", ".eggs", ".mypy_cache", ".pytest_cache", ".ruff_cache", "__pypackages__",
    })

    @classmethod
    def _ignorada(cls, relativa: Path) -> bool:
        """`relativa`: ruta respecto a la raíz del escaneo (las carpetas por encima de la raíz no cuentan)."""
        return any(parte in cls.CARPETAS_IGNORADAS or parte.endswith(".egg-info") for parte in relativa.parts)

    @staticmethod
    def es_archivo_de_tests(relativa: str | Path) -> bool:
        """¿Es código de tests? (`tests/` o `test/`, `test_*.py`, `*_test.py`, `conftest.py`).

        Los tests son la red que valida cada reforma: nunca son objetivo del ciclo evolutivo. Se escanean igual (para
        el grafo de llamadas y los informes), pero el triage no los propone.
        """
        partes = Path(relativa).parts
        if not partes:
            return False
        nombre = partes[-1]
        return (any(p in ("tests", "test") for p in partes[:-1]) or nombre.startswith("test_")
                or nombre.endswith("_test.py") or nombre == "conftest.py")

    def escanear_directorio(self, subdirectorio: str = "mundo_mental") -> Dict[str, ReporteModuloAST]:
        """Escanea `<raiz>/<subdirectorio>`; si no existe, toda la raíz (sin las carpetas de `CARPETAS_IGNORADAS`).

        Quien reforma código (el daemon) debe validar antes que el subdirectorio existe, para no ampliar el alcance
        sin querer.
        """
        dir_objetivo = self.raiz / subdirectorio
        if not dir_objetivo.is_dir():
            dir_objetivo = self.raiz

        archivos_ast: Dict[str, ast.AST] = {}
        for p in dir_objetivo.rglob("*.py"):
            if self._ignorada(p.relative_to(self.raiz)):
                continue
            rep = self.escanear_archivo(p)
            if rep:
                try:
                    archivos_ast[rep.ruta_archivo] = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
                except SyntaxError:
                    pass

        # Construir y cruzar grafo de dependencias
        self.grafo_llamadas_global = AnalizadorGrafoLlamadas.construir_grafo(archivos_ast)

        # Inyectar métricas de Fan-In y calcular riesgo final
        for reporte in self.reportes_modulos.values():
            for nombre_fn, fn_metricas in reporte.funciones.items():
                info_grafo = self.grafo_llamadas_global.get(nombre_fn, {})
                fan_in = info_grafo.get("fan_in", 0)
                fn_metricas.llamadas_entrantes_fan_in = fan_in
                fn_metricas.riesgo_mutacion = self._calcular_indice_riesgo(fn_metricas)

        return self.reportes_modulos

    def _analizar_nodo_funcion(
        self,
        nodo: ast.FunctionDef | ast.AsyncFunctionDef,
        ruta_archivo: str,
        lineas: List[str],
        nombre: Optional[str] = None,
        clase: Optional[str] = None,
    ) -> MetricasFuncion:
        visitador = VisitadorMetricasDetalladas()
        visitador.visit(nodo)

        metricas_halstead = visitador.calcular_metricas_halstead()
        complejidad_cognitiva = CalculadorComplejidadCognitiva.evaluar(nodo)

        # Detectar anti-patrones locales exclusivos de la función
        detector_local = DetectorAntiPatronesAlgoritmicos()
        detector_local.visit(nodo)

        inicio = nodo.lineno
        fin = nodo.end_lineno if nodo.end_lineno is not None else inicio
        argumentos = [arg.arg for arg in nodo.args.args]

        es_estatica = any(isinstance(d, ast.Name) and d.id == "staticmethod" for d in nodo.decorator_list)
        return MetricasFuncion(
            nombre=nombre or nodo.name,
            nombre_simple=nodo.name,
            clase=clase,
            es_async=isinstance(nodo, ast.AsyncFunctionDef),
            es_estatica=es_estatica,
            efectos=DetectorEfectos.analizar(nodo, clase is not None, es_estatica),
            archivo=ruta_archivo,
            linea_inicio=inicio,
            linea_fin=fin,
            total_lineas=(fin - inicio + 1),
            argumentos=argumentos,
            complejidad_ciclomatica=visitador.complejidad_ciclomatica,
            complejidad_cognitiva=complejidad_cognitiva,
            metricas_halstead=metricas_halstead,
            anti_patrones=list(detector_local.peligros),
            llamadas_salientes_fan_out=set(visitador.llamadas)
        )

    @staticmethod
    def _calcular_indice_riesgo(fn: MetricasFuncion) -> float:
        """Puntuación de riesgo: a mayor puntuación, mayor probabilidad de contener bugs o ser ineficiente."""
        base = (fn.complejidad_ciclomatica * 1.5) + (fn.complejidad_cognitiva * 2.0)
        penalizacion_patrones = sum(
            15.0 if p.severidad == SeveridadPeligro.CRITICA else
            8.0 if p.severidad == SeveridadPeligro.ALTA else
            3.0 for p in fn.anti_patrones
        )
        volumen_factor = min(20.0, fn.metricas_halstead.volumen_V / 100.0)
        # El Fan-In alto aumenta el riesgo de regresión global si se altera
        fan_in_factor = fn.llamadas_entrantes_fan_in * 2.5

        return round(base + penalizacion_patrones + volumen_factor + fan_in_factor, 2)
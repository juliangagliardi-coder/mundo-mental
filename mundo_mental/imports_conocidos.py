"""Completa los imports de la biblioteca estándar que un candidato usa sin importar.

Los modelos pequeños escriben `Counter(lista)` o `defaultdict(int)` y olvidan el import aunque el prompt les pida
importar dentro de la función. El candidato moría con `NameError` y, peor, quedaba recordado como rechazado aunque la
idea fuera correcta (visto con el 3B en `pares_que_suman_cero`, `ordenar_burbuja` y `contar_palabras`).

La reparación es determinista y conservadora: solo nombres de una tabla fija, solo si no están definidos en ninguna
parte del módulo ni de la función ni son builtins, y nunca si el módulo hace `import *`.
"""
from __future__ import annotations

import ast
import builtins
from typing import Dict, List, Set, Tuple

_DESDE: Dict[str, Tuple[str, ...]] = {
    "collections": ("Counter", "defaultdict", "deque", "OrderedDict", "namedtuple", "ChainMap"),
    "itertools": ("accumulate", "chain", "groupby", "combinations", "permutations", "product", "islice",
                  "zip_longest", "count", "repeat", "starmap", "takewhile", "dropwhile", "pairwise"),
    "functools": ("reduce", "lru_cache", "cache", "partial", "cmp_to_key"),
    "heapq": ("heappush", "heappop", "heapify", "nlargest", "nsmallest", "merge"),
    "bisect": ("bisect", "bisect_left", "bisect_right", "insort", "insort_left", "insort_right"),
    "operator": ("itemgetter", "attrgetter", "add", "mul"),
}
_MODULOS = ("collections", "itertools", "functools", "heapq", "bisect", "operator", "math", "re", "string",
            "statistics", "random")

# Nombre usado → sentencia de import. Los nombres de módulo se importan tal cual (`import math`).
IMPORTS_CONOCIDOS: Dict[str, str] = {m: f"import {m}" for m in _MODULOS}
for _modulo, _nombres in _DESDE.items():
    for _nombre in _nombres:
        IMPORTS_CONOCIDOS.setdefault(_nombre, f"from {_modulo} import {_nombre}")


def _ligados(arbol: ast.AST) -> Set[str]:
    """Todos los nombres que se definen en algún punto de `arbol` (asignación, parámetro, import, def, class...)."""
    nombres: Set[str] = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Name) and isinstance(nodo.ctx, (ast.Store, ast.Del)):
            nombres.add(nodo.id)
        elif isinstance(nodo, ast.arg):
            nombres.add(nodo.arg)
        elif isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            nombres.add(nodo.name)
        elif isinstance(nodo, (ast.Import, ast.ImportFrom)):
            for alias in nodo.names:
                nombres.add(alias.asname or alias.name.split(".")[0])
        elif isinstance(nodo, ast.ExceptHandler) and nodo.name:
            nombres.add(nodo.name)
        elif isinstance(nodo, (ast.Global, ast.Nonlocal)):
            nombres.update(nodo.names)
    return nombres


def completar_imports(codigo_funcion: str, fuente_modulo: str = "") -> Tuple[str, List[str]]:
    """(código con los imports que faltaban al principio del cuerpo, sentencias añadidas).

    `codigo_funcion` es UNA función (como la devuelve `CirujanoAST.aislar_y_normalizar_funcion`); el resultado sale
    de `ast.unparse`. Si no falta nada, o algo no se puede analizar, devuelve el código intacto.
    """
    try:
        arbol = ast.parse(codigo_funcion)
        modulo = ast.parse(fuente_modulo) if fuente_modulo else ast.Module(body=[], type_ignores=[])
    except (SyntaxError, ValueError, RecursionError):
        return codigo_funcion, []
    funciones = [n for n in arbol.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    if len(funciones) != 1:
        return codigo_funcion, []
    if any(isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names) for n in ast.walk(modulo)):
        return codigo_funcion, []  # con `import *` no se sabe qué nombres existen

    funcion = funciones[0]
    usados = {n.id for n in ast.walk(funcion) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    conocidos = _ligados(funcion) | _ligados(modulo) | set(dir(builtins))
    faltan = sorted(n for n in usados - conocidos if n in IMPORTS_CONOCIDOS)
    if not faltan:
        return codigo_funcion, []

    sentencias = sorted({IMPORTS_CONOCIDOS[n] for n in faltan})
    nuevos = [ast.parse(s).body[0] for s in sentencias]
    cuerpo = funcion.body
    tiene_docstring = (cuerpo and isinstance(cuerpo[0], ast.Expr) and isinstance(cuerpo[0].value, ast.Constant)
                       and isinstance(cuerpo[0].value.value, str))
    posicion = 1 if tiene_docstring else 0
    funcion.body = cuerpo[:posicion] + nuevos + cuerpo[posicion:]
    return ast.unparse(funcion), sentencias

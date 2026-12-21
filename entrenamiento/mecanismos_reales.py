"""Candidatas que usan las constantes y los auxiliares del módulo (propuestas por Codex el 17-dic, revisadas).

Se descartó «comprimir_reduccion»: cambiaba la entrada por su suma cuando era una lista de enteros, que es lo que
el juez sabe generar; explotaba sus entradas en vez de optimizar."""

from __future__ import annotations

import ast
import builtins
import re
import runpy
import symtable
from functools import lru_cache
from pathlib import Path


_modulo = lru_cache(maxsize=8)(runpy.run_path)


def _funcion(codigo, nombre):
    fn, = ast.parse(codigo).body
    return fn, symtable.symtable(codigo, nombre, "exec").lookup(nombre).get_namespace()


def _global(tabla, nombre):
    return nombre not in tabla.get_identifiers() or tabla.lookup(nombre).is_global()


def _builtin(tabla, espacio, *nombres):
    return all(_global(tabla, n) and espacio.get(n, getattr(builtins, n)) is getattr(builtins, n)
               for n in nombres)


def _texto(fn):
    return ast.unparse(ast.fix_missing_locations(fn))


_CLASE = r"([^\[\]\\^\-\n]+)"
_BLANCA = re.compile(r"\^\[" + _CLASE + r"\]\+\$")
_PREFIJO = re.compile(r"\(\^\[" + _CLASE + r"\]\*\)\(\?:\[\^\1\n\]\)")


def regex_por_lineas(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Usa métodos de str para dos formas de patrones anclados al salto LF."""
    fn, tabla = _funcion(codigo, nombre)
    cambiado = False

    class Cambiar(ast.NodeTransformer):
        def visit_FunctionDef(self, nodo):
            # Los nombres de una función anidada tienen otro ámbito.
            return nodo

        visit_AsyncFunctionDef = visit_Lambda = visit_ClassDef = visit_FunctionDef
        visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = visit_FunctionDef

        def visit_Call(self, nodo):
            nonlocal cambiado
            self.generic_visit(nodo)
            if (nodo.keywords or not isinstance(nodo.func, ast.Attribute)
                    or not isinstance(nodo.func.value, ast.Name)
                    or not _global(tabla, nodo.func.value.id)):
                return nodo
            metodo = nodo.func.attr
            borrar = (metodo == "sub" and len(nodo.args) == 2
                      and isinstance(nodo.args[0], ast.Constant) and nodo.args[0].value == "")
            if not (borrar or (metodo == "findall" and len(nodo.args) == 1)):
                return nodo
            entrada = nodo.args[-1]
            if not isinstance(entrada, ast.Name):
                return nodo
            espacio = _modulo(str(archivo))
            patron = espacio.get(nodo.func.value.id)
            if (type(patron) is not re.Pattern or patron.flags != re.MULTILINE | re.UNICODE
                    or not isinstance(patron.pattern, str) or not _builtin(tabla, espacio, "type", "str")):
                return nodo
            coincidencia = (_BLANCA if borrar else _PREFIJO).fullmatch(patron.pattern)
            if coincidencia is None:
                return nodo
            chars = repr(coincidencia[1])
            x = entrada.id
            linea = "_mm_linea"
            while linea in tabla.get_identifiers():
                linea += "_"
            # split('\n') conserva CR y los otros caracteres que el motor no trata como finales de línea.
            lineas = f"{x}.split('\\n')"
            if borrar:
                rapido = f"'\\n'.join({linea} if {linea}.strip({chars}) else '' for {linea} in {lineas})"
                simple = f"({x} if {x}.strip({chars}) else '')"
            else:
                resto = linea + "_resto"
                while resto in tabla.get_identifiers():
                    resto += "_"
                rapido = (f"[{linea}[:len({linea}) - len({resto})] for {linea} in {lineas} "
                          f"for {resto} in ({linea}.lstrip({chars}),) if {resto}]")
                simple = None
                if not _builtin(tabla, espacio, "len"):
                    return nodo
            if simple is not None:
                rapido = f"({simple} if '\\n' not in {x} else {rapido})"
            cambiado = True
            return ast.parse(f"({rapido} if type({x}) is str else {ast.unparse(nodo)})", mode="eval").body

    cambiar = Cambiar()
    fn.body = [cambiar.visit(nodo) for nodo in fn.body]
    return [("regex por lineas", _texto(fn))] if cambiado else []


def despacho_sin_excepcion(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Quita la captura de TypeError si issubclass recibe dos tipos garantizados."""
    fn, tabla = _funcion(codigo, nombre)
    for i, nodo in enumerate(fn.body):
        match nodo:
            case ast.Try(body=[ast.Assign(
                targets=[ast.Name(id=resultado)],
                value=ast.Call(func=ast.Name(id="issubclass"),
                               args=[ast.Name(id=clase), ast.Name(id="type")], keywords=[]))],
                handlers=[ast.ExceptHandler(type=ast.Name(id="TypeError"), name=None)],
                orelse=[], finalbody=[]):
                pass
            case _:
                continue
        # Entre type y la consulta solo caben el despacho y una salida anticipada.
        for j in range(i - 1, -1, -1):
            previo = fn.body[j]
            if isinstance(previo, ast.Assign) and ast.unparse(previo.targets[0]) == clase:
                llamada = previo.value
                break
        else:
            continue
        if not (isinstance(llamada, ast.Call) and isinstance(llamada.func, ast.Name) and llamada.func.id == "type"
                and len(llamada.args) == 1 and not llamada.keywords and isinstance(llamada.args[0], ast.Name)):
            continue
        intermedias = fn.body[j + 1:i]
        if not all(
            isinstance(p, ast.Assign) and len(p.targets) == 1
            and isinstance(p.targets[0], ast.Name) and p.targets[0].id != clase
            or isinstance(p, ast.If) and not p.orelse and len(p.body) == 1 and isinstance(p.body[0], ast.Return)
            for p in intermedias
        ) or any(isinstance(n, ast.NamedExpr) for p in intermedias for n in ast.walk(p)):
            continue
        espacio = _modulo(str(archivo))
        if not _builtin(tabla, espacio, "type", "issubclass", "TypeError"):
            continue
        # El manejador puede contener efectos propios. Solo se elimina la alternativa booleana.
        if [ast.unparse(n) for n in nodo.handlers[0].body] != [f"{resultado} = False"]:
            continue
        fn.body[i:i + 1] = nodo.body
        return [("issubclass con tipos exactos", _texto(fn))]
    return []


_MUESTRAS = {int: (0, 7, -3), float: (0.5, -2.0), complex: (1j,), str: ("", "ab"), bytes: (b"", b"x"),
             bool: (True,), type(None): (None,), tuple: ((), (1, 2)), frozenset: (frozenset(), frozenset({1})),
             range: (range(3),), type: (int,), list: ([1],), dict: ({"a": 1},), set: ({1},), bytearray: (bytearray(b"x"),)}


def despacho_identidad(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Evaluación parcial de una tabla de despacho: `h = TABLA.get(cls)` + `if h: return h(x)`, con TABLA del módulo.
    Para los tipos integrados cuyo manejador devuelve el MISMO objeto (inmutables en copy.copy), se pone antes
    `if cls in (int, str, ...): return x`: ni búsqueda en la tabla ni llamada. Se comprueba con muestras de cada tipo."""
    fn, tabla = _funcion(codigo, nombre)
    if not fn.args.args:
        return []
    x = fn.args.args[0].arg
    for i, nodo in enumerate(fn.body):
        match nodo:
            case ast.Assign(targets=[ast.Name(id=h)], value=ast.Call(
                    func=ast.Attribute(value=ast.Name(id=nombre_tabla), attr="get"), args=[ast.Name(id=cls)], keywords=[])):
                pass
            case _:
                continue
        siguiente = fn.body[i + 1] if i + 1 < len(fn.body) else None
        if (not _global(tabla, nombre_tabla) or not isinstance(siguiente, ast.If)
                or not isinstance(siguiente.test, ast.Name) or siguiente.test.id != h):
            continue
        despacho = _modulo(str(archivo)).get(nombre_tabla)
        if not isinstance(despacho, dict):
            continue
        identidad = []
        for t, manejador in despacho.items():
            muestras = _MUESTRAS.get(t)
            if not muestras or getattr(builtins, t.__name__, None) is not t or not callable(manejador):
                continue
            try:
                if all(manejador(m) is m for m in muestras):
                    identidad.append(t.__name__)
            except Exception:  # noqa: BLE001
                continue
        if not identidad:
            continue
        atajo = ast.parse(f"if {cls} in ({', '.join(sorted(identidad))},):\n    return {x}").body[0]
        fn.body.insert(i, atajo)
        return [("despacho por identidad", _texto(fn))]
    return []


def candidatas(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    return (regex_por_lineas(archivo, nombre, codigo)
            + despacho_sin_excepcion(archivo, nombre, codigo)
            + despacho_identidad(archivo, nombre, codigo))

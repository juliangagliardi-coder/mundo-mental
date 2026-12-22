"""Candidatas que usan las constantes y los auxiliares del módulo (propuestas por Codex el 17-dic, revisadas).

Se descartó «comprimir_reduccion»: cambiaba la entrada por su suma cuando era una lista de enteros, que es lo que
el juez sabe generar; explotaba sus entradas en vez de optimizar."""

from __future__ import annotations

import ast
import builtins
import copy
import inspect
import re
import runpy
import symtable
import textwrap
import types
from contextlib import contextmanager
from contextvars import ContextVar
from functools import lru_cache
from pathlib import Path


_modulo_cache = lru_cache(maxsize=8)(runpy.run_path)
_contexto = ContextVar("contexto_mecanismos_reales", default=None)


def _modulo(archivo):
    contexto = _contexto.get()
    if contexto is not None and contexto[0] == str(archivo):
        return contexto[1]
    return _modulo_cache(str(archivo))


@contextmanager
def contexto_modulo(archivo, espacio):
    """Usa el espacio de nombres que corresponde a la versión que se está optimizando."""
    token = _contexto.set((str(archivo), espacio))
    try:
        yield
    finally:
        _contexto.reset(token)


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


def _disponible_al_definir(archivo, nombre, simbolo):
    """Un auxiliar a continuación del def solo puede usar nombres ya ligados."""
    from mundo_mental.imports_conocidos import _ligados

    arbol = ast.parse(Path(archivo).read_text(encoding="utf-8"))
    for sentencia in arbol.body:
        if isinstance(sentencia, ast.FunctionDef) and sentencia.name == nombre:
            return False
        if isinstance(sentencia, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if simbolo == sentencia.name:
                return True
        elif isinstance(sentencia, (ast.Assign, ast.AnnAssign, ast.Import, ast.ImportFrom)):
            if simbolo in _ligados(sentencia):
                return True
    return False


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
                limpio = linea + "_limpio"
                while limpio in tabla.get_identifiers():
                    limpio += "_"
                unido = f"'\\n'.join({linea} if {linea}.strip({chars}) else '' for {linea} in {lineas})"
                # re.sub devuelve el objeto original cuando no encuentra una
                # coincidencia. Conserva también esa identidad para str exacto.
                rapido = f"({limpio} if ({limpio} := {unido}) != {x} else {x})"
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


def despacho_identidad(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Inlinea un manejador de identidad demostrado por su cuerpo, tras consultar la tabla."""
    fn, tabla = _funcion(codigo, nombre)
    if not fn.args.args:
        return []
    x = fn.args.args[0].arg
    for i, nodo in enumerate(fn.body):
        match nodo:
            case ast.Assign(targets=[ast.Name(id=h)], value=ast.Call(
                    func=ast.Attribute(value=ast.Name(id=nombre_tabla), attr="get"), args=[ast.Name()], keywords=[])):
                pass
            case _:
                continue
        siguiente = fn.body[i + 1] if i + 1 < len(fn.body) else None
        if (not _global(tabla, nombre_tabla) or not isinstance(siguiente, ast.If)
                or not isinstance(siguiente.test, ast.Name) or siguiente.test.id != h
                or siguiente.orelse or len(siguiente.body) != 1
                or ast.unparse(siguiente.body[0]) != f"return {h}({x})"):
            continue
        espacio = _modulo(str(archivo))
        despacho = espacio.get(nombre_tabla)
        if type(despacho) is not dict:
            continue
        for identidad in espacio:
            manejador = espacio[identidad]
            if not _global(tabla, identidad) or not inspect.isfunction(manejador) or not any(
                    valor is manejador for valor in despacho.values()):
                continue
            try:
                real = ast.parse(textwrap.dedent(inspect.getsource(manejador))).body[0]
            except (OSError, TypeError, SyntaxError):
                continue
            if (not isinstance(real, ast.FunctionDef) or real.decorator_list or len(real.args.args) != 1
                    or real.args.posonlyargs or real.args.kwonlyargs or real.args.vararg or real.args.kwarg
                    or len(_cuerpo(real)) != 1
                    or ast.unparse(_cuerpo(real)[0]) != f"return {real.args.args[0].arg}"):
                continue
            if not _disponible_al_definir(archivo, nombre, identidad):
                continue
            alias = f"_mm_{nombre}_identidad"
            if alias in espacio or alias in tabla.get_identifiers():
                continue
            atajo = ast.parse(f"if {h} is {alias}:\n    return {x}").body[0]
            nuevo = copy.deepcopy(fn)
            nuevo.body.insert(i + 1, atajo)
            auxiliar = f"\n\n{alias} = {identidad}"
            salida = [("despacho por identidad", _texto(nuevo) + auxiliar)]
            # Mantiene la consulta y la prueba de verdad originales, pero
            # integra la asignación del manejador en el mismo salto.
            siguiente.test = ast.NamedExpr(target=ast.Name(id=h, ctx=ast.Store()), value=nodo.value)
            siguiente.body = ast.parse(f"return {x} if {h} is {alias} else {h}({x})").body
            fn.body.pop(i)
            salida.append(("despacho por identidad integrado", _texto(fn) + auxiliar))
            return salida
    return []


def ligar_consulta(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Reutiliza el método get de una tabla, conservando mutaciones y reasignaciones."""
    fn, tabla = _funcion(codigo, nombre)
    auxiliares = {}

    class Cambiar(ast.NodeTransformer):
        def visit_FunctionDef(self, nodo):
            return nodo

        visit_AsyncFunctionDef = visit_ClassDef = visit_Lambda = visit_FunctionDef
        visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = visit_FunctionDef

        def visit_Call(self, nodo):
            self.generic_visit(nodo)
            match nodo:
                case ast.Call(func=ast.Attribute(value=ast.Name(id=tabla_global), attr="get"),
                              args=args, keywords=[]):
                    if not _global(tabla, tabla_global):
                        return nodo
                case _:
                    return nodo
            espacio = _modulo(str(archivo))
            if (type(espacio.get(tabla_global)) is not dict or not _builtin(tabla, espacio, "dict", "type", "object")
                    or not _disponible_al_definir(archivo, nombre, tabla_global)):
                return nodo
            alias = f"_mm_{nombre}_{tabla_global}"
            consulta = alias + "_get"
            if any(a in espacio or a in tabla.get_identifiers() for a in (alias, consulta)):
                return nodo
            auxiliares[alias] = (
                f"{alias} = {tabla_global} if type({tabla_global}) is dict else object()\n"
                f"{consulta} = {alias}.get if type({alias}) is dict else None")
            return ast.IfExp(test=ast.Compare(left=ast.Name(id=tabla_global, ctx=ast.Load()), ops=[ast.Is()],
                                             comparators=[ast.Name(id=alias, ctx=ast.Load())]),
                             body=ast.Call(func=ast.Name(id=consulta, ctx=ast.Load()), args=copy.deepcopy(args), keywords=[]),
                             orelse=nodo)

    cambiar = Cambiar()
    fn.body = [cambiar.visit(n) for n in fn.body]
    if not auxiliares:
        return []
    return [("consulta de tabla ligada", _texto(fn) + "\n\n" + "\n".join(auxiliares.values()))]


def despacho_descriptor(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Especializa las llamadas polimórficas a descriptores C tras el despacho.

    El resultado real de get decide qué se ejecuta, incluso al modificar la
    tabla. Una llamada monomórfica permite al intérprete especializarla.
    """
    fn, tabla = _funcion(codigo, nombre)
    espacio = _modulo(str(archivo))
    salida = []
    for i, nodo in enumerate(fn.body[:-1]):
        match nodo, fn.body[i + 1]:
            case (ast.Assign(targets=[ast.Name(id=h)], value=ast.Call(
                    func=ast.Attribute(value=ast.Name(id=d), attr="get"), args=[ast.Name()], keywords=[])),
                  ast.If(test=ast.Name(id=prueba), body=[ast.Return(value=ast.Call(
                    func=ast.Name(id=llamada), args=[ast.Name(id=x)], keywords=[]))], orelse=[])) if h == prueba == llamada:
                pass
            case _:
                continue
        despacho = espacio.get(d)
        if not _global(tabla, d) or type(despacho) is not dict:
            continue
        atajos, constructores, auxiliares, auxiliares_constructores = [], [], [], []
        for descriptor in dict.fromkeys(v for v in despacho.values() if type(v) is types.MethodDescriptorType):
            clase = getattr(descriptor, "__objclass__", None)
            metodo = descriptor.__name__
            if (not isinstance(clase, type) or getattr(builtins, clase.__name__, None) is not clase
                    or not _builtin(tabla, espacio, clase.__name__)
                    or getattr(clase, metodo, None) is not descriptor):
                continue
            alias = f"_mm_{nombre}_{clase.__name__}_{metodo}"
            if alias in espacio or alias in tabla.get_identifiers():
                continue
            atajos.append(ast.parse(f"if {h} is {alias}:\n    return {alias}({x})").body[0])
            auxiliares.append(f"{alias} = {clase.__name__}.{metodo}")
            # dict.copy puede clonar una tabla con claves en colisión sin
            # compararlas; reconstruirla con {**x} sí puede llamar a __eq__.
            if clase is list and descriptor is list.copy and _builtin(tabla, espacio, "type"):
                constructores.append(ast.parse(f"if {h} is {alias} and type({x}) is {clase.__name__}:\n"
                                               f"    return [*{x}]").body[0])
                auxiliares_constructores.append(auxiliares[-1])
        if atajos:
            for etiqueta, guardas, ligaduras in (("despacho de descriptores", atajos, auxiliares),
                                                ("despacho de constructores", constructores, auxiliares_constructores)):
                if not guardas:
                    continue
                nuevo = copy.deepcopy(fn)
                nuevo.body[i + 1].body[:0] = guardas
                salida.append((etiqueta, _texto(nuevo) + "\n\n" + "\n".join(ligaduras)))
            break
    return salida


def _cuerpo(fn):
    """Cuerpo ejecutable, conservando la posición del docstring."""
    return fn.body[1:] if ast.get_docstring(fn) is not None else fn.body


def contar_secuencias(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Un recorrido que solo cuenta elementos puede usar len en contenedores exactos."""
    fn, tabla = _funcion(codigo, nombre)
    if not fn.args.args:
        return []
    x = fn.args.args[0].arg
    cuerpo = _cuerpo(fn)
    match cuerpo:
        case [ast.Assign(targets=[ast.Name(id=contador)], value=ast.Constant(value=0)),
              ast.For(target=ast.Tuple(elts=[ast.Name(id=indice), ast.Name(id=elemento)]),
                      iter=ast.Call(func=ast.Name(id="enumerate"),
                                    args=[ast.Name(id=iterable), ast.Constant(value=1)], keywords=[]),
                      body=[ast.Pass()], orelse=[]),
              ast.Return(value=ast.Name(id=resultado))] if contador == indice == resultado and iterable == x:
            if len({contador, elemento, x}) != 3 or type(cuerpo[0].value.value) is not int:
                return []
            requeridos = ("enumerate",)
        case [ast.Assign(targets=[ast.Name(id=contador)], value=ast.Call(func=ast.Name(id=cuenta), args=[], keywords=[])),
              ast.Expr(value=ast.Call(func=ast.Name(id=consume),
                                     args=[ast.Call(func=ast.Name(id="zip"),
                                                    args=[ast.Name(id=iterable), ast.Name(id=c)], keywords=[])],
                                     keywords=[ast.keyword(arg="maxlen", value=ast.Constant(value=0))])),
              ast.Return(value=ast.Call(func=ast.Name(id="next"), args=[ast.Name(id=r)], keywords=[]))] \
                if contador == c == r and iterable == x:
            import collections
            import itertools
            espacio = _modulo(str(archivo))
            if (not _global(tabla, cuenta) or not _global(tabla, consume)
                    or espacio.get(cuenta) is not itertools.count or espacio.get(consume) is not collections.deque):
                return []
            requeridos = ("zip", "next")
        case _:
            return []
    # Estos contenedores no ejecutan código del usuario al recorrer sus elementos.
    # range puede tener más de sys.maxsize elementos, y el iterador debe consumirse.
    tipos = ("list", "tuple", "str", "bytes", "bytearray", "dict", "set", "frozenset")
    if not _builtin(tabla, _modulo(str(archivo)), "type", "len", *tipos, *requeridos):
        return []
    clase = "_mm_tipo"
    while clase in tabla.get_identifiers():
        clase += "_"
    guardas = [tipos, tipos[:3]]
    salida = []
    for seleccion in guardas:
        guarda = " or ".join(f"{clase} is {t}" for t in seleccion)
        nuevo = copy.deepcopy(fn)
        posicion = len(fn.body) - len(cuerpo)
        nuevo.body[posicion:posicion] = ast.parse(
            f"{clase} = type({x})\nif {guarda}:\n    return len({x})").body
        salida.append(("longitud de contenedor exacto", _texto(nuevo)))
    return salida


def interseccion_booleana(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Evita materializar una intersección cuando solo se pregunta si está vacía."""
    fn, tabla = _funcion(codigo, nombre)
    salida = []

    class Cambiar(ast.NodeTransformer):
        def __init__(self, usar_regex):
            self.usar_regex = usar_regex
            self.cambiado = False
            self.auxiliares = {}

        def visit_FunctionDef(self, nodo):
            return nodo

        visit_AsyncFunctionDef = visit_ClassDef = visit_Lambda = visit_FunctionDef

        def visit_If(self, nodo):
            self.generic_visit(nodo)
            prueba = nodo.test
            negada = isinstance(prueba, ast.UnaryOp) and isinstance(prueba.op, ast.Not)
            llamada = prueba.operand if negada else prueba
            match llamada:
                case ast.Call(func=ast.Attribute(value=ast.Name(id=conjunto), attr="intersection"),
                              args=[ast.Name(id=x)], keywords=[]):
                    espacio = _modulo(str(archivo))
                    valores = espacio.get(conjunto)
                    if (not _global(tabla, conjunto) or type(valores) is not frozenset
                            or not all(type(v) is str for v in valores)
                            or not _builtin(tabla, espacio, "type", "str", "frozenset", "all", "object", "__import__")
                            or not _disponible_al_definir(archivo, nombre, conjunto)):
                        return nodo
                case _:
                    return nodo
            # Para iteradores, subclases o elementos con __hash__ observable se conserva
            # el recorrido original completo, incluso si el primer elemento ya coincide.
            alias = f"_mm_{nombre}_{conjunto}"
            buscar = alias + "_buscar"
            if any(a in espacio or a in tabla.get_identifiers() for a in (alias, buscar)):
                return nodo
            literal = tuple(sorted(valores))
            self.auxiliares[alias] = (
                f"{alias} = ({conjunto} if type({conjunto}) is frozenset and "
                f"all(type(v) is str for v in {conjunto}) and {conjunto} == frozenset({literal!r}) else object())")
            condicion = f"type({x}) is str and {conjunto} is {alias}"
            if self.usar_regex:
                if not valores or any(len(v) != 1 for v in valores):
                    return nodo
                patron = "[" + re.escape("".join(sorted(valores))) + "]"
                self.auxiliares[alias] += f"\n{buscar} = __import__('re').compile({patron!r}).search"
                rapido = f"{buscar}({x}) is {'None' if negada else 'not None'}"
            else:
                rapido = f"{conjunto}.isdisjoint({x})"
                if not negada:
                    rapido = "not " + rapido
            nodo.test = ast.parse(f"({rapido} if {condicion} else {ast.unparse(prueba)})", mode="eval").body
            self.cambiado = True
            return nodo

    for usar_regex in (False, True):
        nuevo = copy.deepcopy(fn)
        cambiar = Cambiar(usar_regex)
        nuevo.body = [cambiar.visit(n) for n in nuevo.body]
        if cambiar.cambiado:
            codigo = _texto(nuevo)
            if cambiar.auxiliares:
                codigo += "\n\n" + "\n".join(cambiar.auxiliares.values())
            salida.append(("intersección por regex" if usar_regex else "intersección booleana", codigo))
    return salida


def _caracteres_ascii(patron):
    from entrenamiento.comportamiento import _clase_negada

    if type(patron) is re.Pattern and type(patron.pattern) is str and patron.flags == re.ASCII:
        caracteres = _clase_negada(patron)
        if caracteres is not None:
            return caracteres.decode("ascii")
    return None


def regex_clase(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Una búsqueda de un carácter prohibido equivale a recortar los permitidos."""
    fn, tabla = _funcion(codigo, nombre)
    salida = []
    for metodo in ("strip", "alnum", "translate", "tabla bytes", "alnum y regex", "borrado bytes", "fullmatch"):
        cambiado = False
        auxiliares = {}

        class Cambiar(ast.NodeTransformer):
            def visit_FunctionDef(self, nodo):
                return nodo

            visit_AsyncFunctionDef = visit_Lambda = visit_ClassDef = visit_FunctionDef
            visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = visit_FunctionDef

            def visit_Compare(self, nodo):
                nonlocal cambiado
                match nodo:
                    case ast.Compare(left=ast.Call(func=ast.Name(id=buscar), args=[ast.Name(id=x)], keywords=[]),
                                     ops=[ast.Is() | ast.IsNot()], comparators=[ast.Constant(value=None)]):
                        if not _global(tabla, buscar):
                            return nodo
                    case _:
                        return self.generic_visit(nodo)
                espacio = _modulo(str(archivo))
                if not _builtin(tabla, espacio, "str"):
                    return nodo
                busqueda = espacio.get(buscar)
                patron = getattr(busqueda, "__self__", None)
                caracteres = _caracteres_ascii(patron)
                if caracteres is None or type(busqueda) is not type(patron.search) or busqueda != patron.search:
                    return nodo
                rapido = f"not str.strip({x}, {caracteres!r})"
                if metodo in ("alnum", "alnum y regex"):
                    import string
                    if not set(string.ascii_letters + string.digits) <= set(caracteres):
                        return nodo
                    alternativa = (f"{buscar}({x}) is None" if metodo == "alnum y regex" else
                                   f"not str.encode({x}).translate(None, {caracteres.encode()!r})")
                    rapido = f"str.isascii({x}) and (str.isalnum({x}) or {alternativa})"
                elif metodo == "translate":
                    alias = f"_mm_{nombre}_{buscar}_borrar"
                    if alias in espacio or alias in tabla.get_identifiers():
                        return nodo
                    auxiliares[alias] = f"{alias} = str.maketrans('', '', {caracteres!r})"
                    rapido = f"not str.translate({x}, {alias})"
                elif metodo == "tabla bytes":
                    # La traducción sin eliminación usa una tabla de bytes;
                    # la búsqueda posterior se realiza también en C.
                    tabla_bytes = bytes(0 if chr(i) in caracteres else 1 for i in range(256))
                    prohibido = repr(b"\x01")
                    rapido = f"str.isascii({x}) and {prohibido} not in str.encode({x}).translate({tabla_bytes!r})"
                elif metodo == "borrado bytes":
                    rapido = f"str.isascii({x}) and not str.encode({x}).translate(None, {caracteres.encode()!r})"
                elif metodo == "fullmatch":
                    if not caracteres or not _builtin(tabla, espacio, "__import__"):
                        return nodo
                    alias = f"_mm_{nombre}_{buscar}_fullmatch"
                    if alias in espacio or alias in tabla.get_identifiers():
                        return nodo
                    patron_positivo = "[" + re.escape(caracteres) + "]*"
                    auxiliares[alias] = f"{alias} = __import__('re').compile({patron_positivo!r}).fullmatch"
                    rapido = f"{alias}({x}) is not None"
                # Los descriptores de str ignoran redefiniciones de los métodos en subclases,
                # igual que el motor de regex. No aceptan objetos que la regex tampoco admite.
                if isinstance(nodo.ops[0], ast.IsNot):
                    rapido = f"not ({rapido})"
                cambiado = True
                return ast.parse(rapido, mode="eval").body

        nuevo = copy.deepcopy(fn)
        nuevo.body = [Cambiar().visit(n) for n in nuevo.body]
        if cambiado:
            codigo = _texto(nuevo)
            if auxiliares:
                codigo += "\n\n" + "\n".join(auxiliares.values())
            salida.append((f"clase ASCII por {metodo}", codigo))
    return salida


def traducir_clase_ascii(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Especializa un filtro ASCII por traducción para evitar codificar el texto."""
    fn, tabla = _funcion(codigo, nombre)
    constantes = {}
    for sentencia in fn.body:
        match sentencia:
            case ast.Assign(targets=[ast.Name(id=variable)], value=ast.Constant(value=bytes() as valor)):
                if sum(isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)) and n.id == variable
                       for n in ast.walk(fn)) == 1:
                    constantes[variable] = (sentencia.lineno, valor)
            case _:
                continue
    salida = []
    for metodo in ("alnum", "translate", "fullmatch", "search", "tabla bytes"):
        auxiliares = {}
        cambiado = False

        class Cambiar(ast.NodeTransformer):
            def visit_FunctionDef(self, nodo):
                return nodo

            visit_AsyncFunctionDef = visit_ClassDef = visit_Lambda = visit_FunctionDef
            visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = visit_FunctionDef

            def visit_BoolOp(self, nodo):
                nonlocal cambiado
                match nodo:
                    case ast.BoolOp(op=ast.And(), values=[
                        ast.Call(func=ast.Attribute(value=ast.Name(id=x), attr="isascii"), args=[], keywords=[]),
                        ast.UnaryOp(op=ast.Not(), operand=ast.Call(
                            func=ast.Attribute(value=ast.Call(
                                func=ast.Attribute(value=ast.Name(id=y), attr="encode"), args=[], keywords=[]),
                                attr="translate"), args=[ast.Constant(value=None)], keywords=[
                                    ast.keyword(arg="delete", value=borrar)]))]) if x == y:
                        pass
                    case _:
                        return self.generic_visit(nodo)
                if isinstance(borrar, ast.Name) and borrar.id in constantes:
                    linea, valor = constantes[borrar.id]
                    if linea >= nodo.lineno:
                        return nodo
                elif isinstance(borrar, ast.Constant) and type(borrar.value) is bytes:
                    valor = borrar.value
                else:
                    return nodo
                if not valor.isascii():
                    return nodo
                espacio = _modulo(str(archivo))
                if not _builtin(tabla, espacio, "type", "str"):
                    return nodo
                if metodo == "alnum":
                    import string
                    if not set(string.ascii_letters + string.digits) <= set(valor.decode("ascii")):
                        return nodo
                    rapido = (f"{x}.isascii() and ({x}.isalnum() or "
                              f"not {x}.encode().translate(None, delete={valor!r}))")
                elif metodo == "translate":
                    alias = f"_mm_{nombre}_borrar_{len(auxiliares)}"
                    if alias in espacio or alias in tabla.get_identifiers():
                        return nodo
                    auxiliares[alias] = f"{alias} = str.maketrans('', '', {valor.decode('ascii')!r})"
                    rapido = f"not str.translate({x}, {alias})"
                elif metodo in ("fullmatch", "search"):
                    if not valor or not _builtin(tabla, espacio, "__import__"):
                        return nodo
                    alias = f"_mm_{nombre}_{metodo}_{len(auxiliares)}"
                    if alias in espacio or alias in tabla.get_identifiers():
                        return nodo
                    clase = re.escape(valor.decode('ascii'))
                    patron = f"[{clase}]*" if metodo == "fullmatch" else f"[^{clase}]"
                    auxiliares[alias] = f"{alias} = __import__('re').compile({patron!r}).{metodo}"
                    rapido = f"{alias}({x}) is {'not None' if metodo == 'fullmatch' else 'None'}"
                else:
                    tabla_bytes = bytes(0 if i in valor else 1 for i in range(256))
                    prohibido = repr(b"\x01")
                    rapido = f"{x}.isascii() and {prohibido} not in {x}.encode().translate({tabla_bytes!r})"
                cambiado = True
                return ast.parse(f"({rapido} if type({x}) is str else {ast.unparse(nodo)})", mode="eval").body

        nuevo = copy.deepcopy(fn)
        nuevo.body = [Cambiar().visit(n) for n in nuevo.body]
        if cambiado:
            codigo = _texto(nuevo)
            if auxiliares:
                codigo += "\n\n" + "\n".join(auxiliares.values())
            salida.append((f"traducción ASCII por {metodo}", codigo))
    return salida


_ESPACIO_OPCIONAL = re.compile(r"\\s\*\(\?:([^\\.^$*+?{}\[\]|()])\\s\*\)\?\$")


def regex_por_defecto(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Especializa un match por defecto de espacios y un literal opcional.

    Guarda la identidad del argumento original al definir la función, de modo
    que sustituir el valor por defecto o pasar otro callable conserve el camino original.
    """
    fn, tabla = _funcion(codigo, nombre)
    cuerpo = _cuerpo(fn)
    if fn.decorator_list or not fn.args.defaults or len(cuerpo) != 1:
        return []
    match cuerpo[0]:
        case ast.Return(value=ast.Compare(left=ast.Call(func=ast.Name(id=pat), args=[ast.Name(id=x)], keywords=[]),
                                          ops=[ast.IsNot()], comparators=[ast.Constant(value=None)])):
            pass
        case _:
            return []
    args = fn.args.posonlyargs + fn.args.args
    con_defecto = [a.arg for a in args[-len(fn.args.defaults):]]
    if pat not in con_defecto:
        return []
    espacio = _modulo(str(archivo))
    if not _builtin(tabla, espacio, "str"):
        return []
    original = espacio.get(nombre)
    if not inspect.isfunction(original) or not original.__defaults__:
        return []
    indice = con_defecto.index(pat)
    match_original = original.__defaults__[indice]
    patron = getattr(match_original, "__self__", None)
    if (type(patron) is not re.Pattern or type(patron.pattern) is not str or patron.flags != re.UNICODE
            or type(match_original) is not type(patron.match) or match_original != patron.match):
        return []
    literal = _ESPACIO_OPCIONAL.fullmatch(patron.pattern)
    if literal is None or literal[1].isspace():
        return []
    alias = f"_mm_{nombre}_defecto"
    if alias in espacio or alias in tabla.get_identifiers():
        return []
    # La especialización solo vale para el objeto que efectivamente se usa como
    # default en este código (no para otra versión de la función del mismo nombre).
    default = fn.args.defaults[indice]
    match default:
        case ast.Attribute(attr="match", value=ast.Call(
                func=ast.Attribute(value=ast.Name(), attr="compile"),
                args=[ast.Constant(value=str() as patron_literal)], keywords=[])):
            # Algunos módulos eliminan el nombre re tras definir sus funciones.
            # El método por defecto ya evaluado acredita el motor y el patrón.
            if patron_literal != patron.pattern:
                return []
        case _:
            return []
    try:
        real = ast.parse(textwrap.dedent(inspect.getsource(original))).body[0]
        if ast.dump(real.args.defaults[indice]) != ast.dump(default):
            return []
    except (OSError, IndexError, TypeError, SyntaxError):
        return []
    guarda = ast.parse(f"if {pat} is {alias}:\n    return str.strip({x}) in {literal[1]!r}").body[0]
    fn.body.insert(len(fn.body) - 1, guarda)
    auxiliar = f"\n\n{alias} = {nombre}.__defaults__[{indice}]"
    salida = [("match por defecto de espacios", _texto(fn) + auxiliar)]
    recortar = f"_mm_{nombre}_strip"
    if recortar not in espacio and recortar not in tabla.get_identifiers():
        guarda.body = ast.parse(f"return {recortar}({x}) in {literal[1]!r}").body
        salida.append(("match por defecto con descriptor ligado", _texto(fn) + auxiliar + f"\n{recortar} = str.strip"))
    return salida


def recursion_identidad(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Inlinea el caso base de identidad en la recursión sobre contenedores."""
    fn, tabla = _funcion(codigo, nombre)
    if (not fn.args.args or fn.decorator_list or fn.args.posonlyargs or fn.args.kwonlyargs or fn.args.vararg or fn.args.kwarg
            or not _global(tabla, nombre)):
        return []
    parametros = [a.arg for a in fn.args.args]
    x = parametros[0]
    cuerpo = _cuerpo(fn)
    if not cuerpo:
        return []
    match cuerpo[0]:
        case ast.If(test=ast.Compare(left=ast.Call(func=ast.Name(id="type"), args=[ast.Name(id=argumento)], keywords=[]),
                                    ops=[ast.In()], comparators=[ast.Name(id=atomicos)]),
                    body=[ast.Return(value=ast.Name(id=resultado))]) if argumento == resultado == x:
            pass
        case _:
            return []
    espacio = _modulo(str(archivo))
    tipos = espacio.get(atomicos)
    if (not _global(tabla, atomicos) or type(tipos) is not frozenset
            or not all(type(t) is type for t in tipos)
            or not _builtin(tabla, espacio, "type", "list", "frozenset", "all", "object")
            or not _disponible_al_definir(archivo, nombre, atomicos)):
        return []
    alias = f"_mm_{nombre}_atomicos"
    if alias in espacio or alias in tabla.get_identifiers():
        return []
    auxiliar = (f"\n\n{alias} = {atomicos} if type({atomicos}) is frozenset "
                f"and all(type(t) is type for t in {atomicos}) else object()")
    clase = f"_mm_{nombre}_clase"
    nombres = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)} | set(tabla.get_identifiers())
    while clase in nombres:
        clase += "_"
    # Un argumento explícito o una variable adicional evaluada por la llamada
    # impediría suprimirla. Solo se propagan los parámetros intactos.
    resto = parametros[1:]
    if any(isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)) and n.id in resto
           for n in ast.walk(fn)):
        return []
    cambiado = False

    class CasoBase(ast.NodeTransformer):
        def __init__(self, ligados):
            self.ligados = ligados

        def visit_Lambda(self, nodo):
            return nodo

        visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = visit_Lambda

        def visit_Call(self, nodo):
            nonlocal cambiado
            if (isinstance(nodo.func, ast.Name) and nodo.func.id == nombre and not nodo.keywords
                    and len(nodo.args) == len(parametros) and all(isinstance(a, ast.Name) for a in nodo.args)
                    and nodo.args[0].id in self.ligados and [a.id for a in nodo.args[1:]] == resto):
                v = nodo.args[0].id
                cambiado = True
                # Un metatipo puede ejecutar __hash__ o __eq__ al consultar el
                # conjunto. En ese caso conserva la única consulta original.
                guarda = f"{atomicos} is {alias} and type(({clase} := type({v}))) is type and {clase} in {atomicos}"
                return ast.parse(f"({v} if {guarda} else {ast.unparse(nodo)})", mode="eval").body
            return self.generic_visit(nodo)

    class Cambiar(ast.NodeTransformer):
        def visit_FunctionDef(self, nodo):
            return nodo

        visit_AsyncFunctionDef = visit_ClassDef = visit_Lambda = visit_FunctionDef

        def _caso_base(self, nodo):
            ligados = {n.id for g in nodo.generators for n in ast.walk(g.target) if isinstance(n, ast.Name)}
            if ligados & {"type", atomicos, alias, nombre, *resto}:
                return None
            return CasoBase(ligados)

        def visit_GeneratorExp(self, nodo):
            caso_base = self._caso_base(nodo)
            if caso_base is not None:
                nodo.elt = caso_base.visit(nodo.elt)
            return nodo

        visit_ListComp = visit_SetComp = visit_GeneratorExp

        def visit_DictComp(self, nodo):
            caso_base = self._caso_base(nodo)
            if caso_base is not None:
                nodo.key = caso_base.visit(nodo.key)
                nodo.value = caso_base.visit(nodo.value)
            return nodo

    fn.body = [Cambiar().visit(n) for n in fn.body]
    salida = [("caso base recursivo en comprensión", _texto(fn) + auxiliar)] if cambiado else []
    if not cambiado:
        return salida

    class ListaExacta(ast.NodeTransformer):
        def visit_FunctionDef(self, nodo):
            return nodo

        visit_AsyncFunctionDef = visit_ClassDef = visit_Lambda = visit_FunctionDef

        def visit_Return(self, nodo):
            match nodo.value:
                case ast.Call(func=ast.Call(func=ast.Name(id="type"), args=[ast.Name(id=arg)], keywords=[]),
                              args=[ast.GeneratorExp(generators=[ast.comprehension(iter=ast.Name(id=it))]) as gen],
                              keywords=[]) if arg == it:
                    comprension = ast.ListComp(elt=copy.deepcopy(gen.elt), generators=copy.deepcopy(gen.generators))
                    guarda = ast.parse(f"if type({arg}) is list:\n    return []").body[0]
                    guarda.body[0].value = comprension
                    return [guarda, nodo]
                case _:
                    return nodo

    nuevo = copy.deepcopy(fn)
    nuevo.body = ListaExacta().visit(ast.Module(body=nuevo.body, type_ignores=[])).body
    if ast.dump(nuevo) != ast.dump(fn):
        salida.append(("caso base y lista exacta", _texto(nuevo) + auxiliar))
    return salida


def juntar_fragmentos_texto(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Fusiona dos append de texto en una comprensión si el contexto es exacto."""
    fn, tabla = _funcion(codigo, nombre)
    cuerpo = _cuerpo(fn)
    if len(cuerpo) != 3 or not _builtin(tabla, _modulo(str(archivo)), "type", "str"):
        return []
    match cuerpo:
        case [ast.Assign(targets=[ast.Name(id=lista)], value=ast.List(elts=[])), bloque,
              ast.Return(value=ast.Call(func=ast.Attribute(value=ast.Constant(value=""), attr="join"),
                                        args=[ast.Name(id=resultado)], keywords=[]))] if lista == resultado:
            pass
        case _:
            return []
    # La rama alternativa puede ejecutar un predicado arbitrario. Se conserva.
    if isinstance(bloque, ast.If):
        match bloque.test:
            case ast.Compare(left=ast.Name(), ops=[ast.Is()], comparators=[ast.Constant(value=None)]) if len(bloque.body) == 1:
                bucle = bloque.body[0]
            case _:
                return []
    else:
        bucle = bloque
    match bucle:
        case ast.For(target=ast.Name(id=linea), iter=ast.Call(func=ast.Attribute(value=ast.Name(id=texto), attr="splitlines"),
                      args=[ast.Constant(value=True)], keywords=[]), body=[
                        ast.If(test=ast.UnaryOp(op=ast.Not(), operand=ast.Call(
                            func=ast.Attribute(value=ast.Name(id=leida), attr="isspace"), args=[], keywords=[])),
                            body=[ast.Expr(value=ast.Call(func=ast.Attribute(value=ast.Name(id=l1), attr="append"),
                                args=[ast.Name(id=prefijo)], keywords=[]))], orelse=[]),
                        ast.Expr(value=ast.Call(func=ast.Attribute(value=ast.Name(id=l2), attr="append"),
                            args=[ast.Name(id=fragmento)], keywords=[]))], orelse=[]) \
                if linea == leida == fragmento and lista == l1 == l2:
            pass
        case _:
            return []
    parametros = {a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs}
    if not {texto, prefijo} <= parametros or len({texto, prefijo, linea, lista}) != 4:
        return []
    # El prefijo no vacío garantiza que una concatenación de una línea no
    # introduzca un alias que el join original no hubiera devuelto.
    guarda = f"type({texto}) is str and type({prefijo}) is str and {prefijo}"
    rapido = (f"if {guarda}:\n"
              f"    return ''.join([{prefijo} + {linea} if not {linea}.isspace() else {linea} "
              f"for {linea} in {texto}.splitlines(True)])")
    atajo = ast.parse(rapido).body[0]
    nuevo = copy.deepcopy(fn)
    if isinstance(bloque, ast.If):
        bloque.body.insert(0, atajo)
    else:
        fn.body.insert(fn.body.index(bucle), atajo)
    salida = [("unir fragmentos de texto por comprensión", _texto(fn))]
    espacio = _modulo(str(archivo))
    alias = f"_mm_{nombre}_inicio_linea"
    if alias in espacio or alias in tabla.get_identifiers() or not _builtin(tabla, espacio, "__import__"):
        return salida
    # splitlines reconoce estos separadores, incluido CRLF como una unidad.
    # Solo se inserta el prefijo antes de líneas con contenido no blanco.
    saltos = r"\n\r\v\f\x1c-\x1e\x85\u2028\u2029"
    inicio = r"(?:\A|(?<=\n)|(?<=\r)(?!\n)|(?<=[\v\f\x1c-\x1e\x85\u2028\u2029]))"
    patron = inicio + rf"(?=[^\S{saltos}]*\S)"
    barra = repr("\\")
    escapada = repr("\\\\")
    rapido = ast.parse(f"if {guarda} and {texto} and not {texto}.isspace():\n"
                       f"    return {alias}({prefijo}.replace({barra}, {escapada}), {texto})").body[0]
    bloque = _cuerpo(nuevo)[1]
    if isinstance(bloque, ast.If):
        bloque.body.insert(0, rapido)
    else:
        nuevo.body.insert(nuevo.body.index(bloque), rapido)
    salida.append(("unir fragmentos por sustitución de inicios", _texto(nuevo) +
                   f"\n\n{alias} = __import__('re').compile({patron!r}).sub"))
    return salida


def unir_generador_texto(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Evita el generador interno y el predicado por defecto al unir líneas exactas."""
    fn, tabla = _funcion(codigo, nombre)
    cuerpo = _cuerpo(fn)
    if len(cuerpo) != 3 or not _builtin(tabla, _modulo(str(archivo)), "type", "str"):
        return []
    match cuerpo:
        case [ast.If(test=ast.Compare(left=ast.Name(id=pred), ops=[ast.Is()], comparators=[ast.Constant(value=None)]),
                     body=[ast.FunctionDef(name=p, args=argumentos) as predicado], orelse=[]),
              ast.FunctionDef(name=generador, args=args_gen) as interno,
              ast.Return(value=ast.Call(func=ast.Attribute(value=ast.Constant(value=""), attr="join"),
                  args=[ast.Call(func=ast.Name(id=llamada), args=[], keywords=[])], keywords=[]))] if p == pred and generador == llamada:
            pass
        case _:
            return []
    if (predicado.decorator_list or interno.decorator_list or predicado.returns or interno.returns
            or getattr(predicado, "type_params", ()) or getattr(interno, "type_params", ()) or len(argumentos.args) != 1
            or argumentos.defaults or argumentos.posonlyargs or argumentos.kwonlyargs or argumentos.vararg or argumentos.kwarg
            or argumentos.args[0].annotation
            or args_gen.args or args_gen.posonlyargs or args_gen.kwonlyargs or args_gen.vararg or args_gen.kwarg):
        return []
    argumento = argumentos.args[0].arg
    match _cuerpo(predicado):
        case [ast.Return(value=ast.Call(func=ast.Attribute(value=ast.Name(id=a), attr="strip"), args=[], keywords=[]))] if a == argumento:
            pass
        case [ast.Return(value=ast.UnaryOp(op=ast.Not(), operand=ast.Call(
              func=ast.Attribute(value=ast.Name(id=a), attr="isspace"), args=[], keywords=[])))] if a == argumento:
            pass
        case _:
            return []
    match _cuerpo(interno):
        case [ast.For(target=ast.Name(id=linea), iter=ast.Call(func=ast.Attribute(value=ast.Name(id=texto), attr="splitlines"),
                  args=[ast.Constant(value=True)], keywords=[]), body=[ast.Expr(value=ast.Yield(value=ast.IfExp(
                    test=ast.Call(func=ast.Name(id=prueba), args=[ast.Name(id=leida)], keywords=[]),
                    body=ast.BinOp(left=ast.Name(id=prefijo), op=ast.Add(), right=ast.Name(id=unida)),
                    orelse=ast.Name(id=original))))], orelse=[])] if prueba == pred and linea == leida == unida == original:
            pass
        case _:
            return []
    parametros = {a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs}
    if not {pred, texto, prefijo} <= parametros or len({pred, texto, prefijo, generador, linea}) != 5:
        return []
    # El predicado explícito puede lanzar StopIteration dentro del generador.
    # El camino original conserva esa semántica, junto con las subclases.
    guarda = ast.parse(f"if {pred} is None and type({texto}) is str and type({prefijo}) is str and {prefijo}:\n"
                       f"    return ''.join([{prefijo} + {linea} if not {linea}.isspace() else {linea} "
                       f"for {linea} in {texto}.splitlines(True)])").body[0]
    fn.body.insert(fn.body.index(cuerpo[0]), guarda)
    return [("unir generador interno con predicado por defecto", _texto(fn))]


def candidatas(archivo: Path, nombre: str, codigo: str) -> list[tuple[str, str]]:
    identidades = despacho_identidad(archivo, nombre, codigo)
    combinadas = []
    for etiqueta, candidata in identidades:
        funcion, *auxiliares = ast.parse(candidata).body
        for consulta, combinada in ligar_consulta(archivo, nombre, _texto(funcion)):
            combinadas.append((f"{etiqueta} y {consulta}", combinada + "\n\n" + ast.unparse(
                ast.Module(body=auxiliares, type_ignores=[]))))
    descriptores = despacho_descriptor(archivo, nombre, codigo)
    for etiqueta, candidata in descriptores:
        funcion, *auxiliares = ast.parse(candidata).body
        for consulta, combinada in ligar_consulta(archivo, nombre, _texto(funcion)):
            combinadas.append((f"{etiqueta} y {consulta}", combinada + "\n\n" + ast.unparse(
                ast.Module(body=auxiliares, type_ignores=[]))))
    return (regex_por_lineas(archivo, nombre, codigo)
            + despacho_sin_excepcion(archivo, nombre, codigo)
            + identidades
            + ligar_consulta(archivo, nombre, codigo)
            + combinadas
            + descriptores
            + contar_secuencias(archivo, nombre, codigo)
            + interseccion_booleana(archivo, nombre, codigo)
            + regex_clase(archivo, nombre, codigo)
            + traducir_clase_ascii(archivo, nombre, codigo)
            + regex_por_defecto(archivo, nombre, codigo)
            + recursion_identidad(archivo, nombre, codigo)
            + juntar_fragmentos_texto(archivo, nombre, codigo)
            + unir_generador_texto(archivo, nombre, codigo))

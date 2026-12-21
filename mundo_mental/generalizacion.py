"""Generalización: dos neuronas que hacen lo mismo con expresiones distintas se funden en una regla con huecos.

Antiunificación (generalización menos general, Plotkin 1970): se recorren a la vez los árboles de dos moléculas
(`moleculas.Molecula`); donde coinciden, se conserva el nodo; donde difieren dos EXPRESIONES, se pone un hueco `h<k>`
que en otra función casa con cualquier expresión (la misma pareja de diferencias, el mismo hueco). Las variables se
emparejan v<i> ↔ v<j> de forma biyectiva. El lado «después» se generaliza con las mismas parejas; si necesitara un
hueco que el «antes» no tiene, no se puede generalizar (no sabríamos qué poner).

Ejemplo: `for v0 in v1: v2[v0] = v1.count(v0)` y `for v0 in v1: v2[v0] = sum(1 for x in v1 if x == v0)` dan
`for v0 in v1: v2[v0] = h0` → … El hueco es la parte en la que las dos ideas no importaban.

Sin IA y sin garantías: como con cualquier molécula, el evaluador decide si el resultado vale.
"""
from __future__ import annotations

import ast
import builtins
import copy
import hashlib
import re
from typing import Dict, List, Optional, Sequence, Tuple

from mundo_mental.moleculas import rasgos_de_sitio

_RESERVADOS = set(dir(builtins))
_VAR = re.compile(r"^v\d+$")
_HUECO = re.compile(r"^h\d+$")
MAX_HUECOS = 3
MIN_NODOS = 12  # sin contar los huecos: un patrón casi todo huecos casaría con cualquier cosa


class _NoGeneraliza(Exception):
    pass


def _nodos_sin_huecos(sentencias: Sequence[ast.AST]) -> int:
    return sum(1 for s in sentencias for n in ast.walk(s) if not (isinstance(n, ast.Name) and _HUECO.match(n.id)))


class _Antiunificador:
    def __init__(self) -> None:
        self.vars: Dict[Tuple[str, str], str] = {}
        self.izq: Dict[str, str] = {}
        self.der: Dict[str, str] = {}
        self.huecos: Dict[Tuple[str, str], str] = {}
        self.permitir_huecos_nuevos = True

    def _hueco(self, x: ast.AST, y: ast.AST) -> ast.Name:
        if not (isinstance(x, ast.expr) and isinstance(y, ast.expr)):
            raise _NoGeneraliza
        if not isinstance(getattr(x, "ctx", ast.Load()), ast.Load) or not isinstance(getattr(y, "ctx", ast.Load()), ast.Load):
            raise _NoGeneraliza  # un destino de asignación no puede ser un hueco
        clave = (ast.dump(x), ast.dump(y))
        if clave not in self.huecos:
            if not self.permitir_huecos_nuevos:
                raise _NoGeneraliza
            self.huecos[clave] = f"h{len(self.huecos)}"
        return ast.Name(id=self.huecos[clave], ctx=ast.Load())

    def _variable(self, a: str, b: str) -> Optional[str]:
        if self.izq.get(a, b) != b or self.der.get(b, a) != a:
            return None  # rompería la biyección
        if (a, b) not in self.vars:
            self.vars[(a, b)] = f"v{len(self.vars)}"
            self.izq[a], self.der[b] = b, a
        return self.vars[(a, b)]

    def generalizar(self, x: ast.AST, y: ast.AST) -> ast.AST:
        try:
            return self._generalizar(x, y)
        except _NoGeneraliza:
            return self._hueco(x, y)

    def _generalizar(self, x: ast.AST, y: ast.AST) -> ast.AST:
        if type(x) is not type(y):
            raise _NoGeneraliza
        if isinstance(x, ast.Name):
            if x.id == y.id and not _VAR.match(x.id):
                return ast.Name(id=x.id, ctx=copy.deepcopy(x.ctx))
            if _VAR.match(x.id) and _VAR.match(y.id) and type(x.ctx) is type(y.ctx):
                nombre = self._variable(x.id, y.id)
                if nombre is not None:
                    return ast.Name(id=nombre, ctx=copy.deepcopy(x.ctx))
            raise _NoGeneraliza
        if isinstance(x, ast.arg):
            if _VAR.match(x.arg) and _VAR.match(y.arg):
                nombre = self._variable(x.arg, y.arg)
                if nombre is not None:
                    return ast.arg(arg=nombre)
            raise _NoGeneraliza
        nuevo = type(x)()
        for campo, vx in ast.iter_fields(x):
            vy = getattr(y, campo, None)
            if isinstance(vx, list):
                if not isinstance(vy, list) or len(vx) != len(vy):
                    raise _NoGeneraliza
                setattr(nuevo, campo, [self.generalizar(a, b) if isinstance(a, ast.AST) else self._igual(a, b)
                                       for a, b in zip(vx, vy)])
            elif isinstance(vx, ast.AST):
                if not isinstance(vy, ast.AST):
                    raise _NoGeneraliza
                setattr(nuevo, campo, self.generalizar(vx, vy) if isinstance(vx, ast.expr) else self._generalizar(vx, vy))
            else:
                setattr(nuevo, campo, self._igual(vx, vy))
        return nuevo

    @staticmethod
    def _igual(a, b):
        if a != b or type(a) is not type(b):
            raise _NoGeneraliza
        return a


def _canonico(antes: List[ast.stmt], despues: List[ast.stmt]) -> Tuple[str, str]:
    """Renumera variables y huecos por orden de aparición (antes y luego después): misma idea, mismo texto."""
    mapa: Dict[str, str] = {}

    class _R(ast.NodeTransformer):
        def _n(self, nombre: str) -> str:
            for patron, letra in ((_VAR, "v"), (_HUECO, "h")):
                if patron.match(nombre):
                    if nombre not in mapa:
                        mapa[nombre] = f"{letra}{sum(1 for v in mapa.values() if v[0] == letra)}"
                    return mapa[nombre]
            return nombre

        def visit_Name(self, n):
            n.id = self._n(n.id)
            return n

        def visit_arg(self, n):
            n.arg = self._n(n.arg)
            return n

    a = [_R().visit(copy.deepcopy(s)) for s in antes]
    d = [_R().visit(copy.deepcopy(s)) for s in despues]
    modulo = lambda cuerpo: ast.fix_missing_locations(ast.Module(body=cuerpo, type_ignores=[]))  # noqa: E731
    return ast.unparse(modulo(a)), ast.unparse(modulo(d))


def antiunificar(antes_a: str, despues_a: str, antes_b: str, despues_b: str) -> Optional["MoleculaGeneral"]:
    """La generalización de dos moléculas, o None si no comparten estructura suficiente."""
    try:
        aa, ab = ast.parse(antes_a).body, ast.parse(antes_b).body
        da, db = ast.parse(despues_a).body, ast.parse(despues_b).body
    except SyntaxError:
        return None
    if len(aa) != len(ab) or len(da) != len(db) or antes_a == antes_b:
        return None
    u = _Antiunificador()
    try:
        antes = [u._generalizar(x, y) for x, y in zip(aa, ab)]
        u.permitir_huecos_nuevos = False
        despues = [u._generalizar(x, y) for x, y in zip(da, db)]
    except _NoGeneraliza:
        return None
    if not 1 <= len(u.huecos) <= MAX_HUECOS or _nodos_sin_huecos(antes) < MIN_NODOS:
        return None
    try:
        return MoleculaGeneral(*_canonico(antes, despues))
    except SyntaxError:
        return None


class MoleculaGeneral:
    """Molécula con huecos: `h<k>` casa con cualquier expresión (la misma cada vez que aparece)."""

    def __init__(self, antes: str, despues: str, doc: str = "", condiciones=()):
        self.antes, self.despues, self.doc = antes, despues, doc
        # Rasgos que el sitio debe tener para aplicarla (aprendidos de sus contraejemplos, `seleccion_generales.py`).
        self.condiciones = frozenset(tuple(c) for c in condiciones)
        self._antes = ast.parse(antes).body
        self._despues = ast.parse(despues).body
        self.ident = "g" + hashlib.md5(f"{antes}\n->\n{despues}".encode("utf-8")).hexdigest()[:6]

    def _casar(self, p: ast.AST, r: ast.AST, vars_: Dict[str, str], inversa: Dict[str, str],
               huecos: Dict[str, ast.AST]) -> bool:
        if isinstance(p, ast.Name) and _HUECO.match(p.id):
            if not isinstance(r, ast.expr) or not isinstance(getattr(r, "ctx", ast.Load()), ast.Load):
                return False
            if p.id in huecos:
                return ast.dump(huecos[p.id]) == ast.dump(r)
            huecos[p.id] = r
            return True
        if type(p) is not type(r):
            return False
        if isinstance(p, (ast.Name, ast.arg)):
            pn, rn = (p.id, r.id) if isinstance(p, ast.Name) else (p.arg, r.arg)
            if isinstance(p, ast.Name) and type(p.ctx) is not type(r.ctx):
                return False
            if not _VAR.match(pn):
                return pn == rn
            if rn in _RESERVADOS:
                return False
            if vars_.setdefault(pn, rn) != rn or inversa.setdefault(rn, pn) != pn:
                return False
            return True
        for campo, vp in ast.iter_fields(p):
            vr = getattr(r, campo, None)
            if isinstance(vp, list):
                if not isinstance(vr, list) or len(vp) != len(vr):
                    return False
                for a, b in zip(vp, vr):
                    if isinstance(a, ast.AST):
                        if not (isinstance(b, ast.AST) and self._casar(a, b, vars_, inversa, huecos)):
                            return False
                    elif a != b or type(a) is not type(b):
                        return False
            elif isinstance(vp, ast.AST):
                if not (isinstance(vr, ast.AST) and self._casar(vp, vr, vars_, inversa, huecos)):
                    return False
            elif vp != vr or type(vp) is not type(vr):
                return False
        return True

    def rasgos(self, fn: ast.FunctionDef) -> Optional[set]:
        """Rasgos del primer sitio de `fn` donde casa el patrón (sin mirar condiciones), o None si no casa."""
        largo = len(self._antes)
        cuerpos = [lista for n in ast.walk(fn) for campo in ("body", "orelse")
                   for lista in [getattr(n, campo, None)] if isinstance(lista, list) and lista
                   and isinstance(lista[0], ast.stmt)]
        for cuerpo in cuerpos:
            for k in range(len(cuerpo) - largo + 1):
                vars_: Dict[str, str] = {}
                inversa: Dict[str, str] = {}
                huecos: Dict[str, ast.AST] = {}
                if all(self._casar(p, r, vars_, inversa, huecos) for p, r in zip(self._antes, cuerpo[k:k + largo])):
                    return self._rasgos(fn, cuerpo[k:k + largo], vars_, huecos)
        return None

    @staticmethod
    def _rasgos(fn, tramo, variables, huecos) -> set:
        rasgos = rasgos_de_sitio(fn, tramo, variables)
        rasgos.update((h, "expresion", type(expr).__name__) for h, expr in huecos.items())
        return rasgos

    def aplicar(self, fn: ast.FunctionDef) -> bool:
        """Sustituye el primer tramo de `fn` que casa (y cumple las condiciones). Devuelve si cambió algo."""
        largo = len(self._antes)
        usados = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)} | {a.arg for a in ast.walk(fn)
                                                                              if isinstance(a, ast.arg)}
        cuerpos = [lista for n in ast.walk(fn) for campo in ("body", "orelse")
                   for lista in [getattr(n, campo, None)] if isinstance(lista, list) and lista
                   and isinstance(lista[0], ast.stmt)]
        for cuerpo in cuerpos:
            for k in range(len(cuerpo) - largo + 1):
                vars_: Dict[str, str] = {}
                inversa: Dict[str, str] = {}
                huecos: Dict[str, ast.AST] = {}
                if not all(self._casar(p, r, vars_, inversa, huecos) for p, r in zip(self._antes, cuerpo[k:k + largo])):
                    continue
                if self.condiciones and not self.condiciones <= self._rasgos(fn, cuerpo[k:k + largo], vars_, huecos):
                    continue
                reales = dict(vars_)

                class _Poner(ast.NodeTransformer):
                    def visit_Name(self, n):
                        if _HUECO.match(n.id):
                            return copy.deepcopy(huecos[n.id])
                        if _VAR.match(n.id):
                            if n.id not in reales:
                                nuevo = f"_g_{n.id}"
                                while nuevo in usados:
                                    nuevo += "_"
                                reales[n.id] = nuevo
                            n.id = reales[n.id]
                        return n

                cuerpo[k:k + largo] = [_Poner().visit(copy.deepcopy(s)) for s in self._despues]
                ast.fix_missing_locations(fn)
                return True
        return False


def mutantes_con_hueco(antes: str, despues: str, maximo: int = 8) -> List["MoleculaGeneral"]:
    """Duplicación y divergencia (biología: un gen duplicado puede cambiar sin perder la función del original): copias
    de una molécula en las que UNA subexpresión del «antes» (constante, llamada, atributo, índice...) pasa a ser un
    hueco, en todas sus apariciones y también en el «después». Encajan donde la original no encajaba por ese detalle.
    Solo subexpresiones que también aparecen en el «después» (se trasladan tal cual al hueco)."""
    try:
        a, d = ast.parse(antes).body, ast.parse(despues).body
    except SyntaxError:
        return []
    candidatas: Dict[str, ast.expr] = {}
    for s in a:
        for n in ast.walk(s):
            if isinstance(n, (ast.Constant, ast.Call, ast.Attribute, ast.Subscript, ast.BinOp, ast.Compare)) \
                    and isinstance(getattr(n, "ctx", ast.Load()), ast.Load):
                candidatas.setdefault(ast.dump(n), n)
    salida = []
    for clave in list(candidatas)[:maximo * 3]:
        class _Hueco(ast.NodeTransformer):
            def visit(self, nodo):
                if isinstance(nodo, ast.expr) and ast.dump(nodo) == clave:
                    return ast.Name(id="h0", ctx=ast.Load())
                return super().visit(nodo)

        na = [_Hueco().visit(copy.deepcopy(s)) for s in a]
        nd = [_Hueco().visit(copy.deepcopy(s)) for s in d]
        if not any(isinstance(n, ast.Name) and n.id == "h0" for s in nd for n in ast.walk(s)):
            continue  # el «después» no usa esa parte: convertirla en hueco la haría desaparecer sin más
        if _nodos_sin_huecos(na) < MIN_NODOS:
            continue
        try:
            salida.append(MoleculaGeneral(*_canonico(na, nd)))
        except SyntaxError:
            continue
        if len(salida) >= maximo:
            break
    return salida


class ReglaExpresion:
    """Regla de una expresión a otra con huecos (`h0`...), descubierta por enumeración (`entrenamiento/identidades.py`).

    Casa con cualquier subexpresión de una función (no solo con sentencias enteras, como `MoleculaGeneral`): p. ej.
    `max([v for i, v in enumerate(h0) if v not in h0[:i]], default=None)` → `max(h0, default=None)`. Las variables
    ligadas dentro de la expresión (las del bucle de una comprensión) se emparejan como cualquier variable."""

    def __init__(self, antes: str, despues: str, doc: str = ""):
        self.antes, self.despues, self.doc = antes, despues, doc
        self._antes = ast.parse(antes, mode="eval").body
        self._despues = ast.parse(despues, mode="eval").body
        self.ident = "e" + hashlib.md5(f"{antes}\n->\n{despues}".encode("utf-8")).hexdigest()[:6]
        self._casador = MoleculaGeneral("pass", "pass")

    def aplicar(self, fn: ast.FunctionDef) -> bool:
        regla = self

        class _Sustituir(ast.NodeTransformer):
            hecho = False

            def generic_visit(self, nodo):
                if self.hecho:
                    return nodo
                if isinstance(nodo, ast.expr):
                    vars_, huecos = {}, {}
                    if regla._casador._casar(regla._antes, nodo, vars_, {}, huecos):
                        reales = dict(vars_)

                        class _Poner(ast.NodeTransformer):
                            def visit_Name(self, n):
                                if _HUECO.match(n.id):
                                    return copy.deepcopy(huecos[n.id])
                                if _VAR.match(n.id) and n.id in reales:
                                    n.id = reales[n.id]
                                return n

                        self.hecho = True
                        return _Poner().visit(copy.deepcopy(regla._despues))
                return super().generic_visit(nodo)

        sustituto = _Sustituir()
        sustituto.visit(fn)
        if sustituto.hecho:
            ast.fix_missing_locations(fn)
        return sustituto.hecho

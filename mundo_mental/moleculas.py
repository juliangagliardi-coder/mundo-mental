"""Moléculas: cambios mínimos antes → después, con los nombres normalizados, que encajan en otras funciones.

Una molécula sale de comparar una función con otra versión suya (una mejora adoptada o una idea rechazada): es el
tramo de sentencias que cambia, quitando el prefijo y el sufijo iguales. Los nombres de variables se sustituyen por
v0, v1... con un mismo mapa para los dos lados, así que la molécula no depende de cómo se llamaban.

Encaja en otra función si esta tiene un tramo de sentencias con la misma forma bajo un renombrado (que se deduce del
propio tramo, en orden de aparición). Aplicarla sustituye ese tramo por el lado «después» con los nombres reales.
Sin IA y sin garantías: quien decide si el resultado vale es el evaluador.
"""
from __future__ import annotations

import ast
import builtins
import copy
import hashlib
import re
from typing import Dict, List, Optional, Sequence, Tuple

_RESERVADOS = set(dir(builtins))
_NORMALIZADO = re.compile(r"^v\d+$")


class _Renombrar(ast.NodeTransformer):
    """Variables (no builtins ni atributos) → v<k> en orden de aparición, compartiendo `mapa`."""

    def __init__(self, mapa: Dict[str, str]):
        self.mapa = mapa

    def _n(self, nombre: str) -> str:
        if nombre in _RESERVADOS:
            return nombre
        if nombre not in self.mapa:
            self.mapa[nombre] = f"v{len(self.mapa)}"
        return self.mapa[nombre]

    def visit_Name(self, n):
        n.id = self._n(n.id)
        return n

    def visit_arg(self, n):
        n.arg = self._n(n.arg)
        return n


def _sin_docstring(cuerpo: List[ast.stmt]) -> List[ast.stmt]:
    if cuerpo and isinstance(cuerpo[0], ast.Expr) and isinstance(cuerpo[0].value, ast.Constant) \
            and isinstance(cuerpo[0].value.value, str):
        return cuerpo[1:]
    return cuerpo


def _cuerpos(nodo: ast.AST):
    for n in ast.walk(nodo):
        for campo in ("body", "orelse"):
            lista = getattr(n, campo, None)
            if isinstance(lista, list) and lista and isinstance(lista[0], ast.stmt):
                yield lista


def _constantes(nodos) -> List[ast.Constant]:
    return [n for s in nodos for n in ast.walk(s) if isinstance(n, ast.Constant)]


def _forma(s: ast.stmt, huecos: bool) -> str:
    """Forma de una sentencia ya renombrada; con `huecos`, sin el valor de las constantes (solo su tipo)."""
    if huecos:
        s = copy.deepcopy(s)
        for c in _constantes([s]):
            c.value = f"<{type(c.value).__name__}>"
    return ast.dump(s)


USOS = ("len", "in", "compara", "return", "en_return", "atributo", "indice", "itera", "otro")


def _uso(n: ast.Name, padres: Dict[ast.AST, ast.AST]) -> str:
    """Cómo se usa una lectura de variable: lo que decide si cambiar su tipo (lista → set...) es seguro."""
    p = padres.get(n)
    if isinstance(p, ast.Call) and isinstance(p.func, ast.Name) and p.func.id == "len" and n in p.args:
        return "len"
    if isinstance(p, ast.Compare):
        if n is not p.left and any(isinstance(o, (ast.In, ast.NotIn)) for o in p.ops):
            return "in"
        return "compara"
    if isinstance(p, ast.Return):
        return "return"
    if isinstance(p, ast.Attribute):
        return "atributo"
    if isinstance(p, ast.Subscript) and p.value is n:
        return "indice"
    if isinstance(p, (ast.For, ast.comprehension)) and p.iter is n:
        return "itera"
    while p is not None and not isinstance(p, ast.stmt):
        p = padres.get(p)
    return "en_return" if isinstance(p, ast.Return) else "otro"


def rasgos_de_sitio(fn: ast.FunctionDef, tramo: Sequence[ast.stmt], real: Dict[str, str]) -> set:
    """Rasgos del lugar donde encaja una molécula: para cada variable vK del patrón (con su nombre real), cómo se usa
    FUERA del tramo (`("v0", "uso:return", True)`), si es un parámetro y su anotación. Son el vocabulario de las
    condiciones que Curiosidad aprende de los contraejemplos (`entrenamiento/condiciones.py`)."""
    dentro = {id(n) for st in tramo for n in ast.walk(st)}
    padres: Dict[ast.AST, ast.AST] = {}
    for p in ast.walk(fn):
        for h in ast.iter_child_nodes(p):
            padres[h] = p
    argumentos = fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs
    parametros = {a.arg: a for a in argumentos}
    padre = padres.get(tramo[0]) if tramo else None
    en_bucle = False
    while padre is not None and not isinstance(padre, (ast.FunctionDef, ast.AsyncFunctionDef)):
        if isinstance(padre, (ast.For, ast.AsyncFor, ast.While)):
            en_bucle = True
            break
        padre = padres.get(padre)
    salida = {("tramo", "en_bucle", en_bucle)}
    for v, nombre in real.items():
        usos = {_uso(n, padres) for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == nombre
                and isinstance(n.ctx, ast.Load) and id(n) not in dentro}
        salida.update((v, f"uso:{k}", k in usos) for k in USOS)
        salida.add((v, "parametro", nombre in parametros))
        if nombre in parametros and parametros[nombre].annotation is not None:
            salida.add((v, "anotacion", ast.unparse(parametros[nombre].annotation)))
    return salida


class Molecula:
    """Un cambio antes → después con nombres normalizados (ver el docstring del módulo).

    Con `huecos`, las constantes del lado «antes» son huecos: encaja también con otros valores del mismo tipo, y en el
    lado «después» cada constante igual a una del «antes» se sustituye por el valor que tenía la función real."""

    def __init__(self, antes: str, despues: str, huecos: bool = False, condiciones: Sequence[Tuple] = ()):
        """`condiciones`: rasgos (ver `rasgos_de_sitio`) que debe tener el sitio para aplicarla; los aprende
        Curiosidad de los contraejemplos. No cambian la identidad de la molécula (es la misma idea, más prudente)."""
        self.antes, self.despues, self.huecos = antes, despues, huecos
        self.condiciones = frozenset(tuple(c) for c in condiciones)
        self._antes = ast.parse(antes).body
        self._despues = ast.parse(despues).body
        self._forma = [_forma(s, huecos) for s in self._antes]
        self.primera = self._forma[0]  # forma de la primera sentencia: para buscar dónde puede encajar sin probarla
        self.ident = hashlib.md5(f"{antes}\n->\n{despues}".encode("utf-8")).hexdigest()[:6] + ("h" if huecos else "")

    def con_huecos(self) -> Optional["Molecula"]:
        """La misma molécula con huecos, o None si no tiene constantes (sería igual)."""
        return Molecula(self.antes, self.despues, True) if _constantes(self._antes) else None

    @classmethod
    def de_par(cls, original: str, otra: str, minimo_nodos: int = 12) -> Optional["Molecula"]:
        """La molécula que lleva de `original` a `otra` (dos versiones de una misma función), o None si no hay un
        tramo que cambie, si el cambio mete imports o si el tramo es demasiado pequeño (casaría con cualquier cosa)."""
        try:
            fa, fb = ast.parse(original).body[0], ast.parse(otra).body[0]
        except (SyntaxError, IndexError):
            return None
        if not (isinstance(fa, ast.FunctionDef) and isinstance(fb, ast.FunctionDef)):
            return None
        a, b = _sin_docstring(fa.body), _sin_docstring(fb.body)
        i = 0
        while i < min(len(a), len(b)) and ast.dump(a[i]) == ast.dump(b[i]):
            i += 1
        j = 0
        while j < min(len(a), len(b)) - i and ast.dump(a[-1 - j]) == ast.dump(b[-1 - j]):
            j += 1
        tramo_a, tramo_b = a[i:len(a) - j], b[i:len(b) - j]
        if not tramo_a or not tramo_b or any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal))
                                             for s in tramo_b for n in ast.walk(s)):
            return None
        if sum(1 for s in tramo_a for _ in ast.walk(s)) < minimo_nodos:
            return None
        mapa: Dict[str, str] = {}
        antes = [_Renombrar(mapa).visit(copy.deepcopy(s)) for s in tramo_a]
        despues = [_Renombrar(mapa).visit(copy.deepcopy(s)) for s in tramo_b]
        try:
            return cls(ast.unparse(antes), ast.unparse(despues))
        except SyntaxError:
            return None

    def sitios(self, fn: ast.FunctionDef) -> List[set]:
        """Rasgos de cada sitio de `fn` donde encaja la forma (sin mirar las condiciones ni modificar `fn`)."""
        return [rasgos for _, _, _, _, rasgos in self._encajes(fn, filtrar=False)]

    def aplicar(self, fn: ast.FunctionDef) -> bool:
        """Sustituye el primer tramo de `fn` que encaja y cumple las condiciones. Devuelve si cambió algo."""
        largo = len(self._antes)
        usados = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)} | {a.arg for a in ast.walk(fn)
                                                                              if isinstance(a, ast.arg)}
        for cuerpo, k, mapa, valores, _ in self._encajes(fn):
            real = {v: nombre for nombre, v in mapa.items()}

            class _Reales(ast.NodeTransformer):
                def visit_Name(self, n):
                    if n.id in real:
                        n.id = real[n.id]
                    elif _NORMALIZADO.match(n.id):  # variable nueva del lado «después»
                        nuevo = f"_m_{n.id}"
                        while nuevo in usados:
                            nuevo += "_"
                        real[n.id] = nuevo
                        n.id = nuevo
                    return n

            nuevo = [_Reales().visit(copy.deepcopy(s)) for s in self._despues]
            for c in _constantes(nuevo):
                if (type(c.value), c.value) in valores:
                    c.value = valores[(type(c.value), c.value)]
            cuerpo[k:k + largo] = nuevo
            ast.fix_missing_locations(fn)
            return True
        return False

    def _encajes(self, fn: ast.FunctionDef, filtrar: bool = True):
        """(cuerpo, posición, mapa nombre real → vK, valores de los huecos, rasgos del sitio) de cada encaje."""
        largo = len(self._antes)
        for cuerpo in list(_cuerpos(fn)):
            for k in range(len(cuerpo) - largo + 1):
                mapa: Dict[str, str] = {}
                tramo = [_Renombrar(mapa).visit(copy.deepcopy(s)) for s in cuerpo[k:k + largo]]
                if [_forma(s, self.huecos) for s in tramo] != self._forma:
                    continue
                valores: Dict[Tuple[type, object], object] = {}
                if self.huecos:  # cada constante del patrón toma el valor que tiene aquí (siempre el mismo)
                    coherente = True
                    for p, t in zip(_constantes(self._antes), _constantes(tramo)):
                        clave = (type(p.value), p.value)
                        if valores.setdefault(clave, t.value) != t.value:
                            coherente = False
                            break
                    if not coherente:
                        continue
                rasgos = None
                if self.condiciones or not filtrar:
                    rasgos = rasgos_de_sitio(fn, cuerpo[k:k + largo], {v: nombre for nombre, v in mapa.items()})
                    if filtrar and not self.condiciones <= rasgos:
                        continue
                yield cuerpo, k, mapa, valores, rasgos


def formas_de(fn: ast.FunctionDef, huecos: bool = False) -> set:
    """Forma normalizada de cada sentencia de `fn` por separado. Una molécula solo puede encajar si su `primera` está
    aquí (la numeración v0, v1... de una sentencia sola es la misma que al principio de un tramo)."""
    return {_forma(_Renombrar({}).visit(copy.deepcopy(s)), huecos) for cuerpo in _cuerpos(fn) for s in cuerpo}


def moleculas_distintas(pares: Sequence[Tuple[str, str]]) -> Dict[str, Molecula]:
    """Moléculas únicas (por identificador) de una lista de pares (original, otra versión)."""
    salida: Dict[str, Molecula] = {}
    for original, otra in pares:
        m = Molecula.de_par(original, otra)
        if m is not None:
            salida.setdefault(m.ident, m)
    return salida

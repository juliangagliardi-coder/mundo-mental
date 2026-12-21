"""Extrae plantillas de ediciones de rendimiento y mide su alcance sintáctico en la stdlib."""
from __future__ import annotations

import argparse
import ast
import builtins
import copy
import json
import re
import sys
import sysconfig
from collections import defaultdict
from dataclasses import dataclass
from difflib import SequenceMatcher
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from tempfile import NamedTemporaryFile

AQUI = Path(__file__).resolve().parent
if __name__ == "__main__":
    sys.path.insert(0, str(AQUI.parent))

from entrenamiento.arqueologia import CANDIDATOS, PATRON
from mundo_mental.generalizacion import MoleculaGeneral, ReglaExpresion, antiunificar
from mundo_mental.moleculas import Molecula, _Renombrar, _sin_docstring

SALIDA = AQUI / "datos" / "mecanismos_minados.jsonl"
RENDIMIENTO = re.compile(rf"{PATRON}|\bspeed\b|\boptim|\bperf\b", re.IGNORECASE)
_VARIABLE = re.compile(r"v\d+")
_HUECO = re.compile(r"h\d+")


def _funcion(codigo, nombre=None):
    try:
        return next(n for n in ast.parse(codigo).body
                    if isinstance(n, ast.FunctionDef) and (nombre is None or n.name == nombre))
    except (SyntaxError, StopIteration):
        return None


def _ancla_sentencia(nodo):
    """Conserva el destino de una asignación o la cabecera de un bloque al alinear su contexto."""
    cabecera = list(getattr(nodo, "targets", ()))
    for campo in ("target", "test", "iter"):
        valor = getattr(nodo, campo, None)
        if isinstance(valor, ast.AST):
            cabecera.append(valor)
    return type(nodo), tuple(map(ast.dump, cabecera))


def _sentencias_editadas(antes, despues):
    """Alinea sentencias cuando se insertaron o eliminaron otras en el mismo bloque."""
    claves_a = [_ancla_sentencia(n) for n in antes]
    claves_d = [_ancla_sentencia(n) for n in despues]
    alineacion = SequenceMatcher(None, claves_a, claves_d, autojunk=False)
    for i, j, cantidad in alineacion.get_matching_blocks():
        for a, d in zip(antes[i:i + cantidad], despues[j:j + cantidad]):
            if ast.dump(a) != ast.dump(d):
                yield a, d


def _diferencias(antes, despues):
    """Hijos editados en posiciones que siguen alineadas, o None si cambia la estructura local."""
    if type(antes) is not type(despues):
        return None
    cambios = []
    for campo, valor in ast.iter_fields(antes):
        otro = getattr(despues, campo)
        lista_a = valor if isinstance(valor, list) else [valor]
        lista_d = otro if isinstance(otro, list) else [otro]
        if len(lista_a) != len(lista_d):
            if isinstance(valor, list) and isinstance(otro, list) and all(
                    isinstance(n, ast.stmt) for n in (*lista_a, *lista_d)):
                cambios.extend(_sentencias_editadas(lista_a, lista_d))
                continue
            return None
        for a, d in zip(lista_a, lista_d):
            if isinstance(a, ast.AST) and isinstance(d, ast.AST):
                if ast.dump(a) != ast.dump(d):
                    cambios.append((a, d))
            elif type(a) is not type(d) or a != d:
                return None
    return cambios


def _lectura(nodo):
    return (isinstance(nodo, ast.expr) and not isinstance(nodo, (ast.FormattedValue, ast.Slice, ast.Starred))
            and isinstance(getattr(nodo, "ctx", ast.Load()), ast.Load))


def _anclada(antes):
    """Descarta patrones gen?ricos como llamar a una funci?n cualquiera con un argumento."""
    operaciones = (ast.Call, ast.BinOp, ast.Compare, ast.Subscript, ast.BoolOp, ast.IfExp,
                   ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
    complejas = 0
    for nodo in ast.walk(antes):
        if (isinstance(nodo, (ast.Attribute, ast.In, ast.NotIn))
                or isinstance(nodo, ast.Name) and nodo.id in vars(builtins)):
            return True
        complejas += isinstance(nodo, operaciones)
    return complejas >= 2


def _expresiones(antes, despues):
    """Busca la expresión más pequeña que conserva contexto para cada cambio localizado."""
    cambios = _diferencias(antes, despues)
    if cambios == []:
        return
    if not (_lectura(antes) and _lectura(despues)):
        if cambios:
            for a, d in cambios:
                yield from _expresiones(a, d)
        return
    if cambios and len(cambios) == 1:
        menores = list(_expresiones(*cambios[0]))
        if menores:
            yield from menores
            return
    if not isinstance(antes, (ast.Name, ast.Constant)) and _anclada(antes):
        yield antes, despues


def _nombres(nodo):
    return {n.id for n in ast.walk(nodo) if isinstance(n, ast.Name)}


class _ExpresionesSustituibles(ast.NodeTransformer):
    def visit_JoinedStr(self, nodo):
        # La lista de un f-string solo admite texto literal e interpolaciones.
        for valor in nodo.values:
            if isinstance(valor, ast.FormattedValue):
                valor.value = self.visit(valor.value)
        return nodo


def _expresion_con_huecos(antes, despues):
    """Factoriza subárboles intactos y conserva las referencias a variables ligadas dentro del patrón."""
    ligados = {n.id for raiz in (antes, despues) for n in ast.walk(raiz)
               if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    ligados.update(n.arg for raiz in (antes, despues) for n in ast.walk(raiz) if isinstance(n, ast.arg))
    intactos = {ast.dump(n) for n in ast.walk(despues) if _lectura(n)}
    huecos = {}

    class _Huecos(_ExpresionesSustituibles):
        def visit(self, nodo):
            if nodo is not raiz and _lectura(nodo) and not isinstance(nodo, ast.Name) \
                    and not (_nombres(nodo) & ligados):
                clave = ast.dump(nodo)
                if clave in intactos:
                    nombre = huecos.setdefault(clave, f"h{len(huecos)}")
                    return ast.Name(id=nombre, ctx=ast.Load())
            return super().visit(nodo)

    raiz = copy.deepcopy(antes)
    a = _Huecos().visit(raiz)

    class _Reutilizar(_ExpresionesSustituibles):
        def visit(self, nodo):
            nombre = huecos.get(ast.dump(nodo)) if _lectura(nodo) else None
            if nombre is not None:
                return ast.Name(id=nombre, ctx=ast.Load())
            return super().visit(nodo)

    d = _Reutilizar().visit(copy.deepcopy(despues))
    if _anclada(a) and not (_nombres(d) - _nombres(a) - (_nombres(despues) - _nombres(antes))):
        return ast.unparse(a), ast.unparse(d)
    return None


def _pares_expresion(lento, rapido):
    anterior, posterior = _funcion(lento), _funcion(rapido)
    if anterior is None or posterior is None:
        return
    a = ast.Module(body=_sin_docstring(anterior.body), type_ignores=[])
    d = ast.Module(body=_sin_docstring(posterior.body), type_ignores=[])
    for antes, despues in _expresiones(a, d):
        mapa = {}
        antes = _Renombrar(mapa).visit(antes)
        despues = _Renombrar(mapa).visit(despues)
        if any(_VARIABLE.fullmatch(n) for n in _nombres(despues) - _nombres(antes)):
            continue
        yield antes, despues


def _forma(nodo, profundidad=2):
    if profundidad == 0:
        return type(nodo).__name__ if not isinstance(nodo, ast.expr) else "expr"
    return type(nodo).__name__, tuple(_forma(hijo, profundidad - 1) for hijo in ast.iter_child_nodes(nodo))


def _forma_par(tipo, antes, despues):
    if tipo == "expresion":
        return tuple(_forma(ast.parse(c, mode="eval").body) for c in (antes, despues))
    return tuple(tuple(_forma(n) for n in ast.parse(c).body) for c in (antes, despues))


def _generalizar(tipo, par_a, par_b):
    if tipo == "sentencias":
        regla = antiunificar(*par_a, *par_b)
        return (regla.antes, regla.despues) if regla else None

    # El antiunificador existente también compara expresiones si se envuelven en un Return.
    regla = antiunificar(*(f"return {texto}" for texto in (*par_a, *par_b)))
    if regla:
        a, d = (ast.parse(c).body[0].value for c in (regla.antes, regla.despues))
        if isinstance(a, (ast.Name, ast.Constant)) or not _anclada(a):
            return None
        if not any(_VARIABLE.fullmatch(n) for n in _nombres(d) - _nombres(a)):
            return ast.unparse(a), ast.unparse(d)
    return None


@dataclass(frozen=True, order=True)
class Origen:
    repo: str
    archivo: str
    nombre: str
    commit: str
    mensaje: str

    def es_funcion(self, archivo, nombre):
        archivo = Path(archivo)
        ruta = self.archivo.replace("\\", "/")
        if nombre == self.nombre:
            if archivo.as_posix().casefold().endswith("/" + ruta.casefold()) or archivo.as_posix() == ruta:
                return True
            if self.repo.casefold() == "cpython" and ruta.startswith("Lib/"):
                destino = Path(sysconfig.get_path("stdlib")) / ruta[4:]
                return archivo == destino
        return (archivo.parent.name == "gimnasio_real" and bool(self.commit)
                and nombre == f"{self.nombre.strip('_')}_{self.repo[:3]}_{self.commit[:6]}")


def _rasgos(nodos, patron=False):
    """Los rasgos fijos permiten descartar sitios sin copiar su árbol."""
    salida = set()
    for raiz in nodos:
        for nodo in ast.walk(raiz):
            if isinstance(nodo, ast.Name):
                if patron and (_VARIABLE.fullmatch(nodo.id) or _HUECO.fullmatch(nodo.id)):
                    continue
                salida.add((ast.Name, nodo.id))
            elif isinstance(nodo, ast.Attribute):
                salida.add((ast.Attribute, nodo.attr))
            elif isinstance(nodo, ast.arg) and patron and _VARIABLE.fullmatch(nodo.arg):
                continue
            else:
                salida.add(type(nodo))
    return salida


@dataclass
class Plantilla:
    tipo: str
    regla: MoleculaGeneral | ReglaExpresion
    origenes: tuple[Origen, ...]
    rasgos: set

    @classmethod
    def crear(cls, tipo, antes, despues, origenes):
        if tipo == "expresion":
            regla = ReglaExpresion(antes, despues)
            nodos = [regla._antes]
        else:
            regla = MoleculaGeneral(antes, despues)
            nodos = regla._antes
        return cls(tipo, regla, tuple(sorted(origenes)), _rasgos(nodos, patron=True))

    def aplicar(self, archivo, nombre, fuente, rasgos):
        if not self.rasgos <= rasgos or any(o.es_funcion(archivo, nombre) for o in self.origenes):
            return None
        try:
            nueva = ast.parse(fuente).body[0]
            if not self.regla.aplicar(nueva):
                return None
            codigo = ast.unparse(nueva)
            if codigo == fuente:
                return None
            compile(codigo, str(archivo), "exec")
        except (SyntaxError, ValueError):
            return None
        return codigo

    def registro(self, sitios):
        return {"tipo": self.tipo, "antes": self.regla.antes, "despues": self.regla.despues,
                "origenes": [vars(o) for o in self.origenes], "sitios_stdlib": sitios}


def extraer_plantillas(candidatos):
    grupos = defaultdict(lambda: defaultdict(set))
    unicas = defaultdict(set)
    for dato in candidatos:
        if not RENDIMIENTO.search(dato["mensaje"]):
            continue
        origen = Origen(dato["repo"], dato["archivo"], dato["nombre"], dato.get("commit", ""), dato["mensaje"])
        lento, rapido = dato["lento"], dato["rapido"]
        molecula = Molecula.de_par(lento, rapido)
        if molecula:
            par = molecula.antes, molecula.despues
            if par[0] != par[1]:
                grupos["sentencias", _forma_par("sentencias", *par)][par].add(origen)
                unicas[("sentencias", *par)].add(origen)
        for antes, despues in _pares_expresion(lento, rapido):
            par = ast.unparse(antes), ast.unparse(despues)
            if par[0] != par[1]:
                grupos["expresion", _forma_par("expresion", *par)][par].add(origen)
                unicas[("expresion", *par)].add(origen)
                con_huecos = _expresion_con_huecos(antes, despues)
                if con_huecos:
                    unicas[("expresion", *con_huecos)].add(origen)

    for (tipo, _), grupo in grupos.items():
        for par_a, par_b in combinations(grupo, 2):
            try:
                par = _generalizar(tipo, par_a, par_b)
            except ValueError:
                continue  # Ciertos campos del AST no admiten un hueco.
            if par and par[0] != par[1]:
                unicas[(tipo, *par)].update(grupo[par_a] | grupo[par_b])

    for (tipo, antes, despues), origenes in sorted(unicas.items()):
        try:
            yield Plantilla.crear(tipo, antes, despues, origenes)
        except SyntaxError:
            continue


def _sitio(codigo, nombre):
    fn = _funcion(codigo, nombre)
    if fn is None:
        return None
    return ast.unparse(fn), _rasgos([fn])


def medir_sitios(plantillas, funciones):
    """Cuenta una aplicación por plantilla y función, como hacen los dos aplicadores."""
    sitios = {}
    for archivo, _, nombre, codigo, _ in funciones:
        sitio = _sitio(codigo, nombre)
        if sitio:
            sitios[archivo, nombre] = sitio
    cubiertos = set()
    registros = []
    for plantilla in plantillas:
        encajes = {clave for clave, sitio in sitios.items() if plantilla.aplicar(*clave, *sitio) is not None}
        if encajes:
            registros.append(plantilla.registro(len(encajes)))
            cubiertos.update(encajes)
    return registros, len(cubiertos)


@lru_cache(maxsize=1)
def _cargar(ruta, version):
    with ruta.open(encoding="utf-8") as archivo:
        return tuple(Plantilla.crear(d["tipo"], d["antes"], d["despues"], (Origen(**o) for o in d["origenes"]))
                     for d in map(json.loads, archivo) if d["sitios_stdlib"])


_COPIAS = {"list", "tuple", "set", "frozenset", "dict", "sorted", "bytes", "bytearray"}


def _copias(texto: str) -> int:
    """Cuántas copias defensivas de un nombre hay (`list(x)`, `sorted(x)`...)."""
    return sum(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in _COPIAS and len(n.args) == 1
               and isinstance(n.args[0], ast.Name) for n in ast.walk(ast.parse(texto)))


def candidatas(archivo, nombre: str, codigo: str) -> list[tuple[str, str]]:
    """Aplica las plantillas minadas que encajan en el código recibido."""
    try:
        estado = SALIDA.stat()
        plantillas = _cargar(SALIDA, (estado.st_mtime_ns, estado.st_size))
    except FileNotFoundError:
        return []
    sitio = _sitio(codigo, nombre)
    if sitio is None:
        return []
    salida = {}
    for plantilla in plantillas:
        candidata = plantilla.aplicar(archivo, nombre, *sitio)
        # Nunca quitar una copia defensiva (getopt: `longopts = list(longopts)` → `longopts = longopts` agotaba un
        # generador; types.resolve_bases modificaba la lista de quien llama). El juez no genera esas entradas.
        if candidata is not None and _copias(candidata) < _copias(codigo):
            continue
        if candidata is not None:
            salida.setdefault(candidata, f"minado:{plantilla.regla.ident}")
    return [(etiqueta, candidata) for candidata, etiqueta in salida.items()]


def main(argv=None) -> int:
    from entrenamiento import librerias

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=SALIDA)
    salida = parser.parse_args(argv).salida
    with CANDIDATOS.open(encoding="utf-8") as archivo:
        registros, funciones = medir_sitios(extraer_plantillas(map(json.loads, archivo)), librerias.funciones(10**6))
    temporal = None
    try:
        with NamedTemporaryFile("w", encoding="utf-8", dir=salida.parent, delete=False) as archivo:
            temporal = Path(archivo.name)
            for registro in registros:
                archivo.write(json.dumps(registro, ensure_ascii=False) + "\n")
        temporal.replace(salida)
    finally:
        if temporal is not None:
            temporal.unlink(missing_ok=True)
    total = sum(d["sitios_stdlib"] for d in registros)
    print(f"{len(registros)} plantillas; {total} sitios stdlib en {funciones} funciones distintas")
    return 0


if __name__ == "__main__":
    sys.exit(main())

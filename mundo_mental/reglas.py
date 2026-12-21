"""Cirujano determinista: transformaciones de rendimiento sobre el AST, sin llamar al modelo.

VISION.md, puntos 8 y 9: lo que una regla sabe hacer no se le pregunta al 3B. Cada regla reescribe un patrón lento
conocido; NINGUNA se da por buena sola: el taller verifica cada candidato con el fiscal (equivalencia en toda la
batería) y lo mide dos veces. Por eso las reglas pueden ser atrevidas, y para los datos raros (elementos que no caben
en un `set`, por ejemplo) existe la variante «con respaldo», que ante un TypeError ejecuta el original.

Reglas (generales: ninguna está escrita para un ejercicio concreto):
    set_espejo          `x in L` sobre una lista que se construye con append → un set paralelo.
    append_en_vez_de_mas `L = L + [x]` → `L.append(x)` (L creada en la propia función).
    texto_en_lista      `T += x` / `T = x + T` en un bucle, sin leer T dentro → lista y join al final.
    indice_negativo     `L[len(L) - k]` → `L[-k]`.
    counter_para_count  `L.count(x)` dentro de un bucle → Counter(L) calculado una vez.
    bandera_de_busqueda bucle interior que solo enciende una bandera al encontrar x → `x in set(B)` una vez.
    conteo_interior     bucle interior que cuenta apariciones de x → Counter(L) una vez.
    pertenencia_invariante `x in P` dentro de un bucle, con P una colección que no cambia → set(P) una vez.
    quitar_todas        `while x in L: L.remove(x)` (o `L.pop(L.index(x))`) → una comprensión que filtra x.
    ultimo_que_cumple   recorrer TODO para quedarse con el último que cumple → recorrer al revés y parar en el primero.
    calculo_invariante  `max(L)`, `sum(L)`, `sorted(L)`... repetido en un bucle sobre algo que no cambia → una vez.
"""
from __future__ import annotations

import ast
import copy
from typing import Callable, Dict, List, Optional, Set, Tuple


def _funcion(arbol: ast.AST) -> Optional[ast.FunctionDef]:
    return next((n for n in ast.walk(arbol) if isinstance(n, ast.FunctionDef)), None)


def _es_lista_nueva(valor: ast.AST) -> bool:
    return (isinstance(valor, ast.List)
            or isinstance(valor, ast.ListComp)
            or (isinstance(valor, ast.Call) and isinstance(valor.func, ast.Name) and valor.func.id == "list"))


def _listas_locales(fn: ast.FunctionDef) -> Set[str]:
    """Nombres a los que se asigna una lista creada en la función (nunca un parámetro: mutarla sería un efecto)."""
    params = {a.arg for a in fn.args.args + fn.args.kwonlyargs}
    nombres = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) \
                and _es_lista_nueva(n.value) and n.targets[0].id not in params:
            nombres.add(n.targets[0].id)
        if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.value is not None \
                and _es_lista_nueva(n.value) and n.target.id not in params:
            nombres.add(n.target.id)
    return nombres


def _dentro_de_bucle(fn: ast.FunctionDef) -> Set[int]:
    ids = set()
    for b in ast.walk(fn):
        if isinstance(b, (ast.For, ast.While)):
            ids.update(id(n) for n in ast.walk(b) if n is not b)
    return ids


_MUTADORES = {"remove", "pop", "insert", "extend", "clear", "sort", "reverse", "__setitem__", "__delitem__"}


def _mutada_de_otra_forma(fn: ast.FunctionDef, nombre: str, permitidos: Set[str]) -> bool:
    """¿Se modifica `nombre` por una vía distinta de los métodos permitidos (asignación por índice, del, otros)?"""
    for n in ast.walk(fn):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) \
                and n.func.value.id == nombre and n.func.attr in _MUTADORES - permitidos:
            return True
        if isinstance(n, (ast.Assign, ast.AugAssign, ast.Delete)):
            objetivos = n.targets if isinstance(n, (ast.Assign, ast.Delete)) else [n.target]
            for t in objetivos:
                if isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name) and t.value.id == nombre:
                    return True
    return False


# ------------------------------------------------------------------ reglas

def set_espejo(fn: ast.FunctionDef) -> bool:
    cambiado = False
    en_bucle = _dentro_de_bucle(fn)
    for lista in sorted(_listas_locales(fn)):
        pruebas = [n for n in ast.walk(fn) if isinstance(n, ast.Compare) and id(n) in en_bucle
                   and any(isinstance(op, (ast.In, ast.NotIn)) for op in n.ops)
                   and any(isinstance(c, ast.Name) and c.id == lista for c in n.comparators)]
        if not pruebas or _mutada_de_otra_forma(fn, lista, {"append"}):
            continue
        # Si la lista se vuelve a crear en el mismo bucle donde se pregunta una sola vez por vuelta, el conjunto solo
        # añade trabajo (se llena entero para una consulta): medido -20 % a -40 %.
        bucle_de = {}
        for b in ast.walk(fn):
            if isinstance(b, (ast.For, ast.While)):
                for x in ast.walk(b):
                    if x is not b:
                        bucle_de[id(x)] = b  # el más interior gana: ast.walk va de fuera hacia dentro
        inicios = [n for n in ast.walk(fn) if isinstance(n, (ast.Assign, ast.AnnAssign)) and any(
            isinstance(t, ast.Name) and t.id == lista for t in (n.targets if isinstance(n, ast.Assign) else [n.target]))]
        if inicios and all(bucle_de.get(id(p)) is not None and all(bucle_de.get(id(i)) is bucle_de.get(id(p))
                                                                   for i in inicios) for p in pruebas):
            continue
        espejo = f"_{lista}_vistos"
        for p in pruebas:
            p.comparators = [ast.Name(espejo, ast.Load()) if isinstance(c, ast.Name) and c.id == lista else c
                             for c in p.comparators]

        class Duplicar(ast.NodeTransformer):
            def visit_Assign(self, nodo):  # L = [] → L = []; L_vistos = set()
                if len(nodo.targets) == 1 and isinstance(nodo.targets[0], ast.Name) and nodo.targets[0].id == lista:
                    semilla = ast.Call(ast.Name("set", ast.Load()), [copy.deepcopy(nodo.value)], []) \
                        if not (isinstance(nodo.value, ast.List) and not nodo.value.elts) \
                        else ast.Call(ast.Name("set", ast.Load()), [], [])
                    return [nodo, ast.Assign([ast.Name(espejo, ast.Store())], semilla)]
                return nodo

            def visit_AnnAssign(self, nodo):  # L: list[T] = [] → igual que sin anotación
                if isinstance(nodo.target, ast.Name) and nodo.target.id == lista and nodo.value is not None:
                    semilla = ast.Call(ast.Name("set", ast.Load()), [copy.deepcopy(nodo.value)], []) \
                        if not (isinstance(nodo.value, ast.List) and not nodo.value.elts) \
                        else ast.Call(ast.Name("set", ast.Load()), [], [])
                    return [nodo, ast.Assign([ast.Name(espejo, ast.Store())], semilla)]
                return nodo

            def visit_Expr(self, nodo):  # L.append(e) → _v = e; L.append(_v); L_vistos.add(_v)
                c = nodo.value
                if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr == "append" \
                        and isinstance(c.func.value, ast.Name) and c.func.value.id == lista and len(c.args) == 1:
                    v = f"_{lista}_nuevo"
                    return [ast.Assign([ast.Name(v, ast.Store())], c.args[0]),
                            ast.Expr(ast.Call(c.func, [ast.Name(v, ast.Load())], [])),
                            ast.Expr(ast.Call(ast.Attribute(ast.Name(espejo, ast.Load()), "add", ast.Load()),
                                              [ast.Name(v, ast.Load())], []))]
                return nodo

        Duplicar().visit(fn)
        cambiado = True
    return cambiado


def append_en_vez_de_mas(fn: ast.FunctionDef) -> bool:
    listas = _listas_locales(fn)
    cambios = []

    class Cambiar(ast.NodeTransformer):
        def visit_Assign(self, nodo):
            v = nodo.value
            if len(nodo.targets) == 1 and isinstance(nodo.targets[0], ast.Name) and nodo.targets[0].id in listas \
                    and isinstance(v, ast.BinOp) and isinstance(v.op, ast.Add) and isinstance(v.left, ast.Name) \
                    and v.left.id == nodo.targets[0].id and isinstance(v.right, ast.List):
                cambios.append(1)
                metodo, args = ("append", [v.right.elts[0]]) if len(v.right.elts) == 1 else ("extend", [v.right])
                return ast.Expr(ast.Call(ast.Attribute(ast.Name(v.left.id, ast.Load()), metodo, ast.Load()), args, []))
            return nodo

    Cambiar().visit(fn)
    return bool(cambios)


def _sumandos(e: ast.AST) -> List[ast.AST]:
    """`a + b + c` (asociado a la izquierda) → [a, b, c]."""
    if isinstance(e, ast.BinOp) and isinstance(e.op, ast.Add):
        return _sumandos(e.left) + [e.right]
    return [e]


def texto_en_lista(fn: ast.FunctionDef) -> bool:
    """Solo con el texto iniciado a "" en el cuerpo principal y usado dentro de UN bucle de primer nivel."""
    cambiado = False
    for i, inicio in enumerate(list(fn.body)):
        if not (isinstance(inicio, ast.Assign) and len(inicio.targets) == 1 and isinstance(inicio.targets[0], ast.Name)
                and isinstance(inicio.value, ast.Constant) and inicio.value.value == ""):
            continue
        t = inicio.targets[0].id
        bucles = [s for s in fn.body[i + 1:] if isinstance(s, (ast.For, ast.While))
                  and any(isinstance(n, ast.Name) and n.id == t for n in ast.walk(s))]
        if len(bucles) != 1:
            continue
        bucle = bucles[0]
        entre = fn.body[i + 1:fn.body.index(bucle)]
        if any(isinstance(n, ast.Name) and n.id == t for s in entre for n in ast.walk(s)):
            continue
        sentidos, usos_validos = set(), set()
        for n in ast.walk(bucle):
            if isinstance(n, ast.AugAssign) and isinstance(n.op, ast.Add) and isinstance(n.target, ast.Name) \
                    and n.target.id == t:
                sentidos.add("final")
                usos_validos.add(id(n.target))
            elif isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) \
                    and n.targets[0].id == t and isinstance(n.value, ast.BinOp) and isinstance(n.value.op, ast.Add):
                izq, der = n.value.left, n.value.right
                cadena = _sumandos(n.value)
                if isinstance(cadena[0], ast.Name) and cadena[0].id == t and not any(_usa(x, t) for x in cadena[1:]):
                    # `t = t + a + b` es `(t + a) + b`: se añaden a y b por orden.
                    sentidos.add("final")
                    usos_validos.update({id(n.targets[0]), id(cadena[0])})
                elif isinstance(izq, ast.Name) and izq.id == t and not _usa(der, t):
                    sentidos.add("final")
                    usos_validos.update({id(n.targets[0]), id(izq)})
                elif isinstance(der, ast.Name) and der.id == t and not _usa(izq, t):
                    sentidos.add("principio")
                    usos_validos.update({id(n.targets[0]), id(der)})
        otros = [n for n in ast.walk(bucle) if isinstance(n, ast.Name) and n.id == t and id(n) not in usos_validos]
        if len(sentidos) != 1 or otros:
            continue  # el texto se lee dentro del bucle (p. ej. `if texto:`) o se añade por los dos lados
        partes, principio = f"_{t}_partes", sentidos == {"principio"}

        class Cambiar(ast.NodeTransformer):
            def _anadir(self, valor):
                return ast.Expr(ast.Call(ast.Attribute(ast.Name(partes, ast.Load()), "append", ast.Load()), [valor], []))

            def visit_AugAssign(self, nodo):
                if isinstance(nodo.target, ast.Name) and nodo.target.id == t:
                    return self._anadir(nodo.value)
                return nodo

            def visit_Assign(self, nodo):
                if len(nodo.targets) == 1 and isinstance(nodo.targets[0], ast.Name) and nodo.targets[0].id == t \
                        and isinstance(nodo.value, ast.BinOp):
                    if principio:
                        return self._anadir(nodo.value.left)
                    return [self._anadir(x) for x in _sumandos(nodo.value)[1:]]
                return nodo

        Cambiar().visit(bucle)
        fuente_partes = ast.Name(partes, ast.Load())
        if principio:
            fuente_partes = ast.Call(ast.Name("reversed", ast.Load()), [fuente_partes], [])
        union = ast.Assign([ast.Name(t, ast.Store())],
                           ast.Call(ast.Attribute(ast.Constant(""), "join", ast.Load()), [fuente_partes], []))
        fn.body[i] = ast.Assign([ast.Name(partes, ast.Store())], ast.List([], ast.Load()))
        fn.body.insert(fn.body.index(bucle) + 1, union)
        cambiado = True
        break  # el índice del cuerpo cambió: una sola por pasada
    return cambiado


def _usa(nodo: ast.AST, nombre: str) -> bool:
    return any(isinstance(n, ast.Name) and n.id == nombre for n in ast.walk(nodo))


def indice_negativo(fn: ast.FunctionDef) -> bool:
    cambios = []

    class Cambiar(ast.NodeTransformer):
        def visit_Subscript(self, nodo):
            self.generic_visit(nodo)
            s = nodo.slice
            if isinstance(nodo.value, ast.Name) and isinstance(s, ast.BinOp) and isinstance(s.op, ast.Sub) \
                    and isinstance(s.left, ast.Call) and isinstance(s.left.func, ast.Name) and s.left.func.id == "len" \
                    and len(s.left.args) == 1 and isinstance(s.left.args[0], ast.Name) \
                    and s.left.args[0].id == nodo.value.id and isinstance(s.right, ast.Constant) \
                    and isinstance(s.right.value, int) and s.right.value >= 1:
                cambios.append(1)
                nodo.slice = ast.UnaryOp(ast.USub(), ast.Constant(s.right.value))
            return nodo

    Cambiar().visit(fn)
    return bool(cambios)


def counter_para_count(fn: ast.FunctionDef) -> bool:
    """`L.count(x)` en un bucle, con L una lista que no cambia → Counter(L) una vez (import local)."""
    params_lista = {a.arg for a in fn.args.args
                    if a.annotation is not None and "list" in ast.unparse(a.annotation)}
    de_split = {n.targets[0].id for n in ast.walk(fn) if isinstance(n, ast.Assign) and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name) and isinstance(n.value, ast.Call)
                and isinstance(n.value.func, ast.Attribute) and n.value.func.attr == "split"}
    # Textos `str`: solo si lo que se cuenta es seguro UN carácter (si no, count cuenta subcadenas y Counter no).
    textos = {a.arg for a in fn.args.args + fn.args.kwonlyargs
              if _anotacion_base(a.annotation) == "str" and _no_cambia(fn, a.arg)}
    bucles = [n for n in ast.walk(fn) if isinstance(n, (ast.For, ast.comprehension))]
    caracteres = {n.target.id for n in bucles if isinstance(n.target, ast.Name) and isinstance(n.iter, ast.Name)
                  and n.iter.id in textos}
    # Un nombre que también recorre otra cosa, o se asigna, ya no es seguro un carácter.
    caracteres -= {t.id for n in bucles if not (isinstance(n.iter, ast.Name) and n.iter.id in textos)
                   for t in ast.walk(n.target) if isinstance(t, ast.Name)}
    caracteres -= {t.id for n in ast.walk(fn) if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.NamedExpr))
                   for o in (n.targets if isinstance(n, ast.Assign) else [n.target]) for t in ast.walk(o)
                   if isinstance(t, ast.Name)}

    def un_caracter(x: ast.AST) -> bool:
        return ((isinstance(x, ast.Name) and x.id in caracteres)
                or (isinstance(x, ast.Constant) and isinstance(x.value, str) and len(x.value) == 1)
                or (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id in textos
                    and not isinstance(x.slice, ast.Slice)))

    candidatas = params_lista | de_split | _listas_locales(fn) | textos
    en_bucle = _dentro_de_bucle(fn)
    llamadas = [n for n in ast.walk(fn) if isinstance(n, ast.Call) and id(n) in en_bucle
                and isinstance(n.func, ast.Attribute) and n.func.attr == "count" and len(n.args) == 1
                and isinstance(n.func.value, ast.Name) and n.func.value.id in candidatas]
    texto_dudoso = {c.func.value.id for c in llamadas if c.func.value.id in textos and not un_caracter(c.args[0])}
    llamadas = [c for c in llamadas if c.func.value.id not in texto_dudoso]
    nombres = {c.func.value.id for c in llamadas}
    parametros = {a.arg for a in fn.args.args + fn.args.kwonlyargs}

    def asignaciones(nombre: str) -> list:
        return [n for n in ast.walk(fn) if (isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign)) and any(
            isinstance(t, ast.Name) and t.id == nombre for o in (n.targets if isinstance(n, ast.Assign) else [n.target])
            for t in ast.walk(o))) or (isinstance(n, (ast.For, ast.comprehension, ast.NamedExpr)) and any(
            isinstance(t, ast.Name) and t.id == nombre for t in ast.walk(n.target)))]

    # El Counter se calcula UNA vez: la lista debe ser un parámetro nunca reasignado o asignarse una sola vez en el
    # cuerpo principal (no dentro de un bucle, donde cambiaría en cada vuelta: pasó con una lista por comprensión).
    nombres = {n for n in nombres if (n in parametros and not asignaciones(n)) or (
        n not in parametros and len(asignaciones(n)) == 1 and any(asignaciones(n)[0] is st for st in fn.body))}
    nombres = {n for n in nombres if not _mutada_de_otra_forma(fn, n, set())
               and not any(isinstance(m, ast.Call) and isinstance(m.func, ast.Attribute)
                           and isinstance(m.func.value, ast.Name) and m.func.value.id == n
                           and m.func.attr == "append" for m in ast.walk(fn))}
    if not nombres:
        return False
    for c in llamadas:
        if c.func.value.id in nombres:
            # Se sustituye en el sitio: Call → Subscript (mismo padre); se hace con un transformador abajo.
            pass

    class Cambiar(ast.NodeTransformer):
        def visit_Call(self, nodo):
            self.generic_visit(nodo)
            if any(nodo is c for c in llamadas) and nodo.func.value.id in nombres:
                return ast.Subscript(ast.Name(f"_{nodo.func.value.id}_cuenta", ast.Load()), nodo.args[0], ast.Load())
            return nodo

    Cambiar().visit(fn)
    # Tras la asignación de la lista (o al principio si es un parámetro), calcular el Counter.
    for nombre in sorted(nombres):
        calculo = [ast.ImportFrom("collections", [ast.alias("Counter", "_Counter")], 0),
                   ast.Assign([ast.Name(f"_{nombre}_cuenta", ast.Store())],
                              ast.Call(ast.Name("_Counter", ast.Load()), [ast.Name(nombre, ast.Load())], []))]
        posicion = next((k + 1 for k, s in enumerate(fn.body) if isinstance(s, ast.Assign)
                         and any(isinstance(t, ast.Name) and t.id == nombre for t in s.targets)), None)
        if posicion is None:
            posicion = 1 if fn.body and isinstance(fn.body[0], ast.Expr) and isinstance(
                getattr(fn.body[0], "value", None), ast.Constant) else 0
        fn.body[posicion:posicion] = calculo
    return True


def _no_cambia(fn: ast.FunctionDef, nombre: str) -> bool:
    """`nombre` no se reasigna ni se modifica en la función (se puede precalcular algo a partir de él al principio)."""
    for n in ast.walk(fn):
        if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            objetivos = n.targets if isinstance(n, ast.Assign) else [n.target]
            if any(isinstance(t, ast.Name) and t.id == nombre for t in objetivos):
                return False
        if isinstance(n, (ast.For, ast.comprehension)) and isinstance(n.target, ast.Name) and n.target.id == nombre:
            return False
    return not _mutada_de_otra_forma(fn, nombre, set()) and not any(
        isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
        and n.func.value.id == nombre and n.func.attr == "append" for n in ast.walk(fn))


def _fija(fn: ast.FunctionDef, nombre: str) -> bool:
    """Como `_no_cambia`, pero admite una única asignación `nombre = E` en el cuerpo principal (`p = t.split()`)."""
    if _no_cambia(fn, nombre):
        return True
    asignaciones = [n for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == nombre
                    and isinstance(n.ctx, (ast.Store, ast.Del))]
    unica = [st for st in fn.body if isinstance(st, ast.Assign) and len(st.targets) == 1
             and isinstance(st.targets[0], ast.Name) and st.targets[0].id == nombre]
    return (len(asignaciones) == 1 and len(unica) == 1 and not _mutada_de_otra_forma(fn, nombre, set())
            and not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                        and isinstance(n.func.value, ast.Name) and n.func.value.id == nombre for n in ast.walk(fn)))


def _precalcular(fn: ast.FunctionDef, sentencias: List[ast.stmt]) -> None:
    """Inserta sentencias al principio del cuerpo (tras el docstring)."""
    pos = 1 if fn.body and isinstance(fn.body[0], ast.Expr) and isinstance(getattr(fn.body[0], "value", None),
                                                                             ast.Constant) else 0
    fn.body[pos:pos] = sentencias


def _igualdad_entre(test: ast.AST, a: str, b: str) -> bool:
    return isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq) \
        and {getattr(test.left, "id", None), getattr(test.comparators[0], "id", None)} == {a, b}


def _cuerpos(fn: ast.FunctionDef):
    """Todas las listas de sentencias de la función (para buscar secuencias de dos sentencias seguidas)."""
    for n in ast.walk(fn):
        for campo in ("body", "orelse"):
            lista = getattr(n, campo, None)
            if isinstance(lista, list) and lista and isinstance(lista[0], ast.stmt):
                yield lista


def bandera_de_busqueda(fn: ast.FunctionDef) -> bool:
    """`f = False` + `for y in B: if x == y: f = True` → `f = x in _B_set` (con `_B_set = set(B)` al principio)."""
    precalculos: Dict[str, ast.stmt] = {}
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        k = 0
        while k + 1 < len(cuerpo):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            ok = (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                  and isinstance(ini.value, ast.Constant) and isinstance(ini.value.value, bool)
                  and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name)
                  and isinstance(bucle.iter, ast.Name) and not bucle.orelse and len(bucle.body) == 1
                  and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse)
            if ok:
                bandera, y, coleccion = ini.targets[0].id, bucle.target.id, bucle.iter.id
                si = bucle.body[0]
                cuerpo_si = [s for s in si.body if not isinstance(s, ast.Break)]
                otro = next((getattr(n, "id", None) for n in (si.test.left, *si.test.comparators)
                             if getattr(n, "id", None) not in (y, None)), None) if isinstance(si.test, ast.Compare) else None
                ok = (otro is not None and _igualdad_entre(si.test, y, otro) and len(cuerpo_si) == 1
                      and isinstance(cuerpo_si[0], ast.Assign) and len(cuerpo_si[0].targets) == 1
                      and getattr(cuerpo_si[0].targets[0], "id", None) == bandera
                      and isinstance(cuerpo_si[0].value, ast.Constant)
                      and cuerpo_si[0].value.value is (not ini.value.value) and _no_cambia(fn, coleccion))
                if ok:
                    conjunto = f"_{coleccion}_set"
                    precalculos[conjunto] = ast.Assign([ast.Name(conjunto, ast.Store())],
                                                       ast.Call(ast.Name("set", ast.Load()),
                                                                [ast.Name(coleccion, ast.Load())], []))
                    op = ast.In() if ini.value.value is False else ast.NotIn()
                    cuerpo[k:k + 2] = [ast.Assign([ast.Name(bandera, ast.Store())],
                                                  ast.Compare(ast.Name(otro, ast.Load()), [op],
                                                              [ast.Name(conjunto, ast.Load())]))]
                    cambiado = True
            k += 1
    if cambiado:
        _precalcular(fn, list(precalculos.values()))
    return cambiado


def conteo_interior(fn: ast.FunctionDef) -> bool:
    """`c = 0` + `for y in L: if y == x: c += 1` → `c = _L_cuenta[x]` (con Counter(L) al principio)."""
    precalculos: Dict[str, List[ast.stmt]] = {}
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        k = 0
        while k + 1 < len(cuerpo):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            ok = (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                  and isinstance(ini.value, ast.Constant) and ini.value.value == 0 and not isinstance(ini.value.value, bool)
                  and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name)
                  and isinstance(bucle.iter, ast.Name) and not bucle.orelse and len(bucle.body) == 1
                  and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse and len(bucle.body[0].body) == 1)
            if ok:
                c, y, coleccion, si = ini.targets[0].id, bucle.target.id, bucle.iter.id, bucle.body[0]
                suma = si.body[0]
                otro = next((getattr(n, "id", None) for n in (si.test.left, *si.test.comparators)
                             if getattr(n, "id", None) not in (y, None)), None) if isinstance(si.test, ast.Compare) else None
                ok = (otro is not None and _igualdad_entre(si.test, y, otro) and isinstance(suma, ast.AugAssign)
                      and isinstance(suma.op, ast.Add) and getattr(suma.target, "id", None) == c
                      and isinstance(suma.value, ast.Constant) and suma.value.value == 1 and _no_cambia(fn, coleccion))
                if ok:
                    cuenta = f"_{coleccion}_cuenta"
                    precalculos[cuenta] = [ast.ImportFrom("collections", [ast.alias("Counter", "_Counter")], 0),
                                           ast.Assign([ast.Name(cuenta, ast.Store())],
                                                      ast.Call(ast.Name("_Counter", ast.Load()),
                                                               [ast.Name(coleccion, ast.Load())], []))]
                    cuerpo[k:k + 2] = [ast.Assign([ast.Name(c, ast.Store())],
                                                  ast.Subscript(ast.Name(cuenta, ast.Load()),
                                                                ast.Name(otro, ast.Load()), ast.Load()))]
                    cambiado = True
            k += 1
    if cambiado:
        _precalcular(fn, [s for lista in precalculos.values() for s in lista])
    return cambiado


_COLECCIONES = {"list", "List", "tuple", "Tuple", "Sequence", "Iterable", "Collection", "set", "Set", "frozenset",
                "FrozenSet", "MutableSequence", "Container"}


def _anotacion_base(nodo: Optional[ast.AST]) -> Optional[str]:
    while isinstance(nodo, (ast.Subscript, ast.Attribute)):
        nodo = nodo.value if isinstance(nodo, ast.Subscript) else ast.Name(nodo.attr)
    return nodo.id if isinstance(nodo, ast.Name) else None


def _en_bucle_o_comprension(fn: ast.FunctionDef) -> Set[int]:
    ids = _dentro_de_bucle(fn)
    for c in ast.walk(fn):
        if isinstance(c, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            ids.update(id(n) for n in ast.walk(c) if n is not c)
    return ids


def _sin_cambios_tras_crearla(fn: ast.FunctionDef, nombre: str) -> bool:
    """Lista local asignada UNA vez en el cuerpo principal y nunca modificada ni reasignada después."""
    asignaciones = [n for n in ast.walk(fn) if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign))
                    and any(isinstance(t, ast.Name) and t.id == nombre
                            for t in (n.targets if isinstance(n, ast.Assign) else [n.target]))]
    if len(asignaciones) != 1 or asignaciones[0] not in fn.body or _mutada_de_otra_forma(fn, nombre, set()):
        return False
    return not any(
        (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
         and n.func.value.id == nombre and n.func.attr in ("append", "add"))
        or (isinstance(n, (ast.For, ast.comprehension)) and isinstance(n.target, ast.Name) and n.target.id == nombre)
        for n in ast.walk(fn))


def pertenencia_invariante(fn: ast.FunctionDef) -> bool:
    """`x in P` repetido (en un bucle o comprensión) sobre una colección P que no cambia → `x in _P_set`, con
    `_P_set = set(P)` calculado una vez. P: parámetro anotado como colección (nunca `str`: ahí `in` busca
    subcadenas) o lista creada en la función. Si P no cabe en un set, la variante con respaldo usa el original.
    `in` compara por identidad o igualdad; un set también (y 1, 1.0 y True comparten hash): mismo resultado."""
    anotadas = {a.arg for a in fn.args.args + fn.args.kwonlyargs if _anotacion_base(a.annotation) in _COLECCIONES}
    en_bucle = _en_bucle_o_comprension(fn)
    cambiado = False
    for nombre in sorted(anotadas | _listas_locales(fn)):
        if nombre in anotadas:
            if not _no_cambia(fn, nombre):
                continue
        elif not _sin_cambios_tras_crearla(fn, nombre):
            continue
        pruebas = [n for n in ast.walk(fn) if isinstance(n, ast.Compare) and id(n) in en_bucle and len(n.ops) == 1
                   and isinstance(n.ops[0], (ast.In, ast.NotIn)) and isinstance(n.comparators[0], ast.Name)
                   and n.comparators[0].id == nombre]
        if not pruebas:
            continue
        conjunto = f"_{nombre}_set"
        for prueba in pruebas:
            prueba.comparators = [ast.Name(conjunto, ast.Load())]
        calculo = ast.Assign([ast.Name(conjunto, ast.Store())],
                             ast.Call(ast.Name("set", ast.Load()), [ast.Name(nombre, ast.Load())], []))
        if nombre in anotadas:
            _precalcular(fn, [calculo])
        else:
            asignacion = next(n for n in fn.body if isinstance(n, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == nombre for t in n.targets))
            fn.body.insert(fn.body.index(asignacion) + 1, calculo)
        cambiado = True
    return cambiado


def quitar_todas(fn: ast.FunctionDef) -> bool:
    """`while x in L: L.remove(x)` / `L.pop(L.index(x))`, con L una lista creada en la función →
    `if x in L: L = [y for y in L if not (y is x or y == x)]` (la comparación de `in` y `remove`). O(n·k) → O(n)."""
    listas = _listas_locales(fn)
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        for i, s in enumerate(cuerpo):
            if not (isinstance(s, ast.While) and not s.orelse and len(s.body) == 1 and isinstance(s.test, ast.Compare)
                    and len(s.test.ops) == 1 and isinstance(s.test.ops[0], ast.In)
                    and isinstance(s.test.comparators[0], ast.Name) and s.test.comparators[0].id in listas
                    and isinstance(s.test.left, (ast.Name, ast.Constant))):
                continue
            lista, x = s.test.comparators[0].id, s.test.left
            llamada = s.body[0].value if isinstance(s.body[0], ast.Expr) else None
            if not (isinstance(llamada, ast.Call) and isinstance(llamada.func, ast.Attribute)
                    and isinstance(llamada.func.value, ast.Name) and llamada.func.value.id == lista
                    and len(llamada.args) == 1 and not llamada.keywords):
                continue
            arg = llamada.args[0]
            es_remove = llamada.func.attr == "remove" and ast.dump(arg) == ast.dump(x)
            es_pop = (llamada.func.attr == "pop" and isinstance(arg, ast.Call) and isinstance(arg.func, ast.Attribute)
                      and isinstance(arg.func.value, ast.Name) and arg.func.value.id == lista
                      and arg.func.attr == "index" and len(arg.args) == 1 and ast.dump(arg.args[0]) == ast.dump(x))
            if not (es_remove or es_pop):
                continue
            y = "_quitar_y"
            distinto = ast.UnaryOp(ast.Not(), ast.BoolOp(ast.Or(), [
                ast.Compare(ast.Name(y, ast.Load()), [ast.Is()], [copy.deepcopy(x)]),
                ast.Compare(ast.Name(y, ast.Load()), [ast.Eq()], [copy.deepcopy(x)])]))
            filtrar = ast.Assign([ast.Name(lista, ast.Store())], ast.ListComp(
                ast.Name(y, ast.Load()),
                [ast.comprehension(ast.Name(y, ast.Store()), ast.Name(lista, ast.Load()), [distinto], 0)]))
            # `if x in L:` conserva el camino rápido (x ausente: una sola búsqueda en C, sin recorrer en Python).
            cuerpo[i] = ast.If(copy.deepcopy(s.test), [filtrar], [])
            cambiado = True
    return cambiado


def _sin_efectos(nodo: ast.AST) -> bool:
    """Expresión sin llamadas ni efectos: nombres, constantes, índices, comparaciones y operadores."""
    permitidos = (ast.Name, ast.Constant, ast.Subscript, ast.Compare, ast.BoolOp, ast.UnaryOp, ast.BinOp, ast.Load,
                  ast.cmpop, ast.boolop, ast.unaryop, ast.operator, ast.Slice, ast.Tuple)
    return all(isinstance(n, permitidos) for n in ast.walk(nodo))


def ultimo_que_cumple(fn: ast.FunctionDef) -> bool:
    """`for i in range(len(L)): if C: v = E` (sin break, quedándose con el ÚLTIMO que cumple) →
    `for i in range(len(L) - 1, -1, -1): if C: v = E; break`. Solo si el cuerpo es exactamente ese `if`, C y E no
    tienen efectos ni leen v, y L no cambia: entonces el último hacia delante es el primero hacia atrás."""
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        for s in cuerpo:
            if not (isinstance(s, ast.For) and not s.orelse and isinstance(s.target, ast.Name) and len(s.body) == 1
                    and isinstance(s.iter, ast.Call) and isinstance(s.iter.func, ast.Name)
                    and s.iter.func.id == "range" and len(s.iter.args) == 1 and not s.iter.keywords):
                continue
            largo = s.iter.args[0]
            if not (isinstance(largo, ast.Call) and isinstance(largo.func, ast.Name) and largo.func.id == "len"
                    and len(largo.args) == 1 and isinstance(largo.args[0], ast.Name)):
                continue
            si = s.body[0]
            if not (isinstance(si, ast.If) and not si.orelse and len(si.body) == 1 and isinstance(si.body[0], ast.Assign)
                    and len(si.body[0].targets) == 1 and isinstance(si.body[0].targets[0], ast.Name)):
                continue
            v, i = si.body[0].targets[0].id, s.target.id
            if v == i or not (_sin_efectos(si.test) and _sin_efectos(si.body[0].value)) \
                    or _usa(si.test, v) or _usa(si.body[0].value, v) or not _no_cambia(fn, largo.args[0].id):
                continue
            s.iter = ast.Call(ast.Name("range", ast.Load()), [
                ast.BinOp(copy.deepcopy(largo), ast.Sub(), ast.Constant(1)),
                ast.UnaryOp(ast.USub(), ast.Constant(1)), ast.UnaryOp(ast.USub(), ast.Constant(1))], [])
            si.body.append(ast.Break())
            cambiado = True
    return cambiado


# Sin `len`: es O(1) en las colecciones integradas; sacarlo del bucle no gana nada y el `:=` estorba a otras reglas.
_PURAS_INVARIANTES = {"max", "min", "sum", "sorted", "set", "frozenset", "tuple", "list", "any", "all", "Counter"}
# Métodos sin argumentos que devuelven una copia nueva e inmutable (str/bytes): llamarlos una vez da lo mismo.
_METODOS_INVARIANTES = {"lower", "upper", "casefold", "strip", "lstrip", "rstrip", "title", "swapcase"}


def _alias_de_collections(fn: ast.FunctionDef) -> Dict[str, str]:
    """`from collections import Counter as _C` (en la función) → {"_C": "Counter"}."""
    return {(a.asname or a.name): a.name for n in ast.walk(fn)
            if isinstance(n, ast.ImportFrom) and n.module == "collections" for a in n.names}


def calculo_invariante(fn: ast.FunctionDef) -> bool:
    """`f(X)` con f una función integrada pura (max, sum, sorted...) y X nombres que no cambian en la función, dentro
    de un bucle `for`/`while` → se calcula UNA vez, perezosamente, la primera vez que se necesita:

        _max_nums = _SIN_CALCULAR                               (antes del bucle)
        ... (_max_nums := max(nums)) if _max_nums is _SIN_CALCULAR else _max_nums ...

    Perezoso a propósito: `max([])` lanza, y si el bucle no llega a ejecutarse el original nunca lo llama. Así las
    excepciones y el momento en que ocurren son los mismos. No toca comprensiones (el `:=` cambia de ámbito ahí)."""
    cambiado = False
    centinela = "_SIN_CALCULAR"
    for bucle in [n for n in ast.walk(fn) if isinstance(n, (ast.For, ast.While))]:
        if any(isinstance(n, (ast.For, ast.While)) and n is not bucle and bucle in list(ast.walk(n))
               for n in ast.walk(fn)):
            continue  # solo bucles de primer nivel: el cálculo se coloca justo antes
        if bucle not in fn.body:
            continue
        variables = set()
        if isinstance(bucle, ast.For):
            variables |= {n.id for n in ast.walk(bucle.target) if isinstance(n, ast.Name)}
        asignadas = {t.id for n in ast.walk(bucle) if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign))
                     for t in ast.walk(n.targets[0] if isinstance(n, ast.Assign) else n.target)
                     if isinstance(t, ast.Name)}
        en_comprension = {id(n) for c in ast.walk(bucle)
                          if isinstance(c, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.Lambda))
                          for n in ast.walk(c)}
        nombres_hechos = {}
        partes = [bucle.body, bucle.orelse] + ([[ast.Expr(bucle.test)]] if isinstance(bucle, ast.While) else [])

        alias = _alias_de_collections(fn)

        class Cambiar(ast.NodeTransformer):
            def visit_Call(self, nodo):
                self.generic_visit(nodo)
                if id(nodo) in en_comprension or nodo.keywords:
                    return nodo
                f = nodo.func
                if isinstance(f, ast.Name) and alias.get(f.id, f.id) in _PURAS_INVARIANTES and nodo.args:
                    etiqueta, argumentos = alias.get(f.id, f.id), nodo.args
                elif (isinstance(f, ast.Attribute) and f.attr in _METODOS_INVARIANTES and not nodo.args
                      and isinstance(f.value, ast.Name)):
                    etiqueta, argumentos = f.attr, [f.value]
                else:
                    return nodo
                if not all(isinstance(a, ast.Name) for a in argumentos):
                    return nodo
                ids = [a.id for a in argumentos]
                if any(i in variables or i in asignadas or not _no_cambia(fn, i) for i in ids):
                    return nodo
                clave = ast.dump(nodo)
                if clave not in nombres_hechos:
                    nombres_hechos[clave] = f"_{etiqueta}_{'_'.join(ids)}"
                cache = nombres_hechos[clave]
                return ast.IfExp(
                    ast.Compare(ast.Name(cache, ast.Load()), [ast.Is()], [ast.Name(centinela, ast.Load())]),
                    ast.NamedExpr(ast.Name(cache, ast.Store()), nodo),
                    ast.Name(cache, ast.Load()))

        for parte in partes:
            for i, sentencia in enumerate(parte):
                parte[i] = Cambiar().visit(sentencia)
        if isinstance(bucle, ast.While):
            bucle.test = partes[-1][0].value
        if nombres_hechos:
            pos = fn.body.index(bucle)
            fn.body[pos:pos] = [ast.Assign([ast.Name(n, ast.Store())], ast.Name(centinela, ast.Load()))
                                for n in nombres_hechos.values()]
            if not any(isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == centinela
                                                          for t in n.targets) for n in fn.body):
                _precalcular(fn, [ast.Assign([ast.Name(centinela, ast.Store())],
                                             ast.Call(ast.Name("object", ast.Load()), [], []))])
            cambiado = True
    return cambiado


_SALTOS = (ast.Continue, ast.Break, ast.Return, ast.Raise, ast.Try, ast.With, ast.Yield, ast.YieldFrom)


def _bucle_de_indices(bucle: ast.AST) -> Optional[Tuple[str, str]]:
    """`for i in range(len(L))` → (i, L)."""
    if not (isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse):
        return None
    it = bucle.iter
    if (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "range" and len(it.args) == 1
            and isinstance(it.args[0], ast.Call) and isinstance(it.args[0].func, ast.Name)
            and it.args[0].func.id == "len" and len(it.args[0].args) == 1 and isinstance(it.args[0].args[0], ast.Name)):
        return bucle.target.id, it.args[0].args[0].id
    return None


def _es_i_mas_1(nodo: ast.AST, i: str) -> bool:
    return (isinstance(nodo, ast.BinOp) and isinstance(nodo.op, ast.Add) and isinstance(nodo.left, ast.Name)
            and nodo.left.id == i and isinstance(nodo.right, ast.Constant) and nodo.right.value == 1)


def _es_prefijo(nodo: ast.AST, lista: str, i: str) -> bool:
    """`L[:i + 1]`."""
    return (isinstance(nodo, ast.Subscript) and isinstance(nodo.value, ast.Name) and nodo.value.id == lista
            and isinstance(nodo.slice, ast.Slice) and nodo.slice.lower is None and nodo.slice.step is None
            and nodo.slice.upper is not None and _es_i_mas_1(nodo.slice.upper, i))


def _evaluadas_siempre(sentencia: ast.stmt) -> List[ast.AST]:
    """Subexpresiones que se evalúan SIEMPRE que se ejecuta la sentencia (ni ramas, ni `and`/`or`, ni ámbitos)."""
    if isinstance(sentencia, (ast.Assign, ast.AugAssign, ast.Expr)):
        raices = [sentencia.value]
    elif isinstance(sentencia, ast.If):
        raices = [sentencia.test]
    else:
        return []
    salida: List[ast.AST] = []
    pila = list(raices)
    while pila:
        n = pila.pop()
        salida.append(n)
        if isinstance(n, (ast.IfExp, ast.BoolOp, ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp,
                          ast.GeneratorExp)):
            continue
        pila.extend(ast.iter_child_nodes(n))
    return salida


def prefijo_corriente(fn: ast.FunctionDef) -> bool:
    """En `for i in range(len(L))` (L e i sin cambios), lo que recorre el prefijo entero en cada vuelta pasa a llevarse
    como acumulador corriente, con exactamente las mismas operaciones en el mismo orden:

    - `t = 0` + `for j in range(i + 1): t += L[j]` → `_suma_L = _suma_L + L[i]` + `t = _suma_L` (cuadrático → lineal);
    - `max(L[:i + 1])` / `min(...)` → `(_max_L := L[i] if i == 0 else max(_max_L, L[i]))`.

    `sum(L[:i + 1])` NO: desde Python 3.12 `sum` de flotantes compensa el redondeo y una suma corriente daría otro
    número. Solo se toca lo que se ejecuta en TODAS las vueltas (nada de `continue`/`break`/`return`/`try` antes, ni
    dentro de un `if`), para que el acumulador vea cada elemento una vez y en orden."""
    cambiado = False
    for bucle in list(fn.body):
        datos = _bucle_de_indices(bucle)
        if datos is None:
            continue
        i, lista = datos
        if not _no_cambia(fn, lista) or any(isinstance(n, ast.Name) and n.id == i and isinstance(n.ctx, ast.Store)
                                            for s in bucle.body for n in ast.walk(s)):
            continue
        antes_del_bucle: List[ast.stmt] = []
        k = 0
        while k < len(bucle.body):
            s = bucle.body[k]
            sig = bucle.body[k + 1] if k + 1 < len(bucle.body) else None
            # (1) suma interior del prefijo
            if (isinstance(s, ast.Assign) and len(s.targets) == 1 and isinstance(s.targets[0], ast.Name)
                    and isinstance(s.value, ast.Constant) and type(s.value.value) in (int, float)
                    and isinstance(sig, ast.For) and isinstance(sig.target, ast.Name) and not sig.orelse
                    and isinstance(sig.iter, ast.Call) and isinstance(sig.iter.func, ast.Name)
                    and sig.iter.func.id == "range" and len(sig.iter.args) == 1 and _es_i_mas_1(sig.iter.args[0], i)
                    and len(sig.body) == 1 and isinstance(sig.body[0], ast.AugAssign)
                    and isinstance(sig.body[0].op, ast.Add) and isinstance(sig.body[0].target, ast.Name)
                    and sig.body[0].target.id == s.targets[0].id
                    and isinstance(sig.body[0].value, ast.Subscript) and isinstance(sig.body[0].value.value, ast.Name)
                    and sig.body[0].value.value.id == lista and isinstance(sig.body[0].value.slice, ast.Name)
                    and sig.body[0].value.slice.id == sig.target.id
                    and not any(isinstance(n, ast.Name) and n.id == sig.target.id
                                for otra in fn.body for n in ast.walk(otra) if otra is not bucle)
                    and not any(isinstance(n, ast.Name) and n.id == sig.target.id
                                for otra in bucle.body if otra is not sig for n in ast.walk(otra))):
                acc = f"_suma_{lista}"
                t = s.targets[0].id
                antes_del_bucle.append(ast.Assign([ast.Name(acc, ast.Store())], ast.Constant(s.value.value)))
                bucle.body[k:k + 2] = [
                    ast.Assign([ast.Name(acc, ast.Store())],
                               ast.BinOp(ast.Name(acc, ast.Load()), ast.Add(),
                                         ast.Subscript(ast.Name(lista, ast.Load()), ast.Name(i, ast.Load()),
                                                       ast.Load()))),
                    ast.Assign([ast.Name(t, ast.Store())], ast.Name(acc, ast.Load()))]
                cambiado = True
                k += 2
                continue
            # (2) max/min del prefijo
            for n in _evaluadas_siempre(s):
                if (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("max", "min")
                        and len(n.args) == 1 and not n.keywords and _es_prefijo(n.args[0], lista, i)):
                    f = n.func.id
                    acc = f"_{f}_{lista}"
                    elemento = ast.Subscript(ast.Name(lista, ast.Load()), ast.Name(i, ast.Load()), ast.Load())
                    valor = ast.IfExp(
                        ast.Compare(ast.Name(i, ast.Load()), [ast.Eq()], [ast.Constant(0)]), elemento,
                        ast.Call(ast.Name(f, ast.Load()), [ast.Name(acc, ast.Load()), copy.deepcopy(elemento)], []))
                    nuevo = ast.NamedExpr(ast.Name(acc, ast.Store()), valor)
                    n.func, n.args = ast.Name("_identidad_", ast.Load()), [nuevo]
                    if not any(isinstance(a, ast.Assign) and a.targets[0].id == acc for a in antes_del_bucle
                               if isinstance(a.targets[0], ast.Name)):
                        antes_del_bucle.append(ast.Assign([ast.Name(acc, ast.Store())], ast.Constant(None)))
                    cambiado = True
            if any(isinstance(x, _SALTOS) for x in ast.walk(s)):
                break  # lo que viene después puede no ejecutarse en todas las vueltas
            k += 1
        if antes_del_bucle:
            pos = fn.body.index(bucle)
            fn.body[pos:pos] = antes_del_bucle
    # Las llamadas marcadas como `_identidad_(x)` se sustituyen por `x` (el `:=` va entre paréntesis al imprimir).
    for padre in ast.walk(fn):
        for campo, valor in ast.iter_fields(padre):
            hijos = valor if isinstance(valor, list) else [valor]
            for j, n in enumerate(hijos):
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "_identidad_":
                    if isinstance(valor, list):
                        valor[j] = n.args[0]
                    else:
                        setattr(padre, campo, n.args[0])
    return cambiado


def _rebanada_de(valor: ast.AST, lista: str, i: str) -> Optional[str]:
    """`L[:i]` → "izq"; `L[i + 1:]` → "der"; otra cosa → None."""
    if not (isinstance(valor, ast.Subscript) and isinstance(valor.value, ast.Name) and valor.value.id == lista
            and isinstance(valor.slice, ast.Slice) and valor.slice.step is None):
        return None
    a, b = valor.slice.lower, valor.slice.upper
    if a is None and isinstance(b, ast.Name) and b.id == i:
        return "izq"
    if b is None and a is not None and _es_i_mas_1(a, i):
        return "der"
    return None


def rebanadas_a_indices(fn: ast.FunctionDef) -> bool:
    """`for i in range(len(L))` con `izq = L[:i]` / `der = L[i + 1:]` usadas solo con `len(...)`, `[k]`, `[-k]` o
    `[len(...) - k]`: se leen de L por índice en vez de copiar la lista en cada vuelta (O(n²) → O(n)). Añadida el
    2026-12-15 por `pico`, atascado desde noviembre."""
    cambiado = False
    for bucle in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        par = _bucle_de_indices(bucle)
        if not par:
            continue
        i, lista = par
        reasignados = {t.id for n in ast.walk(bucle) if n is not bucle and isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.For, ast.NamedExpr))
                       for objetivo in (n.targets if isinstance(n, ast.Assign) else [n.target])
                       for t in ast.walk(objetivo) if isinstance(t, ast.Name)}
        if lista in reasignados or i in reasignados or any(isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
                                       and n.value.id == lista for n in ast.walk(bucle)):
            continue  # la lista o su contenido podrían cambiar dentro del bucle
        progreso = True
        while progreso:  # cada cambio copia el resto del cuerpo: se vuelve a recorrer
            progreso = False
            for sentencia in list(bucle.body):
                if not (isinstance(sentencia, ast.Assign) and len(sentencia.targets) == 1
                        and isinstance(sentencia.targets[0], ast.Name)):
                    continue
                v = sentencia.targets[0].id
                lado = _rebanada_de(sentencia.value, lista, i)
                asignaciones = sum(isinstance(t, ast.Name) and t.id == v and isinstance(t.ctx, ast.Store)
                                   for t in ast.walk(fn))
                if lado is None or asignaciones != 1 or v in (i, lista):
                    continue
                pos = bucle.body.index(sentencia)
                resto = copy.deepcopy(bucle.body[pos + 1:])

                def L(indice: ast.expr) -> ast.expr:
                    return ast.Subscript(ast.Name(lista, ast.Load()), indice, ast.Load())

                def k_negativo(nodo: ast.AST) -> Optional[int]:
                    if isinstance(nodo, ast.UnaryOp) and isinstance(nodo.op, ast.USub) \
                            and isinstance(nodo.operand, ast.Constant) and type(nodo.operand.value) is int:
                        return nodo.operand.value
                    if isinstance(nodo, ast.BinOp) and isinstance(nodo.op, ast.Sub) and _es_len_de(nodo.left, v) \
                            and isinstance(nodo.right, ast.Constant) and type(nodo.right.value) is int:
                        return nodo.right.value
                    return None

                def _es_len_de(nodo: ast.AST, nombre: str) -> bool:
                    return (isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id == "len"
                            and len(nodo.args) == 1 and not nodo.keywords and isinstance(nodo.args[0], ast.Name)
                            and nodo.args[0].id == nombre)

                class Cambiar(ast.NodeTransformer):
                    def visit_Call(self, nodo):
                        if _es_len_de(nodo, v):
                            if lado == "izq":
                                return ast.Name(i, ast.Load())
                            return ast.BinOp(ast.BinOp(ast.Call(ast.Name("len", ast.Load()), [ast.Name(lista, ast.Load())],
                                                                []), ast.Sub(), ast.Name(i, ast.Load())),
                                             ast.Sub(), ast.Constant(1))
                        return self.generic_visit(nodo)

                    def visit_Subscript(self, nodo):
                        if not (isinstance(nodo.value, ast.Name) and nodo.value.id == v
                                and isinstance(nodo.ctx, ast.Load)):
                            return self.generic_visit(nodo)
                        k = nodo.slice
                        neg = k_negativo(k)
                        if neg is not None and neg >= 1:
                            if lado == "izq":
                                return L(ast.BinOp(ast.Name(i, ast.Load()), ast.Sub(), ast.Constant(neg)))
                            return L(ast.UnaryOp(ast.USub(), ast.Constant(neg)))
                        if isinstance(k, ast.Constant) and type(k.value) is int and k.value >= 0:
                            if lado == "izq":
                                return L(ast.Constant(k.value))
                            return L(ast.BinOp(ast.Name(i, ast.Load()), ast.Add(), ast.Constant(1 + k.value)))
                        return self.generic_visit(nodo)

                def no_vacia() -> ast.expr:
                    if lado == "izq":
                        return ast.Compare(ast.Name(i, ast.Load()), [ast.Gt()], [ast.Constant(0)])
                    return ast.Compare(ast.Name(i, ast.Load()), [ast.Lt()], [ast.BinOp(
                        ast.Call(ast.Name("len", ast.Load()), [ast.Name(lista, ast.Load())], []), ast.Sub(),
                        ast.Constant(1))])

                def en_condicion(nodo: ast.expr) -> ast.expr:
                    """Solo donde se usa como verdad (if, while, not, y los `and`/`or` de una condición), una lista y
                    su "no está vacía" valen lo mismo."""
                    if isinstance(nodo, ast.Name) and nodo.id == v:
                        return no_vacia()
                    if isinstance(nodo, ast.BoolOp):
                        nodo.values = [en_condicion(x) for x in nodo.values]
                    elif isinstance(nodo, ast.UnaryOp) and isinstance(nodo.op, ast.Not):
                        nodo.operand = en_condicion(nodo.operand)
                    return nodo

                for x in resto:
                    for n in ast.walk(x):
                        if isinstance(n, (ast.If, ast.While, ast.IfExp, ast.Assert)):
                            n.test = en_condicion(n.test)
                        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
                            n.operand = en_condicion(n.operand)
                        elif isinstance(n, ast.comprehension):
                            n.ifs = [en_condicion(c) for c in n.ifs]
                resto = [Cambiar().visit(x) for x in resto]
                if any(isinstance(n, ast.Name) and n.id == v for x in resto for n in ast.walk(x)):
                    continue  # se usa de otra forma (iterar, pasarla a una función...): la copia hace falta
                fuera = sum(isinstance(n, ast.Name) and n.id == v for n in ast.walk(fn)) \
                    - sum(isinstance(n, ast.Name) and n.id == v for n in ast.walk(bucle))
                if fuera:
                    continue  # se usa después del bucle: hay que conservar la última copia
                bucle.body[pos:] = resto
                cambiado = progreso = True
                break
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def _es_L_en(nodo: ast.AST, lista: str, j: str, mas: int) -> bool:
    """`L[j]` (mas=0) o `L[j + 1]` (mas=1)."""
    if not (isinstance(nodo, ast.Subscript) and isinstance(nodo.value, ast.Name) and nodo.value.id == lista):
        return False
    k = nodo.slice
    if mas == 0:
        return isinstance(k, ast.Name) and k.id == j
    return _es_i_mas_1(k, j)


def _intercambio(cuerpo: List[ast.stmt], lista: str, j: str) -> Tuple[bool, Optional[str]]:
    """¿El cuerpo solo intercambia L[j] y L[j + 1] (y quizá pone una bandera a True)? → (sí, bandera)."""
    bandera = None
    resto = []
    for st in cuerpo:
        if (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                and isinstance(st.value, ast.Constant) and st.value.value is True):
            bandera = st.targets[0].id
        else:
            resto.append(st)
    if len(resto) == 1:
        st = resto[0]
        ok = (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Tuple)
              and isinstance(st.value, ast.Tuple) and len(st.targets[0].elts) == 2 and len(st.value.elts) == 2
              and _es_L_en(st.targets[0].elts[0], lista, j, 0) and _es_L_en(st.targets[0].elts[1], lista, j, 1)
              and _es_L_en(st.value.elts[0], lista, j, 1) and _es_L_en(st.value.elts[1], lista, j, 0))
        return ok, bandera
    if len(resto) == 3 and all(isinstance(x, ast.Assign) and len(x.targets) == 1 for x in resto):
        a, b, c = resto
        t = a.targets[0]
        ok = (isinstance(t, ast.Name) and _es_L_en(a.value, lista, j, 0)
              and _es_L_en(b.targets[0], lista, j, 0) and _es_L_en(b.value, lista, j, 1)
              and _es_L_en(c.targets[0], lista, j, 1) and isinstance(c.value, ast.Name) and c.value.id == t.id)
        return ok, bandera
    return False, None


def _clave_de_comparacion(test: ast.AST, lista: str, j: str) -> Optional[Tuple[Optional[ast.expr], bool]]:
    """`E(L[j]) > E(L[j + 1])` → (E como lambda o None si E es la identidad, descendente=False); `<` → descendente."""
    if not (isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], (ast.Gt, ast.Lt))):
        return None
    izq, der = test.left, test.comparators[0]
    descendente = isinstance(test.ops[0], ast.Lt)
    marca = "_x_clave"

    def sustituir(expr: ast.expr, mas: int) -> Optional[ast.expr]:
        expr = copy.deepcopy(expr)
        vistos = []

        class S(ast.NodeTransformer):
            def visit_Subscript(self, nodo):
                if _es_L_en(nodo, lista, j, mas):
                    vistos.append(1)
                    return ast.Name(marca, ast.Load())
                return self.generic_visit(nodo)

        expr = S().visit(expr)
        if len(vistos) != 1 or _usa(expr, j) or _usa(expr, lista):
            return None
        return expr

    a, b = sustituir(izq, 0), sustituir(der, 1)
    if a is None or b is None:
        a, b = sustituir(izq, 1), sustituir(der, 0)  # `L[j + 1] < L[j]` es lo mismo que `L[j] > L[j + 1]`
        descendente = not descendente
        if a is None or b is None:
            return None
    if ast.dump(a) != ast.dump(b):
        return None
    if isinstance(a, ast.Name) and a.id == marca:
        return None, descendente
    if any(isinstance(n, ast.Attribute)
           or (isinstance(n, ast.Call) and not (isinstance(n.func, ast.Name) and n.func.id in _PURAS_CLAVE))
           for n in ast.walk(a)):
        return None  # solo claves sin efectos: len(x), abs(x), x[0], -x...
    return ast.Lambda(ast.arguments([], [ast.arg(marca)], None, [], [], None, []), a), descendente


_PURAS_CLAVE = {"len", "abs", "str", "int", "float", "sum", "min", "max", "tuple", "sorted"}


def _sort(lista: str, clave: Optional[ast.expr], descendente: bool) -> ast.stmt:
    """`L.sort(...)`. Con clave, solo si hay 2 o más: `sort` evalúa la clave aunque haya un solo elemento y la burbuja
    no compara nada (con `int` sobre `["a"]`, ValueError en vez de nada). Con 2 o más, la primera pasada de la burbuja
    evalúa la clave de todos, en el mismo orden que `sort`."""
    kws = ([ast.keyword("key", clave)] if clave is not None else []) + \
        ([ast.keyword("reverse", ast.Constant(True))] if descendente else [])
    orden = ast.Expr(ast.Call(ast.Attribute(ast.Name(lista, ast.Load()), "sort", ast.Load()), [], kws))
    if clave is None:
        return orden
    return ast.If(ast.Compare(ast.Call(ast.Name("len", ast.Load()), [ast.Name(lista, ast.Load())], []),
                              [ast.Gt()], [ast.Constant(1)]), [orden], [])


def _es_len_menos(nodo: ast.AST, lista: str, alias: Set[str], j_resta: Optional[str] = None) -> bool:
    """`len(L) - 1`, `n - 1`, `len(L) - 1 - i`, `n - i - 1`... (alias: nombres que valen len(L))."""
    def base(x):
        return (isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id == "len" and len(x.args) == 1
                and isinstance(x.args[0], ast.Name) and x.args[0].id == lista) or (isinstance(x, ast.Name)
                                                                                  and x.id in alias)
    partes = []
    while isinstance(nodo, ast.BinOp) and isinstance(nodo.op, ast.Sub):
        partes.append(nodo.right)
        nodo = nodo.left
    if not base(nodo):
        return False
    unos = sum(isinstance(p, ast.Constant) and p.value == 1 for p in partes)
    otros = [p for p in partes if not (isinstance(p, ast.Constant) and p.value == 1)]
    if unos != 1:
        return False
    if j_resta is None:
        return not otros
    return not otros or (len(otros) == 1 and isinstance(otros[0], ast.Name) and otros[0].id == j_resta)


def burbuja_a_sort(fn: ast.FunctionDef) -> bool:
    """Ordenación de burbuja a mano (con bandera `while cambiado` o con dos `for`) → `L.sort(...)`: mismo orden
    estable, O(n log n) en vez de O(n²)."""
    cambiado = False
    for padre in list(ast.walk(fn)):
        for campo in ("body", "orelse"):
            cuerpo = getattr(padre, campo, None)
            if not isinstance(cuerpo, list):
                continue
            k = 0
            while k < len(cuerpo):
                st = cuerpo[k]
                nuevo = _burbuja(fn, st)
                if nuevo is not None:
                    cuerpo[k:k + 1] = nuevo
                    cambiado = True
                k += 1
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def _burbuja(fn: ast.FunctionDef, st: ast.stmt) -> Optional[List[ast.stmt]]:
    def alias_de(lista: str) -> Set[str]:
        asignaciones = [n for n in ast.walk(fn) if isinstance(n, (ast.Assign, ast.AugAssign, ast.For))
                        and any(isinstance(t, ast.Name) for t in ast.walk(
                            n.targets[0] if isinstance(n, ast.Assign) else n.target))]
        salida = set()
        for n in asignaciones:
            if (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
                    and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name)
                    and n.value.func.id == "len" and len(n.value.args) == 1 and isinstance(n.value.args[0], ast.Name)
                    and n.value.args[0].id == lista):
                nombre = n.targets[0].id
                if sum(isinstance(m, ast.Name) and m.id == nombre and isinstance(m.ctx, ast.Store)
                       for m in ast.walk(fn)) == 1:
                    salida.add(nombre)
        return salida

    def interior(bucle: ast.AST, j_resta: Optional[str]) -> Optional[Tuple[str, str, Optional[str], ast.If]]:
        if not (isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse):
            return None
        it = bucle.iter
        if not (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "range"
                and len(it.args) == 1):
            return None
        j, si = bucle.target.id, bucle.body[0]
        # La lista que se ordena es la indexada con j; otra lista fija puede formar parte de la clave (`M[L[j]]`).
        listas = {n.value.id for n in ast.walk(si.test) if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name)
                  and _usa(n.slice, j) and not any(isinstance(m, ast.Subscript) for m in ast.walk(n.slice))}
        otras = {n.value.id for n in ast.walk(si.test) if isinstance(n, ast.Subscript)
                 and isinstance(n.value, ast.Name)} - listas
        if len(listas) != 1 or any(not _fija(fn, o) for o in otras):
            return None
        lista = listas.pop()
        if not _es_len_menos(it.args[0], lista, alias_de(lista), j_resta):
            return None
        ok, bandera = _intercambio(si.body, lista, j)
        return (j, lista, bandera, si) if ok else None

    # Forma 1: while bandera: bandera = False; for j in range(len(L) - 1): if ...: intercambio; bandera = True
    if (isinstance(st, ast.While) and isinstance(st.test, ast.Name) and not st.orelse and len(st.body) == 2
            and isinstance(st.body[0], ast.Assign) and len(st.body[0].targets) == 1
            and isinstance(st.body[0].targets[0], ast.Name) and st.body[0].targets[0].id == st.test.id
            and isinstance(st.body[0].value, ast.Constant) and st.body[0].value.value is False):
        datos = interior(st.body[1], None)
        if datos and datos[2] == st.test.id:
            j, lista, bandera, si = datos
            clave = _clave_de_comparacion(si.test, lista, j)
            if clave is not None and not _fuera_de(fn, st, {j}):
                return [_sort(lista, *clave), ast.Assign([ast.Name(bandera, ast.Store())], ast.Constant(False))]
        return None
    # Forma 2: for i in range(n): for j in range(n - 1 - i): if ...: intercambio
    if (isinstance(st, ast.For) and isinstance(st.target, ast.Name) and not st.orelse and len(st.body) == 1
            and isinstance(st.iter, ast.Call) and isinstance(st.iter.func, ast.Name) and st.iter.func.id == "range"
            and len(st.iter.args) == 1):
        i = st.target.id
        datos = interior(st.body[0], i)
        if datos and datos[2] is None:
            j, lista, _, si = datos
            n = st.iter.args[0]
            vueltas_ok = (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "len"
                          and len(n.args) == 1 and isinstance(n.args[0], ast.Name) and n.args[0].id == lista) or \
                (isinstance(n, ast.Name) and n.id in alias_de(lista)) or _es_len_menos(n, lista, alias_de(lista))
            clave = _clave_de_comparacion(si.test, lista, j)
            if vueltas_ok and clave is not None and not _fuera_de(fn, st, {i, j}):
                return [_sort(lista, *clave)]
        return _intercambio_ij(fn, st, alias_de)
    return None


def _intercambio_ij(fn: ast.FunctionDef, st: ast.For, alias_de) -> Optional[List[ast.stmt]]:
    """`for i in range(n): for j in range(i + 1, n): if L[j] > L[i]: L[i], L[j] = L[j], L[i]` (ordenación por
    intercambio: no estable, así que solo sin clave, comparando los elementos mismos) → `L.sort(reverse=True)`."""
    i = st.target.id
    if not (len(st.body) == 1 and isinstance(st.body[0], ast.For)):
        return None
    interior = st.body[0]
    if not (isinstance(interior.target, ast.Name) and not interior.orelse and len(interior.body) == 1
            and isinstance(interior.body[0], ast.If) and not interior.body[0].orelse):
        return None
    j, si = interior.target.id, interior.body[0]
    it = interior.iter
    if not (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "range" and len(it.args) == 2
            and _es_i_mas_1(it.args[0], i)):
        return None
    test = si.test
    if not (isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], (ast.Gt, ast.Lt))):
        return None
    izq, der = test.left, test.comparators[0]
    if not (isinstance(izq, ast.Subscript) and isinstance(der, ast.Subscript) and isinstance(izq.value, ast.Name)
            and isinstance(der.value, ast.Name) and izq.value.id == der.value.id):
        return None
    lista = izq.value.id
    ii = {getattr(izq.slice, "id", None), getattr(der.slice, "id", None)}
    if ii != {i, j}:
        return None
    alias = alias_de(lista)

    def es_n(x):
        return (isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id == "len" and len(x.args) == 1
                and isinstance(x.args[0], ast.Name) and x.args[0].id == lista) or (isinstance(x, ast.Name)
                                                                                  and x.id in alias)
    if not (es_n(st.iter.args[0]) and es_n(it.args[1])):
        return None
    cuerpo = si.body
    ok = (len(cuerpo) == 1 and isinstance(cuerpo[0], ast.Assign) and len(cuerpo[0].targets) == 1
          and isinstance(cuerpo[0].targets[0], ast.Tuple) and isinstance(cuerpo[0].value, ast.Tuple)
          and [getattr(getattr(e, "slice", None), "id", None) for e in cuerpo[0].targets[0].elts] in ([i, j], [j, i])
          and [getattr(getattr(e, "slice", None), "id", None) for e in cuerpo[0].value.elts]
          == list(reversed([getattr(getattr(e, "slice", None), "id", None) for e in cuerpo[0].targets[0].elts]))
          and all(isinstance(e, ast.Subscript) and isinstance(e.value, ast.Name) and e.value.id == lista
                  for e in cuerpo[0].targets[0].elts + cuerpo[0].value.elts))
    if not ok or _fuera_de(fn, st, {i, j}):
        return None
    # Se intercambia cuando L[j] (posterior) "gana" a L[i]: con `L[j] > L[i]` queda de mayor a menor.
    posterior_mayor = (getattr(izq.slice, "id", None) == j) == isinstance(test.ops[0], ast.Gt)
    return [_sort(lista, None, posterior_mayor)]


def _fuera_de(fn: ast.FunctionDef, bloque: ast.AST, nombres: Set[str]) -> bool:
    """¿Se usa alguno de `nombres` fuera de `bloque` sin volver a definirlo en otro bucle?"""
    cubiertos = {id(x) for otro in ast.walk(fn) if isinstance(otro, ast.For) and isinstance(otro.target, ast.Name)
                 and otro.target.id in nombres for x in ast.walk(otro)} | {id(x) for x in ast.walk(bloque)}
    # Una comprensión que define el nombre tiene su propio ámbito (salvo el primer iterable, que se evalúa fuera).
    for c in ast.walk(fn):
        if isinstance(c, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)) and any(
                isinstance(t, ast.Name) and t.id in nombres for g in c.generators for t in ast.walk(g.target)):
            fuera = {id(x) for x in ast.walk(c.generators[0].iter)}
            cubiertos |= {id(x) for x in ast.walk(c) if id(x) not in fuera}
    # Redefinido después en el cuerpo principal (`i = max(a, 0)`, sin leer el valor viejo): desde ahí, otro valor.
    pos = next((k for k, st in enumerate(fn.body) if any(x is bloque for x in ast.walk(st))), None)
    if pos is not None:
        for nombre in nombres:
            for k in range(pos + 1, len(fn.body)):
                st = fn.body[k]
                if (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                        and st.targets[0].id == nombre and not _usa(st.value, nombre)):
                    cubiertos |= {id(x) for resto in fn.body[k:] for x in ast.walk(resto)
                                  if isinstance(x, ast.Name) and x.id == nombre}
                    break
    return any(isinstance(n, ast.Name) and n.id in nombres and id(n) not in cubiertos for n in ast.walk(fn))


def _no_vacia_texto(test: ast.AST, nombre: str) -> bool:
    """`t != ''`, `t` a secas, `len(t) > 0`, `len(t) != 0`."""
    if isinstance(test, ast.Name):
        return test.id == nombre
    if isinstance(test, ast.Compare) and len(test.ops) == 1:
        izq, der, op = test.left, test.comparators[0], test.ops[0]
        if isinstance(izq, ast.Name) and izq.id == nombre and isinstance(op, ast.NotEq) \
                and isinstance(der, ast.Constant) and der.value == "":
            return True
        es_len = (isinstance(izq, ast.Call) and isinstance(izq.func, ast.Name) and izq.func.id == "len"
                  and len(izq.args) == 1 and isinstance(izq.args[0], ast.Name) and izq.args[0].id == nombre)
        return es_len and isinstance(der, ast.Constant) and der.value == 0 and isinstance(op, (ast.Gt, ast.NotEq))
    return False


def _es_asignacion(st: ast.AST, nombre: str, valor) -> bool:
    return (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
            and st.targets[0].id == nombre and isinstance(st.value, (ast.Constant, ast.List))
            and (ast.dump(st.value) == ast.dump(ast.List([], ast.Load())) if valor == [] else
                 isinstance(st.value, ast.Constant) and st.value.value == valor))


def _es_volcado(st: ast.AST, lista: str, actual: str) -> bool:
    """`if actual != '': lista.append(actual)` (con o sin `actual = ''` detrás)."""
    if not (isinstance(st, ast.If) and not st.orelse and _no_vacia_texto(st.test, actual) and 1 <= len(st.body) <= 2):
        return False
    a = st.body[0]
    ok = (isinstance(a, ast.Expr) and isinstance(a.value, ast.Call) and isinstance(a.value.func, ast.Attribute)
          and a.value.func.attr == "append" and isinstance(a.value.func.value, ast.Name)
          and a.value.func.value.id == lista and len(a.value.args) == 1 and isinstance(a.value.args[0], ast.Name)
          and a.value.args[0].id == actual)
    return ok and (len(st.body) == 1 or _es_asignacion(st.body[1], actual, ""))


def separar_a_mano(fn: ast.FunctionDef) -> bool:
    """`palabras = []; actual = ''; for c in texto: if c.isspace(): <volcar> else: actual += c; <volcar>`
    → `palabras = texto.split()` (misma definición de espacio que `str.isspace`)."""
    cambiado = False
    for padre in list(ast.walk(fn)):
        cuerpo = getattr(padre, "body", None)
        if not isinstance(cuerpo, list):
            continue
        k = 0
        while k + 3 < len(cuerpo):
            a, b, bucle, fin = cuerpo[k:k + 4]
            nombres = {}
            for st in (a, b):
                if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
                    if _es_asignacion(st, st.targets[0].id, []):
                        nombres["lista"] = st.targets[0].id
                    elif _es_asignacion(st, st.targets[0].id, ""):
                        nombres["actual"] = st.targets[0].id
            lista, actual = nombres.get("lista"), nombres.get("actual")
            ok = (lista and actual and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name)
                  and isinstance(bucle.iter, ast.Name) and not bucle.orelse and len(bucle.body) == 1
                  and isinstance(bucle.body[0], ast.If) and _es_volcado(fin, lista, actual))
            if ok:
                c, texto, si = bucle.target.id, bucle.iter.id, bucle.body[0]
                ok = (isinstance(si.test, ast.Call) and isinstance(si.test.func, ast.Attribute)
                      and si.test.func.attr == "isspace" and not si.test.args
                      and isinstance(si.test.func.value, ast.Name) and si.test.func.value.id == c
                      and len(si.body) == 1 and _es_volcado(si.body[0], lista, actual) and len(si.body[0].body) == 2
                      and len(si.orelse) == 1)
                if ok:
                    suma = si.orelse[0]
                    ok = (isinstance(suma, ast.AugAssign) and isinstance(suma.op, ast.Add)
                          and isinstance(suma.target, ast.Name) and suma.target.id == actual
                          and isinstance(suma.value, ast.Name) and suma.value.id == c) or \
                         (isinstance(suma, ast.Assign) and len(suma.targets) == 1
                          and isinstance(suma.targets[0], ast.Name) and suma.targets[0].id == actual
                          and isinstance(suma.value, ast.BinOp) and isinstance(suma.value.op, ast.Add)
                          and isinstance(suma.value.left, ast.Name) and suma.value.left.id == actual
                          and isinstance(suma.value.right, ast.Name) and suma.value.right.id == c)
                # Fuera del trozo, `actual` y la variable del bucle no se usan: su valor final no importa.
                ok = ok and not _fuera_de(fn, ast.Module(body=[a, b, bucle, fin], type_ignores=[]), {actual, c})
            if ok:
                cuerpo[k:k + 4] = [ast.Assign([ast.Name(lista, ast.Store())], ast.Call(
                    ast.Attribute(ast.Name(texto, ast.Load()), "split", ast.Load()), [], []))]
                cambiado = True
            k += 1
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def _listas_seguras(fn: ast.FunctionDef) -> Set[str]:
    """Nombres que siempre valen una lista: parámetros anotados `list`/`List`, o locales asignados solo con `[]`,
    `list(...)`, `sorted(...)`, `x.split(...)` o una lista por comprensión."""
    salida = {a.arg for a in fn.args.args + fn.args.kwonlyargs + fn.args.posonlyargs
              if _anotacion_base(a.annotation) in ("list", "List")}
    asignaciones: Dict[str, List[ast.AST]] = {}
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign):
            for t in n.targets:
                for x in ast.walk(t):
                    if isinstance(x, ast.Name):
                        asignaciones.setdefault(x.id, []).append(n.value if isinstance(t, ast.Name) else None)
        elif isinstance(n, (ast.AugAssign, ast.AnnAssign, ast.For, ast.NamedExpr)):
            for x in ast.walk(n.target):
                if isinstance(x, ast.Name):
                    asignaciones.setdefault(x.id, []).append(None)

    def es_lista(v):
        return isinstance(v, (ast.List, ast.ListComp)) or (
            isinstance(v, ast.Call) and ((isinstance(v.func, ast.Name) and v.func.id in ("list", "sorted"))
                                         or (isinstance(v.func, ast.Attribute) and v.func.attr == "split")))
    for nombre, valores in asignaciones.items():
        if all(v is not None and es_lista(v) for v in valores):
            salida.add(nombre)
        elif nombre in salida:
            salida.discard(nombre)
    return salida


def conteo_a_count(fn: ast.FunctionDef) -> bool:
    """`c = 0` + `for y in L: if y == x: c += 1` → `c = L.count(x)` cuando L es seguro una lista (para una cadena,
    `count` contaría subcadenas). Complementa a `conteo_interior` cuando L no se puede precalcular al principio.
    También con una cadena `str` si x es seguro UN carácter (`T[k]` de otra `str`, o una constante de largo 1)."""
    listas = _listas_seguras(fn)
    textos = {a.arg for a in fn.args.args + fn.args.kwonlyargs
              if _anotacion_base(a.annotation) == "str" and _no_cambia(fn, a.arg)}

    def un_caracter(x: ast.AST) -> bool:
        return ((isinstance(x, ast.Constant) and isinstance(x.value, str) and len(x.value) == 1)
                or (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id in textos
                    and not isinstance(x.slice, ast.Slice)))
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        k = 0
        while k + 1 < len(cuerpo):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            ok = (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                  and isinstance(ini.value, ast.Constant) and type(ini.value.value) is int and ini.value.value == 0
                  and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name)
                  and isinstance(bucle.iter, ast.Name) and bucle.iter.id in listas | textos and not bucle.orelse
                  and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse
                  and len(bucle.body[0].body) == 1 and isinstance(bucle.body[0].test, ast.Compare))
            if ok:
                c, y, si = ini.targets[0].id, bucle.target.id, bucle.body[0]
                test, suma = si.test, si.body[0]
                lados = [test.left, *test.comparators]
                otros = [x for x in lados if not (isinstance(x, ast.Name) and x.id == y)]
                ok = (len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq) and len(otros) == 1
                      and not _usa(otros[0], y) and not _usa(otros[0], c)
                      and all(isinstance(n, (ast.Name, ast.Constant, ast.Load, ast.Subscript, ast.Attribute))
                              for n in ast.walk(otros[0]))
                      and isinstance(suma, ast.AugAssign) and isinstance(suma.op, ast.Add)
                      and isinstance(suma.target, ast.Name) and suma.target.id == c
                      and isinstance(suma.value, ast.Constant) and suma.value.value == 1
                      and not _fuera_de(fn, bucle, {y})
                      and (bucle.iter.id in listas or un_caracter(otros[0])))
                if ok:
                    cuerpo[k:k + 2] = [ast.Assign([ast.Name(c, ast.Store())], ast.Call(ast.Attribute(
                        ast.Name(bucle.iter.id, ast.Load()), "count", ast.Load()), [otros[0]], []))]
                    cambiado = True
            k += 1
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def _es_rango_puro(nodo: ast.AST) -> bool:
    """`range(...)` con argumentos puros (se evalúan igual una vez que otra)."""
    return (isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id == "range"
            and 1 <= len(nodo.args) <= 3 and not nodo.keywords and all(_expresion_pura(x) for x in nodo.args))


def largo_a_mano(fn: ast.FunctionDef) -> bool:
    """`n = 0` + `for x in S: n += 1` → `n = len(S)` (si S no tuviera len, lo resuelve la versión con respaldo); con
    `for j in range(...)`, `len(range(...))`, que es exactamente el número de vueltas."""
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        k = 0
        while k + 1 < len(cuerpo):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            if (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and type(ini.value.value) is int and ini.value.value == 0
                    and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                    and (isinstance(bucle.iter, (ast.Name, ast.Subscript)) or _es_rango_puro(bucle.iter))
                    and len(bucle.body) == 1
                    and isinstance(bucle.body[0], ast.AugAssign) and isinstance(bucle.body[0].op, ast.Add)
                    and isinstance(bucle.body[0].target, ast.Name) and bucle.body[0].target.id == ini.targets[0].id
                    and isinstance(bucle.body[0].value, ast.Constant) and bucle.body[0].value.value == 1
                    and (_es_rango_puro(bucle.iter) or all(isinstance(n, (ast.Name, ast.Subscript, ast.Constant, ast.Load))
                                                         for n in ast.walk(bucle.iter)))
                    and not _fuera_de(fn, bucle, {bucle.target.id})):
                medida = bucle.iter
                # len(range(len(X))) es len(X); con otro rango, len(range(...)) da exactamente las vueltas.
                if (_es_rango_puro(medida) and len(medida.args) == 1 and isinstance(medida.args[0], ast.Call)
                        and isinstance(medida.args[0].func, ast.Name) and medida.args[0].func.id == "len"):
                    medida = medida.args[0].args[0]
                cuerpo[k:k + 2] = [ast.Assign([ast.Name(ini.targets[0].id, ast.Store())], ast.Call(
                    ast.Name("len", ast.Load()), [medida], []))]
                cambiado = True
            k += 1
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def _listas_por_ifs(cuerpo: List[ast.stmt]):
    """`cuerpo` y las listas de sentencias de sus `if` (sin entrar en otros bucles ni funciones)."""
    yield cuerpo
    for st in cuerpo:
        if isinstance(st, ast.If):
            yield from _listas_por_ifs(st.body)
            yield from _listas_por_ifs(st.orelse)


def suma_de_prefijo_en_bucle(fn: ast.FunctionDef) -> bool:
    """Dentro de `for i in range(...)` ascendente: `s = 0; for j in range(i + 1): s += L[j]` (o `range(i)`) recalcula
    la suma del prefijo en cada vuelta: O(n²). Se lleva un acumulado que se pone al día solo con lo nuevo
    (`range(_hasta, i + 1)`): suma en el MISMO orden (exacto también con floats) y vale aunque el cálculo esté dentro
    de un `if` o tras un `continue`, porque lo saltado se suma en la vuelta siguiente. El término puede ser una
    expresión pura de L[j] (`ord(s[j])`, `L[j] * k`) si sus otros nombres no cambian dentro del bucle."""
    cambiado = False
    for bucle in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        r = bucle.iter
        if not (isinstance(bucle.target, ast.Name) and isinstance(r, ast.Call) and isinstance(r.func, ast.Name)
                and r.func.id == "range" and 1 <= len(r.args) <= 2 and not r.keywords
                and (len(r.args) == 1 or (isinstance(r.args[0], ast.Constant) and type(r.args[0].value) is int
                                          and r.args[0].value >= 0))):  # con i negativo range(i) estaría vacío
            continue
        i = bucle.target.id
        for cuerpo in list(_listas_por_ifs(bucle.body)):
            hecho = False
            for k in range(len(cuerpo) - 1):
                ini, interior = cuerpo[k], cuerpo[k + 1]
                if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                        and isinstance(ini.value, ast.Constant) and type(ini.value.value) is int
                        and ini.value.value == 0 and isinstance(interior, ast.For)
                        and isinstance(interior.target, ast.Name) and not interior.orelse
                        and len(interior.body) == 1):
                    continue
                acc, j = ini.targets[0].id, interior.target.id
                it, suma = interior.iter, interior.body[0]
                if not (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "range"
                        and len(it.args) == 1 and not it.keywords):
                    continue
                hasta = it.args[0]
                if not (_es_i_mas_1(hasta, i) or (isinstance(hasta, ast.Name) and hasta.id == i)):
                    continue
                termino = None
                if (isinstance(suma, ast.AugAssign) and isinstance(suma.op, ast.Add)
                        and isinstance(suma.target, ast.Name) and suma.target.id == acc):
                    termino = suma.value
                elif (isinstance(suma, ast.Assign) and len(suma.targets) == 1 and isinstance(suma.targets[0], ast.Name)
                      and suma.targets[0].id == acc and isinstance(suma.value, ast.BinOp)
                      and isinstance(suma.value.op, ast.Add) and isinstance(suma.value.left, ast.Name)
                      and suma.value.left.id == acc):
                    termino = suma.value.right
                # El término: L[j] o una expresión pura de L[j] (p. ej. ord(s[j])) cuyos demás nombres no cambian.
                if termino is None or not _expresion_pura(termino):
                    continue
                elementos = [n for n in ast.walk(termino) if isinstance(n, ast.Subscript)
                             and isinstance(n.value, ast.Name) and isinstance(n.slice, ast.Name) and n.slice.id == j]
                usos_j = [n for n in ast.walk(termino) if isinstance(n, ast.Name) and n.id == j]
                if not elementos or len({e.value.id for e in elementos}) != 1 or len(usos_j) != len(elementos):
                    continue
                lista = elementos[0].value.id
                otros = {n.id for n in ast.walk(termino) if isinstance(n, ast.Name)} - {j, lista}
                if otros and _toca_nombres(bucle, otros):
                    continue
                # Ni la lista ni i ni el acumulado privado cambian dentro del bucle exterior; j no se usa fuera.
                if any(isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Delete)) and any(
                        (isinstance(t, ast.Name) and t.id in (i, lista)) or (
                            isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name) and t.value.id == lista)
                        for objetivo in (n.targets if isinstance(n, (ast.Assign, ast.Delete)) else [n.target])
                        for t in ast.walk(objetivo)) for n in ast.walk(bucle)) or any(
                        isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == lista
                        for n in ast.walk(bucle)) or _fuera_de(fn, interior, {j}):
                    continue
                corriente, visto = f"_suma_{lista}", f"_hasta_{lista}"
                if any(isinstance(n, ast.Name) and n.id in (corriente, visto) for n in ast.walk(fn)):
                    continue
                padre = _cuerpo_que_contiene(fn, bucle)
                if padre is None:
                    continue
                # La forma `s = s + x` y la `s += x` hacen la misma suma: se usa siempre `s = s + x`.
                ponerse_al_dia = ast.For(ast.Name(j, ast.Store()), ast.Call(
                    ast.Name("range", ast.Load()), [ast.Name(visto, ast.Load()), copy.deepcopy(hasta)], []), [
                    ast.Assign([ast.Name(corriente, ast.Store())], ast.BinOp(
                        ast.Name(corriente, ast.Load()), ast.Add(), copy.deepcopy(termino)))], [])
                cuerpo[k:k + 2] = [ponerse_al_dia,
                                   ast.Assign([ast.Name(visto, ast.Store())], copy.deepcopy(hasta)),
                                   ast.Assign([ast.Name(acc, ast.Store())], ast.Name(corriente, ast.Load()))]
                pos = next(n for n, x in enumerate(padre) if x is bucle)
                padre[pos:pos] = [ast.Assign([ast.Name(corriente, ast.Store())], ast.Constant(0)),
                                  ast.Assign([ast.Name(visto, ast.Store())], ast.Constant(0))]
                cambiado = hecho = True
                break
            if hecho:
                break
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def _cuerpo_que_contiene(fn: ast.FunctionDef, st: ast.stmt) -> Optional[List[ast.stmt]]:
    for n in ast.walk(fn):
        for campo in ("body", "orelse", "finalbody"):
            cuerpo = getattr(n, campo, None)
            if isinstance(cuerpo, list) and any(x is st for x in cuerpo):
                return cuerpo
    return None


def unicos_de_texto(fn: ast.FunctionDef) -> bool:
    """`r = ''` + `for c in texto: if c not in r: r += c` (texto anotado `str`, así que cada c es un carácter) →
    `r = ''.join(dict.fromkeys(texto))`: O(n) en vez de buscar en la cadena que crece."""
    textos = {a.arg for a in fn.args.args + fn.args.kwonlyargs + fn.args.posonlyargs
              if _anotacion_base(a.annotation) == "str" and _no_cambia(fn, a.arg)}
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        k = 0
        while k + 1 < len(cuerpo):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            if (_es_asignacion(ini, getattr(ini.targets[0], "id", None) if isinstance(ini, ast.Assign) and
                               len(ini.targets) == 1 else None, "")
                    and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name)
                    and isinstance(bucle.iter, ast.Name) and bucle.iter.id in textos and not bucle.orelse
                    and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse
                    and len(bucle.body[0].body) == 1):
                r, c, si = ini.targets[0].id, bucle.target.id, bucle.body[0]
                t, suma = si.test, si.body[0]
                ok = (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.NotIn)
                      and isinstance(t.left, ast.Name) and t.left.id == c and isinstance(t.comparators[0], ast.Name)
                      and t.comparators[0].id == r)
                ok = ok and ((isinstance(suma, ast.AugAssign) and isinstance(suma.op, ast.Add)
                              and isinstance(suma.target, ast.Name) and suma.target.id == r
                              and isinstance(suma.value, ast.Name) and suma.value.id == c)
                             or (isinstance(suma, ast.Assign) and len(suma.targets) == 1
                                 and isinstance(suma.targets[0], ast.Name) and suma.targets[0].id == r
                                 and isinstance(suma.value, ast.BinOp) and isinstance(suma.value.op, ast.Add)
                                 and isinstance(suma.value.left, ast.Name) and suma.value.left.id == r
                                 and isinstance(suma.value.right, ast.Name) and suma.value.right.id == c))
                if ok and not _fuera_de(fn, bucle, {c}):
                    unir = ast.Call(ast.Attribute(ast.Constant(""), "join", ast.Load()), [ast.Call(
                        ast.Attribute(ast.Name("dict", ast.Load()), "fromkeys", ast.Load()),
                        [ast.Name(bucle.iter.id, ast.Load())], [])], [])
                    cuerpo[k:k + 2] = [ast.Assign([ast.Name(r, ast.Store())], unir)]
                    cambiado = True
            k += 1
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def busqueda_lineal(fn: ast.FunctionDef) -> bool:
    """`pos = -1` + `for k in range(len(S)): if S[k] == c: pos = k; break` → `pos = S.index(c) if c in S else -1`
    (la búsqueda se hace en C). Si S fuera una cadena y c más de un carácter, `in` buscaría subcadenas: lo descarta
    la verificación del taller."""
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        k = 0
        while k + 1 < len(cuerpo):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            par = _bucle_de_indices(bucle)
            if (par and isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.UnaryOp) and isinstance(ini.value.op, ast.USub)
                    and isinstance(ini.value.operand, ast.Constant) and ini.value.operand.value == 1
                    and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse):
                pos, (i, seq), si = ini.targets[0].id, par, bucle.body[0]
                t = si.test
                ok = (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)
                      and len(si.body) == 2 and isinstance(si.body[1], ast.Break)
                      and isinstance(si.body[0], ast.Assign) and len(si.body[0].targets) == 1
                      and isinstance(si.body[0].targets[0], ast.Name) and si.body[0].targets[0].id == pos
                      and isinstance(si.body[0].value, ast.Name) and si.body[0].value.id == i)
                if ok:
                    lados = [t.left, t.comparators[0]]
                    elem = [x for x in lados if isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name)
                            and x.value.id == seq and isinstance(x.slice, ast.Name) and x.slice.id == i]
                    otro = [x for x in lados if not any(x is e for e in elem)]
                    ok = (len(elem) == 1 and len(otro) == 1 and not _usa(otro[0], i) and not _usa(otro[0], pos)
                          and all(isinstance(n, (ast.Name, ast.Constant, ast.Load)) for n in ast.walk(otro[0]))
                          and not _fuera_de(fn, bucle, {i}))
                if ok:
                    c = otro[0]
                    expr = ast.IfExp(ast.Compare(copy.deepcopy(c), [ast.In()], [ast.Name(seq, ast.Load())]),
                                     ast.Call(ast.Attribute(ast.Name(seq, ast.Load()), "index", ast.Load()),
                                              [copy.deepcopy(c)], []),
                                     ast.UnaryOp(ast.USub(), ast.Constant(1)))
                    cuerpo[k:k + 2] = [ast.Assign([ast.Name(pos, ast.Store())], expr)]
                    cambiado = True
            k += 1
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def conteo_con_count_en_dict(fn: ast.FunctionDef) -> bool:
    """`d = {}` + `for x in L: if x not in d: d[x] = L.count(x)` → `d = dict(Counter(L))` (mismo orden de claves:
    primera aparición). O(n) en vez de O(n·distintos)."""
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        k = 0
        while k + 1 < len(cuerpo):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            if (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Dict) and not ini.value.keys
                    and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name)
                    and isinstance(bucle.iter, ast.Name) and not bucle.orelse and len(bucle.body) == 1
                    and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse
                    and len(bucle.body[0].body) == 1):
                d, x, L, si = ini.targets[0].id, bucle.target.id, bucle.iter.id, bucle.body[0]
                t, a = si.test, si.body[0]
                ok = (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.NotIn)
                      and isinstance(t.left, ast.Name) and t.left.id == x and isinstance(t.comparators[0], ast.Name)
                      and t.comparators[0].id == d and isinstance(a, ast.Assign) and len(a.targets) == 1
                      and isinstance(a.targets[0], ast.Subscript) and isinstance(a.targets[0].value, ast.Name)
                      and a.targets[0].value.id == d and isinstance(a.targets[0].slice, ast.Name)
                      and a.targets[0].slice.id == x and isinstance(a.value, ast.Call)
                      and isinstance(a.value.func, ast.Attribute) and a.value.func.attr == "count"
                      and isinstance(a.value.func.value, ast.Name) and a.value.func.value.id == L
                      and len(a.value.args) == 1 and isinstance(a.value.args[0], ast.Name)
                      and a.value.args[0].id == x and not _fuera_de(fn, bucle, {x}))
                if ok:
                    cuerpo[k:k + 2] = [
                        ast.ImportFrom("collections", [ast.alias("Counter", "_Counter")], 0),
                        ast.Assign([ast.Name(d, ast.Store())], ast.Call(ast.Name("dict", ast.Load()), [ast.Call(
                            ast.Name("_Counter", ast.Load()), [ast.Name(L, ast.Load())], [])], []))]
                    cambiado = True
            k += 1
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def extremo_de_prefijo_en_bucle(fn: ast.FunctionDef) -> bool:
    """Dentro de un bucle ascendente en i: `for j in range(i + 1): if L[j] > m: m = L[j]` recorre otra vez todo el
    prefijo. Repasar elementos ya comparados no cambia m (con comparación estricta, ni con empates), así que basta empezar donde se quedó la vuelta anterior: `range(_hasta_m, i + 1)` y `_hasta_m = i + 1`.
    Exacto aunque haya `continue`, porque lo no visto se recorre en la vuelta siguiente."""
    cambiado = False
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        it = exterior.iter
        if not (isinstance(exterior.target, ast.Name) and isinstance(it, ast.Call) and isinstance(it.func, ast.Name)
                and it.func.id == "range" and 1 <= len(it.args) <= 2 and not it.keywords):
            continue
        i = exterior.target.id
        for interior in [n for n in ast.walk(exterior) if isinstance(n, ast.For) and n is not exterior]:
            r = interior.iter
            if not (isinstance(interior.target, ast.Name) and isinstance(r, ast.Call) and isinstance(r.func, ast.Name)
                    and r.func.id == "range" and len(r.args) == 1 and not interior.orelse
                    and (_es_i_mas_1(r.args[0], i) or (isinstance(r.args[0], ast.Name) and r.args[0].id == i))
                    and len(interior.body) == 1 and isinstance(interior.body[0], ast.If)
                    and not interior.body[0].orelse and len(interior.body[0].body) == 1):
                continue
            j, si = interior.target.id, interior.body[0]
            t, a = si.test, si.body[0]
            if not (isinstance(t, ast.Compare) and len(t.ops) == 1
                    and isinstance(t.ops[0], (ast.Gt, ast.Lt))  # con >= un igual de otro tipo (1 / 1.0) cambiaría m
                    and isinstance(a, ast.Assign) and len(a.targets) == 1 and isinstance(a.targets[0], ast.Name)):
                continue
            m = a.targets[0].id
            lados = [t.left, t.comparators[0]]
            elem = [x for x in lados if isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name)
                    and isinstance(x.slice, ast.Name) and x.slice.id == j]
            if not (len(elem) == 1 and any(isinstance(x, ast.Name) and x.id == m for x in lados)
                    and ast.dump(a.value) == ast.dump(elem[0])):
                continue
            lista = elem[0].value.id
            # m solo cambia aquí; ni la lista ni i se tocan dentro del bucle exterior; j no se usa fuera.
            asigna_m = [n for n in ast.walk(exterior) if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign))
                        and any(isinstance(x, ast.Name) and x.id == m
                                for o in (n.targets if isinstance(n, ast.Assign) else [n.target]) for x in ast.walk(o))]
            toca = any(isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Delete)) and any(
                isinstance(x, ast.Name) and x.id in (lista, i)
                for o in (n.targets if isinstance(n, (ast.Assign, ast.Delete)) else [n.target]) for x in ast.walk(o))
                for n in ast.walk(exterior)) or any(
                isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == lista
                for n in ast.walk(exterior))
            if asigna_m != [a] or toca or _fuera_de(fn, interior, {j}):
                continue
            hasta = f"_hasta_{m}"
            if any(isinstance(n, ast.Name) and n.id == hasta for n in ast.walk(fn)):
                continue
            cuerpo = _cuerpo_que_contiene(fn, interior)
            padre = _cuerpo_que_contiene(fn, exterior)
            if cuerpo is None or padre is None:
                continue
            fin = copy.deepcopy(r.args[0])
            interior.iter = ast.Call(ast.Name("range", ast.Load()), [ast.Name(hasta, ast.Load()), fin], [])
            pos = next(k for k, x in enumerate(cuerpo) if x is interior)
            cuerpo.insert(pos + 1, ast.Assign([ast.Name(hasta, ast.Store())], copy.deepcopy(fin)))
            pos = next(k for k, x in enumerate(padre) if x is exterior)
            padre.insert(pos, ast.Assign([ast.Name(hasta, ast.Store())], ast.Constant(0)))
            cambiado = True
            break
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def _elementos_de(fn: ast.FunctionDef, tipos: Set[str]) -> Dict[str, str]:
    """Parámetros anotados `list[T]` con T en `tipos` que la función no modifica: {nombre: T}."""
    salida = {}
    for a in fn.args.args + fn.args.kwonlyargs:
        an = a.annotation
        if (isinstance(an, ast.Subscript) and _anotacion_base(an.value) in ("list", "List")
                and isinstance(an.slice, ast.Name) and an.slice.id in tipos and _no_cambia(fn, a.arg)):
            salida[a.arg] = an.slice.id
    return salida


def _es_largo_de(fn: ast.FunctionDef, nodo: ast.AST, lista: str) -> bool:
    """`len(lista)`, o un nombre asignado una sola vez a `len(lista)`."""
    if (isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id == "len" and len(nodo.args) == 1
            and isinstance(nodo.args[0], ast.Name) and nodo.args[0].id == lista):
        return True
    if not isinstance(nodo, ast.Name):
        return False
    # Toda escritura del nombre (también dentro de tuplas: `na, nb = len(a), len(b)`).
    escrituras = [n for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == nodo.id
                  and isinstance(n.ctx, (ast.Store, ast.Del))]
    if len(escrituras) != 1:
        return False
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign) and len(n.targets) == 1:
            t, v = n.targets[0], n.value
            if isinstance(t, ast.Name) and t is escrituras[0]:
                return _es_largo_de(fn, v, lista)
            if (isinstance(t, ast.Tuple) and isinstance(v, ast.Tuple) and len(t.elts) == len(v.elts)
                    and not any(isinstance(x, ast.Starred) for x in t.elts + v.elts)):
                for x, y in zip(t.elts, v.elts):
                    if x is escrituras[0]:
                        return _es_largo_de(fn, y, lista)
    return False


def pares_con_diccionario(fn: ast.FunctionDef) -> bool:
    """Pares i<j con `L[i] == L[j]` o `L[i] + L[j] == T`, contados (`total += 1`) o buscados (`return X`) con dos
    bucles anidados → un recorrido que recuerda lo visto (O(n) en vez de O(n²)). Admite `range(i + 1, n)` y también
    `range(n)` con `i < j and ...` (`i != j` cuenta cada par dos veces). Solo con listas `list[int]`/`list[str]` (con
    float, nan y la suma inexacta lo cambiarían) y T entero."""
    listas = _elementos_de(fn, {"int", "str"})
    enteros = {a.arg for a in fn.args.args + fn.args.kwonlyargs
               if _anotacion_base(a.annotation) == "int" and _no_cambia(fn, a.arg)}
    cambiado = False
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        if not (isinstance(exterior.target, ast.Name) and len(exterior.body) == 1 and not exterior.orelse
                and isinstance(exterior.body[0], ast.For) and not exterior.body[0].orelse):
            continue
        i, interior = exterior.target.id, exterior.body[0]
        ri, rj = exterior.iter, interior.iter
        if not (isinstance(interior.target, ast.Name) and len(interior.body) == 1
                and isinstance(interior.body[0], ast.If) and not interior.body[0].orelse
                and len(interior.body[0].body) == 1
                and isinstance(ri, ast.Call) and isinstance(ri.func, ast.Name) and ri.func.id == "range"
                and len(ri.args) == 1 and isinstance(rj, ast.Call) and isinstance(rj.func, ast.Name)
                and rj.func.id == "range" and 1 <= len(rj.args) <= 2 and not ri.keywords and not rj.keywords):
            continue
        j, si = interior.target.id, interior.body[0]
        # `if G: if C: X` es lo mismo que `if G and C: X` (sin else en ninguno).
        if (isinstance(si.body[0], ast.If) and not si.body[0].orelse and len(si.body[0].body) == 1
                and not isinstance(si.test, ast.BoolOp)):
            si = ast.If(ast.BoolOp(ast.And(), [si.test, si.body[0].test]), si.body[0].body, [])
        lista = next((L for L in listas if _es_largo_de(fn, ri.args[0], L)), None)
        if lista is None or not _es_largo_de(fn, rj.args[-1], lista):
            continue
        # Condición: la del par, más `i < j` / `i != j` si el bucle interior recorre todo.
        partes = si.test.values if isinstance(si.test, ast.BoolOp) and isinstance(si.test.op, ast.And) else [si.test]
        veces = 1
        if len(rj.args) == 2:
            if not _es_i_mas_1(rj.args[0], i) or len(partes) != 1:
                continue
        else:
            if len(partes) != 2:
                continue
            guarda, partes = partes[0], partes[1:]
            if not (isinstance(guarda, ast.Compare) and len(guarda.ops) == 1
                    and all(isinstance(x, ast.Name) for x in (guarda.left, guarda.comparators[0]))):
                continue
            par = (guarda.left.id, type(guarda.ops[0]), guarda.comparators[0].id)
            if par in ((i, ast.Lt, j), (j, ast.Gt, i)):
                veces = 1
            elif par in ((i, ast.NotEq, j), (j, ast.NotEq, i)):
                veces = 2
            else:
                continue
        c = partes[0]
        if not (isinstance(c, ast.Compare) and len(c.ops) == 1 and isinstance(c.ops[0], ast.Eq)):
            continue

        def elem(x, k):
            return (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id == lista
                    and isinstance(x.slice, ast.Name) and x.slice.id == k)

        a, b = c.left, c.comparators[0]
        objetivo = None
        if {(elem(a, i), elem(b, j)), (elem(a, j), elem(b, i))} & {(True, True)}:
            objetivo = None  # igualdad
        else:
            suma, t = (a, b) if isinstance(a, ast.BinOp) else (b, a)
            if not (isinstance(suma, ast.BinOp) and isinstance(suma.op, ast.Add) and listas[lista] == "int"
                    and ((elem(suma.left, i) and elem(suma.right, j)) or (elem(suma.left, j) and elem(suma.right, i)))
                    and ((isinstance(t, ast.Constant) and type(t.value) is int)
                         or (isinstance(t, ast.Name) and t.id in enteros))):
                continue
            objetivo = t
        accion = si.body[0]
        cuenta = (isinstance(accion, ast.AugAssign) and isinstance(accion.op, ast.Add)
                  and isinstance(accion.target, ast.Name) and isinstance(accion.value, ast.Constant)
                  and accion.value.value == 1 and type(accion.value.value) is int)
        busca = (isinstance(accion, ast.Return) and accion.value is not None
                 and not _usa(accion.value, i) and not _usa(accion.value, j))
        if not (cuenta or busca) or _fuera_de(fn, exterior, {i, j}):
            continue
        if cuenta and accion.target.id in (i, j, lista):
            continue
        cuerpo = _cuerpo_que_contiene(fn, exterior)
        if cuerpo is None:
            continue
        v, vistos = f"_{lista}_v", f"_{lista}_vistos"
        if any(isinstance(n, ast.Name) and n.id in (v, vistos) for n in ast.walk(fn)):
            continue
        clave = (ast.BinOp(copy.deepcopy(objetivo), ast.Sub(), ast.Name(v, ast.Load())) if objetivo is not None
                 else ast.Name(v, ast.Load()))
        if cuenta:
            previos = ast.Call(ast.Attribute(ast.Name(vistos, ast.Load()), "get", ast.Load()), [clave, ast.Constant(0)], [])
            if veces == 2:
                previos = ast.BinOp(ast.Constant(2), ast.Mult(), previos)
            nuevo = [ast.Assign([ast.Name(vistos, ast.Store())], ast.Dict([], [])), ast.For(
                ast.Name(v, ast.Store()), ast.Name(lista, ast.Load()), [
                    ast.AugAssign(ast.Name(accion.target.id, ast.Store()), ast.Add(), previos),
                    ast.Assign([ast.Subscript(ast.Name(vistos, ast.Load()), ast.Name(v, ast.Load()), ast.Store())],
                               ast.BinOp(ast.Call(ast.Attribute(ast.Name(vistos, ast.Load()), "get", ast.Load()),
                                                  [ast.Name(v, ast.Load()), ast.Constant(0)], []),
                                         ast.Add(), ast.Constant(1)))], [])]
        else:
            nuevo = [ast.Assign([ast.Name(vistos, ast.Store())], ast.Call(ast.Name("set", ast.Load()), [], [])), ast.For(
                ast.Name(v, ast.Store()), ast.Name(lista, ast.Load()), [
                    ast.If(ast.Compare(clave, [ast.In()], [ast.Name(vistos, ast.Load())]), [accion], []),
                    ast.Expr(ast.Call(ast.Attribute(ast.Name(vistos, ast.Load()), "add", ast.Load()),
                                      [ast.Name(v, ast.Load())], []))], [])]
        pos = next(k for k, x in enumerate(cuerpo) if x is exterior)
        cuerpo[pos:pos + 1] = nuevo
        cambiado = True
        break
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def _es_extremo_de(st: ast.stmt, m: str, s: str) -> Optional[str]:
    """"max" si es `m = max(m, s)` / `if s > m: m = s` (o simétricas), "min" con min / `<`; si no, None."""
    if (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
            and st.targets[0].id == m and isinstance(st.value, ast.Call) and isinstance(st.value.func, ast.Name)
            and st.value.func.id in ("max", "min") and len(st.value.args) == 2 and not st.value.keywords
            and sorted(a.id for a in st.value.args if isinstance(a, ast.Name)) == sorted([m, s])):
        return st.value.func.id
    if isinstance(st, ast.If) and not st.orelse and len(st.body) == 1:
        t, a = st.test, st.body[0]
        if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.left, ast.Name)
                and isinstance(t.comparators[0], ast.Name) and isinstance(a, ast.Assign) and len(a.targets) == 1
                and isinstance(a.targets[0], ast.Name) and a.targets[0].id == m and isinstance(a.value, ast.Name)
                and a.value.id == s):
            return None
        par, op = (t.left.id, t.comparators[0].id), type(t.ops[0])
        if (op is ast.Gt and par == (s, m)) or (op is ast.Lt and par == (m, s)):
            return "max"
        if (op is ast.Lt and par == (s, m)) or (op is ast.Gt and par == (m, s)):
            return "min"
    return None


def kadane(fn: ast.FunctionDef) -> bool:
    """La mayor (o menor) suma de un tramo contiguo probando todos los tramos (`for i: s = 0; for j in range(i, n): s += L[j];
    m = max(m, s)`), O(n²) → Kadane, O(n): la mejor suma que acaba en j es `s + L[j]` si s > 0, o `L[j]`. El máximo
    final es el mismo (las sumas que ve Kadane incluyen la mayor). Solo con `list[int]` (con float, el orden de las
    sumas cambiaría el redondeo)."""
    listas = _elementos_de(fn, {"int"})
    cambiado = False
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        r = exterior.iter
        if not (isinstance(exterior.target, ast.Name) and isinstance(r, ast.Call) and isinstance(r.func, ast.Name)
                and r.func.id == "range" and len(r.args) == 1 and not r.keywords and not exterior.orelse
                and len(exterior.body) == 2):
            continue
        i, (ini, interior) = exterior.target.id, exterior.body
        if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                and isinstance(ini.value, ast.Constant) and type(ini.value.value) is int and ini.value.value == 0
                and isinstance(interior, ast.For) and isinstance(interior.target, ast.Name) and not interior.orelse
                and len(interior.body) == 2):
            continue
        s, j, rj = ini.targets[0].id, interior.target.id, interior.iter
        if not (isinstance(rj, ast.Call) and isinstance(rj.func, ast.Name) and rj.func.id == "range"
                and len(rj.args) == 2 and not rj.keywords and isinstance(rj.args[0], ast.Name) and rj.args[0].id == i):
            continue
        lista = next((L for L in listas if _es_largo_de(fn, r.args[0], L) and _es_largo_de(fn, rj.args[1], L)), None)
        suma, maximo = interior.body
        termino = None
        if (isinstance(suma, ast.AugAssign) and isinstance(suma.op, ast.Add) and isinstance(suma.target, ast.Name)
                and suma.target.id == s):
            termino = suma.value
        elif (isinstance(suma, ast.Assign) and len(suma.targets) == 1 and isinstance(suma.targets[0], ast.Name)
              and suma.targets[0].id == s and isinstance(suma.value, ast.BinOp) and isinstance(suma.value.op, ast.Add)
              and isinstance(suma.value.left, ast.Name) and suma.value.left.id == s):
            termino = suma.value.right
        if not (lista and isinstance(termino, ast.Subscript) and isinstance(termino.value, ast.Name)
                and termino.value.id == lista and isinstance(termino.slice, ast.Name) and termino.slice.id == j):
            continue
        m = (maximo.targets[0].id if isinstance(maximo, ast.Assign) and len(maximo.targets) == 1
             and isinstance(maximo.targets[0], ast.Name) else
             maximo.body[0].targets[0].id if isinstance(maximo, ast.If) and maximo.body
             and isinstance(maximo.body[0], ast.Assign) and isinstance(maximo.body[0].targets[0], ast.Name) else None)
        sentido = _es_extremo_de(maximo, m, s) if m not in (None, s, i, j, lista) else None
        if sentido is None or _fuera_de(fn, exterior, {i, j, s}):
            continue
        cuerpo = _cuerpo_que_contiene(fn, exterior)
        if cuerpo is None:
            continue
        x = f"_{lista}_x"
        if any(isinstance(n, ast.Name) and n.id == x for n in ast.walk(fn)):
            continue
        # Para el mínimo, lo simétrico: seguir sumando solo si lo acumulado es negativo.
        elegir = ast.Assign([ast.Name(s, ast.Store())], ast.IfExp(
            ast.Compare(ast.Name(s, ast.Load()), [ast.Gt() if sentido == "max" else ast.Lt()], [ast.Constant(0)]),
            ast.BinOp(ast.Name(s, ast.Load()), ast.Add(), ast.Name(x, ast.Load())), ast.Name(x, ast.Load())))
        pos = next(k for k, y in enumerate(cuerpo) if y is exterior)
        cuerpo[pos:pos + 1] = [ast.Assign([ast.Name(s, ast.Store())], ast.Constant(0)),
                               ast.For(ast.Name(x, ast.Store()), ast.Name(lista, ast.Load()), [elegir, maximo], [])]
        cambiado = True
        break
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def tramo_con_suma(fn: ast.FunctionDef) -> bool:
    """¿Hay (o cuántos hay) tramos contiguos con suma T? Probarlos todos es O(n²) (o O(n³) con `sum(L[i:j + 1])`);
    con sumas de prefijo, un tramo i..j suma T si `P[j+1] - T` ya salió como prefijo: O(n). Formas:
    `for i: s = 0; for j in range(i, n): s += L[j]; if s == T: ...` y `for i: for j in range(i, n): if
    sum(L[i:j + 1]) == T: ...`, con `return X` o `total += 1`; también `s % K == 0` (mismo resto de prefijos).
    Solo `list[int]` y T, K enteros (exacto)."""
    listas = _elementos_de(fn, {"int"})
    enteros = {a.arg for a in fn.args.args + fn.args.kwonlyargs
               if _anotacion_base(a.annotation) == "int" and _no_cambia(fn, a.arg)}
    cambiado = False
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        r = exterior.iter
        if not (isinstance(exterior.target, ast.Name) and isinstance(r, ast.Call) and isinstance(r.func, ast.Name)
                and r.func.id == "range" and len(r.args) == 1 and not r.keywords and not exterior.orelse
                and 1 <= len(exterior.body) <= 2 and isinstance(exterior.body[-1], ast.For)):
            continue
        i, interior = exterior.target.id, exterior.body[-1]
        rj = interior.iter
        if not (isinstance(interior.target, ast.Name) and not interior.orelse and isinstance(rj, ast.Call)
                and isinstance(rj.func, ast.Name) and rj.func.id == "range" and len(rj.args) == 2 and not rj.keywords
                and isinstance(rj.args[0], ast.Name) and rj.args[0].id == i):
            continue
        j = interior.target.id
        lista = next((L for L in listas if _es_largo_de(fn, r.args[0], L) and _es_largo_de(fn, rj.args[1], L)), None)
        if lista is None:
            continue

        def es_suma_tramo(x):  # sum(L[i:j + 1])
            return (isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id == "sum"
                    and len(x.args) == 1 and not x.keywords and isinstance(x.args[0], ast.Subscript)
                    and isinstance(x.args[0].value, ast.Name) and x.args[0].value.id == lista
                    and isinstance(x.args[0].slice, ast.Slice) and x.args[0].slice.step is None
                    and isinstance(x.args[0].slice.lower, ast.Name) and x.args[0].slice.lower.id == i
                    and x.args[0].slice.upper is not None and _es_i_mas_1(x.args[0].slice.upper, j))

        acumulado = None
        if len(exterior.body) == 2:
            ini = exterior.body[0]
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and type(ini.value.value) is int and ini.value.value == 0
                    and len(interior.body) == 2):
                continue
            acumulado, suma = ini.targets[0].id, interior.body[0]
            termino = (suma.value if isinstance(suma, ast.AugAssign) and isinstance(suma.op, ast.Add)
                       and isinstance(suma.target, ast.Name) and suma.target.id == acumulado else
                       suma.value.right if isinstance(suma, ast.Assign) and len(suma.targets) == 1
                       and isinstance(suma.targets[0], ast.Name) and suma.targets[0].id == acumulado
                       and isinstance(suma.value, ast.BinOp) and isinstance(suma.value.op, ast.Add)
                       and isinstance(suma.value.left, ast.Name) and suma.value.left.id == acumulado else None)
            if not (isinstance(termino, ast.Subscript) and isinstance(termino.value, ast.Name)
                    and termino.value.id == lista and isinstance(termino.slice, ast.Name) and termino.slice.id == j):
                continue
        elif len(interior.body) != 1:
            continue
        si = interior.body[-1]
        if not (isinstance(si, ast.If) and not si.orelse and len(si.body) == 1 and isinstance(si.test, ast.Compare)
                and len(si.test.ops) == 1 and isinstance(si.test.ops[0], ast.Eq)):
            continue
        lados = [si.test.left, si.test.comparators[0]]
        # Variante «múltiplo de K»: `s % K == 0` (K entero distinto de cero o parámetro int; si K es 0, el original
        # y el nuevo lanzan ZeroDivisionError en el mismo primer paso).
        modulo = None
        if acumulado:
            for a_, b_ in (lados, lados[::-1]):
                if (isinstance(a_, ast.BinOp) and isinstance(a_.op, ast.Mod) and isinstance(a_.left, ast.Name)
                        and a_.left.id == acumulado and isinstance(b_, ast.Constant) and type(b_.value) is int
                        and b_.value == 0 and ((isinstance(a_.right, ast.Constant) and type(a_.right.value) is int
                                                and a_.right.value != 0)
                                               or (isinstance(a_.right, ast.Name) and a_.right.id in enteros))):
                    modulo = a_.right
        if modulo is None:
            es_tramo = [(isinstance(x, ast.Name) and x.id == acumulado) if acumulado else es_suma_tramo(x)
                        for x in lados]
            if es_tramo.count(True) != 1:
                continue
            t = lados[es_tramo.index(False)]
            if not ((isinstance(t, ast.Constant) and type(t.value) is int)
                    or (isinstance(t, ast.Name) and t.id in enteros)):
                continue
        accion = si.body[0]
        cuenta = (isinstance(accion, ast.AugAssign) and isinstance(accion.op, ast.Add)
                  and isinstance(accion.target, ast.Name) and isinstance(accion.value, ast.Constant)
                  and type(accion.value.value) is int and accion.value.value == 1
                  and accion.target.id not in (i, j, lista, acumulado))
        busca = (isinstance(accion, ast.Return) and accion.value is not None
                 and not any(_usa(accion.value, v) for v in (i, j, acumulado) if v))
        # `M = max(M, j - i + 1)`: el tramo más largo (el máximo no depende del orden en que se encuentren).
        largo = (isinstance(accion, ast.Assign) and len(accion.targets) == 1 and isinstance(accion.targets[0], ast.Name)
                 and accion.targets[0].id not in (i, j, lista, acumulado) and isinstance(accion.value, ast.Call)
                 and isinstance(accion.value.func, ast.Name) and accion.value.func.id == "max"
                 and len(accion.value.args) == 2 and not accion.value.keywords
                 and isinstance(accion.value.args[0], ast.Name) and accion.value.args[0].id == accion.targets[0].id
                 and ast.dump(accion.value.args[1]) in {
                     ast.dump(ast.parse(e, mode="eval").body) for e in (f"{j} - {i} + 1", f"{j} + 1 - {i}")})
        if not (cuenta or busca or largo) or _fuera_de(fn, exterior, {v for v in (i, j, acumulado) if v}):
            continue
        cuerpo = _cuerpo_que_contiene(fn, exterior)
        pref, vistas, x = f"_{lista}_pref", f"_{lista}_vistas", f"_{lista}_x"
        if cuerpo is None or any(isinstance(n, ast.Name) and n.id in (pref, vistas, x) for n in ast.walk(fn)):
            continue

        def nombre(n, ctx=ast.Load):
            return ast.Name(n, ctx())

        if modulo is None:
            falta = ast.BinOp(nombre(pref), ast.Sub(), copy.deepcopy(t))
            clave = nombre(pref)
        else:  # un tramo i..j es múltiplo de K si los prefijos P[i] y P[j+1] dan el mismo resto
            falta = ast.BinOp(nombre(pref), ast.Mod(), copy.deepcopy(modulo))
            clave = ast.BinOp(nombre(pref), ast.Mod(), copy.deepcopy(modulo))
        sumar = ast.Assign([nombre(pref, ast.Store)], ast.BinOp(nombre(pref), ast.Add(), nombre(x)))
        if largo:
            # primero[clave] = cuántos elementos llevaba el prefijo la primera vez que salió esa clave.
            pos_x, M = f"_{lista}_p", accion.targets[0].id
            if any(isinstance(n, ast.Name) and n.id == pos_x for n in ast.walk(fn)):
                continue
            inicio = ast.Dict([ast.Constant(0)], [ast.Constant(0)])
            cuerpo_nuevo = [sumar, ast.AugAssign(nombre(pos_x, ast.Store), ast.Add(), ast.Constant(1)),
                            ast.If(ast.Compare(falta, [ast.In()], [nombre(vistas)]), [ast.Assign(
                                [nombre(M, ast.Store)], ast.Call(nombre("max"), [nombre(M), ast.BinOp(
                                    nombre(pos_x), ast.Sub(), ast.Subscript(nombre(vistas), copy.deepcopy(falta),
                                                                            ast.Load()))], []))], []),
                            ast.If(ast.Compare(copy.deepcopy(clave), [ast.NotIn()], [nombre(vistas)]), [ast.Assign(
                                [ast.Subscript(nombre(vistas), copy.deepcopy(clave), ast.Store())],
                                nombre(pos_x))], [])]
        elif cuenta:
            inicio = ast.Dict([ast.Constant(0)], [ast.Constant(1)])
            cuerpo_nuevo = [sumar, ast.AugAssign(nombre(accion.target.id, ast.Store), ast.Add(), ast.Call(
                ast.Attribute(nombre(vistas), "get", ast.Load()), [falta, ast.Constant(0)], [])),
                ast.Assign([ast.Subscript(nombre(vistas), copy.deepcopy(clave), ast.Store())], ast.BinOp(ast.Call(
                    ast.Attribute(nombre(vistas), "get", ast.Load()), [copy.deepcopy(clave), ast.Constant(0)], []),
                    ast.Add(), ast.Constant(1)))]
        else:
            inicio = ast.Set([ast.Constant(0)])
            cuerpo_nuevo = [sumar, ast.If(ast.Compare(falta, [ast.In()], [nombre(vistas)]), [accion], []),
                            ast.Expr(ast.Call(ast.Attribute(nombre(vistas), "add", ast.Load()),
                                              [copy.deepcopy(clave)], []))]
        pos = next(k for k, y in enumerate(cuerpo) if y is exterior)
        cuerpo[pos:pos + 1] = [ast.Assign([nombre(pref, ast.Store)], ast.Constant(0)),
                               ast.Assign([nombre(vistas, ast.Store)], inicio),
                               *([ast.Assign([nombre(f"_{lista}_p", ast.Store)], ast.Constant(0))] if largo else []),
                               ast.For(nombre(x, ast.Store), nombre(lista), cuerpo_nuevo, [])]
        cambiado = True
        break
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def pertenencia_en_prefijo(fn: ast.FunctionDef) -> bool:
    """`x in L[:i]` dentro de `for i in range(...)` ascendente copia y recorre el prefijo en cada vuelta: O(n²).
    Un conjunto que se pone al día con lo nuevo al empezar cada vuelta (`_hasta`) responde igual en O(1). Solo
    `list[int]`/`list[str]` (ahí `in` de conjunto y de lista coinciden)."""
    listas = dict(_elementos_de(fn, {"int", "str"}))
    textos = _textos_seguros(fn)
    cambiado = False
    for bucle in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        r = bucle.iter
        if not (isinstance(bucle.target, ast.Name) and isinstance(r, ast.Call) and isinstance(r.func, ast.Name)
                and r.func.id == "range" and 1 <= len(r.args) <= 2 and not r.keywords
                and (len(r.args) == 1 or (isinstance(r.args[0], ast.Constant) and type(r.args[0].value) is int
                                          and r.args[0].value >= 0))):
            continue
        i = bucle.target.id
        usos = [c for c in ast.walk(bucle) if isinstance(c, ast.Compare) and len(c.ops) == 1
                and isinstance(c.ops[0], (ast.In, ast.NotIn)) and isinstance(c.comparators[0], ast.Subscript)
                and isinstance(c.comparators[0].value, ast.Name)
                and (c.comparators[0].value.id in listas or (
                    # En un texto, solo con un carácter a la izquierda (si no, `in` busca subcadenas).
                    c.comparators[0].value.id in textos and isinstance(c.left, ast.Subscript)
                    and isinstance(c.left.value, ast.Name) and c.left.value.id in textos
                    and isinstance(c.left.slice, ast.Name)))
                and isinstance(c.comparators[0].slice, ast.Slice) and c.comparators[0].slice.lower is None
                and c.comparators[0].slice.step is None and isinstance(c.comparators[0].slice.upper, ast.Name)
                and c.comparators[0].slice.upper.id == i]
        if not usos or any(isinstance(n, (ast.FunctionDef, ast.Lambda)) for n in ast.walk(bucle)):
            continue
        lista = usos[0].comparators[0].value.id
        usos = [c for c in usos if c.comparators[0].value.id == lista]
        if _toca_nombres(bucle, {lista, i}):
            continue
        conjunto, hasta, k = f"_{lista}_previos", f"_{lista}_hasta", f"_{lista}_k"
        padre = _cuerpo_que_contiene(fn, bucle)
        if padre is None or any(isinstance(n, ast.Name) and n.id in (conjunto, hasta, k) for n in ast.walk(fn)):
            continue
        for c in usos:
            c.comparators[0] = ast.Name(conjunto, ast.Load())
        bucle.body[0:0] = [
            ast.For(ast.Name(k, ast.Store()), ast.Call(ast.Name("range", ast.Load()),
                                                       [ast.Name(hasta, ast.Load()), ast.Name(i, ast.Load())], []),
                    [ast.Expr(ast.Call(ast.Attribute(ast.Name(conjunto, ast.Load()), "add", ast.Load()),
                                       [ast.Subscript(ast.Name(lista, ast.Load()), ast.Name(k, ast.Load()),
                                                      ast.Load())], []))], []),
            ast.Assign([ast.Name(hasta, ast.Store())], ast.Name(i, ast.Load()))]
        pos = next(n for n, x in enumerate(padre) if x is bucle)
        padre[pos:pos] = [ast.Assign([ast.Name(conjunto, ast.Store())], ast.Call(ast.Name("set", ast.Load()), [], [])),
                          ast.Assign([ast.Name(hasta, ast.Store())], ast.Constant(0))]
        cambiado = True
        break
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def _lista_vacia_inicial(st: ast.stmt) -> Optional[str]:
    """Nombre de `r = []` o `r: list[...] = []`; si no, None."""
    if (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
            and isinstance(st.value, ast.List) and not st.value.elts):
        return st.targets[0].id
    if (isinstance(st, ast.AnnAssign) and isinstance(st.target, ast.Name) and st.simple
            and isinstance(st.value, ast.List) and not st.value.elts):
        return st.target.id
    return None


def _reasignar(st: ast.stmt, valor: ast.AST) -> ast.stmt:
    """La misma asignación inicial (con su anotación, si la tenía) con otro valor."""
    if isinstance(st, ast.AnnAssign):
        return ast.AnnAssign(ast.Name(st.target.id, ast.Store()), st.annotation, valor, 1)
    return ast.Assign([ast.Name(st.targets[0].id, ast.Store())], valor)


_BOOLEANAS = ("startswith", "endswith", "isdigit", "isalpha", "isalnum", "isspace", "isupper", "islower", "isascii",
              "isdisjoint", "issubset", "issuperset", "isidentifier", "isnumeric", "isdecimal")


def _es_booleana(e: ast.expr) -> bool:
    """¿La expresión vale siempre True o False? (comparaciones, not, and/or de booleanas, isinstance, métodos is*)."""
    if isinstance(e, ast.Compare) or (isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.Not)):
        return True
    if isinstance(e, ast.BoolOp):
        return all(_es_booleana(v) for v in e.values)
    if isinstance(e, ast.Call):
        f = e.func
        return ((isinstance(f, ast.Name) and f.id in ("isinstance", "issubclass", "callable", "bool", "any", "all"))
                or (isinstance(f, ast.Attribute) and f.attr in _BOOLEANAS))
    return isinstance(e, ast.Constant) and isinstance(e.value, bool)


_CONTRARIO = {ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot,
              ast.IsNot: ast.Is}


def _negar(e: ast.expr) -> ast.expr:
    """`not e`, sin el `not` cuando basta con cambiar el operador (`a != b` → `a == b`; no con < > por los NaN)."""
    if isinstance(e, ast.Compare) and len(e.ops) == 1 and type(e.ops[0]) in _CONTRARIO:
        return ast.Compare(e.left, [_CONTRARIO[type(e.ops[0])]()], e.comparators)
    if isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.Not):
        return e.operand
    return ast.UnaryOp(ast.Not(), e)


def devolver_condicion(fn: ast.FunctionDef) -> bool:
    """`if C: return True` + `return False` al final → `return C` (y `not C` al revés), con C booleana: una rama y un
    salto menos (ntpath._isreservedname, CPython)."""
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        if len(cuerpo) < 2:
            continue
        si, final = cuerpo[-2], cuerpo[-1]
        if not (isinstance(si, ast.If) and not si.orelse and len(si.body) == 1 and isinstance(si.body[0], ast.Return)
                and isinstance(final, ast.Return) and _es_booleana(si.test)):
            continue
        dentro, fuera = si.body[0].value, final.value
        if not (isinstance(dentro, ast.Constant) and isinstance(fuera, ast.Constant)
                and isinstance(dentro.value, bool) and isinstance(fuera.value, bool) and dentro.value != fuera.value):
            continue
        valor = si.test if dentro.value else _negar(si.test)
        cuerpo[-2:] = [ast.Return(value=valor)]
        cambiado = True
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def incrustar_lambda_por_defecto(fn: ast.FunctionDef) -> bool:
    """`if p is None: p = lambda a: E` y después `p(x)`: con el valor por defecto se usa E directamente, sin una llamada
    por vuelta (evaluación parcial; textwrap.indent, CPython). El resto del cuerpo se duplica: una rama con E
    incrustada y otra con el `p` que llegó. Solo si p se usa únicamente llamándolo con nombres simples y el resto
    termina en `return`."""
    cuerpo = fn.body
    parametros = {a.arg for a in fn.args.args}
    for k, st in enumerate(cuerpo):
        if not (isinstance(st, ast.If) and not st.orelse and len(st.body) == 1 and isinstance(st.test, ast.Compare)
                and isinstance(st.test.left, ast.Name) and st.test.left.id in parametros
                and len(st.test.ops) == 1 and isinstance(st.test.ops[0], ast.Is)
                and isinstance(st.test.comparators[0], ast.Constant) and st.test.comparators[0].value is None):
            continue
        p = st.test.left.id
        asignacion = st.body[0]
        if not (isinstance(asignacion, ast.Assign) and len(asignacion.targets) == 1
                and isinstance(asignacion.targets[0], ast.Name) and asignacion.targets[0].id == p
                and isinstance(asignacion.value, ast.Lambda) and len(asignacion.value.args.args) == 1
                and not asignacion.value.args.defaults):
            return False
        resto = cuerpo[k + 1:]
        if not resto or not isinstance(resto[-1], ast.Return):
            return False
        llamadas = [n for r in resto for n in ast.walk(r) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                    and n.func.id == p]
        usos = [n for r in resto for n in ast.walk(r) if isinstance(n, ast.Name) and n.id == p]
        if not llamadas or len(usos) != len(llamadas) or any(
                len(c.args) != 1 or c.keywords or not isinstance(c.args[0], ast.Name) for c in llamadas):
            return False
        argumento, expresion = asignacion.value.args.args[0].arg, asignacion.value.body

        class _Incrustar(ast.NodeTransformer):
            def visit_Call(self, n):
                self.generic_visit(n)
                if isinstance(n.func, ast.Name) and n.func.id == p:
                    nombre = n.args[0].id

                    class _Poner(ast.NodeTransformer):
                        def visit_Name(self, m):
                            return ast.Name(nombre, m.ctx) if m.id == argumento else m

                    return _Poner().visit(copy.deepcopy(expresion))
                return n

        incrustado = [_Incrustar().visit(copy.deepcopy(r)) for r in resto]
        rama = ast.If(test=copy.deepcopy(st.test), body=incrustado, orelse=[])
        cuerpo[k:] = [rama] + resto
        ast.fix_missing_locations(fn)
        return True
    return False


def bucle_a_comprension(fn: ast.FunctionDef) -> bool:
    """`r = []` + `for x in IT: r.append(E)` (o con un `if C:` delante) → `r = [E for x in IT if C]`, y `list(IT)`
    si E es x sin condición: la comprensión se ejecuta sin llamar a `append` en cada vuelta. Solo sin `try` en la
    función (con una excepción a medias, la lista parcial podría verse) y si x no se usa después del bucle."""
    if any(isinstance(n, (ast.Try, ast.TryStar, ast.With)) for n in ast.walk(fn)):
        return False
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        k = 0
        while k + 1 < len(cuerpo):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            k += 1
            r = _lista_vacia_inicial(ini)
            if not (r and isinstance(bucle, ast.For) and not bucle.orelse and len(bucle.body) in (1, 2)):
                continue
            temporal = None
            if len(bucle.body) == 2:
                # `v = E` + `r.append(v)` con v de usar y tirar: como `r.append(E)` (dataclasses._astuple_inner, CPython)
                temporal, ultima = bucle.body
                if not (isinstance(temporal, ast.Assign) and len(temporal.targets) == 1
                        and isinstance(temporal.targets[0], ast.Name) and isinstance(ultima, ast.Expr)
                        and isinstance(ultima.value, ast.Call) and len(ultima.value.args) == 1
                        and isinstance(ultima.value.args[0], ast.Name)
                        and ultima.value.args[0].id == temporal.targets[0].id
                        and sum(isinstance(n, ast.Name) and n.id == temporal.targets[0].id for n in ast.walk(fn)) == 2):
                    continue
            st, condicion = bucle.body[-1], None
            if isinstance(st, ast.If) and not st.orelse and len(st.body) == 1:
                condicion, st = st.test, st.body[0]
            if not (isinstance(st, ast.Expr) and isinstance(st.value, ast.Call)
                    and isinstance(st.value.func, ast.Attribute) and st.value.func.attr == "append"
                    and isinstance(st.value.func.value, ast.Name) and st.value.func.value.id == r
                    and len(st.value.args) == 1 and not st.value.keywords):
                continue
            elemento = temporal.value if temporal is not None else st.value.args[0]
            partes = [elemento, bucle.iter] + ([condicion] if condicion is not None else [])
            objetivos = {n.id for n in ast.walk(bucle.target) if isinstance(n, ast.Name)}
            if (any(_usa(p, r) for p in partes) or _fuera_de(fn, bucle, objetivos)
                    or any(isinstance(n, (ast.NamedExpr, ast.Yield, ast.YieldFrom, ast.Await)) for p in partes
                           for n in ast.walk(p))):
                continue
            if (condicion is None and isinstance(elemento, ast.Name) and isinstance(bucle.target, ast.Name)
                    and elemento.id == bucle.target.id):
                valor = ast.Call(ast.Name("list", ast.Load()), [bucle.iter], [])
            else:
                valor = ast.ListComp(elemento, [ast.comprehension(bucle.target, bucle.iter,
                                                                  [condicion] if condicion is not None else [], 0)])
            cuerpo[k - 1:k + 1] = [_reasignar(ini, valor)]
            cambiado = True
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


_CONTAR_INVERSIONES = """
def _inversiones(_a):
    _a = list(_a)
    _n, _t, _w = len(_a), 0, 1
    while _w < _n:
        for _lo in range(0, _n, 2 * _w):
            _izq, _der = _a[_lo:_lo + _w], _a[_lo + _w:_lo + 2 * _w]
            _p = _q = 0
            _k = _lo
            while _p < len(_izq) and _q < len(_der):
                if _der[_q] < _izq[_p]:
                    _a[_k] = _der[_q]
                    _q += 1
                    _t += len(_izq) - _p
                else:
                    _a[_k] = _izq[_p]
                    _p += 1
                _k += 1
            for _r in _izq[_p:] + _der[_q:]:
                _a[_k] = _r
                _k += 1
        _w *= 2
    return _t
"""


def inversiones(fn: ast.FunctionDef) -> bool:
    """Pares i<j con `L[i] > L[j]` (o `<`) contados con dos bucles, O(n²) → recuento con mezcla ordenada
    (merge sort), O(n log n). Solo `list[int]` (con `<` cambiado de signo se cuentan los pares crecientes)."""
    listas = _elementos_de(fn, {"int"})
    if any(isinstance(n, ast.Name) and n.id == "_inversiones" for n in ast.walk(fn)):
        return False
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        if not (isinstance(exterior.target, ast.Name) and len(exterior.body) == 1 and not exterior.orelse
                and isinstance(exterior.body[0], ast.For) and not exterior.body[0].orelse):
            continue
        i, interior = exterior.target.id, exterior.body[0]
        ri, rj = exterior.iter, interior.iter
        if not (isinstance(interior.target, ast.Name) and len(interior.body) == 1
                and isinstance(interior.body[0], ast.If) and not interior.body[0].orelse
                and len(interior.body[0].body) == 1
                and isinstance(ri, ast.Call) and isinstance(ri.func, ast.Name) and ri.func.id == "range"
                and len(ri.args) == 1 and isinstance(rj, ast.Call) and isinstance(rj.func, ast.Name)
                and rj.func.id == "range" and len(rj.args) == 2 and _es_i_mas_1(rj.args[0], i)
                and not ri.keywords and not rj.keywords):
            continue
        j, si = interior.target.id, interior.body[0]
        lista = next((L for L in listas if _es_largo_de(fn, ri.args[0], L) and _es_largo_de(fn, rj.args[1], L)), None)
        t, accion = si.test, si.body[0]
        if lista is None or not (isinstance(t, ast.Compare) and len(t.ops) == 1
                                 and isinstance(t.ops[0], (ast.Gt, ast.Lt))):
            continue

        def elem(x, k):
            return (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id == lista
                    and isinstance(x.slice, ast.Name) and x.slice.id == k)

        a, b = t.left, t.comparators[0]
        if elem(a, i) and elem(b, j):
            decreciente = isinstance(t.ops[0], ast.Gt)
        elif elem(a, j) and elem(b, i):
            decreciente = isinstance(t.ops[0], ast.Lt)
        else:
            continue
        if not (isinstance(accion, ast.AugAssign) and isinstance(accion.op, ast.Add)
                and isinstance(accion.target, ast.Name) and isinstance(accion.value, ast.Constant)
                and type(accion.value.value) is int and accion.value.value == 1
                and accion.target.id not in (i, j, lista)) or _fuera_de(fn, exterior, {i, j}):
            continue
        cuerpo = _cuerpo_que_contiene(fn, exterior)
        if cuerpo is None:
            continue
        datos = ast.Name(lista, ast.Load()) if decreciente else ast.ListComp(
            ast.UnaryOp(ast.USub(), ast.Name("_x", ast.Load())),
            [ast.comprehension(ast.Name("_x", ast.Store()), ast.Name(lista, ast.Load()), [], 0)])
        pos = next(k for k, y in enumerate(cuerpo) if y is exterior)
        cuerpo[pos:pos + 1] = [ast.AugAssign(ast.Name(accion.target.id, ast.Store()), ast.Add(),
                                             ast.Call(ast.Name("_inversiones", ast.Load()), [datos], []))]
        _precalcular(fn, ast.parse(_CONTAR_INVERSIONES).body)
        ast.fix_missing_locations(fn)
        return True
    return False


def invertir_a_mano(fn: ast.FunctionDef) -> bool:
    """`r = ""` + `for c in S: r = c + r` (cada pieza delante: O(n²) copias) → `r = "".join([*S][::-1])`. Exacto: las
    mismas piezas en el mismo orden, y el mismo TypeError si alguna no es texto."""
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        k = 0
        while k + 1 < len(cuerpo):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            k += 1
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and ini.value.value == "" and isinstance(bucle, ast.For)
                    and isinstance(bucle.target, ast.Name) and not bucle.orelse and len(bucle.body) == 1):
                continue
            r, c, st = ini.targets[0].id, bucle.target.id, bucle.body[0]
            # `for c in reversed(S): r = r + c` (o +=) con S seguro un texto → `r = S[::-1]`.
            it = bucle.iter
            if (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "reversed"
                    and len(it.args) == 1 and isinstance(it.args[0], ast.Name) and it.args[0].id in _textos_seguros(fn)
                    and not _fuera_de(fn, bucle, {c})
                    and ((isinstance(st, ast.AugAssign) and isinstance(st.op, ast.Add) and isinstance(st.target, ast.Name)
                          and st.target.id == r and isinstance(st.value, ast.Name) and st.value.id == c)
                         or (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                             and st.targets[0].id == r and isinstance(st.value, ast.BinOp)
                             and isinstance(st.value.op, ast.Add) and isinstance(st.value.left, ast.Name)
                             and st.value.left.id == r and isinstance(st.value.right, ast.Name)
                             and st.value.right.id == c))):
                cuerpo[k - 1:k + 1] = [ast.Assign([ast.Name(r, ast.Store())], ast.Subscript(
                    ast.Name(it.args[0].id, ast.Load()),
                    ast.Slice(None, None, ast.UnaryOp(ast.USub(), ast.Constant(1))), ast.Load()))]
                cambiado = True
                continue
            if not (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                    and st.targets[0].id == r and isinstance(st.value, ast.BinOp) and isinstance(st.value.op, ast.Add)
                    and isinstance(st.value.left, ast.Name) and st.value.left.id == c
                    and isinstance(st.value.right, ast.Name) and st.value.right.id == r
                    and not _usa(bucle.iter, r) and not _fuera_de(fn, bucle, {c})):
                continue
            piezas = ast.Subscript(ast.List([ast.Starred(bucle.iter, ast.Load())], ast.Load()),
                                   ast.Slice(None, None, ast.UnaryOp(ast.USub(), ast.Constant(1))), ast.Load())
            cuerpo[k - 1:k + 1] = [ast.Assign([ast.Name(r, ast.Store())], ast.Call(
                ast.Attribute(ast.Constant(""), "join", ast.Load()), [piezas], []))]
            cambiado = True
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def suma_de_rebanadas(fn: ast.FunctionDef) -> bool:
    """`sum(L[:i])`, `sum(L[:i + 1])`, `sum(L[i:])`, `sum(L[i + 1:])` dentro de `for i in range(len(L))` copian y
    suman la mitad de la lista en cada vuelta: O(n²). Con un prefijo que se pone al día al empezar cada vuelta (`_hasta`)
    y el total calculado una vez, cada una es O(1). Solo `list[int]` (con float el redondeo cambiaría)."""
    listas = _elementos_de(fn, {"int"})
    for bucle in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        r = bucle.iter
        if not (isinstance(bucle.target, ast.Name) and isinstance(r, ast.Call) and isinstance(r.func, ast.Name)
                and r.func.id == "range" and 1 <= len(r.args) <= 2 and not r.keywords
                and (len(r.args) == 1 or (isinstance(r.args[0], ast.Constant) and type(r.args[0].value) is int
                                          and r.args[0].value >= 0))):
            continue
        i = bucle.target.id
        lista = next((L for L in listas if _es_largo_de(fn, r.args[-1], L)), None)
        if lista is None or _toca_nombres(bucle, {lista, i}) or any(
                isinstance(n, (ast.FunctionDef, ast.Lambda)) for n in ast.walk(bucle)):
            continue
        pref, hasta, total, k = (f"_{lista}_{x}" for x in ("pref", "hasta", "total", "k"))
        if any(isinstance(n, ast.Name) and n.id in (pref, hasta, total, k) for n in ast.walk(fn)):
            continue

        def nombre(n):
            return ast.Name(n, ast.Load())

        def elemento():
            return ast.Subscript(nombre(lista), nombre(i), ast.Load())

        cambios = 0
        usa_total = False
        for n in list(ast.walk(bucle)):
            for campo, valor in ast.iter_fields(n):
                hijos = valor if isinstance(valor, list) else [valor]
                for posicion, h in enumerate(hijos):
                    if not (isinstance(h, ast.Call) and isinstance(h.func, ast.Name) and h.func.id == "sum"
                            and len(h.args) == 1 and not h.keywords and isinstance(h.args[0], ast.Subscript)
                            and isinstance(h.args[0].value, ast.Name) and h.args[0].value.id == lista
                            and isinstance(h.args[0].slice, ast.Slice) and h.args[0].slice.step is None):
                        continue
                    bajo, alto = h.args[0].slice.lower, h.args[0].slice.upper
                    es_i = lambda x: isinstance(x, ast.Name) and x.id == i  # noqa: E731
                    if bajo is None and es_i(alto):
                        nuevo = nombre(pref)
                    elif bajo is None and alto is not None and _es_i_mas_1(alto, i):
                        nuevo = ast.BinOp(nombre(pref), ast.Add(), elemento())
                    elif alto is None and es_i(bajo):
                        nuevo, usa_total = ast.BinOp(nombre(total), ast.Sub(), nombre(pref)), True
                    elif alto is None and bajo is not None and _es_i_mas_1(bajo, i):
                        nuevo, usa_total = ast.BinOp(ast.BinOp(nombre(total), ast.Sub(), nombre(pref)), ast.Sub(),
                                                     elemento()), True
                    else:
                        continue
                    if isinstance(valor, list):
                        valor[posicion] = nuevo
                    else:
                        setattr(n, campo, nuevo)
                    cambios += 1
        if not cambios:
            continue
        padre = _cuerpo_que_contiene(fn, bucle)
        bucle.body[0:0] = [
            ast.For(ast.Name(k, ast.Store()), ast.Call(ast.Name("range", ast.Load()), [nombre(hasta), nombre(i)], []),
                    [ast.Assign([ast.Name(pref, ast.Store())], ast.BinOp(nombre(pref), ast.Add(), ast.Subscript(
                        nombre(lista), nombre(k), ast.Load())))], []),
            ast.Assign([ast.Name(hasta, ast.Store())], nombre(i))]
        antes = [ast.Assign([ast.Name(pref, ast.Store())], ast.Constant(0)),
                 ast.Assign([ast.Name(hasta, ast.Store())], ast.Constant(0))]
        if usa_total:
            antes.append(ast.Assign([ast.Name(total, ast.Store())], ast.Call(ast.Name("sum", ast.Load()),
                                                                             [nombre(lista)], [])))
        pos = next(n for n, x in enumerate(padre) if x is bucle)
        padre[pos:pos] = antes
        ast.fix_missing_locations(fn)
        return True
    return False


_FUNCIONES_PURAS = {"len", "abs", "str", "int", "float", "tuple", "ord", "chr", "min", "max", "sorted", "round",
                    "bool", "frozenset"}
_METODOS_PUROS = {"lower", "upper", "strip", "lstrip", "rstrip", "casefold", "title", "capitalize"}


def _expresion_pura(x: ast.AST) -> bool:
    """Sin efectos y con el mismo valor si se evalúa dos veces: nombres, constantes, índices, operaciones y llamadas a
    funciones o métodos de texto conocidos."""
    for n in ast.walk(x):
        if isinstance(n, ast.Call):
            if not ((isinstance(n.func, ast.Name) and n.func.id in _FUNCIONES_PURAS)
                    or (isinstance(n.func, ast.Attribute) and n.func.attr in _METODOS_PUROS)):
                return False
        elif not isinstance(n, (ast.Name, ast.Constant, ast.Subscript, ast.Slice, ast.Attribute, ast.BinOp,
                                ast.UnaryOp, ast.Tuple, ast.Load, ast.operator, ast.unaryop, ast.keyword)):
            return False
    return True


def unicos_con_fromkeys(fn: ast.FunctionDef) -> bool:
    """`r = []` + `for x in IT: if x not in r: r.append(x)` → `r = list(dict.fromkeys(IT))` (con una expresión pura
    E de x en vez de x: `dict.fromkeys(E for x in IT)`): mismo orden de primera
    aparición y la misma igualdad (identidad, luego ==; 1, 1.0 y True cuentan como el mismo, y queda el primero),
    todo en C. Con elementos no hashables da TypeError: la versión +respaldo vuelve al original."""
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        k = 0
        while k + 1 < len(cuerpo):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            k += 1
            r = _lista_vacia_inicial(ini)
            if not (r and isinstance(bucle, ast.For)
                    and isinstance(bucle.target, ast.Name) and not bucle.orelse and len(bucle.body) == 1
                    and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse
                    and len(bucle.body[0].body) == 1):
                continue
            x, si = bucle.target.id, bucle.body[0]
            t, a = si.test, si.body[0]
            if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.NotIn)
                    and isinstance(t.comparators[0], ast.Name) and t.comparators[0].id == r
                    and isinstance(a, ast.Expr) and isinstance(a.value, ast.Call)
                    and isinstance(a.value.func, ast.Attribute) and a.value.func.attr == "append"
                    and isinstance(a.value.func.value, ast.Name) and a.value.func.value.id == r
                    and len(a.value.args) == 1 and ast.dump(a.value.args[0]) == ast.dump(t.left)
                    and _expresion_pura(t.left) and not _usa(t.left, r)
                    and not _usa(bucle.iter, r) and not _fuera_de(fn, bucle, {x})):
                continue
            claves = (bucle.iter if isinstance(t.left, ast.Name) and t.left.id == x else ast.GeneratorExp(
                t.left, [ast.comprehension(bucle.target, bucle.iter, [], 0)]))
            cuerpo[k - 1:k + 1] = [_reasignar(ini, ast.Call(ast.Name("list", ast.Load()), [
                ast.Call(ast.Attribute(ast.Name("dict", ast.Load()), "fromkeys", ast.Load()), [claves], [])], []))]
            cambiado = True
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def racha_desde_cada_inicio(fn: ast.FunctionDef) -> bool:
    """Dentro de `for i in range(len(L))`: `c = 0; for j in range(i, len(L)): if L[j] == L[i]: c += 1 else: break`
    vuelve a recorrer la racha que empieza en i: O(n²) con rachas largas. Las rachas de todos los inicios se precalculan
    de derecha a izquierda en O(n). Solo `list[int]`/`list[str]` (== transitivo; con nan, L[i] == L[i] es falso).
    También con un predicado que no depende de i (`if L[j] == ' '`, `if L[j] % 3 == 0`...): la racha de elementos
    que lo cumplen desde i. El predicado no puede lanzar según el valor (nada de índices, `ord` ni `% n`), porque
    ahora se evalúa en todos los elementos y el original solo hasta el primer fallo."""
    listas = dict(_elementos_de(fn, {"int", "str"}))
    listas.update({t: "str" for t in _textos_seguros(fn) if t in
                   {a.arg for a in fn.args.args + fn.args.kwonlyargs}})
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        r = exterior.iter
        if not (isinstance(exterior.target, ast.Name) and isinstance(r, ast.Call) and isinstance(r.func, ast.Name)
                and r.func.id == "range" and len(r.args) == 1 and not r.keywords):
            continue
        i = exterior.target.id
        lista = next((L for L in listas if _es_largo_de(fn, r.args[0], L)), None)
        if lista is None or _toca_nombres(exterior, {lista, i}):
            continue
        cuerpo = exterior.body
        for k in range(len(cuerpo) - 1):
            ini, interior = cuerpo[k], cuerpo[k + 1]
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and type(ini.value.value) is int
                    and ini.value.value in (0, 1)
                    and isinstance(interior, ast.For) and isinstance(interior.target, ast.Name)
                    and not interior.orelse and isinstance(interior.body[-1], ast.If)):
                continue
            c, j, rj, si = ini.targets[0].id, interior.target.id, interior.iter, interior.body[-1]
            # Temporales antes del if (`p = L[j]; es = p == p[::-1]; if es:`): se sustituyen en la condición si
            # solo se usan dentro de este bucle y se asignan una vez.
            temporales: Dict[str, ast.expr] = {}
            for st in interior.body[:-1]:
                if not (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)):
                    break
                nombre_t = st.targets[0].id

                class _Pon(ast.NodeTransformer):
                    def visit_Name(self, n):
                        return copy.deepcopy(temporales[n.id]) if n.id in temporales else n

                temporales[nombre_t] = _Pon().visit(copy.deepcopy(st.value))
            if len(temporales) != len(interior.body) - 1 or any(
                    t in (c, j, i, lista) or sum(isinstance(n, ast.Name) and n.id == t for n in ast.walk(fn))
                    != sum(isinstance(n, ast.Name) and n.id == t for n in ast.walk(interior))
                    or sum(isinstance(n, ast.Name) and n.id == t and isinstance(n.ctx, ast.Store)
                           for n in ast.walk(fn)) != 1 for t in temporales):
                continue
            if temporales:
                class _Sustituye(ast.NodeTransformer):
                    def visit_Name(self, n):
                        return copy.deepcopy(temporales[n.id]) if n.id in temporales else n

                si = ast.If(_Sustituye().visit(copy.deepcopy(si.test)), si.body, si.orelse)
            # Dos formas: `c = 0; for j in range(i, n)` o, comparando con el anterior, `c = 1; for j in range(i + 1, n)`.
            desde_siguiente = ini.value.value == 1
            if not (isinstance(rj, ast.Call) and isinstance(rj.func, ast.Name) and rj.func.id == "range"
                    and len(rj.args) == 2 and _es_largo_de(fn, rj.args[1], lista) and len(si.body) == 1
                    and len(si.orelse) == 1 and isinstance(si.orelse[0], ast.Break)):
                continue
            ini_j = rj.args[0]
            if desde_siguiente:
                if not (isinstance(ini_j, ast.BinOp) and isinstance(ini_j.op, ast.Add)
                        and isinstance(ini_j.left, ast.Name) and ini_j.left.id == i
                        and isinstance(ini_j.right, ast.Constant) and ini_j.right.value == 1):
                    continue
            elif not (isinstance(ini_j, ast.Name) and ini_j.id == i):
                continue

            def elem(x, v):
                return (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id == lista
                        and isinstance(x.slice, ast.Name) and x.slice.id == v)

            suma = si.body[0]
            t = si.test
            iguales = not desde_siguiente and (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)
                       and ((elem(t.left, j) and elem(t.comparators[0], i))
                            or (elem(t.left, i) and elem(t.comparators[0], j))))
            predicado = None
            if not iguales:
                # P(L[j], j) sin i: L[j] → _e y j → _j; que no pueda lanzar según el valor.
                def anterior(x):
                    return (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id == lista
                            and isinstance(x.slice, ast.BinOp) and isinstance(x.slice.op, ast.Sub)
                            and isinstance(x.slice.left, ast.Name) and x.slice.left.id == j
                            and isinstance(x.slice.right, ast.Constant) and x.slice.right.value == 1)

                class _Cambio(ast.NodeTransformer):
                    def visit_Subscript(self, n):
                        if elem(n, j):
                            return ast.Name("_e", ast.Load())
                        if desde_siguiente and anterior(n):  # j >= i + 1 >= 1: L[j - 1] es el elemento anterior
                            return ast.Name("_p", ast.Load())
                        return self.generic_visit(n)

                    def visit_Name(self, n):
                        return ast.Name("_j", ast.Load()) if n.id == j else n

                p_ = _Cambio().visit(copy.deepcopy(t))
                fijos = {x.arg: _anotacion_base(x.annotation) for x in fn.args.args + fn.args.kwonlyargs
                         if _anotacion_base(x.annotation) in ("int", "str") and _no_cambia(fn, x.arg)}
                fijos["_j"] = "int"
                fijos["_p"] = listas[lista]
                nombres = {n.id for n in ast.walk(p_) if isinstance(n, ast.Name)} - {"len"}
                # Dividir entre un int fijo vale si la racha es lo primero de la vuelta (k == 0): si es 0, original y
                # tabla lanzan ZeroDivisionError con el primer elemento que miran (y con lista vacía ninguno lanza).
                if (_usa(p_, i) or "_e" not in nombres or nombres - {"_e"} - set(fijos)
                        or (listas[lista] == "str" and any(isinstance(n, ast.BinOp) for n in ast.walk(p_)))
                        or not _clave_hashable(p_, "_e", listas[lista], fijos)
                        or any((isinstance(n, ast.Subscript) and not (
                                    # Un trozo de constantes de un texto nunca lanza (`_e[::-1]`).
                                    listas[lista] == "str" and isinstance(n.value, ast.Name) and n.value.id == "_e"
                                    and isinstance(n.slice, ast.Slice) and all(
                                        x is None or isinstance(x, ast.Constant) and type(x.value) is int
                                        or isinstance(x, ast.UnaryOp) and isinstance(x.operand, ast.Constant)
                                        for x in (n.slice.lower, n.slice.upper, n.slice.step))))
                               or (isinstance(n, ast.Name) and n.id == "ord")
                               or (isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Mod, ast.FloorDiv))
                                   and not isinstance(n.right, ast.Constant)
                                   and not (isinstance(n.right, ast.Name) and fijos.get(n.right.id) == "int"
                                            and n.right.id != "_j" and k == 0))
                               for n in ast.walk(p_))):
                    continue
                predicado = p_
            if not (isinstance(suma, ast.AugAssign) and isinstance(suma.op, ast.Add)
                    and isinstance(suma.target, ast.Name) and suma.target.id == c
                    and isinstance(suma.value, ast.Constant) and type(suma.value.value) is int
                    and suma.value.value == 1 and not _fuera_de(fn, interior, {j})):
                continue
            racha, q = f"_{lista}_racha", f"_{lista}_q"
            padre = _cuerpo_que_contiene(fn, exterior)
            if padre is None or any(isinstance(n, ast.Name) and n.id in (racha, q) for n in ast.walk(fn)):
                continue
            if predicado is None:
                plantilla = ast.parse(
                    f"{racha} = [0] * (len({lista}) + 1)\n"
                    f"for {q} in range(len({lista}) - 1, -1, -1):\n"
                    f"    {racha}[{q}] = {racha}[{q} + 1] + 1 if {q} + 1 < len({lista}) and "
                    f"{lista}[{q} + 1] == {lista}[{q}] else 1\n").body
            else:
                class _Vuelta(ast.NodeTransformer):
                    def visit_Name(self, n):
                        if n.id == "_e":
                            return ast.Subscript(ast.Name(lista, ast.Load()), ast.Name(q, ast.Load()), ast.Load())
                        if n.id == "_p":
                            return ast.parse(f"{lista}[{q} - 1]", mode="eval").body
                        return ast.Name(q, ast.Load()) if n.id == "_j" else n

                cumple = ast.unparse(_Vuelta().visit(copy.deepcopy(predicado)))
                plantilla = ast.parse(
                    f"{racha} = [0] * (len({lista}) + 1)\n"
                    f"for {q} in range(len({lista}) - 1, {0 if desde_siguiente else -1}, -1):\n"
                    f"    {racha}[{q}] = {racha}[{q} + 1] + 1 if {cumple} else 0\n").body
            if desde_siguiente:  # i + 1 <= len(L): la tabla tiene esa casilla (vale 0 al final)
                cuerpo[k:k + 2] = ast.parse(f"{c} = 1 + {racha}[{i} + 1]").body
            else:
                cuerpo[k:k + 2] = [ast.Assign([ast.Name(c, ast.Store())], ast.Subscript(
                    ast.Name(racha, ast.Load()), ast.Name(i, ast.Load()), ast.Load()))]
            pos = next(n for n, x in enumerate(padre) if x is exterior)
            padre[pos:pos] = plantilla
            ast.fix_missing_locations(fn)
            return True
    return False


def siguiente_con_pila(fn: ast.FunctionDef) -> bool:
    """Dentro de `for i in range(len(L))`: `for j in range(i + 1, len(L)): if L[j] OP L[i]: <cuerpo>; break` busca
    el siguiente elemento menor/mayor: O(n²). Con una pila monótona se calcula de una vez, para todo i, el primer
    j > i que cumple (o -1), y queda `if _L_sig[i] != -1: j = _L_sig[i]; <cuerpo>`. Exacto con `list[int]` o
    `list[str]` (orden total: la pila guarda valores ordenados y comparar nunca lanza). El cuerpo no puede tener
    `break`/`continue` del bucle interior, y j no se usa fuera."""
    listas = _elementos_de(fn, {"int", "str"})
    giro = {ast.Lt: ast.Gt, ast.Gt: ast.Lt, ast.LtE: ast.GtE, ast.GtE: ast.LtE}
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        r = exterior.iter
        if not (isinstance(exterior.target, ast.Name) and isinstance(r, ast.Call) and isinstance(r.func, ast.Name)
                and r.func.id == "range" and len(r.args) == 1 and not r.keywords):
            continue
        i = exterior.target.id
        lista = next((L for L in listas if _es_largo_de(fn, r.args[0], L)), None)
        # L no cambia en la función (lo asegura _elementos_de); i solo la asigna el propio bucle (`R[i] = ...` vale).
        if lista is None or any(isinstance(n, ast.Name) and n.id == i and isinstance(n.ctx, (ast.Store, ast.Del))
                                and n is not exterior.target for n in ast.walk(exterior)):
            continue
        for cuerpo in [c for n in ast.walk(exterior) for c in (getattr(n, "body", None), getattr(n, "orelse", None))
                       if isinstance(c, list) and c and isinstance(c[0], ast.stmt)]:
            for k, interior in enumerate(cuerpo):
                if not (isinstance(interior, ast.For) and isinstance(interior.target, ast.Name)
                        and not interior.orelse and len(interior.body) == 1 and isinstance(interior.body[0], ast.If)
                        and not interior.body[0].orelse and interior is not exterior):
                    continue
                j, rj, si = interior.target.id, interior.iter, interior.body[0]
                if not (isinstance(rj, ast.Call) and isinstance(rj.func, ast.Name) and rj.func.id == "range"
                        and len(rj.args) == 2 and not rj.keywords and isinstance(rj.args[0], ast.BinOp)
                        and isinstance(rj.args[0].op, ast.Add) and isinstance(rj.args[0].left, ast.Name)
                        and rj.args[0].left.id == i and isinstance(rj.args[0].right, ast.Constant)
                        and rj.args[0].right.value == 1 and _es_largo_de(fn, rj.args[1], lista)
                        and len(si.body) >= 1 and isinstance(si.body[-1], ast.Break)):
                    continue

                def elem(x, v):
                    return (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id == lista
                            and isinstance(x.slice, ast.Name) and x.slice.id == v)

                t = si.test
                if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and type(t.ops[0]) in giro):
                    continue
                if elem(t.left, j) and elem(t.comparators[0], i):
                    op = type(t.ops[0])
                elif elem(t.left, i) and elem(t.comparators[0], j):
                    op = giro[type(t.ops[0])]
                else:
                    continue
                resto = si.body[:-1]
                if any(isinstance(n, (ast.Break, ast.Continue)) for st in resto for n in ast.walk(st)) \
                        or any(isinstance(n, (ast.For, ast.While)) for st in resto for n in ast.walk(st)) \
                        or _fuera_de(fn, interior, {j}) or any(
                            isinstance(n, ast.Name) and n.id in (j, i) and isinstance(n.ctx, ast.Store)
                            for st in resto for n in ast.walk(st)):
                    continue
                sig, pila, q = f"_{lista}_sig", f"_{lista}_pila", f"_{lista}_q"
                padre = _cuerpo_que_contiene(fn, exterior)
                if padre is None or any(isinstance(n, ast.Name) and n.id in (sig, pila, q) for n in ast.walk(fn)):
                    continue
                simbolo = {ast.Lt: "<", ast.Gt: ">", ast.LtE: "<=", ast.GtE: ">="}[op]
                plantilla = ast.parse(
                    f"{sig} = [-1] * len({lista})\n{pila} = []\n"
                    f"for {q} in range(len({lista})):\n"
                    f"    while {pila} and {lista}[{q}] {simbolo} {lista}[{pila}[-1]]:\n"
                    f"        {sig}[{pila}.pop()] = {q}\n"
                    f"    {pila}.append({q})\n").body
                nuevo = ast.parse(f"if {sig}[{i}] != -1:\n    {j} = {sig}[{i}]\n").body[0]
                nuevo.body.extend(resto)
                cuerpo[k] = nuevo
                pos = next(n for n, x in enumerate(padre) if x is exterior)
                padre[pos:pos] = plantilla
                ast.fix_missing_locations(fn)
                return True
    return False


def producto_maximo_ordenando(fn: ast.FunctionDef) -> bool:
    """Máximo de `L[i] * L[j]` (i < j) o de `L[i] * L[j] * L[m]` (i < j < m) con bucles anidados, O(n²)/O(n³) →
    ordenar una vez: el mayor producto de dos es `max(s[0]*s[1], s[-1]*s[-2])` y el de tres,
    `max(s[-1]*s[-2]*s[-3], s[0]*s[1]*s[-1])`. Solo `list[int]` (producto exacto, sin nan). La actualización debe ser
    de máximo (`m = max(m, p)`, `if p > m: m = p`, `if m is None or p > m: m = p`): el resultado es el máximo de todos
    los productos, y de enteros iguales da igual cuál. Las variables de los bucles y la temporal no se usan fuera."""
    listas = set(_elementos_de(fn, {"int"}))

    def rango(it, desde):
        if not (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "range"
                and not it.keywords and len(it.args) == (1 if desde is None else 2)):
            return None
        if desde is not None and not _es_i_mas_1(it.args[0], desde):
            return None
        return it.args[-1]

    for cuerpo in list(_cuerpos(fn)):
        for k, ext in enumerate(cuerpo):
            if not (isinstance(ext, ast.For) and isinstance(ext.target, ast.Name) and not ext.orelse
                    and len(ext.body) == 1 and isinstance(ext.body[0], ast.For)):
                continue
            hasta = rango(ext.iter, None)
            lista = next((L for L in listas if hasta is not None and _es_largo_de(fn, hasta, L)), None)
            if lista is None:
                continue
            indices, bucle = [ext.target.id], ext.body[0]
            while (isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                   and len(indices) < 3):
                h = rango(bucle.iter, indices[-1])
                if h is None or not _es_largo_de(fn, h, lista):
                    break
                indices.append(bucle.target.id)
                if len(bucle.body) == 1 and isinstance(bucle.body[0], ast.For):
                    bucle = bucle.body[0]
                else:
                    break
            if len(indices) < 2 or len(set(indices)) != len(indices) or not isinstance(bucle, ast.For) \
                    or bucle.target.id != indices[-1]:
                continue
            interior = bucle.body
            temp = None
            if len(interior) == 2 and isinstance(interior[0], ast.Assign) and len(interior[0].targets) == 1 \
                    and isinstance(interior[0].targets[0], ast.Name):
                temp, producto, actualiza = interior[0].targets[0].id, interior[0].value, interior[1]
            elif len(interior) == 1:
                producto, actualiza = None, interior[0]
            else:
                continue

            def factores(e):
                if isinstance(e, ast.BinOp) and isinstance(e.op, ast.Mult):
                    return factores(e.left) + factores(e.right)
                return [e]

            def es_producto(e):
                fs = factores(e)
                return (len(fs) == len(indices) and all(
                    isinstance(f, ast.Subscript) and isinstance(f.value, ast.Name) and f.value.id == lista
                    and isinstance(f.slice, ast.Name) for f in fs)
                    and sorted(f.slice.id for f in fs) == sorted(indices))

            def es_valor(e):
                return (isinstance(e, ast.Name) and e.id == temp) if temp else es_producto(e)

            if temp is not None and not es_producto(producto):
                continue
            # La actualización de máximo: devuelve el nombre del acumulado y la forma.
            mejor = forma = None
            a = actualiza
            if (isinstance(a, ast.Assign) and len(a.targets) == 1 and isinstance(a.targets[0], ast.Name)
                    and isinstance(a.value, ast.Call) and isinstance(a.value.func, ast.Name)
                    and a.value.func.id == "max" and len(a.value.args) == 2 and not a.value.keywords):
                x, y = a.value.args
                m_ = a.targets[0].id
                if isinstance(x, ast.Name) and x.id == m_ and es_valor(y) or \
                        isinstance(y, ast.Name) and y.id == m_ and es_valor(x):
                    mejor, forma = m_, "max"
            elif (isinstance(a, ast.If) and not a.orelse and len(a.body) == 1 and isinstance(a.body[0], ast.Assign)
                  and len(a.body[0].targets) == 1 and isinstance(a.body[0].targets[0], ast.Name)
                  and es_valor(a.body[0].value)):
                m_ = a.body[0].targets[0].id

                def mayor(t):
                    return (isinstance(t, ast.Compare) and len(t.ops) == 1 and (
                        isinstance(t.ops[0], ast.Gt) and es_valor(t.left) and isinstance(t.comparators[0], ast.Name)
                        and t.comparators[0].id == m_
                        or isinstance(t.ops[0], ast.Lt) and isinstance(t.left, ast.Name) and t.left.id == m_
                        and es_valor(t.comparators[0])))

                t = a.test
                if mayor(t):
                    mejor, forma = m_, "si"
                elif (isinstance(t, ast.BoolOp) and isinstance(t.op, ast.Or) and len(t.values) == 2
                      and isinstance(t.values[0], ast.Compare) and len(t.values[0].ops) == 1
                      and isinstance(t.values[0].ops[0], ast.Is) and isinstance(t.values[0].left, ast.Name)
                      and t.values[0].left.id == m_ and isinstance(t.values[0].comparators[0], ast.Constant)
                      and t.values[0].comparators[0].value is None and mayor(t.values[1])):
                    mejor, forma = m_, "none"
            if mejor is None or mejor in indices or mejor in (temp, lista):
                continue
            usados = set(indices) | ({temp} if temp else set())
            if _fuera_de(fn, ext, usados):
                continue
            s_ = f"_{lista}_ord"
            if any(isinstance(n, ast.Name) and n.id == s_ for n in ast.walk(fn)):
                continue
            if len(indices) == 2:
                formula = f"max({s_}[0] * {s_}[1], {s_}[-1] * {s_}[-2])"
            else:
                formula = f"max({s_}[-1] * {s_}[-2] * {s_}[-3], {s_}[0] * {s_}[1] * {s_}[-1])"
            v = temp or f"_{lista}_prod"
            actual = {"max": f"{mejor} = max({mejor}, {v})", "si": f"if {v} > {mejor}:\n        {mejor} = {v}",
                      "none": f"if {mejor} is None or {v} > {mejor}:\n        {mejor} = {v}"}[forma]
            cuerpo[k] = ast.parse(f"if len({lista}) >= {len(indices)}:\n    {s_} = sorted({lista})\n"
                                  f"    {v} = {formula}\n    {actual}\n").body[0]
            ast.fix_missing_locations(fn)
            return True
    return False


def lis_con_bisect(fn: ast.FunctionDef) -> bool:
    """Subsecuencia creciente más larga por programación dinámica, O(n²): con `D` iniciada a unos (`[1] * len(L)`),
    `for i in range(len(L)): for j in range(i): if L[j] < L[i]: if D[j] + 1 > D[i]: D[i] = D[j] + 1` (o
    `D[i] = max(D[i], D[j] + 1)`) → paciencia con `bisect`, O(n log n): la posición p de L[i] en las colas es
    exactamente lo que D[i] - 1 valdría (la racha creciente más larga que acaba en i). `<` usa bisect_left y `<=`,
    bisect_right; `>`/`>=` igual sobre -L[i] (solo enteros). `list[int]`/`list[str]` sin modificar; D solo se escribe
    al iniciarla y en ese bucle, y j no se usa fuera."""
    listas = _elementos_de(fn, {"int", "str"})
    for cuerpo in list(_cuerpos(fn)):
        for k, ext in enumerate(cuerpo):
            if not (isinstance(ext, ast.For) and isinstance(ext.target, ast.Name) and not ext.orelse
                    and len(ext.body) == 1 and isinstance(ext.body[0], ast.For) and not ext.body[0].orelse
                    and isinstance(ext.body[0].target, ast.Name) and len(ext.body[0].body) == 1
                    and isinstance(ext.body[0].body[0], ast.If) and not ext.body[0].body[0].orelse):
                continue
            i, interior = ext.target.id, ext.body[0]
            j, si = interior.target.id, interior.body[0]
            r, rj = ext.iter, interior.iter
            if not (isinstance(r, ast.Call) and isinstance(r.func, ast.Name) and r.func.id == "range"
                    and len(r.args) == 1 and not r.keywords and isinstance(rj, ast.Call)
                    and isinstance(rj.func, ast.Name) and rj.func.id == "range" and len(rj.args) == 1
                    and not rj.keywords and isinstance(rj.args[0], ast.Name) and rj.args[0].id == i):
                continue
            lista = next((L for L in listas if _es_largo_de(fn, r.args[0], L)), None)
            if lista is None:
                continue

            def elem(x, v, nombre=None):
                return (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name)
                        and x.value.id == (nombre or lista) and isinstance(x.slice, ast.Name) and x.slice.id == v)

            # Condición de orden (L[j] OP L[i]) y la actualización, anidadas o con `and`.
            if isinstance(si.test, ast.BoolOp) and isinstance(si.test.op, ast.And) and len(si.test.values) == 2 \
                    and len(si.body) == 1:
                orden, mejora, cuerpo_d = si.test.values[0], si.test.values[1], si.body
            elif len(si.body) == 1 and isinstance(si.body[0], ast.If) and not si.body[0].orelse:
                orden, mejora, cuerpo_d = si.test, si.body[0].test, si.body[0].body
            elif len(si.body) == 1:
                orden, mejora, cuerpo_d = si.test, None, si.body
            else:
                continue
            if not (isinstance(orden, ast.Compare) and len(orden.ops) == 1
                    and type(orden.ops[0]) in (ast.Lt, ast.LtE, ast.Gt, ast.GtE)):
                continue
            op = type(orden.ops[0])
            if elem(orden.left, i) and elem(orden.comparators[0], j):
                op = {ast.Lt: ast.Gt, ast.Gt: ast.Lt, ast.LtE: ast.GtE, ast.GtE: ast.LtE}[op]
            elif not (elem(orden.left, j) and elem(orden.comparators[0], i)):
                continue
            if op in (ast.Gt, ast.GtE) and listas[lista] != "int":
                continue
            if not (len(cuerpo_d) == 1 and isinstance(cuerpo_d[0], ast.Assign) and len(cuerpo_d[0].targets) == 1
                    and isinstance(cuerpo_d[0].targets[0], ast.Subscript)
                    and isinstance(cuerpo_d[0].targets[0].value, ast.Name)):
                continue
            D = cuerpo_d[0].targets[0].value.id
            if not elem(cuerpo_d[0].targets[0], i, D) or D in (lista, i, j):
                continue
            v = cuerpo_d[0].value

            def mas_uno(x):
                return (isinstance(x, ast.BinOp) and isinstance(x.op, ast.Add) and elem(x.left, j, D)
                        and isinstance(x.right, ast.Constant) and x.right.value == 1 and type(x.right.value) is int)

            if mejora is None:  # D[i] = max(D[i], D[j] + 1)
                if not (isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "max"
                        and len(v.args) == 2 and not v.keywords
                        and (elem(v.args[0], i, D) and mas_uno(v.args[1]) or elem(v.args[1], i, D) and mas_uno(v.args[0]))):
                    continue
            else:  # if D[j] + 1 > D[i]: D[i] = D[j] + 1
                if not (mas_uno(v) and isinstance(mejora, ast.Compare) and len(mejora.ops) == 1 and (
                        isinstance(mejora.ops[0], ast.Gt) and mas_uno(mejora.left) and elem(mejora.comparators[0], i, D)
                        or isinstance(mejora.ops[0], ast.Lt) and elem(mejora.left, i, D)
                        and mas_uno(mejora.comparators[0]))):
                    continue
            # D: una sola asignación previa en el mismo cuerpo, a unos y del largo de L; solo se escribe aquí.
            inicios = [n for n in cuerpo[:k] if isinstance(n, ast.Assign) and len(n.targets) == 1
                       and isinstance(n.targets[0], ast.Name) and n.targets[0].id == D]
            if len(inicios) != 1:
                continue
            ini = inicios[0].value
            unos = (isinstance(ini, ast.BinOp) and isinstance(ini.op, ast.Mult) and isinstance(ini.left, ast.List)
                    and len(ini.left.elts) == 1 and isinstance(ini.left.elts[0], ast.Constant)
                    and ini.left.elts[0].value == 1 and type(ini.left.elts[0].value) is int
                    and _es_largo_de(fn, ini.right, lista)) or (
                isinstance(ini, ast.ListComp) and isinstance(ini.elt, ast.Constant) and ini.elt.value == 1
                and type(ini.elt.value) is int and len(ini.generators) == 1 and not ini.generators[0].ifs
                and isinstance(ini.generators[0].iter, ast.Call)
                and isinstance(ini.generators[0].iter.func, ast.Name) and ini.generators[0].iter.func.id == "range"
                and len(ini.generators[0].iter.args) == 1
                and _es_largo_de(fn, ini.generators[0].iter.args[0], lista))
            escrituras = [n for n in ast.walk(fn) if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign,
                                                                    ast.Delete))
                          and any(isinstance(t, ast.Name) and t.id == D for o in (
                              n.targets if isinstance(n, (ast.Assign, ast.Delete)) else [n.target])
                              for t in ast.walk(o))]
            if not unos or len(escrituras) != 2 or any(
                    isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
                    and n.func.value.id == D for n in ast.walk(fn)) or _fuera_de(fn, interior, {j}) \
                    or any(isinstance(n, ast.Name) and n.id == i and isinstance(n.ctx, ast.Store)
                           and n is not ext.target for n in ast.walk(ext)):
                continue
            colas, pos = f"_{lista}_colas", f"_{lista}_p"
            if any(isinstance(n, ast.Name) and n.id in (colas, pos) for n in ast.walk(fn)):
                continue
            func = "bisect_left" if op in (ast.Lt, ast.Gt) else "bisect_right"
            x = f"{lista}[{i}]" if op in (ast.Lt, ast.LtE) else f"-{lista}[{i}]"
            nuevo = ast.parse(
                f"import bisect as _bisect\n{colas} = []\n"
                f"for {i} in range({ast.unparse(r.args[0])}):\n"
                f"    {pos} = _bisect.{func}({colas}, {x})\n"
                f"    if {pos} == len({colas}):\n        {colas}.append({x})\n"
                f"    else:\n        {colas}[{pos}] = {x}\n"
                f"    {D}[{i}] = {pos} + 1\n").body
            cuerpo[k:k + 1] = nuevo
            ast.fix_missing_locations(fn)
            return True
    return False


def subcadena_a_in(fn: ast.FunctionDef) -> bool:
    """Buscar una subcadena a mano: `f = False; for i in range(len(S) - len(T) + 1): if S[i:i + len(T)] == T:
    f = True [break]` → `f = T in S` (y `f = True ... f = False` → `not in`); sin bandera, `...: return X` →
    `if T in S: return X`. Exacto con S y T `str` seguros: con T vacía, el bucle mira S[0:0] == '' (sí está) y si T es
    más larga que S no da ninguna vuelta (no está), igual que `in`. i no se usa fuera."""
    textos = _textos_seguros(fn)

    def largo(x, nombre):
        return (isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id == "len" and len(x.args) == 1
                and not x.keywords and isinstance(x.args[0], ast.Name) and x.args[0].id == nombre)

    for cuerpo in list(_cuerpos(fn)):
        for k, bucle in enumerate(cuerpo):
            if not (isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                    and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse):
                continue
            i, si, r = bucle.target.id, bucle.body[0], bucle.iter
            # range(len(S) - len(T) + 1)
            if not (isinstance(r, ast.Call) and isinstance(r.func, ast.Name) and r.func.id == "range"
                    and len(r.args) == 1 and not r.keywords and isinstance(r.args[0], ast.BinOp)
                    and isinstance(r.args[0].op, ast.Add) and isinstance(r.args[0].right, ast.Constant)
                    and r.args[0].right.value == 1 and type(r.args[0].right.value) is int
                    and isinstance(r.args[0].left, ast.BinOp) and isinstance(r.args[0].left.op, ast.Sub)
                    and isinstance(r.args[0].left.left, ast.Call) and isinstance(r.args[0].left.right, ast.Call)):
                continue
            S = getattr(r.args[0].left.left.args[0], "id", None) if r.args[0].left.left.args else None
            T = getattr(r.args[0].left.right.args[0], "id", None) if r.args[0].left.right.args else None
            if not (S in textos and T in textos and S != T and largo(r.args[0].left.left, S)
                    and largo(r.args[0].left.right, T)) or i in (S, T):
                continue
            t = si.test
            if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)):
                continue

            def tramo(x):  # S[i:i + len(T)]
                return (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id == S
                        and isinstance(x.slice, ast.Slice) and x.slice.step is None
                        and isinstance(x.slice.lower, ast.Name) and x.slice.lower.id == i
                        and isinstance(x.slice.upper, ast.BinOp) and isinstance(x.slice.upper.op, ast.Add)
                        and isinstance(x.slice.upper.left, ast.Name) and x.slice.upper.left.id == i
                        and largo(x.slice.upper.right, T))

            if not ((tramo(t.left) and isinstance(t.comparators[0], ast.Name) and t.comparators[0].id == T)
                    or (tramo(t.comparators[0]) and isinstance(t.left, ast.Name) and t.left.id == T)):
                continue
            if _fuera_de(fn, bucle, {i}):
                continue
            esta = ast.Compare(ast.Name(T, ast.Load()), [ast.In()], [ast.Name(S, ast.Load())])
            resto = [x for x in si.body if not isinstance(x, ast.Break)]
            if (len(si.body) == 1 and isinstance(si.body[0], ast.Return) and si.body[0].value is not None
                    and not _usa(si.body[0].value, i) and _expresion_pura(si.body[0].value)):
                cuerpo[k] = ast.If(esta, si.body, [])
                ast.fix_missing_locations(fn)
                return True
            ini = cuerpo[k - 1] if k else None
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and isinstance(ini.value.value, bool)
                    and len(resto) == 1 and (len(si.body) == 1 or isinstance(si.body[-1], ast.Break))
                    and isinstance(resto[0], ast.Assign) and len(resto[0].targets) == 1
                    and isinstance(resto[0].targets[0], ast.Name) and resto[0].targets[0].id == ini.targets[0].id
                    and isinstance(resto[0].value, ast.Constant) and resto[0].value.value is (not ini.value.value)):
                continue
            if ini.value.value is True:
                esta = ast.Compare(ast.Name(T, ast.Load()), [ast.NotIn()], [ast.Name(S, ast.Load())])
            cuerpo[k - 1:k + 1] = [ast.Assign([ast.Name(ini.targets[0].id, ast.Store())], esta)]
            ast.fix_missing_locations(fn)
            return True
    return False


def dominancia_en_tramo(fn: ast.FunctionDef) -> bool:
    """Dentro de `for i in range([c,] len(L))`: `f = True; for j in range(i + 1, len(L)) (o range(i)): if L[j] OP L[i]:
    f = False [break]` mira si algún elemento del sufijo (o prefijo) supera a L[i]: O(n²). Con una tabla del máximo
    (OP `>`/`>=`) o mínimo (`<`/`<=`) de cada sufijo/prefijo (None si está vacío) queda
    `f = not (_t[i + 1] is not None and _t[i + 1] OP L[i])`. Con `f = False ... f = True`, sin el `not`. Solo
    `list[int]`/`list[str]` sin modificar (orden total: el extremo decide); j no se usa fuera."""
    listas = _elementos_de(fn, {"int", "str"})
    giro = {ast.Lt: ast.Gt, ast.Gt: ast.Lt, ast.LtE: ast.GtE, ast.GtE: ast.LtE}
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For) and isinstance(n.target, ast.Name)]:
        r = exterior.iter
        if not (isinstance(r, ast.Call) and isinstance(r.func, ast.Name) and r.func.id == "range" and not r.keywords
                and 1 <= len(r.args) <= 2 and (len(r.args) == 1 or isinstance(r.args[0], ast.Constant)
                                               and type(r.args[0].value) is int and r.args[0].value >= 0)):
            continue
        i = exterior.target.id
        lista = next((L for L in listas if _es_largo_de(fn, r.args[-1], L)), None)
        if lista is None or any(isinstance(n, ast.Name) and n.id == i and isinstance(n.ctx, ast.Store)
                                and n is not exterior.target for n in ast.walk(exterior)):
            continue

        def elem(x, v):
            return (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id == lista
                    and isinstance(x.slice, ast.Name) and x.slice.id == v)

        for cuerpo in [c for n in ast.walk(exterior) for c in (getattr(n, "body", None), getattr(n, "orelse", None))
                       if isinstance(c, list) and c and isinstance(c[0], ast.stmt) and c is not exterior.orelse]:
            for k in range(1, len(cuerpo)):
                ini, bucle = cuerpo[k - 1], cuerpo[k]
                if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                        and isinstance(ini.value, ast.Constant) and isinstance(ini.value.value, bool)
                        and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                        and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse):
                    continue
                f, j, si, rj = ini.targets[0].id, bucle.target.id, bucle.body[0], bucle.iter
                resto = [st for st in si.body if not isinstance(st, ast.Break)]
                if not (len(resto) == 1 and (len(si.body) == 1 or isinstance(si.body[-1], ast.Break))
                        and isinstance(resto[0], ast.Assign) and len(resto[0].targets) == 1
                        and isinstance(resto[0].targets[0], ast.Name) and resto[0].targets[0].id == f
                        and isinstance(resto[0].value, ast.Constant)
                        and resto[0].value.value is (not ini.value.value)):
                    continue
                if not (isinstance(rj, ast.Call) and isinstance(rj.func, ast.Name) and rj.func.id == "range"
                        and not rj.keywords):
                    continue
                if len(rj.args) == 2 and _es_i_mas_1(rj.args[0], i) and _es_largo_de(fn, rj.args[1], lista):
                    sufijo = True
                elif (len(rj.args) == 1 and isinstance(rj.args[0], ast.Name) and rj.args[0].id == i) or (
                        len(rj.args) == 2 and isinstance(rj.args[0], ast.Constant) and rj.args[0].value == 0
                        and isinstance(rj.args[1], ast.Name) and rj.args[1].id == i):
                    sufijo = False
                else:
                    continue
                t = si.test
                if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and type(t.ops[0]) in giro):
                    continue
                if elem(t.left, j) and elem(t.comparators[0], i):
                    op = type(t.ops[0])
                elif elem(t.left, i) and elem(t.comparators[0], j):
                    op = giro[type(t.ops[0])]
                else:
                    continue
                if _fuera_de(fn, bucle, {j}) or f in (i, j, lista):
                    continue
                maximo = op in (ast.Gt, ast.GtE)
                tabla, q = f"_{lista}_{'suf' if sufijo else 'pre'}_{'max' if maximo else 'min'}", f"_{lista}_q"
                padre = _cuerpo_que_contiene(fn, exterior)
                if padre is None or any(isinstance(n, ast.Name) and n.id in (tabla, q) for n in ast.walk(fn)):
                    continue
                cmp_ = ">" if maximo else "<"
                if sufijo:
                    plantilla = (f"{tabla} = [None] * (len({lista}) + 1)\n"
                                 f"for {q} in range(len({lista}) - 1, -1, -1):\n"
                                 f"    {tabla}[{q}] = {lista}[{q}] if {tabla}[{q} + 1] is None or "
                                 f"{lista}[{q}] {cmp_} {tabla}[{q} + 1] else {tabla}[{q} + 1]\n")
                    celda = f"{tabla}[{i} + 1]"
                else:
                    plantilla = (f"{tabla} = [None] * (len({lista}) + 1)\n"
                                 f"for {q} in range(len({lista})):\n"
                                 f"    {tabla}[{q} + 1] = {lista}[{q}] if {tabla}[{q}] is None or "
                                 f"{lista}[{q}] {cmp_} {tabla}[{q}] else {tabla}[{q}]\n")
                    celda = f"{tabla}[{i}]"
                simbolo = {ast.Gt: ">", ast.GtE: ">=", ast.Lt: "<", ast.LtE: "<="}[op]
                existe = f"{celda} is not None and {celda} {simbolo} {lista}[{i}]"
                valor = f"not ({existe})" if ini.value.value is True else f"({existe})"
                cuerpo[k - 1:k + 1] = ast.parse(f"{f} = {valor}").body
                pos = next(n for n, x in enumerate(padre) if x is exterior)
                padre[pos:pos] = ast.parse(plantilla).body
                ast.fix_missing_locations(fn)
                return True
    return False


def suma_de_rebanada_con_tabla(fn: ast.FunctionDef) -> bool:
    """`sum(L[A:B])` dentro de un bucle suma el trozo entero en cada vuelta (ventanas, rangos...). Con una tabla de
    prefijos de L, calculada antes del bucle más exterior que la contiene, es `_pre[B] - _pre[A]` cuando el trozo
    cabe (`0 <= A <= B <= len(L)`); si no, se deja el `sum` original (índices negativos o fuera de rango). Solo
    `list[int]` que no cambia en la función (con float, el redondeo cambiaría) y A, B puras (se evalúan dos veces)."""
    listas = _elementos_de(fn, {"int"})
    if not listas:
        return False
    padres: Dict[int, ast.AST] = {}
    for n in ast.walk(fn):
        for h in ast.iter_child_nodes(n):
            padres[id(h)] = n
    for nodo in list(ast.walk(fn)):
        if not (isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id == "sum"
                and len(nodo.args) == 1 and not nodo.keywords and isinstance(nodo.args[0], ast.Subscript)
                and isinstance(nodo.args[0].value, ast.Name) and nodo.args[0].value.id in listas
                and isinstance(nodo.args[0].slice, ast.Slice) and nodo.args[0].slice.step is None):
            continue
        L, rebanada = nodo.args[0].value.id, nodo.args[0].slice
        A, B = rebanada.lower, rebanada.upper
        if (A is None and B is None) or any(x is not None and not _expresion_pura(x) for x in (A, B)):
            continue
        # El bucle más exterior que lo contiene (en su cuerpo, no en lo que recorre).
        exterior, hijo, actual = None, nodo, padres.get(id(nodo))
        while actual is not None and actual is not fn:
            if isinstance(actual, (ast.For, ast.While)) and any(hijo is x for x in actual.body):
                exterior = actual
            if isinstance(actual, (ast.FunctionDef, ast.Lambda, ast.ListComp, ast.GeneratorExp, ast.SetComp,
                                   ast.DictComp)) and actual is not fn:
                exterior = None
                break
            hijo, actual = actual, padres.get(id(actual))
        if exterior is None:
            continue
        padre = _cuerpo_que_contiene(fn, exterior)
        tabla, x = f"_{L}_pre", f"_{L}_x"
        if padre is None or any(isinstance(n, ast.Name) and n.id in (tabla, x) for n in ast.walk(fn)):
            continue
        a = ast.unparse(A) if A is not None else "0"
        b = ast.unparse(B) if B is not None else f"len({L})"
        nuevo = ast.parse(f"({tabla}[{b}] - {tabla}[{a}] if 0 <= {a} <= {b} <= len({L}) else {ast.unparse(nodo)})",
                          mode="eval").body
        p_ = padres[id(nodo)]
        for campo, valor in ast.iter_fields(p_):
            if valor is nodo:
                setattr(p_, campo, nuevo)
            elif isinstance(valor, list):
                for k, v in enumerate(valor):
                    if v is nodo:
                        valor[k] = nuevo
        pos = next(n for n, st in enumerate(padre) if st is exterior)
        padre[pos:pos] = ast.parse(f"{tabla} = [0]\nfor {x} in {L}:\n    {tabla}.append({tabla}[-1] + {x})\n").body
        # Las demás sumas de L en el mismo bucle reutilizan la tabla.
        for otro in list(ast.walk(exterior)):
            if not (isinstance(otro, ast.Call) and isinstance(otro.func, ast.Name) and otro.func.id == "sum"
                    and len(otro.args) == 1 and not otro.keywords and isinstance(otro.args[0], ast.Subscript)
                    and isinstance(otro.args[0].value, ast.Name) and otro.args[0].value.id == L
                    and isinstance(otro.args[0].slice, ast.Slice) and otro.args[0].slice.step is None
                    and any(y is not None for y in (otro.args[0].slice.lower, otro.args[0].slice.upper))
                    and all(y is None or _expresion_pura(y) for y in (otro.args[0].slice.lower,
                                                                         otro.args[0].slice.upper))):
                continue
            if any(isinstance(m, ast.IfExp) and any(z is otro for z in ast.walk(m.orelse)) for m in ast.walk(exterior)):
                continue  # es el respaldo de una ya cambiada
            a2 = ast.unparse(otro.args[0].slice.lower) if otro.args[0].slice.lower is not None else "0"
            b2 = ast.unparse(otro.args[0].slice.upper) if otro.args[0].slice.upper is not None else f"len({L})"
            sustituto = ast.parse(f"({tabla}[{b2}] - {tabla}[{a2}] if 0 <= {a2} <= {b2} <= len({L}) "
                                  f"else {ast.unparse(otro)})", mode="eval").body
            for m in ast.walk(exterior):
                for campo, valor in ast.iter_fields(m):
                    if valor is otro:
                        setattr(m, campo, sustituto)
                    elif isinstance(valor, list):
                        for k, v in enumerate(valor):
                            if v is otro:
                                valor[k] = sustituto
        ast.fix_missing_locations(fn)
        return True
    return False


def _predicado_que_no_lanza(p: ast.AST, x: str, tipo: str, fijos: Dict[str, str]) -> bool:
    """¿`p` depende solo de `x` (un `tipo`: "int" o "str" de un carácter o texto), de parámetros fijos y constantes, y
    no puede lanzar? Así se puede evaluar sobre todos los elementos de antemano: comparaciones entre valores del mismo
    tipo, `in` sobre una constante de texto (con x texto), métodos de texto sin argumentos, len, aritmética sin
    dividir."""
    def tipo_de(e):
        if isinstance(e, ast.Name):
            return tipo if e.id == x else fijos.get(e.id)
        if isinstance(e, ast.Constant):
            return {int: "int", str: "str", bool: "bool"}.get(type(e.value))
        if isinstance(e, ast.Call) and isinstance(e.func, ast.Name) and e.func.id == "len" and len(e.args) == 1 \
                and not e.keywords and tipo_de(e.args[0]) == "str":
            return "int"
        if isinstance(e, ast.Call) and isinstance(e.func, ast.Attribute) and not e.args and not e.keywords \
                and tipo_de(e.func.value) == "str":
            if e.func.attr in _PREDICADOS_DE_TEXTO:
                return "bool"
            if e.func.attr in _METODOS_PUROS:
                return "str"
            return None
        if isinstance(e, ast.BinOp) and isinstance(e.op, (ast.Add, ast.Sub, ast.Mult)):
            a, b = tipo_de(e.left), tipo_de(e.right)
            return "int" if a == b == "int" else None
        if isinstance(e, ast.BinOp) and isinstance(e.op, (ast.Mod, ast.FloorDiv)):  # solo entre constantes no nulas
            return "int" if (tipo_de(e.left) == "int" and isinstance(e.right, ast.Constant)
                             and type(e.right.value) is int and e.right.value != 0) else None
        if isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.Not):
            return "bool" if tipo_de(e.operand) else None
        if isinstance(e, ast.BoolOp):
            return "bool" if all(tipo_de(v) for v in e.values) else None
        if isinstance(e, ast.Compare):
            lados = [e.left, *e.comparators]
            for op, a, b in zip(e.ops, lados, lados[1:]):
                ta, tb = tipo_de(a), tipo_de(b)
                if ta is None or tb is None:
                    return None
                if isinstance(op, (ast.In, ast.NotIn)):
                    if not (ta == "str" and tb == "str"):
                        return None
                elif isinstance(op, (ast.Eq, ast.NotEq)):
                    continue
                elif {ta, tb} - {"int", "bool"} and ta != tb:
                    return None  # ordenar un int con un str lanza TypeError
            return "bool"
        return None

    return tipo_de(p) is not None


def conteo_en_rebanada_con_tabla(fn: ast.FunctionDef) -> bool:
    """Dentro de un bucle: `c = 0; for x in L[A:B]: if P(x): c += 1` cuenta en el trozo entero en cada vuelta
    (ventanas). Con una tabla de cuántos cumplen P en cada prefijo, calculada antes del bucle exterior:
    `c = _cnt[B] - _cnt[A]` si el trozo cabe (`0 <= A <= B <= len(L)`), y si no, el bucle original. L, un parámetro
    `str`, `list[int]` o `list[str]` sin modificar; P no puede lanzar (se evalúa en todos los elementos de antemano)."""
    listas = dict(_elementos_de(fn, {"int", "str"}))
    listas.update({a.arg: "str" for a in fn.args.args + fn.args.kwonlyargs
                   if _anotacion_base(a.annotation) == "str" and _no_cambia(fn, a.arg)})
    if not listas:
        return False
    fijos = {a.arg: _anotacion_base(a.annotation) for a in fn.args.args + fn.args.kwonlyargs
             if _anotacion_base(a.annotation) in ("int", "str") and _no_cambia(fn, a.arg)}
    for exterior in [n for n in ast.walk(fn) if isinstance(n, (ast.For, ast.While))]:
        if _cuerpo_que_contiene(fn, exterior) is None:
            continue
        for cuerpo in [c for n in ast.walk(exterior) for c in (getattr(n, "body", None), getattr(n, "orelse", None))
                       if isinstance(c, list) and c and isinstance(c[0], ast.stmt) and c is not exterior.orelse]:
            for k in range(1, len(cuerpo)):
                ini, bucle = cuerpo[k - 1], cuerpo[k]
                if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                        and isinstance(ini.value, ast.Constant) and ini.value.value == 0
                        and type(ini.value.value) is int and isinstance(bucle, ast.For)
                        and isinstance(bucle.target, ast.Name) and not bucle.orelse and len(bucle.body) == 1
                        and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse
                        and len(bucle.body[0].body) == 1 and isinstance(bucle.iter, ast.Subscript)
                        and isinstance(bucle.iter.value, ast.Name) and bucle.iter.value.id in listas
                        and isinstance(bucle.iter.slice, ast.Slice) and bucle.iter.slice.step is None):
                    continue
                c, x, L, si = ini.targets[0].id, bucle.target.id, bucle.iter.value.id, bucle.body[0]
                A, B = bucle.iter.slice.lower, bucle.iter.slice.upper
                st = si.body[0]
                if not (isinstance(st, ast.AugAssign) and isinstance(st.op, ast.Add) and isinstance(st.target, ast.Name)
                        and st.target.id == c and isinstance(st.value, ast.Constant) and st.value.value == 1
                        and type(st.value.value) is int):
                    continue
                if (A is None and B is None) or any(y is not None and (not _expresion_pura(y) or _usa(y, c))
                                                    for y in (A, B)):
                    continue
                if x in fijos or not _predicado_que_no_lanza(si.test, x, listas[L], fijos) or _usa(si.test, c) \
                        or _fuera_de(fn, bucle, {x}):
                    continue
                tabla, q = f"_{L}_cuenta_pre", f"_{L}_q"
                if any(isinstance(n, ast.Name) and n.id in (tabla, q) for n in ast.walk(fn)):
                    continue

                class _Elem(ast.NodeTransformer):
                    def visit_Name(self, n):
                        return ast.Subscript(ast.Name(L, ast.Load()), ast.Name(q, ast.Load()), ast.Load()) \
                            if n.id == x else n

                cumple = ast.unparse(_Elem().visit(copy.deepcopy(si.test)))
                a = ast.unparse(A) if A is not None else "0"
                b = ast.unparse(B) if B is not None else f"len({L})"
                nuevo = ast.parse(f"if 0 <= {a} <= {b} <= len({L}):\n    {c} = {tabla}[{b}] - {tabla}[{a}]\n").body[0]
                nuevo.orelse = [copy.deepcopy(ini), copy.deepcopy(bucle)]
                cuerpo[k - 1:k + 1] = [nuevo]
                padre = _cuerpo_que_contiene(fn, exterior)
                pos = next(n for n, s_ in enumerate(padre) if s_ is exterior)
                padre[pos:pos] = ast.parse(
                    f"{tabla} = [0] * (len({L}) + 1)\nfor {q} in range(len({L})):\n"
                    f"    {tabla}[{q} + 1] = {tabla}[{q}] + (1 if {cumple} else 0)\n").body
                ast.fix_missing_locations(fn)
                return True
    return False


def extremo_de_rebanada_con_tabla(fn: ast.FunctionDef) -> bool:
    """`max(L[A:B])` / `min(L[A:B])` dentro de un bucle recorre el trozo en cada vuelta (máximo de cada ventana...).
    Con una tabla dispersa (sparse table) calculada antes del bucle exterior, cada consulta es O(1):
    `max(_t[j][A], _t[j][B - 2**j])` con `j = (B - A).bit_length() - 1`, cuando `0 <= A < B <= len(L)`; si no (trozo
    vacío: ValueError; índices negativos), el original. Solo `list[int]`/`list[str]` sin modificar: orden total, y de
    valores iguales da igual cuál se devuelve."""
    listas = _elementos_de(fn, {"int", "str"})
    if not listas:
        return False
    padres: Dict[int, ast.AST] = {}
    for n in ast.walk(fn):
        for h in ast.iter_child_nodes(n):
            padres[id(h)] = n
    for nodo in list(ast.walk(fn)):
        if not (isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id in ("max", "min")
                and len(nodo.args) == 1 and not nodo.keywords and isinstance(nodo.args[0], ast.Subscript)
                and isinstance(nodo.args[0].value, ast.Name) and nodo.args[0].value.id in listas
                and isinstance(nodo.args[0].slice, ast.Slice) and nodo.args[0].slice.step is None):
            continue
        L, rebanada, f = nodo.args[0].value.id, nodo.args[0].slice, nodo.func.id
        A, B = rebanada.lower, rebanada.upper
        if (A is None and B is None) or any(x is not None and not _expresion_pura(x) for x in (A, B)):
            continue
        exterior, hijo, actual = None, nodo, padres.get(id(nodo))
        while actual is not None and actual is not fn:
            if isinstance(actual, (ast.For, ast.While)) and any(hijo is x for x in actual.body):
                exterior = actual
            if isinstance(actual, (ast.FunctionDef, ast.Lambda, ast.ListComp, ast.GeneratorExp, ast.SetComp,
                                   ast.DictComp)):
                exterior = None
                break
            hijo, actual = actual, padres.get(id(actual))
        if exterior is None:
            continue
        padre = _cuerpo_que_contiene(fn, exterior)
        tabla, q, j, nivel = f"_{L}_{f}_disp", f"_{L}_q", f"_{L}_j", f"_{L}_nivel"
        if padre is None or any(isinstance(n, ast.Name) and n.id in (tabla, q, j, nivel) for n in ast.walk(fn)):
            continue
        a = ast.unparse(A) if A is not None else "0"
        b = ast.unparse(B) if B is not None else f"len({L})"
        nuevo = ast.parse(
            f"({f}({tabla}[({b} - {a}).bit_length() - 1][{a}], "
            f"{tabla}[({b} - {a}).bit_length() - 1][{b} - (1 << ({b} - {a}).bit_length() - 1)]) "
            f"if 0 <= {a} < {b} <= len({L}) else {ast.unparse(nodo)})", mode="eval").body
        p_ = padres[id(nodo)]
        for campo, valor in ast.iter_fields(p_):
            if valor is nodo:
                setattr(p_, campo, nuevo)
            elif isinstance(valor, list):
                for k, v in enumerate(valor):
                    if v is nodo:
                        valor[k] = nuevo
        pos = next(n for n, st in enumerate(padre) if st is exterior)
        padre[pos:pos] = ast.parse(
            f"{tabla} = [list({L})]\n{j} = 1\n"
            f"while (1 << {j}) <= len({L}):\n"
            f"    {nivel} = {tabla}[-1]\n"
            f"    {tabla}.append([{f}({nivel}[{q}], {nivel}[{q} + (1 << {j} - 1)]) "
            f"for {q} in range(len({L}) - (1 << {j}) + 1)])\n"
            f"    {j} += 1\n").body
        ast.fix_missing_locations(fn)
        return True
    return False


def conteo_de_subcadena(fn: ast.FunctionDef) -> bool:
    """Contar apariciones (también solapadas) a mano: `for i in range(len(S)) (o range(len(S) - len(T) + 1)): if
    S[i:i + len(T)] == T: n += 1` compara un trozo en cada posición en Python → buscar con `S.find(T, p + 1)` (en C).
    Con T no vacía, toda aparición empieza antes de len(S) - len(T) + 1, así que las dos formas cuentan las mismas; con
    T vacía, cada posición del rango cuenta: `n += len(range(...))`. S y T `str` seguros; i no se usa fuera."""
    textos = _textos_seguros(fn)

    def largo(x, nombre):
        return (isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id == "len" and len(x.args) == 1
                and not x.keywords and isinstance(x.args[0], ast.Name) and x.args[0].id == nombre)

    for cuerpo in list(_cuerpos(fn)):
        for k, bucle in enumerate(cuerpo):
            if not (isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                    and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse
                    and len(bucle.body[0].body) == 1 and isinstance(bucle.iter, ast.Call)
                    and isinstance(bucle.iter.func, ast.Name) and bucle.iter.func.id == "range"
                    and len(bucle.iter.args) == 1 and not bucle.iter.keywords):
                continue
            i, si, arg = bucle.target.id, bucle.body[0], bucle.iter.args[0]
            st, t = si.body[0], si.test
            if not (isinstance(st, ast.AugAssign) and isinstance(st.op, ast.Add) and isinstance(st.target, ast.Name)
                    and isinstance(st.value, ast.Constant) and st.value.value == 1 and type(st.value.value) is int
                    and isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)):
                continue
            n = st.target.id
            tramo, otro = (t.left, t.comparators[0]) if isinstance(t.left, ast.Subscript) else (t.comparators[0], t.left)
            if not (isinstance(tramo, ast.Subscript) and isinstance(tramo.value, ast.Name)
                    and isinstance(otro, ast.Name) and isinstance(tramo.slice, ast.Slice) and tramo.slice.step is None):
                continue
            S, T, sl = tramo.value.id, otro.id, tramo.slice
            if not (S in textos and T in textos and S != T and n not in (S, T, i)
                    and isinstance(sl.lower, ast.Name) and sl.lower.id == i and isinstance(sl.upper, ast.BinOp)
                    and isinstance(sl.upper.op, ast.Add) and isinstance(sl.upper.left, ast.Name)
                    and sl.upper.left.id == i and largo(sl.upper.right, T)):
                continue
            forma_corta = (isinstance(arg, ast.BinOp) and isinstance(arg.op, ast.Add) and isinstance(arg.right, ast.Constant)
                           and arg.right.value == 1 and isinstance(arg.left, ast.BinOp) and isinstance(arg.left.op, ast.Sub)
                           and largo(arg.left.left, S) and largo(arg.left.right, T))
            if not (largo(arg, S) or forma_corta) or _fuera_de(fn, bucle, {i}):
                continue
            pos = f"_{S}_pos"
            if any(isinstance(x, ast.Name) and x.id == pos for x in ast.walk(fn)):
                continue
            cuerpo[k] = ast.parse(
                f"if len({T}):\n    {pos} = {S}.find({T})\n    while {pos} != -1:\n        {n} += 1\n"
                f"        {pos} = {S}.find({T}, {pos} + 1)\nelse:\n    {n} += len(range({ast.unparse(arg)}))\n").body[0]
            ast.fix_missing_locations(fn)
            return True
    return False


def racha_sin_repetidos(fn: ast.FunctionDef) -> bool:
    """Dentro de `for i in range(len(L))`: `V = [] (o set()); c = 0; for j in range(i, len(L)): if L[j] in V: break;
    V.append(L[j]) (o add); c += 1` mide la racha sin repetidos que empieza en i: O(n²). Esa racha acaba en el primer
    k >= i cuyo valor vuelve a salir: `c = M[i] - i`, con `sig[k]` la siguiente posición del mismo valor (o n) y M el
    mínimo de cada sufijo de sig, O(n) con un dict. L `str`, `list[int]` o `list[str]` sin modificar (== y hash
    coinciden); V y j no se usan fuera de su bucle."""
    listas = dict(_elementos_de(fn, {"int", "str"}))
    listas.update({a.arg: "str" for a in fn.args.args + fn.args.kwonlyargs
                   if _anotacion_base(a.annotation) == "str" and _no_cambia(fn, a.arg)})
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For) and isinstance(n.target, ast.Name)]:
        r = exterior.iter
        if not (isinstance(r, ast.Call) and isinstance(r.func, ast.Name) and r.func.id == "range" and len(r.args) == 1
                and not r.keywords):
            continue
        i = exterior.target.id
        lista = next((L for L in listas if _es_largo_de(fn, r.args[0], L)), None)
        if lista is None or any(isinstance(n, ast.Name) and n.id == i and isinstance(n.ctx, ast.Store)
                                and n is not exterior.target for n in ast.walk(exterior)):
            continue
        cuerpo = exterior.body
        for k in range(len(cuerpo)):
            interior = cuerpo[k]
            if not (isinstance(interior, ast.For) and isinstance(interior.target, ast.Name) and not interior.orelse
                    and len(interior.body) == 3 and k >= 2):
                continue
            j, rj = interior.target.id, interior.iter
            if not (isinstance(rj, ast.Call) and isinstance(rj.func, ast.Name) and rj.func.id == "range"
                    and len(rj.args) == 2 and isinstance(rj.args[0], ast.Name) and rj.args[0].id == i
                    and _es_largo_de(fn, rj.args[1], lista)):
                continue
            # Las dos inicializaciones justo antes (en cualquier orden): V = [] / set() y c = 0.
            ini = {}
            for st in cuerpo[k - 2:k]:
                if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
                    v = st.value
                    if isinstance(v, ast.Constant) and v.value == 0 and type(v.value) is int:
                        ini["c"] = st.targets[0].id
                    elif (isinstance(v, ast.List) and not v.elts) or (isinstance(v, ast.Call)
                                                                     and isinstance(v.func, ast.Name)
                                                                     and v.func.id == "set" and not v.args):
                        ini["V"] = st.targets[0].id
            if set(ini) != {"c", "V"}:
                continue
            c, V = ini["c"], ini["V"]

            def elem(x):
                return (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id == lista
                        and isinstance(x.slice, ast.Name) and x.slice.id == j)

            si, mete, suma = interior.body
            if not (isinstance(si, ast.If) and not si.orelse and len(si.body) == 1 and isinstance(si.body[0], ast.Break)
                    and isinstance(si.test, ast.Compare) and len(si.test.ops) == 1 and isinstance(si.test.ops[0], ast.In)
                    and elem(si.test.left) and isinstance(si.test.comparators[0], ast.Name)
                    and si.test.comparators[0].id == V
                    and isinstance(mete, ast.Expr) and isinstance(mete.value, ast.Call)
                    and isinstance(mete.value.func, ast.Attribute) and mete.value.func.attr in ("append", "add")
                    and isinstance(mete.value.func.value, ast.Name) and mete.value.func.value.id == V
                    and len(mete.value.args) == 1 and elem(mete.value.args[0])
                    and isinstance(suma, (ast.AugAssign, ast.Assign))):
                continue
            if isinstance(suma, ast.AugAssign):
                ok_suma = (isinstance(suma.op, ast.Add) and isinstance(suma.target, ast.Name) and suma.target.id == c
                           and isinstance(suma.value, ast.Constant) and suma.value.value == 1)
            else:
                ok_suma = (len(suma.targets) == 1 and isinstance(suma.targets[0], ast.Name) and suma.targets[0].id == c
                           and isinstance(suma.value, ast.BinOp) and isinstance(suma.value.op, ast.Add)
                           and isinstance(suma.value.left, ast.Name) and suma.value.left.id == c
                           and isinstance(suma.value.right, ast.Constant) and suma.value.right.value == 1)
            if not ok_suma or _fuera_de(fn, interior, {j}) or len({c, V, i, j, lista}) != 5:
                continue
            # V solo vive aquí: se crea en esta vuelta y no se usa fuera de estas sentencias.
            usos_V = sum(isinstance(n, ast.Name) and n.id == V for n in ast.walk(fn))
            if usos_V != 3:
                continue
            sig, M, q, ult = f"_{lista}_sig", f"_{lista}_hasta", f"_{lista}_q", f"_{lista}_ult"
            padre = _cuerpo_que_contiene(fn, exterior)
            if padre is None or any(isinstance(n, ast.Name) and n.id in (sig, M, q, ult) for n in ast.walk(fn)):
                continue
            plantilla = ast.parse(
                f"{M} = [len({lista})] * (len({lista}) + 1)\n{ult} = {{}}\n"
                f"for {q} in range(len({lista}) - 1, -1, -1):\n"
                f"    {M}[{q}] = min({M}[{q} + 1], {ult}.get({lista}[{q}], len({lista})))\n"
                f"    {ult}[{lista}[{q}]] = {q}\n").body
            cuerpo[k - 2:k + 1] = ast.parse(f"{c} = {M}[{i}] - {i}").body
            pos = next(n for n, x in enumerate(padre) if x is exterior)
            padre[pos:pos] = plantilla
            ast.fix_missing_locations(fn)
            return True
    return False


def separador_a_mano(fn: ast.FunctionDef) -> bool:
    """`R = ''` y, en un bucle, `if R == '': R = T else: R = R + SEP + T` copia el texto entero en cada vuelta: O(n²).
    Con una lista de trozos y su largo total (R está vacío justo cuando el largo es 0, igual que en el original aunque
    algún T sea '') se une una vez al salir del bucle. T tiene que ser texto seguro (f-string, str(...), constante o
    una variable que solo recibe eso) y SEP una constante; R solo se usa ahí y después del bucle."""
    def es_texto(e, fuera=None):
        if isinstance(e, ast.JoinedStr) or (isinstance(e, ast.Constant) and isinstance(e.value, str)):
            return True
        if isinstance(e, ast.Call) and isinstance(e.func, ast.Name) and e.func.id == "str" and len(e.args) == 1:
            return True
        if isinstance(e, ast.IfExp):
            return es_texto(e.body) and es_texto(e.orelse)
        if isinstance(e, ast.Name) and fuera is not None:
            asig = [n for n in ast.walk(fn) if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.For,
                                                                ast.comprehension, ast.NamedExpr))
                    and any(isinstance(t, ast.Name) and t.id == e.id for t in ast.walk(
                        n.targets[0] if isinstance(n, ast.Assign) and len(n.targets) == 1 else
                        getattr(n, "target", ast.Tuple([], ast.Load()))))]
            return bool(asig) and all(isinstance(n, ast.Assign) and len(n.targets) == 1 and es_texto(n.value)
                                      for n in asig)
        return False

    def vacio(test, R):
        if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
            return isinstance(test.operand, ast.Name) and test.operand.id == R
        return (isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq)
                and isinstance(test.left, ast.Name) and test.left.id == R
                and isinstance(test.comparators[0], ast.Constant) and test.comparators[0].value == "")

    for cuerpo in list(_cuerpos(fn)):
        for k, ini in enumerate(cuerpo):
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and ini.value.value == ""):
                continue
            R = ini.targets[0].id
            bucle = next((b for b in cuerpo[k + 1:] if isinstance(b, (ast.For, ast.While)) and _usa(b, R)), None)
            if bucle is None or bucle.orelse or any(_usa(b, R) for b in cuerpo[k + 1:cuerpo.index(bucle)]):
                continue
            sis = [n for n in ast.walk(bucle) if isinstance(n, ast.If) and vacio(n.test, R)]
            if len(sis) != 1:
                continue
            si = sis[0]
            if not (len(si.body) == 1 and len(si.orelse) == 1 and isinstance(si.body[0], ast.Assign)
                    and len(si.body[0].targets) == 1 and isinstance(si.body[0].targets[0], ast.Name)
                    and si.body[0].targets[0].id == R):
                continue
            T = si.body[0].value
            otro = si.orelse[0]
            if isinstance(otro, ast.AugAssign) and isinstance(otro.op, ast.Add) and isinstance(otro.target, ast.Name) \
                    and otro.target.id == R:
                suma = otro.value
                ok = isinstance(suma, ast.BinOp) and isinstance(suma.op, ast.Add)
                sep, t2 = (suma.left, suma.right) if ok else (None, None)
            elif isinstance(otro, ast.Assign) and len(otro.targets) == 1 and isinstance(otro.targets[0], ast.Name) \
                    and otro.targets[0].id == R and isinstance(otro.value, ast.BinOp) and isinstance(otro.value.op, ast.Add) \
                    and isinstance(otro.value.left, ast.BinOp) and isinstance(otro.value.left.op, ast.Add) \
                    and isinstance(otro.value.left.left, ast.Name) and otro.value.left.left.id == R:
                sep, t2 = otro.value.left.right, otro.value.right
            else:
                continue
            if not (isinstance(sep, ast.Constant) and isinstance(sep.value, str) and t2 is not None
                    and ast.dump(t2) == ast.dump(T) and es_texto(T, fuera=True) and not _usa(T, R)):
                continue
            # R no se usa en el bucle salvo en ese if.
            usos = sum(isinstance(n, ast.Name) and n.id == R for n in ast.walk(bucle))
            if usos != sum(isinstance(n, ast.Name) and n.id == R for n in ast.walk(si)):
                continue
            partes, largo, t = f"_{R}_partes", f"_{R}_largo", f"_{R}_t"
            if any(isinstance(n, ast.Name) and n.id in (partes, largo, t) for n in ast.walk(fn)):
                continue
            nuevo = ast.parse(
                f"{t} = {ast.unparse(T)}\nif {largo} == 0:\n    {partes} = [{t}]\n    {largo} = len({t})\n"
                f"else:\n    {partes}.append({sep.value!r})\n    {partes}.append({t})\n"
                f"    {largo} += {len(sep.value)} + len({t})\n").body
            for n in ast.walk(bucle):
                for campo in ("body", "orelse"):
                    lista = getattr(n, campo, None)
                    if isinstance(lista, list) and any(x is si for x in lista):
                        j = next(i for i, x in enumerate(lista) if x is si)
                        lista[j:j + 1] = nuevo
            pos = next(i for i, x in enumerate(cuerpo) if x is bucle)
            cuerpo[pos + 1:pos + 1] = ast.parse(f"{R} = ''.join({partes})").body
            cuerpo[pos:pos] = ast.parse(f"{partes} = []\n{largo} = 0").body
            ast.fix_missing_locations(fn)
            return True
    return False


def distancia_minima_con_bisect(fn: ast.FunctionDef) -> bool:
    """`for x in A: for y in B: d = abs(x - y); if d < m: m = d` (o `m = min(m, abs(x - y))`) mira todos los pares:
    O(n·m). El mínimo de |x - y| para cada x está en uno de los dos vecinos de x en B ordenada, así que basta recorrer
    esos dos (`bisect`): el cuerpo del bucle no cambia, solo lo que recorre. A y B `list[int]` sin modificar."""
    listas = set(_elementos_de(fn, {"int"}))

    def distancia(e, x, y):
        return (isinstance(e, ast.Call) and isinstance(e.func, ast.Name) and e.func.id == "abs" and len(e.args) == 1
                and isinstance(e.args[0], ast.BinOp) and isinstance(e.args[0].op, ast.Sub)
                and {ast.unparse(e.args[0].left), ast.unparse(e.args[0].right)} == {x, y})

    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        if not (isinstance(exterior.target, ast.Name) and isinstance(exterior.iter, ast.Name)
                and exterior.iter.id in listas and len(exterior.body) == 1 and not exterior.orelse
                and isinstance(exterior.body[0], ast.For)):
            continue
        interior = exterior.body[0]
        if not (isinstance(interior.target, ast.Name) and isinstance(interior.iter, ast.Name)
                and interior.iter.id in listas and not interior.orelse):
            continue
        x, y, B = exterior.target.id, interior.target.id, interior.iter.id
        cuerpo, m, temporales = interior.body, None, set()
        if len(cuerpo) == 1 and isinstance(cuerpo[0], ast.Assign) and len(cuerpo[0].targets) == 1 \
                and isinstance(cuerpo[0].targets[0], ast.Name):
            m = cuerpo[0].targets[0].id
            v = cuerpo[0].value
            if not (isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "min" and len(v.args) == 2
                    and not v.keywords and isinstance(v.args[0], ast.Name) and v.args[0].id == m
                    and distancia(v.args[1], x, y)):
                continue
        else:
            d = None
            if len(cuerpo) == 2 and isinstance(cuerpo[0], ast.Assign) and len(cuerpo[0].targets) == 1 \
                    and isinstance(cuerpo[0].targets[0], ast.Name) and distancia(cuerpo[0].value, x, y):
                d, si = cuerpo[0].targets[0].id, cuerpo[1]
                temporales.add(d)
                valor = lambda e: isinstance(e, ast.Name) and e.id == d  # noqa: E731
            elif len(cuerpo) == 1:
                si = cuerpo[0]
                valor = lambda e: distancia(e, x, y)  # noqa: E731
            else:
                continue
            if not (isinstance(si, ast.If) and not si.orelse and len(si.body) == 1 and isinstance(si.body[0], ast.Assign)
                    and len(si.body[0].targets) == 1 and isinstance(si.body[0].targets[0], ast.Name)
                    and isinstance(si.test, ast.Compare) and len(si.test.ops) == 1
                    and isinstance(si.test.ops[0], (ast.Lt, ast.LtE)) and valor(si.test.left)
                    and isinstance(si.test.comparators[0], ast.Name)
                    and si.test.comparators[0].id == si.body[0].targets[0].id and valor(si.body[0].value)):
                continue
            m = si.body[0].targets[0].id
        if m in {x, y, B, exterior.iter.id} | temporales or x == y or _fuera_de(fn, exterior, {y} | temporales):
            continue
        orden, k = f"_{B}_ord", f"_{B}_k"
        padre = _cuerpo_que_contiene(fn, exterior)
        if padre is None or any(isinstance(n, ast.Name) and n.id in (orden, k, "_bisect") for n in ast.walk(fn)):
            continue
        interior.iter = ast.parse(f"{orden}[max(0, {k} - 1):{k} + 1]", mode="eval").body
        exterior.body.insert(0, ast.parse(f"{k} = _bisect.bisect_left({orden}, {x})").body[0])
        pos = next(i for i, st in enumerate(padre) if st is exterior)
        padre[pos:pos] = ast.parse(f"import bisect as _bisect\n{orden} = sorted({B})").body
        ast.fix_missing_locations(fn)
        return True
    return False


def _listas_locales_tipadas(fn: ast.FunctionDef, tipos: Set[str]) -> Dict[str, str]:
    """Listas locales cuyos elementos son seguro de un tipo T de `tipos`: {nombre: T}. Toda asignación es `[]` o una
    expresión de tipo T (`list(E)`, `sorted(E)`, `list(dict.fromkeys(E))`, `E[a:b]`, `A + B`, con E un parámetro
    `list[T]`, un `str` o otra lista así); solo reciben `append(x)` con x de tipo T (variable que recorre algo de
    tipo T, o `E[i]`) y `sort()`; dentro solo se reordenan (`L[a] = L[b]`)."""
    parametros = {a.arg: an.slice.id for a in fn.args.args + fn.args.kwonlyargs
                  for an in [a.annotation] if isinstance(an, ast.Subscript)
                  and _anotacion_base(an.value) in ("list", "List") and isinstance(an.slice, ast.Name)
                  and an.slice.id in tipos and _no_cambia(fn, a.arg)}

    textos = {a.arg for a in fn.args.args + fn.args.kwonlyargs
              if _anotacion_base(a.annotation) == "str" and _no_cambia(fn, a.arg)}
    todos_parametros = {a.arg for a in fn.args.args + fn.args.kwonlyargs + fn.args.posonlyargs}
    salida: Dict[str, str] = {}

    def tipo_de(e: ast.AST) -> Optional[str]:
        """Tipo de los ELEMENTOS de la expresión iterable `e`."""
        if isinstance(e, ast.Name):
            return (parametros.get(e.id) or salida.get(e.id)
                    or ("str" if e.id in textos and "str" in tipos else None))
        if isinstance(e, ast.Subscript) and isinstance(e.slice, ast.Slice):
            return tipo_de(e.value)
        if isinstance(e, ast.BinOp) and isinstance(e.op, ast.Add):
            a, b = tipo_de(e.left), tipo_de(e.right)
            return a if a and a == b else None
        if isinstance(e, ast.Call) and isinstance(e.func, ast.Name) and e.func.id in ("list", "sorted") \
                and len(e.args) == 1 and not e.keywords:
            return tipo_de(e.args[0])
        if (isinstance(e, ast.Call) and isinstance(e.func, ast.Attribute) and e.func.attr == "fromkeys"
                and isinstance(e.func.value, ast.Name) and e.func.value.id == "dict" and len(e.args) == 1):
            return tipo_de(e.args[0])
        return None

    def tipo_elemento(x: ast.AST, bucles: Dict[str, Optional[str]]) -> Optional[str]:
        """Tipo de un VALOR que se añade: variable que recorre algo tipado, o `E[i]` de una lista tipada."""
        if isinstance(x, ast.Name):
            if bucles.get(x.id):
                return bucles[x.id]
            # Una variable que solo se asigna con elementos de listas tipadas (`v = valores[i]`).
            asig = [n for n in todos if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.For,
                                                                  ast.comprehension, ast.NamedExpr))
                    and any(isinstance(t, ast.Name) and t.id == x.id for t in ast.walk(
                        n.targets[0] if isinstance(n, ast.Assign) and len(n.targets) == 1 else
                        (n.target if not isinstance(n, ast.Assign) else ast.Tuple([], ast.Load()))))]
            valores = [n.value for n in asig if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)]
            if asig and len(valores) == len(asig) and all(
                    isinstance(v, ast.Subscript) and not isinstance(v.slice, ast.Slice) for v in valores):
                ts = {tipo_de(v.value) for v in valores}
                return ts.pop() if len(ts) == 1 else None
            return None
        if isinstance(x, ast.Subscript) and not isinstance(x.slice, ast.Slice):
            return tipo_de(x.value)  # un elemento de una lista tipada o un carácter de un texto
        if isinstance(x, ast.Constant) and type(x.value) in (int, str):
            t = "int" if type(x.value) is int else "str"
            return t if t in tipos else None
        return None

    def valor(n):
        return n.value

    todos = list(ast.walk(fn))  # el árbol no cambia aquí dentro: se recorre una vez
    fors = [n for n in todos if isinstance(n, ast.For) and isinstance(n.target, ast.Name)]
    iteradores = [n for n in todos if isinstance(n, (ast.For, ast.comprehension)) and isinstance(n.target, ast.Name)]
    escritos = [n for n in todos if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign))]
    destinos_de_bucle = {t.id for n in todos if isinstance(n, (ast.For, ast.comprehension))
                         for t in ast.walk(n.target) if isinstance(t, ast.Name)}
    llamadas_metodo: Dict[str, List[ast.Call]] = {}
    for n in todos:
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name):
            llamadas_metodo.setdefault(n.func.value.id, []).append(n)
    hay_del = any(isinstance(n, ast.Delete) for n in todos)
    nombres = {t.id for n in todos if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)} \
        | {n.target.id for n in todos if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name)}
    # Hasta que no cambie: una lista tipada puede salir de otra (`trozo = palabras[a:b]`, `conteo.append(w)`).
    for _ in range(3):
        antes = dict(salida)
        for nombre in sorted(nombres - todos_parametros - set(salida)):
            asignaciones = [n for n in escritos
                            if any(isinstance(t, ast.Name) and t.id == nombre for t in
                                   (n.targets if isinstance(n, ast.Assign) else [n.target]))]
            if not asignaciones or any(not (isinstance(n, ast.Assign) and len(n.targets) == 1
                                            or isinstance(n, ast.AnnAssign) and n.value is not None)
                                       for n in asignaciones) or nombre in destinos_de_bucle:
                continue
            vacias = [n for n in asignaciones if isinstance(n.value, ast.List) and not n.value.elts]
            # Hipótesis «los elementos son T»: vale si toda asignación y todo append dan T suponiéndola (por
            # inducción: empieza vacía o tipada, y solo recibe T o elementos de sí misma).
            elegido = None
            for hip in sorted(tipos):
                salida[nombre] = hip
                try:
                    if any(tipo_de(valor(n)) != hip for n in asignaciones if n not in vacias):
                        continue
                    bucles = {n.target.id: tipo_de(n.iter) for n in fors}
                    # Una variable de bucle solo cuenta si todos los bucles que la usan recorren lo mismo.
                    for n in iteradores:
                        if bucles.get(n.target.id) != tipo_de(n.iter):
                            bucles[n.target.id] = None
                    metodos_ok, con_algo = True, len(vacias) < len(asignaciones)
                    for n in llamadas_metodo.get(nombre, []):
                        if n.func.attr == "append" and len(n.args) == 1:
                            metodos_ok = metodos_ok and tipo_elemento(n.args[0], bucles) == hip
                            con_algo = True
                        elif n.func.attr != "sort":
                            metodos_ok = False
                    if metodos_ok and con_algo:
                        elegido = hip
                        break
                finally:
                    del salida[nombre]
            if elegido is None:
                continue
            # Las únicas escrituras por índice deben copiar elementos de la propia lista (reordenar).
            def propio(v, nombre=nombre, elegido=elegido):
                # Un elemento de la propia lista; con int, también aritmética de esos y constantes enteras.
                if isinstance(v, ast.Subscript) and isinstance(v.value, ast.Name) and v.value.id == nombre \
                        and not isinstance(v.slice, ast.Slice):
                    return True
                if elegido == "int" and isinstance(v, ast.Constant) and type(v.value) is int:
                    return True
                return (elegido == "int" and isinstance(v, ast.BinOp) and isinstance(v.op, (ast.Add, ast.Sub, ast.Mult))
                        and propio(v.left) and propio(v.right))

            escrituras_ok = all(
                all(propio(v) for v in (n.value.elts if isinstance(n.value, ast.Tuple) else [n.value]))
                for n in escritos if isinstance(n, ast.Assign) and any(
                    isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name) and t.value.id == nombre
                    for o in n.targets for t in ast.walk(o)))
            if escrituras_ok and not hay_del:
                salida[nombre] = elegido
        if salida == antes:
            break
    return salida


def seleccion_a_sort(fn: ast.FunctionDef) -> bool:
    """Ordenación por selección (`for i: m = i; for j in range(i + 1, n): if L[j] < L[m]: m = j; L[i], L[m] = L[m],
    L[i]`), O(n²) → `L.sort()` (con `>`, `reverse=True`). Solo `list[int]`/`list[str]` comparando los elementos mismos:
    ahí los iguales son indistinguibles, así que da igual que la selección no sea estable."""
    tipos = {**_elementos_de(fn, {"int", "str"}), **_listas_locales_tipadas(fn, {"int", "str"})}
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        ri = exterior.iter
        if not (isinstance(exterior.target, ast.Name) and isinstance(ri, ast.Call) and isinstance(ri.func, ast.Name)
                and ri.func.id == "range" and len(ri.args) == 1 and not ri.keywords and not exterior.orelse
                and len(exterior.body) == 3):
            continue
        i = exterior.target.id
        ini, interior, cambio = exterior.body
        if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                and isinstance(ini.value, ast.Name) and ini.value.id == i and isinstance(interior, ast.For)
                and isinstance(interior.target, ast.Name) and not interior.orelse and len(interior.body) == 1
                and isinstance(interior.body[0], ast.If) and not interior.body[0].orelse
                and len(interior.body[0].body) == 1):
            continue
        m, j, si = ini.targets[0].id, interior.target.id, interior.body[0]
        rj = interior.iter
        lista = next((L for L in tipos if _es_largo_de(fn, ri.args[0], L)), None)
        if not (lista and isinstance(rj, ast.Call) and isinstance(rj.func, ast.Name) and rj.func.id == "range"
                and len(rj.args) == 2 and not rj.keywords and _es_i_mas_1(rj.args[0], i)
                and _es_largo_de(fn, rj.args[1], lista)):
            continue

        def elem(x, v):
            return (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id == lista
                    and isinstance(x.slice, ast.Name) and x.slice.id == v)

        t, a = si.test, si.body[0]
        if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], (ast.Lt, ast.Gt))
                and isinstance(a, ast.Assign) and len(a.targets) == 1 and isinstance(a.targets[0], ast.Name)
                and a.targets[0].id == m and isinstance(a.value, ast.Name) and a.value.id == j):
            continue
        if elem(t.left, j) and elem(t.comparators[0], m):
            creciente = isinstance(t.ops[0], ast.Lt)
        elif elem(t.left, m) and elem(t.comparators[0], j):
            creciente = isinstance(t.ops[0], ast.Gt)
        else:
            continue
        # L[i], L[m] = L[m], L[i] (en cualquier orden de los dos lados)
        if not (isinstance(cambio, ast.Assign) and len(cambio.targets) == 1 and isinstance(cambio.targets[0], ast.Tuple)
                and isinstance(cambio.value, ast.Tuple) and len(cambio.targets[0].elts) == 2
                and len(cambio.value.elts) == 2):
            continue
        izq, der = cambio.targets[0].elts, cambio.value.elts
        if not (((elem(izq[0], i) and elem(izq[1], m)) or (elem(izq[0], m) and elem(izq[1], i)))
                and elem(der[0], izq[1].slice.id) and elem(der[1], izq[0].slice.id)):
            continue
        if _fuera_de(fn, exterior, {i, j, m}):
            continue
        cuerpo = _cuerpo_que_contiene(fn, exterior)
        if cuerpo is None:
            continue
        orden = ast.Expr(ast.Call(ast.Attribute(ast.Name(lista, ast.Load()), "sort", ast.Load()), [],
                                  [] if creciente else [ast.keyword("reverse", ast.Constant(True))]))
        pos = next(k for k, y in enumerate(cuerpo) if y is exterior)
        cuerpo[pos:pos + 1] = [orden]
        ast.fix_missing_locations(fn)
        return True
    return False


def _textos_seguros(fn: ast.FunctionDef) -> Set[str]:
    """Nombres que son seguro `str`: parámetros `str` sin reasignar, variables de bucle que recorren un parámetro
    `list[str]` sin modificar o un texto seguro (un carácter), locales asignadas una vez a una constante de texto,
    `str(...)`, un método de texto o una suma de textos, y acumuladores `t = ''` + `t = t + <texto>` / `t += <texto>`."""
    # Asignaciones de cada nombre, calculadas una vez (el árbol no cambia aquí dentro).
    por_nombre: Dict[str, List[ast.AST]] = {}
    for n in ast.walk(fn):
        if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.NamedExpr)):
            vistos_aqui = set()
            for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                if isinstance(t, ast.Name) and t.id not in vistos_aqui:
                    vistos_aqui.add(t.id)
                    por_nombre.setdefault(t.id, []).append(n)

    def asignaciones(nombre):
        return por_nombre.get(nombre, [])

    salida = {a.arg for a in fn.args.args + fn.args.kwonlyargs
              if _anotacion_base(a.annotation) == "str" and _no_cambia(fn, a.arg)}
    listas = set(_elementos_de(fn, {"str"}))
    bucles = [n for n in ast.walk(fn) if isinstance(n, (ast.For, ast.comprehension))]

    def texto(e):
        if isinstance(e, ast.BinOp) and isinstance(e.op, ast.Add):
            return texto(e.left) and texto(e.right)
        if isinstance(e, ast.Call):
            return ((isinstance(e.func, ast.Name) and e.func.id in ("str", "chr") and len(e.args) == 1
                     and not e.keywords)
                    or (isinstance(e.func, ast.Attribute) and e.func.attr in _METODOS_PUROS
                        and isinstance(e.func.value, ast.Name) and e.func.value.id in salida)
                    # "sep".join(...) devuelve str (o lanza TypeError)
                    or (isinstance(e.func, ast.Attribute) and e.func.attr == "join" and len(e.args) == 1
                        and not e.keywords and isinstance(e.func.value, ast.Constant)
                        and isinstance(e.func.value.value, str)))
        if isinstance(e, ast.Subscript):  # un carácter o un trozo de un texto seguro también es str
            # ...y un elemento (no un trozo) de un parámetro `list[str]` sin modificar.
            return isinstance(e.value, ast.Name) and (e.value.id in salida or (
                e.value.id in listas and not isinstance(e.slice, ast.Slice)))
        return (isinstance(e, ast.Name) and e.id in salida) or (isinstance(e, ast.Constant)
                                                                 and isinstance(e.value, str))

    asignaciones_simples = [st for st in ast.walk(fn) if isinstance(st, ast.Assign) and len(st.targets) == 1
                            and isinstance(st.targets[0], ast.Name)]
    cambia = True
    while cambia:
        cambia = False
        for b in bucles:
            v = b.target.id if isinstance(b.target, ast.Name) else None
            # Todos los bucles que usan v recorren textos seguros o listas de str (y nada más asigna v).
            if (v and v not in salida and not asignaciones(v) and all(
                    isinstance(o.iter, ast.Name) and (o.iter.id in listas or o.iter.id in salida)
                    for o in bucles if isinstance(o.target, ast.Name) and o.target.id == v)):
                salida.add(v)
                cambia = True
        parametros = {a.arg for a in fn.args.args + fn.args.kwonlyargs + fn.args.posonlyargs}
        for st in asignaciones_simples:
            nombre = st.targets[0].id
            if (nombre in salida or nombre in parametros
                    or any(isinstance(o.target, ast.Name) and o.target.id == nombre for o in bucles)):
                continue
            # Toda asignación deja un str: o es un texto seguro, o suma un texto seguro a sí misma (y alguna es
            # de las primeras: una suma a sí misma antes de tener valor lanza UnboundLocalError en los dos códigos).
            todas = asignaciones(nombre)
            directas = [n for n in todas if isinstance(n, ast.Assign) and texto(n.value)
                        and not _suma_a_si_mismo(n, nombre, texto)]
            if directas and all(n in directas or _suma_a_si_mismo(n, nombre, texto) for n in todas):
                salida.add(nombre)
                cambia = True
    return salida


def _suma_a_si_mismo(n: ast.AST, nombre: str, es_texto) -> bool:
    """¿`n` es `nombre = nombre + E`, `nombre = E + nombre` o `nombre += E` con E un texto seguro?"""
    if isinstance(n, ast.AugAssign):
        return isinstance(n.op, ast.Add) and es_texto(n.value)
    if not (isinstance(n, ast.Assign) and isinstance(n.value, ast.BinOp) and isinstance(n.value.op, ast.Add)):
        return False
    a, b = n.value.left, n.value.right
    # `t = t + E` o `t = E + t` (anteponer)
    return ((isinstance(a, ast.Name) and a.id == nombre and es_texto(b))
            or (isinstance(b, ast.Name) and b.id == nombre and es_texto(a)))


def palindromo_a_mano(fn: ast.FunctionDef) -> bool:
    """`f = True` + `for i in range(len(S) // 2): if S[i] != S[len(S) - 1 - i]: f = False [break]` → `f = S ==
    S[::-1]` (C en vez de un bucle de Python); sin bandera, `...: return X` → `if S != S[::-1]: return X`. Solo si S es seguro un `str`: ahí carácter a carácter es lo mismo."""
    textos = _textos_seguros(fn)
    for cuerpo in list(_cuerpos(fn)):
        for k in range(len(cuerpo)):
            ini, bucle = (cuerpo[k - 1] if k else None), cuerpo[k]
            if not (isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                    and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse):
                continue
            i, si, r = bucle.target.id, bucle.body[0], bucle.iter
            # Forma `if S[i] != S[-1 - i]: return X` (sin bandera): `if S != S[::-1]: return X`.
            devuelve = (len(si.body) == 1 and isinstance(si.body[0], ast.Return) and si.body[0].value is not None
                        and not _usa(si.body[0].value, i) and _expresion_pura(si.body[0].value))
            if not devuelve and not (
                    isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and ini.value.value is True):
                continue
            f = None if devuelve else ini.targets[0].id
            # range(len(S) // 2)
            if not (isinstance(r, ast.Call) and isinstance(r.func, ast.Name) and r.func.id == "range"
                    and len(r.args) == 1 and not r.keywords and isinstance(r.args[0], ast.BinOp)
                    and isinstance(r.args[0].op, ast.FloorDiv) and isinstance(r.args[0].right, ast.Constant)
                    and r.args[0].right.value == 2 and type(r.args[0].right.value) is int
                    and isinstance(r.args[0].left, ast.Call) and isinstance(r.args[0].left.func, ast.Name)
                    and r.args[0].left.func.id == "len" and len(r.args[0].left.args) == 1
                    and isinstance(r.args[0].left.args[0], ast.Name) and r.args[0].left.args[0].id in textos):
                continue
            S = r.args[0].left.args[0].id
            cuerpo_si = [x for x in si.body if not isinstance(x, ast.Break)]
            if not devuelve and not (len(cuerpo_si) == 1 and len(si.body) <= 2 and isinstance(cuerpo_si[0], ast.Assign)
                    and len(cuerpo_si[0].targets) == 1 and isinstance(cuerpo_si[0].targets[0], ast.Name)
                    and cuerpo_si[0].targets[0].id == f and isinstance(cuerpo_si[0].value, ast.Constant)
                    and cuerpo_si[0].value.value is False and (len(si.body) == 1 or isinstance(si.body[-1], ast.Break))):
                continue
            t = si.test
            if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.NotEq)):
                continue

            def delante(x):
                return (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id == S
                        and isinstance(x.slice, ast.Name) and x.slice.id == i)

            def detras(x):
                if not (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id == S):
                    return False
                forma = ast.dump(x.slice, annotate_fields=False)
                candidatas = [f"len({S}) - 1 - {i}", f"len({S}) - {i} - 1", f"-1 - {i}", f"-{i} - 1",
                              f"-({i} + 1)"]
                return any(forma == ast.dump(ast.parse(c, mode="eval").body, annotate_fields=False)
                           for c in candidatas)

            a, b = t.left, t.comparators[0]
            if not ((delante(a) and detras(b)) or (detras(a) and delante(b))) or _fuera_de(fn, bucle, {i}):
                continue
            if devuelve:
                cuerpo[k:k + 1] = [ast.If(ast.Compare(ast.Name(S, ast.Load()), [ast.NotEq()], [ast.Subscript(
                    ast.Name(S, ast.Load()), ast.Slice(None, None, ast.UnaryOp(ast.USub(), ast.Constant(1))),
                    ast.Load())]), si.body, [])]
            else:
                cuerpo[k - 1:k + 1] = [ast.Assign([ast.Name(f, ast.Store())], ast.Compare(
                    ast.Name(S, ast.Load()), [ast.Eq()], [ast.Subscript(ast.Name(S, ast.Load()), ast.Slice(
                        None, None, ast.UnaryOp(ast.USub(), ast.Constant(1))), ast.Load())]))]
            ast.fix_missing_locations(fn)
            return True
    return False


_NODOS_PUROS = (ast.Name, ast.Constant, ast.Subscript, ast.Slice, ast.BinOp, ast.UnaryOp, ast.Compare, ast.BoolOp,
                ast.IfExp, ast.Tuple, ast.Load, ast.operator, ast.unaryop, ast.cmpop, ast.boolop)


def _pliegue_puro(cuerpo: List[ast.stmt], estado: Set[str]) -> bool:
    """¿Solo asigna nombres de `estado` con expresiones puras (y elige con `if`)? Sin break/continue/return."""
    for st in cuerpo:
        if isinstance(st, ast.Assign):
            if not (len(st.targets) == 1 and isinstance(st.targets[0], ast.Name) and st.targets[0].id in estado):
                return False
            valores = [st.value]
        elif isinstance(st, ast.AugAssign):
            if not (isinstance(st.target, ast.Name) and st.target.id in estado):
                return False
            valores = [st.value]
        elif isinstance(st, ast.If):
            if not (_pliegue_puro(st.body, estado) and _pliegue_puro(st.orelse, estado)):
                return False
            valores = [st.test]
        else:
            return False
        for v in valores:
            for n in ast.walk(v):
                if isinstance(n, ast.Call):
                    if not (isinstance(n.func, ast.Name) and n.func.id in _FUNCIONES_PURAS
                            or isinstance(n.func, ast.Attribute) and n.func.attr in _METODOS_PUROS):
                        return False
                elif not isinstance(n, _NODOS_PUROS + (ast.Attribute, ast.keyword)):
                    return False
    return True


def pliegue_de_prefijo(fn: ast.FunctionDef) -> bool:
    """Dentro de `for i in range(...)` (de uno en uno, creciente), `X = c; for j in range(a, i [+ k]): <pliegue puro
    sobre X y j>` (a: constante o expresión de nombres fijos durante el bucle exterior) rehace desde cero el mismo
    recorrido en cada vuelta: O(n²). Como el pliegue solo depende
    de j y de nombres que no cambian, se lleva al día perezosamente (`_hasta`) y cada j se procesa una sola vez, en el
    mismo orden: mismo estado, y la misma excepción en la misma vuelta si un paso falla."""
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        r = exterior.iter
        if not (isinstance(exterior.target, ast.Name) and isinstance(r, ast.Call) and isinstance(r.func, ast.Name)
                and r.func.id == "range" and 1 <= len(r.args) <= 2 and not r.keywords
                and all(_expresion_pura(x) for x in r.args)):
            continue
        i = exterior.target.id
        if _toca_nombres(exterior, {i}) or any(isinstance(n, ast.NamedExpr) for n in ast.walk(exterior)):
            continue
        for cuerpo in [c for n in ast.walk(exterior) for c in (getattr(n, "body", None), getattr(n, "orelse", None))
                       if isinstance(c, list) and c and isinstance(c[0], ast.stmt)]:
            if cuerpo is exterior.orelse:
                continue
            for k, interior in enumerate(cuerpo):
                if not (isinstance(interior, ast.For) and isinstance(interior.target, ast.Name) and not interior.orelse
                        and interior is not exterior):
                    continue
                ri, j = interior.iter, interior.target.id
                if not (isinstance(ri, ast.Call) and isinstance(ri.func, ast.Name) and ri.func.id == "range"
                        and 1 <= len(ri.args) <= 2 and not ri.keywords):
                    continue
                inicio = ri.args[0] if len(ri.args) == 2 else ast.Constant(0)
                hasta = ri.args[-1]
                # El límite crece con i: `i` o `i + k`/`i - k` con k constante; el inicio, un entero constante.
                # El inicio: un entero constante o una expresión pura de nombres que el bucle exterior no toca.
                nombres_inicio = {n.id for n in ast.walk(inicio) if isinstance(n, ast.Name)}
                if not (_expresion_pura(inicio) and i not in nombres_inicio
                        and not _toca_nombres(exterior, nombres_inicio)
                        and (isinstance(hasta, ast.Name) and hasta.id == i
                             or isinstance(hasta, ast.BinOp) and isinstance(hasta.op, (ast.Add, ast.Sub))
                             and isinstance(hasta.left, ast.Name) and hasta.left.id == i
                             and isinstance(hasta.right, ast.Constant) and type(hasta.right.value) is int)):
                    continue
                estado = {t.id for st in ast.walk(interior) if isinstance(st, (ast.Assign, ast.AugAssign))
                          for t in (st.targets if isinstance(st, ast.Assign) else [st.target])
                          if isinstance(t, ast.Name)}
                if not estado or j in estado or not _pliegue_puro(interior.body, estado):
                    continue
                # Cada variable de estado se inicia con una constante justo antes del bucle interior.
                inits, m = {}, k - 1
                while m >= 0 and isinstance(cuerpo[m], ast.Assign) and len(cuerpo[m].targets) == 1 \
                        and isinstance(cuerpo[m].targets[0], ast.Name) and cuerpo[m].targets[0].id in estado \
                        and cuerpo[m].targets[0].id not in inits:
                    v = cuerpo[m].value
                    # Constante, o expresión pura de nombres fijos (`L[0]`): esa se evalúa en la primera vuelta,
                    # donde la evaluaba el original (misma excepción si L está vacía).
                    nombres_v = {n.id for n in ast.walk(v) if isinstance(n, ast.Name)}
                    if not (isinstance(v, ast.Constant) or isinstance(v, ast.UnaryOp) and isinstance(v.operand, ast.Constant)
                            or (_expresion_pura(v) and not nombres_v & (estado | {i, j})
                                and not _toca_nombres(exterior, nombres_v))):
                        break
                    inits[cuerpo[m].targets[0].id] = v
                    m -= 1
                if set(inits) != estado:
                    continue
                lecturas = {n.id for st in interior.body for n in ast.walk(st) if isinstance(n, ast.Name)} - estado - {j}
                if i in lecturas or _toca_nombres(exterior, lecturas) or _fuera_de(fn, interior, {j}):
                    continue
                padre = _cuerpo_que_contiene(fn, exterior)
                if padre is None:
                    continue
                usados = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)} | {a.arg for a in ast.walk(fn)
                                                                                   if isinstance(a, ast.arg)}
                sufijo, c = "", 2
                while f"_hasta_{j}{sufijo}" in usados or any(f"_{x}_corr{sufijo}" in usados for x in estado):
                    sufijo, c = str(c), c + 1
                marca = f"_hasta_{j}{sufijo}"
                corr = {x: f"_{x}_corr{sufijo}" for x in estado}

                class Renombrar(ast.NodeTransformer):
                    def visit_Name(self, nodo):
                        return ast.copy_location(ast.Name(corr[nodo.id], nodo.ctx), nodo) if nodo.id in corr else nodo

                nuevo_cuerpo = [Renombrar().visit(copy.deepcopy(st)) for st in interior.body]
                ponerse_al_dia = ast.For(ast.Name(j, ast.Store()), ast.Call(ast.Name("range", ast.Load()), [
                    ast.Name(marca, ast.Load()), copy.deepcopy(hasta)], []), nuevo_cuerpo, [])
                avanzar = ast.Assign([ast.Name(marca, ast.Store())], ast.Call(ast.Name("max", ast.Load()), [
                    ast.Name(marca, ast.Load()), copy.deepcopy(hasta)], []))
                copias = [ast.Assign([ast.Name(x, ast.Store())], ast.Name(corr[x], ast.Load())) for x in sorted(estado)]
                iniciales = [ast.Assign([ast.Name(corr[x], ast.Store())], copy.deepcopy(inits[x])) for x in sorted(estado)]
                iniciales.append(ast.Assign([ast.Name(marca, ast.Store())], copy.deepcopy(inicio)))
                if all(isinstance(v, (ast.Constant, ast.UnaryOp)) for v in inits.values()):
                    cuerpo[m + 1:k + 1] = [ponerse_al_dia, avanzar, *copias]
                    previos = iniciales
                else:
                    primera = ast.If(ast.Compare(ast.Name(marca, ast.Load()), [ast.Is()], [ast.Constant(None)]),
                                     iniciales, [])
                    cuerpo[m + 1:k + 1] = [primera, ponerse_al_dia, avanzar, *copias]
                    previos = [ast.Assign([ast.Name(marca, ast.Store())], ast.Constant(None))]
                pos = next(n for n, x in enumerate(padre) if x is exterior)
                padre[pos:pos] = previos
                ast.fix_missing_locations(fn)
                return True
    return False


def racha_que_acaba_en_i(fn: ast.FunctionDef) -> bool:
    """Dentro de `for i in range(len(L))`: `X = 0; for j in range(i + 1): if L[j] == L[i]: X += 1 else: X = 0` cuenta,
    rehaciendo todo el prefijo, la racha de iguales que acaba en i (con `range(i)`, esa racha menos uno). Se lleva al
    día perezosamente con `L[j] == L[j - 1]`. Solo `list[int]`/`list[str]`/`str`: ahí == es transitivo y reflexivo."""
    listas = set(_elementos_de(fn, {"int", "str"})) | {a.arg for a in fn.args.args + fn.args.kwonlyargs
                                                       if _anotacion_base(a.annotation) == "str" and _no_cambia(fn, a.arg)}
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        r = exterior.iter
        if not (isinstance(exterior.target, ast.Name) and isinstance(r, ast.Call) and isinstance(r.func, ast.Name)
                and r.func.id == "range" and len(r.args) == 1 and not r.keywords):
            continue
        i = exterior.target.id
        lista = next((L for L in listas if _es_largo_de(fn, r.args[0], L)), None)
        if lista is None or _toca_nombres(exterior, {i, lista}):
            continue
        for cuerpo in [c for n in ast.walk(exterior) for c in (getattr(n, "body", None), getattr(n, "orelse", None))
                       if isinstance(c, list) and c and isinstance(c[0], ast.stmt) and c is not exterior.orelse]:
            for k in range(1, len(cuerpo)):
                ini, interior = cuerpo[k - 1], cuerpo[k]
                if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                        and isinstance(ini.value, ast.Constant) and type(ini.value.value) is int and ini.value.value == 0
                        and isinstance(interior, ast.For) and isinstance(interior.target, ast.Name)
                        and not interior.orelse and len(interior.body) == 1 and isinstance(interior.body[0], ast.If)):
                    continue
                X, j, si, ri = ini.targets[0].id, interior.target.id, interior.body[0], interior.iter
                if not (isinstance(ri, ast.Call) and isinstance(ri.func, ast.Name) and ri.func.id == "range"
                        and len(ri.args) == 1 and not ri.keywords):
                    continue
                b = ri.args[0]
                if isinstance(b, ast.Name) and b.id == i:
                    resta = 1
                elif _es_i_mas_1(b, i):
                    resta = 0
                else:
                    continue

                def elem(x, v):
                    return (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id == lista
                            and isinstance(x.slice, ast.Name) and x.slice.id == v)

                def suma_uno(st):
                    return (isinstance(st, ast.AugAssign) and isinstance(st.op, ast.Add) and isinstance(st.target, ast.Name)
                            and st.target.id == X and isinstance(st.value, ast.Constant) and st.value.value == 1
                            and type(st.value.value) is int) or (
                        isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                        and st.targets[0].id == X and isinstance(st.value, ast.BinOp) and isinstance(st.value.op, ast.Add)
                        and isinstance(st.value.left, ast.Name) and st.value.left.id == X
                        and isinstance(st.value.right, ast.Constant) and st.value.right.value == 1
                        and type(st.value.right.value) is int)

                t = si.test
                if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)
                        and ((elem(t.left, j) and elem(t.comparators[0], i)) or (elem(t.left, i) and elem(t.comparators[0], j)))
                        and len(si.body) == 1 and suma_uno(si.body[0]) and len(si.orelse) == 1
                        and isinstance(si.orelse[0], ast.Assign) and len(si.orelse[0].targets) == 1
                        and isinstance(si.orelse[0].targets[0], ast.Name) and si.orelse[0].targets[0].id == X
                        and isinstance(si.orelse[0].value, ast.Constant) and si.orelse[0].value.value == 0
                        and type(si.orelse[0].value.value) is int and not _fuera_de(fn, interior, {j})):
                    continue
                padre = _cuerpo_que_contiene(fn, exterior)
                usados = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)}
                corr, marca = f"_{lista}_racha_fin", f"_{lista}_hasta_fin"
                if padre is None or corr in usados or marca in usados:
                    continue
                plantilla = ast.parse(
                    f"for {j} in range({marca}, {i} + 1):\n"
                    f"    {corr} = {corr} + 1 if {j} > 0 and {lista}[{j}] == {lista}[{j} - 1] else 1\n"
                    f"{marca} = max({marca}, {i} + 1)\n"
                    f"{X} = {corr}" + (" - 1" if resta else "") + "\n").body
                cuerpo[k - 1:k + 1] = plantilla
                pos = next(n for n, x in enumerate(padre) if x is exterior)
                padre[pos:pos] = ast.parse(f"{corr} = 0\n{marca} = 0\n").body
                ast.fix_missing_locations(fn)
                return True
    return False


def _iterable_de_enteros(fn: ast.FunctionDef, it: ast.AST) -> bool:
    """¿`it` es un parámetro `list[int]` sin modificar, una rebanada suya o un `range` puro?"""
    enteros = set(_elementos_de(fn, {"int"})) | {n for n, t in _listas_locales_tipadas(fn, {"int"}).items()}
    if isinstance(it, ast.Subscript) and isinstance(it.slice, ast.Slice) and _expresion_pura(it.slice):
        it = it.value
    return (isinstance(it, ast.Name) and it.id in enteros) or _es_rango_puro(it)


def suma_a_mano(fn: ast.FunctionDef) -> bool:
    """`s = 0` + `for x in IT: s += x` → `s = sum(IT)` (C en vez de un bucle de Python). Solo enteros: `sum` de floats
    compensa el redondeo desde Python 3.12 y daría otro resultado."""
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        for k in range(len(cuerpo) - 1):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            if (isinstance(bucle, ast.For) and len(bucle.body) == 1 and isinstance(ini, ast.Assign)
                    and isinstance(bucle.body[0], (ast.AugAssign, ast.Assign))
                    and any(isinstance(t, ast.Name) and t.id == getattr(ini.targets[0], "id", None)
                            for t in ([bucle.body[0].target] if isinstance(bucle.body[0], ast.AugAssign)
                                      else bucle.body[0].targets))):
                _rebanada_de_cola(fn, bucle)  # `for j in range(i, len(L)): s += L[j]` → `for x in L[i:]` (A ≥ 0)
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and type(ini.value.value) is int and ini.value.value == 0
                    and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                    and len(bucle.body) == 1):
                continue
            s_, x, st = ini.targets[0].id, bucle.target.id, bucle.body[0]
            # `s += int(x)` (o len/ord): siempre enteros, sea cual sea el iterable → `sum(map(int, IT))`.
            termino = (st.value if isinstance(st, ast.AugAssign) and isinstance(st.op, ast.Add)
                       and isinstance(st.target, ast.Name) and st.target.id == s_ else
                       st.value.right if isinstance(st, ast.Assign) and len(st.targets) == 1
                       and isinstance(st.targets[0], ast.Name) and st.targets[0].id == s_
                       and isinstance(st.value, ast.BinOp) and isinstance(st.value.op, ast.Add)
                       and isinstance(st.value.left, ast.Name) and st.value.left.id == s_ else None)
            if (isinstance(termino, ast.Call) and isinstance(termino.func, ast.Name)
                    and termino.func.id in ("int", "len", "ord") and len(termino.args) == 1 and not termino.keywords
                    and isinstance(termino.args[0], ast.Name) and termino.args[0].id == x
                    and not _usa(bucle.iter, s_) and not _fuera_de(fn, bucle, {x})):
                cuerpo[k:k + 2] = [ast.Assign([ast.Name(s_, ast.Store())], ast.Call(ast.Name("sum", ast.Load()), [
                    ast.Call(ast.Name("map", ast.Load()), [ast.Name(termino.func.id, ast.Load()), bucle.iter], [])],
                    []))]
                cambiado = True
                break
            if not _iterable_de_enteros(fn, bucle.iter):
                continue
            suma = ((isinstance(st, ast.AugAssign) and isinstance(st.op, ast.Add) and isinstance(st.target, ast.Name)
                     and st.target.id == s_ and isinstance(st.value, ast.Name) and st.value.id == x)
                    or (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                        and st.targets[0].id == s_ and isinstance(st.value, ast.BinOp) and isinstance(st.value.op, ast.Add)
                        and {getattr(st.value.left, "id", None), getattr(st.value.right, "id", None)} == {s_, x}))
            if not suma or _usa(bucle.iter, s_) or _fuera_de(fn, bucle, {x}):
                continue
            cuerpo[k:k + 2] = [ast.Assign([ast.Name(s_, ast.Store())],
                                          ast.Call(ast.Name("sum", ast.Load()), [bucle.iter], []))]
            cambiado = True
            break
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def extremo_por_dominancia(fn: ast.FunctionDef) -> bool:
    """`for x in L: f = True; for y in L: if y > x: f = False [break]; if f: return x` busca el primer x sin ninguno
    mayor: O(n²) → `if L: return max(L)` (con `<`, min). Solo `list[int]`/`list[str]`: orden total, y los iguales
    son indistinguibles."""
    listas = _elementos_de(fn, {"int", "str"})
    for cuerpo in list(_cuerpos(fn)):
        for k, bucle in enumerate(cuerpo):
            if not (isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and isinstance(bucle.iter, ast.Name)
                    and bucle.iter.id in listas and not bucle.orelse and len(bucle.body) == 3):
                continue
            L, x = bucle.iter.id, bucle.target.id
            ini, interior, final = bucle.body
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and ini.value.value is True
                    and isinstance(interior, ast.For) and isinstance(interior.target, ast.Name)
                    and isinstance(interior.iter, ast.Name) and interior.iter.id == L and not interior.orelse
                    and len(interior.body) == 1 and isinstance(interior.body[0], ast.If)
                    and not interior.body[0].orelse):
                continue
            f, y, si = ini.targets[0].id, interior.target.id, interior.body[0]
            resto = [st for st in si.body if not isinstance(st, ast.Break)]
            if not (len(resto) == 1 and isinstance(resto[0], ast.Assign) and len(resto[0].targets) == 1
                    and isinstance(resto[0].targets[0], ast.Name) and resto[0].targets[0].id == f
                    and isinstance(resto[0].value, ast.Constant) and resto[0].value.value is False
                    and (len(si.body) == 1 or isinstance(si.body[-1], ast.Break))):
                continue
            t = si.test
            if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], (ast.Gt, ast.Lt))
                    and isinstance(t.left, ast.Name) and isinstance(t.comparators[0], ast.Name)
                    and {t.left.id, t.comparators[0].id} == {x, y} and x != y):
                continue
            # y > x (o x < y): hay uno mayor → buscamos el máximo.
            mayor = (t.left.id == y) == isinstance(t.ops[0], ast.Gt)
            if not (isinstance(final, ast.If) and not final.orelse and isinstance(final.test, ast.Name)
                    and final.test.id == f and len(final.body) == 1 and isinstance(final.body[0], ast.Return)
                    and isinstance(final.body[0].value, ast.Name) and final.body[0].value.id == x
                    and not _fuera_de(fn, bucle, {x, y}) and not _fuera_de(fn, bucle, {f})):
                continue
            cuerpo[k] = ast.If(ast.Name(L, ast.Load()), [ast.Return(ast.Call(
                ast.Name("max" if mayor else "min", ast.Load()), [ast.Name(L, ast.Load())], []))], [])
            ast.fix_missing_locations(fn)
            return True
    return False


def suma_de_los_demas(fn: ast.FunctionDef) -> bool:
    """Dentro de `for i in range(len(L))`: `s = 0; for j in range(len(L)): if j != i: s += L[j]` suma todos menos
    L[i] recorriendo la lista entera en cada vuelta: O(n²) → `s = _L_total - L[i]` (con `_L_total = sum(L)` antes del
    bucle). Solo `list[int]` sin modificar: la resta es exacta."""
    enteros = set(_elementos_de(fn, {"int"}))
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        r = exterior.iter
        if not (isinstance(exterior.target, ast.Name) and isinstance(r, ast.Call) and isinstance(r.func, ast.Name)
                and r.func.id == "range" and len(r.args) == 1 and not r.keywords):
            continue
        i = exterior.target.id
        L = next((x for x in enteros if _es_largo_de(fn, r.args[0], x)), None)
        if L is None or _toca_nombres(exterior, {i}):
            continue
        for cuerpo in [c for n in ast.walk(exterior) for c in (getattr(n, "body", None), getattr(n, "orelse", None))
                       if isinstance(c, list) and c and isinstance(c[0], ast.stmt) and c is not exterior.orelse]:
            for k in range(1, len(cuerpo)):
                ini, bucle = cuerpo[k - 1], cuerpo[k]
                if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                        and isinstance(ini.value, ast.Constant) and type(ini.value.value) is int and ini.value.value == 0
                        and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                        and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse
                        and len(bucle.body[0].body) == 1):
                    continue
                s_, j, si = ini.targets[0].id, bucle.target.id, bucle.body[0]
                rj, t, st = bucle.iter, si.test, si.body[0]
                if not (isinstance(rj, ast.Call) and isinstance(rj.func, ast.Name) and rj.func.id == "range"
                        and len(rj.args) == 1 and not rj.keywords and _es_largo_de(fn, rj.args[0], L)
                        and isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.NotEq)
                        and {getattr(t.left, "id", None), getattr(t.comparators[0], "id", None)} == {i, j}):
                    continue
                elem = ast.dump(ast.Subscript(ast.Name(L, ast.Load()), ast.Name(j, ast.Load()), ast.Load()))
                suma = ((isinstance(st, ast.AugAssign) and isinstance(st.op, ast.Add) and isinstance(st.target, ast.Name)
                         and st.target.id == s_ and ast.dump(st.value) == elem)
                        or (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                            and st.targets[0].id == s_ and isinstance(st.value, ast.BinOp)
                            and isinstance(st.value.op, ast.Add) and isinstance(st.value.left, ast.Name)
                            and st.value.left.id == s_ and ast.dump(st.value.right) == elem))
                total = f"_{L}_total"
                padre = _cuerpo_que_contiene(fn, exterior)
                if (not suma or _fuera_de(fn, bucle, {j}) or padre is None
                        or any(isinstance(n, ast.Name) and n.id == total for n in ast.walk(fn))):
                    continue
                cuerpo[k - 1:k + 1] = [ast.Assign([ast.Name(s_, ast.Store())], ast.BinOp(
                    ast.Name(total, ast.Load()), ast.Sub(),
                    ast.Subscript(ast.Name(L, ast.Load()), ast.Name(i, ast.Load()), ast.Load())))]
                pos = next(n for n, x in enumerate(padre) if x is exterior)
                padre[pos:pos] = [ast.Assign([ast.Name(total, ast.Store())],
                                             ast.Call(ast.Name("sum", ast.Load()), [ast.Name(L, ast.Load())], []))]
                ast.fix_missing_locations(fn)
                return True
    return False


def _entera_pura(x: ast.AST, variable: str) -> bool:
    """¿`x` es seguro un int calculado sin efectos a partir de `variable` (len, ord, abs, constantes enteras, + - * // %)?"""
    if isinstance(x, ast.Constant):
        return type(x.value) is int
    if isinstance(x, ast.Call):
        return (isinstance(x.func, ast.Name) and x.func.id in ("len", "ord") and len(x.args) == 1 and not x.keywords
                and all(isinstance(n, (ast.Name, ast.Subscript, ast.Constant, ast.Load, ast.Slice))
                        for n in ast.walk(x.args[0])))
    if isinstance(x, ast.BinOp) and isinstance(x.op, (ast.FloorDiv, ast.Mod)):
        # Solo entre una constante distinta de cero: nada de ZeroDivisionError adelantado.
        return (_entera_pura(x.left, variable) and isinstance(x.right, ast.Constant) and type(x.right.value) is int
                and x.right.value != 0)
    if isinstance(x, ast.BinOp) and isinstance(x.op, (ast.Add, ast.Sub, ast.Mult)):
        return _entera_pura(x.left, variable) and _entera_pura(x.right, variable)
    if isinstance(x, ast.UnaryOp) and isinstance(x.op, ast.USub):
        return _entera_pura(x.operand, variable)
    return False


def _clave_hashable(x: ast.AST, y: str, tipo_y: Optional[str], fijos: Optional[Dict[str, str]] = None) -> bool:
    """¿`x` (a partir de `y`, constantes y `fijos`: parámetros int/str que no cambian) vale seguro un int, str o
    bool? Entre esos tipos `==` coincide con las claves de un diccionario (True == 1 y comparten hash; un str nunca
    es igual a un int)."""
    fijos = fijos or {}
    def h(e):
        if isinstance(e, ast.Constant):
            return type(e.value) in (int, str, bool)
        if isinstance(e, ast.Name):
            return (e.id == y and tipo_y in ("int", "str")) or e.id in fijos
        if isinstance(e, ast.Subscript):  # carácter o trozo de un texto
            return (isinstance(e.value, ast.Name) and e.value.id == y and tipo_y == "str"
                    and _expresion_pura(e.slice) and not _usa(e.slice, y))
        if isinstance(e, ast.Call) and not e.keywords:
            if isinstance(e.func, ast.Name) and e.func.id in ("len", "ord") and len(e.args) == 1:
                return _expresion_pura(e.args[0]) and all(
                    not isinstance(n, ast.Name) or n.id == y for n in ast.walk(e.args[0]))
            if (isinstance(e.func, ast.Attribute) and isinstance(e.func.value, ast.Name) and e.func.value.id == y
                    and tipo_y == "str"):
                if e.func.attr in _METODOS_PUROS | _PREDICADOS_DE_TEXTO and not e.args:
                    return True
                if e.func.attr in ("count", "startswith", "endswith", "find") and len(e.args) == 1:
                    return isinstance(e.args[0], ast.Constant) and isinstance(e.args[0].value, str)
            return False
        if isinstance(e, ast.Compare):
            return h(e.left) and all(h(c) for c in e.comparators)
        if isinstance(e, ast.BoolOp):
            return all(h(v) for v in e.values)
        if isinstance(e, ast.IfExp):
            return h(e.test) and h(e.body) and h(e.orelse)
        if isinstance(e, ast.UnaryOp) and isinstance(e.op, (ast.Not, ast.USub)):
            return h(e.operand)
        if isinstance(e, ast.BinOp) and isinstance(e.op, (ast.Add, ast.Sub, ast.Mult)):
            return h(e.left) and h(e.right)
        if isinstance(e, ast.BinOp) and isinstance(e.op, (ast.FloorDiv, ast.Mod)):
            # Entre una constante distinta de 0 o un parámetro int fijo (si vale 0, el original y el Counter lanzan
            # ZeroDivisionError en la misma primera clave).
            return h(e.left) and ((isinstance(e.right, ast.Constant) and type(e.right.value) is int
                                   and e.right.value != 0)
                                  or (isinstance(e.right, ast.Name) and fijos.get(e.right.id) == "int"))
        return False

    return h(x)


def conteo_por_clave(fn: ast.FunctionDef) -> bool:
    """`c = 0; for y in L: if f(y) == k: c += 1` recorre L en cada uso → `c = _L_por_clave_N[k]` con
    `Counter(f(y) for y in L)`, calculado la primera vez que hace falta (así f solo se evalúa si el original también
    lo haría, en el mismo orden). f pura y de valor int/str/bool (len, ord, aritmética, caracteres y métodos de texto
    si L es `list[str]`...): ahí `==` y las claves del Counter coinciden. También con la clave en una variable
    intermedia (`t = f(y); if t == k`). L, un parámetro sin modificar; k, un nombre o una constante."""
    hechas = 0
    tipos = _elementos_de(fn, {"int", "str"})
    for exterior in [n for n in ast.walk(fn) if isinstance(n, (ast.For, ast.While))]:
        if exterior not in fn.body:
            continue
        for cuerpo in [c for n in ast.walk(exterior) for c in (getattr(n, "body", None), getattr(n, "orelse", None))
                       if isinstance(c, list) and c and isinstance(c[0], ast.stmt)]:
            for k in range(1, len(cuerpo)):
                ini, bucle = cuerpo[k - 1], cuerpo[k]
                if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                        and isinstance(ini.value, ast.Constant) and type(ini.value.value) is int and ini.value.value == 0
                        and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name)
                        and isinstance(bucle.iter, ast.Name) and not bucle.orelse and 1 <= len(bucle.body) <= 2
                        and isinstance(bucle.body[-1], ast.If) and not bucle.body[-1].orelse
                        and len(bucle.body[-1].body) == 1):
                    continue
                c, y, L, si = ini.targets[0].id, bucle.target.id, bucle.iter.id, bucle.body[-1]
                t, st = si.test, si.body[0]
                if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)
                        and isinstance(st, ast.AugAssign) and isinstance(st.op, ast.Add)
                        and isinstance(st.target, ast.Name) and st.target.id == c
                        and isinstance(st.value, ast.Constant) and st.value.value == 1 and type(st.value.value) is int
                        and L in {p.arg for p in fn.args.args + fn.args.kwonlyargs}
                        and _no_cambia(fn, L) and not _fuera_de(fn, bucle, {y})):
                    continue
                t = copy.deepcopy(t)
                if len(bucle.body) == 2:  # `tmp = f(y); if tmp == k` → `if f(y) == k` (tmp no se usa en otro sitio)
                    tmp = bucle.body[0]
                    if not (isinstance(tmp, ast.Assign) and len(tmp.targets) == 1
                            and isinstance(tmp.targets[0], ast.Name)
                            and (_expresion_pura(tmp.value) or _clave_hashable(tmp.value, y, tipos.get(L)))
                            and not _usa(tmp.value, tmp.targets[0].id)):
                        continue
                    v = tmp.targets[0].id
                    usos = sum(isinstance(n, ast.Name) and n.id == v for n in ast.walk(fn))
                    if usos != 1 + sum(isinstance(n, ast.Name) and n.id == v for n in ast.walk(t)) or v in (c, y, L):
                        continue
                    lados = [t.left, t.comparators[0]]
                    for idx, lado in enumerate(lados):
                        if isinstance(lado, ast.Name) and lado.id == v:
                            lados[idx] = copy.deepcopy(tmp.value)
                    if any(_usa(x, v) for x in lados):
                        continue
                    t.left, t.comparators[0] = lados
                a, b = t.left, t.comparators[0]
                if _usa(a, y) and not _usa(b, y):
                    clave, k_ = a, b
                elif _usa(b, y) and not _usa(a, y):
                    clave, k_ = b, a
                else:
                    continue
                fijos = {a.arg: _anotacion_base(a.annotation) for a in fn.args.args + fn.args.kwonlyargs
                         if _anotacion_base(a.annotation) in ("int", "str") and _no_cambia(fn, a.arg)}
                nombres_clave = {n.id for n in ast.walk(clave) if isinstance(n, ast.Name)} - {"len", "ord"} - set(fijos)
                if nombres_clave != {y} or isinstance(clave, ast.Name) or not (
                        isinstance(k_, ast.Name) or (isinstance(k_, ast.Constant))) or _usa(k_, c):
                    continue
                if not (_entera_pura(clave, y) or _clave_hashable(clave, y, tipos.get(L), fijos)):
                    continue
                cuenta = f"_{L}_por_clave{hechas or ''}"
                while any(isinstance(n, ast.Name) and n.id == cuenta for n in ast.walk(fn)):
                    hechas += 1
                    cuenta = f"_{L}_por_clave{hechas}"
                cuerpo[k - 1:k + 1] = ast.parse(
                    f"if {cuenta} is None:\n    from collections import Counter as _Counter\n"
                    f"    {cuenta} = _Counter(({ast.unparse(clave)} for {y} in {L}))\n"
                    f"{c} = {cuenta}[{ast.unparse(k_)}]\n").body
                pos = fn.body.index(exterior)
                fn.body.insert(pos, ast.parse(f"{cuenta} = None").body[0])
                ast.fix_missing_locations(fn)
                return True
    return False


_PREDICADOS_DE_TEXTO = {"isdigit", "isalpha", "isalnum", "isspace", "isupper", "islower", "isdecimal", "isnumeric"}


def contar_con_predicado(fn: ast.FunctionDef) -> bool:
    """`n = 0; for c in S: if c.isdigit(): n += 1` → `n = sum(map(str.isdigit, S))`, y `if c in "aeiou"` →
    `sum(map(S.count, "aeiou"))` (los caracteres del conjunto, sin repetir): el recorrido pasa a C. Solo si S es seguro un `str` (sus elementos son
    textos de un carácter y los predicados devuelven bool)."""
    textos = _textos_seguros(fn)
    for cuerpo in list(_cuerpos(fn)):
        for k in range(len(cuerpo) - 1):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and type(ini.value.value) is int and ini.value.value == 0
                    and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name)
                    and isinstance(bucle.iter, ast.Name) and bucle.iter.id in textos and not bucle.orelse
                    and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse
                    and len(bucle.body[0].body) == 1):
                continue
            n, c, si = ini.targets[0].id, bucle.target.id, bucle.body[0]
            st, t = si.body[0], si.test
            if not (isinstance(st, ast.AugAssign) and isinstance(st.op, ast.Add) and isinstance(st.target, ast.Name)
                    and st.target.id == n and isinstance(st.value, ast.Constant) and st.value.value == 1
                    and type(st.value.value) is int and not _fuera_de(fn, bucle, {c})):
                continue
            if (isinstance(t, ast.Call) and isinstance(t.func, ast.Attribute) and t.func.attr in _PREDICADOS_DE_TEXTO
                    and isinstance(t.func.value, ast.Name) and t.func.value.id == c and not t.args and not t.keywords):
                funcion = ast.Attribute(ast.Name("str", ast.Load()), t.func.attr, ast.Load())
            elif (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.In)
                  and isinstance(t.left, ast.Name) and t.left.id == c and isinstance(t.comparators[0], ast.Constant)
                  and isinstance(t.comparators[0].value, str)):
                # Cada carácter distinto del conjunto se cuenta con `S.count` (en C): sum(map(S.count, "aeiou")).
                distintos = "".join(dict.fromkeys(t.comparators[0].value))
                cuerpo[k:k + 2] = [ast.Assign([ast.Name(n, ast.Store())], ast.Call(ast.Name("sum", ast.Load()), [
                    ast.Call(ast.Name("map", ast.Load()), [
                        ast.Attribute(ast.Name(bucle.iter.id, ast.Load()), "count", ast.Load()),
                        ast.Constant(distintos)], [])], []))]
                ast.fix_missing_locations(fn)
                return True
            else:
                continue
            cuerpo[k:k + 2] = [ast.Assign([ast.Name(n, ast.Store())], ast.Call(ast.Name("sum", ast.Load()), [
                ast.Call(ast.Name("map", ast.Load()), [funcion, ast.Name(bucle.iter.id, ast.Load())], [])], []))]
            ast.fix_missing_locations(fn)
            return True
    return False


def bandera_de_dominancia(fn: ast.FunctionDef) -> bool:
    """Dentro de un bucle que recorre L (x = elemento, o L[i] con i en range(len(L))): `f = True; for y in L: if y > x:
    f = False [break]` → `f = x >= _L_max` (con `<`, `x <= _L_min`), calculado una vez antes del bucle. Solo
    `list[int]`/`list[str]`: orden total, y como x está en L, L no está vacía cuando se usa."""
    listas = _elementos_de(fn, {"int", "str"})
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For) and isinstance(n.target, ast.Name)]:
        if isinstance(exterior.iter, ast.Name) and exterior.iter.id in listas:
            L = exterior.iter.id
            es_x = lambda e, L=L, x=exterior.target.id: isinstance(e, ast.Name) and e.id == x  # noqa: E731
        else:
            par = _bucle_de_indices(exterior)
            if not par or par[1] not in listas:
                continue
            L = par[1]
            es_x = lambda e, L=L, i=par[0]: (isinstance(e, ast.Subscript) and isinstance(e.value, ast.Name)  # noqa: E731
                                            and e.value.id == L and isinstance(e.slice, ast.Name) and e.slice.id == i)
        if _toca_nombres(exterior, {exterior.target.id}):
            continue
        for cuerpo in [c for n in ast.walk(exterior) for c in (getattr(n, "body", None), getattr(n, "orelse", None))
                       if isinstance(c, list) and c and isinstance(c[0], ast.stmt) and c is not exterior.orelse]:
            for k in range(1, len(cuerpo)):
                ini, bucle = cuerpo[k - 1], cuerpo[k]
                if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                        and isinstance(ini.value, ast.Constant) and ini.value.value is True
                        and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name)
                        and isinstance(bucle.iter, ast.Name) and bucle.iter.id == L and not bucle.orelse
                        and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse):
                    continue
                f, y, si = ini.targets[0].id, bucle.target.id, bucle.body[0]
                resto = [st for st in si.body if not isinstance(st, ast.Break)]
                if not (len(resto) == 1 and (len(si.body) == 1 or isinstance(si.body[-1], ast.Break))
                        and isinstance(resto[0], ast.Assign) and len(resto[0].targets) == 1
                        and isinstance(resto[0].targets[0], ast.Name) and resto[0].targets[0].id == f
                        and isinstance(resto[0].value, ast.Constant) and resto[0].value.value is False):
                    continue
                t = si.test
                if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], (ast.Gt, ast.Lt))):
                    continue
                a, b = t.left, t.comparators[0]
                if isinstance(a, ast.Name) and a.id == y and es_x(b):
                    x, mayor = b, isinstance(t.ops[0], ast.Gt)
                elif isinstance(b, ast.Name) and b.id == y and es_x(a):
                    x, mayor = a, isinstance(t.ops[0], ast.Lt)
                else:
                    continue
                if _fuera_de(fn, bucle, {y}):
                    continue
                extremo = f"_{L}_{'max' if mayor else 'min'}"
                padre = _cuerpo_que_contiene(fn, exterior)
                if padre is None or any(isinstance(n, ast.Name) and n.id == extremo for n in ast.walk(fn)):
                    continue
                cuerpo[k - 1:k + 1] = [ast.Assign([ast.Name(f, ast.Store())], ast.Compare(
                    copy.deepcopy(x), [ast.GtE() if mayor else ast.LtE()], [ast.Name(extremo, ast.Load())]))]
                pos = next(n for n, z in enumerate(padre) if z is exterior)
                padre[pos:pos] = ast.parse(f"{extremo} = {'max' if mayor else 'min'}({L}) if {L} else None\n").body
                ast.fix_missing_locations(fn)
                return True
    return False


def ultima_posicion_con_dict(fn: ast.FunctionDef) -> bool:
    """Dentro de un bucle: `u = INI; for j in range(len(L)): if L[j] == X: u = j` busca la última aparición de X
    recorriendo toda L cada vez → `u = _L_ultima.get(X, INI)` con `{v: k for k, v in enumerate(L)}` construido una
    vez. También `range(i, len(L))` si X es L[i] (la última aparición está en i o después). Solo `list[int]`/`list[str]`
    sin modificar y X un elemento de L: hashable, y == coincide con la igualdad del diccionario."""
    listas = _elementos_de(fn, {"int", "str"})
    for exterior in [n for n in ast.walk(fn) if isinstance(n, (ast.For, ast.While))]:
        padre = _cuerpo_que_contiene(fn, exterior)
        if padre is None:
            continue
        for cuerpo in [c for n in ast.walk(exterior) for c in (getattr(n, "body", None), getattr(n, "orelse", None))
                       if isinstance(c, list) and c and isinstance(c[0], ast.stmt)]:
            for k in range(1, len(cuerpo)):
                ini, bucle = cuerpo[k - 1], cuerpo[k]
                if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                        and _expresion_pura(ini.value) and isinstance(bucle, ast.For)
                        and isinstance(bucle.target, ast.Name) and not bucle.orelse and len(bucle.body) == 1
                        and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse
                        and len(bucle.body[0].body) == 1):
                    continue
                u, j, si, r = ini.targets[0].id, bucle.target.id, bucle.body[0], bucle.iter
                asig = si.body[0]
                if not (isinstance(asig, ast.Assign) and len(asig.targets) == 1 and isinstance(asig.targets[0], ast.Name)
                        and asig.targets[0].id == u and isinstance(asig.value, ast.Name) and asig.value.id == j
                        and isinstance(r, ast.Call) and isinstance(r.func, ast.Name) and r.func.id == "range"
                        and 1 <= len(r.args) <= 2 and not r.keywords):
                    continue
                L = next((x for x in listas if _es_largo_de(fn, r.args[-1], x)), None)
                t = si.test
                if L is None or not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)):
                    continue

                def elem(e, v):
                    return (isinstance(e, ast.Subscript) and isinstance(e.value, ast.Name) and e.value.id == L
                            and isinstance(e.slice, ast.Name) and e.slice.id == v)

                a, b = t.left, t.comparators[0]
                X = b if elem(a, j) else a if elem(b, j) else None
                # X: un elemento de L (L[algo] con un índice que no es j) o una variable que recorre L.
                if X is None or _usa(X, j) or _usa(X, u) or not _expresion_pura(X):
                    continue
                de_L = (isinstance(X, ast.Subscript) and isinstance(X.value, ast.Name) and X.value.id == L
                        and isinstance(X.slice, ast.Name)) or (
                    isinstance(X, ast.Name) and any(isinstance(n, ast.For) and isinstance(n.target, ast.Name)
                                                    and n.target.id == X.id and isinstance(n.iter, ast.Name)
                                                    and n.iter.id == L for n in ast.walk(fn)))
                if not de_L or _fuera_de(fn, bucle, {j}):
                    continue
                if len(r.args) == 2:
                    # range(i, len(L)) solo si X es L[i]: la última aparición está en i o después.
                    if not (isinstance(r.args[0], ast.Name) and isinstance(X, ast.Subscript)
                            and X.slice.id == r.args[0].id):
                        continue
                tabla = f"_{L}_ultima"
                if any(isinstance(n, ast.Name) and n.id == tabla for n in ast.walk(fn)):
                    continue
                cuerpo[k - 1:k + 1] = [ast.Assign([ast.Name(u, ast.Store())], ast.Call(ast.Attribute(
                    ast.Name(tabla, ast.Load()), "get", ast.Load()), [copy.deepcopy(X), ini.value], []))]
                pos = next(n for n, z in enumerate(padre) if z is exterior)
                padre[pos:pos] = ast.parse(f"{tabla} = {{_v: _k for _k, _v in enumerate({L})}}\n").body
                ast.fix_missing_locations(fn)
                return True
    return False


def comparar_tramo(fn: ast.FunctionDef) -> bool:
    """`f = True; for j in range(len(B)): if A[I + j] != B[j]: f = False [break]` compara un tramo carácter a
    carácter en Python → `f = A[I:I + len(B)] == B` (en C) cuando el tramo cabe seguro (0 <= I y I + len(B) <=
    len(A)); si no, se ejecuta el bucle original tal cual (mismo resultado o misma excepción). A y B, textos seguros
    o listas de int/str sin modificar; I, una expresión pura."""
    secuencias = _textos_seguros(fn) | set(_elementos_de(fn, {"int", "str"}))
    for cuerpo in list(_cuerpos(fn)):
        for k in range(len(cuerpo) - 1):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and ini.value.value is True
                    and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                    and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse):
                continue
            f, j, si, r = ini.targets[0].id, bucle.target.id, bucle.body[0], bucle.iter
            resto = [st for st in si.body if not isinstance(st, ast.Break)]
            if not (len(resto) == 1 and (len(si.body) == 1 or isinstance(si.body[-1], ast.Break))
                    and isinstance(resto[0], ast.Assign) and len(resto[0].targets) == 1
                    and isinstance(resto[0].targets[0], ast.Name) and resto[0].targets[0].id == f
                    and isinstance(resto[0].value, ast.Constant) and resto[0].value.value is False
                    and isinstance(r, ast.Call) and isinstance(r.func, ast.Name) and r.func.id == "range"
                    and len(r.args) == 1 and not r.keywords):
                continue
            medida = r.args[0]
            if isinstance(medida, ast.Name):  # m = len(B), asignado una sola vez al principio
                defs = [n for n in ast.walk(fn) if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign))
                        and any(isinstance(t, ast.Name) and t.id == medida.id
                                for t in (n.targets if isinstance(n, ast.Assign) else [n.target]))]
                if len(defs) == 1 and defs[0] in fn.body and isinstance(defs[0], ast.Assign):
                    medida = defs[0].value
            if not (isinstance(medida, ast.Call) and isinstance(medida.func, ast.Name) and medida.func.id == "len"
                    and len(medida.args) == 1 and isinstance(medida.args[0], ast.Name)):
                continue
            B = medida.args[0].id
            t = si.test
            if not (B in secuencias and isinstance(t, ast.Compare) and len(t.ops) == 1
                    and isinstance(t.ops[0], ast.NotEq)):
                continue
            a, b = t.left, t.comparators[0]

            def es_bj(e):
                return (isinstance(e, ast.Subscript) and isinstance(e.value, ast.Name) and e.value.id == B
                        and isinstance(e.slice, ast.Name) and e.slice.id == j)

            otro = b if es_bj(a) else a if es_bj(b) else None
            if not (isinstance(otro, ast.Subscript) and isinstance(otro.value, ast.Name)
                    and otro.value.id in secuencias and isinstance(otro.slice, ast.BinOp)
                    and isinstance(otro.slice.op, ast.Add)):
                continue
            A, sl = otro.value.id, otro.slice
            if isinstance(sl.right, ast.Name) and sl.right.id == j:
                I = sl.left
            elif isinstance(sl.left, ast.Name) and sl.left.id == j:
                I = sl.right
            else:
                continue
            if (_usa(I, j) or _usa(I, f) or not _expresion_pura(I) or _fuera_de(fn, bucle, {j})
                    or (A in _textos_seguros(fn)) != (B in _textos_seguros(fn))):
                continue
            I_txt, largo_b = ast.unparse(I), f"len({B})"
            # Con textos, `startswith(B, I)` compara en su sitio sin copiar el trozo (y para en el primer carácter
            # distinto, como el bucle); dentro de la guarda es lo mismo que `A[I:I + len(B)] == B`.
            igual = (f"{A}.startswith({B}, {I_txt})" if A in _textos_seguros(fn)
                     else f"{A}[{I_txt}:{I_txt} + {largo_b}] == {B}")
            rapido = ast.parse(
                f"if 0 <= {I_txt} and {I_txt} + {largo_b} <= len({A}):\n"
                f"    {f} = {igual}\n").body[0]
            rapido.orelse = [copy.deepcopy(ini), copy.deepcopy(bucle)]
            cuerpo[k:k + 2] = [rapido]
            ast.fix_missing_locations(fn)
            return True
    return False


def texto_por_tramos(fn: ast.FunctionDef) -> bool:
    """Textos construidos carácter a carácter en Python → rebanadas (en C):
    `r = ''; for j in range(N): r = r + S[(I + j) % N]` (N = len(S)) es la rotación `S[I % N:] + S[:I % N]`
    (vacía si N es 0), y `r = ''; for j in range(A, B): r = r + S[j]` es `S[A:B]` cuando el tramo cabe
    (0 <= A <= B <= len(S)); si no, se ejecuta el bucle original (mismo resultado o misma excepción). S, texto seguro."""
    textos = _textos_seguros(fn)
    cambiado = False
    # Lista fija de cuerpos: las copias del bucle original que quedan en el `else` no se vuelven a tocar.
    for cuerpo in list(_cuerpos(fn)):
        k = -1
        while k + 2 < len(cuerpo):
            k += 1
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and ini.value.value == ""
                    and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                    and len(bucle.body) == 1 and isinstance(bucle.iter, ast.Call)
                    and isinstance(bucle.iter.func, ast.Name) and bucle.iter.func.id == "range"
                    and 1 <= len(bucle.iter.args) <= 2 and not bucle.iter.keywords):
                continue
            r, j, st = ini.targets[0].id, bucle.target.id, bucle.body[0]
            if (isinstance(st, ast.AugAssign) and isinstance(st.op, ast.Add) and isinstance(st.target, ast.Name)
                    and st.target.id == r):
                termino = st.value
            elif (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                  and st.targets[0].id == r and isinstance(st.value, ast.BinOp) and isinstance(st.value.op, ast.Add)
                  and isinstance(st.value.left, ast.Name) and st.value.left.id == r):
                termino = st.value.right
            else:
                continue
            if not (isinstance(termino, ast.Subscript) and isinstance(termino.value, ast.Name)
                    and termino.value.id in textos and termino.value.id != r) or _fuera_de(fn, bucle, {j}):
                continue
            S, idx, args = termino.value.id, termino.slice, bucle.iter.args
            nuevo = None
            if isinstance(idx, ast.Name) and idx.id == j:
                A = ast.unparse(args[0]) if len(args) == 2 else "0"
                B = ast.unparse(args[-1])
                if any(_usa(a, r) or _usa(a, j) or not _expresion_pura(a) for a in args):
                    continue
                nuevo = ast.parse(f"if 0 <= {A} <= {B} <= len({S}):\n    {r} = {S}[{A}:{B}]\n").body[0]
                nuevo.orelse = [copy.deepcopy(ini), copy.deepcopy(bucle)]
            elif (len(args) == 1 and isinstance(idx, ast.BinOp) and isinstance(idx.op, ast.Mod)
                  and isinstance(idx.left, ast.BinOp) and isinstance(idx.left.op, ast.Add)
                  and ast.dump(idx.right) == ast.dump(args[0])
                  and (_no_cambia(fn, S) or not isinstance(args[0], ast.Name))
                  and _es_largo_de(fn, args[0], S)):
                a, b = idx.left.left, idx.left.right
                I = a if isinstance(b, ast.Name) and b.id == j else b if isinstance(a, ast.Name) and a.id == j else None
                if I is None or _usa(I, j) or _usa(I, r) or not _expresion_pura(I):
                    continue
                N, I_txt = ast.unparse(args[0]), ast.unparse(I)
                nuevo = ast.parse(f"{r} = {S}[({I_txt}) % {N}:] + {S}[:({I_txt}) % {N}] if {N} else ''\n").body[0]
            if nuevo is None:
                continue
            cuerpo[k:k + 2] = [nuevo]
            cambiado = True
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def copiar_texto_a_mano(fn: ast.FunctionDef) -> bool:
    """`for c in S: r = r + c` (o `r += c`) copia S carácter a carácter → `r = r + S` de una vez. Solo si S y r
    son seguro `str` (ahí sumar los caracteres uno a uno da lo mismo que sumar el texto entero)."""
    textos = _textos_seguros(fn)
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        for k, bucle in enumerate(cuerpo):
            if not (isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                    and isinstance(bucle.iter, ast.Name) and bucle.iter.id in textos and len(bucle.body) == 1):
                continue
            c, st = bucle.target.id, bucle.body[0]
            if (isinstance(st, ast.AugAssign) and isinstance(st.op, ast.Add) and isinstance(st.target, ast.Name)
                    and isinstance(st.value, ast.Name) and st.value.id == c):
                r = st.target.id
            elif (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                  and isinstance(st.value, ast.BinOp) and isinstance(st.value.op, ast.Add)
                  and isinstance(st.value.left, ast.Name) and st.value.left.id == st.targets[0].id
                  and isinstance(st.value.right, ast.Name) and st.value.right.id == c):
                r = st.targets[0].id
            else:
                continue
            if r not in textos or r in (c, bucle.iter.id) or _fuera_de(fn, bucle, {c}):
                continue
            cuerpo[k] = ast.Assign([ast.Name(r, ast.Store())], ast.BinOp(
                ast.Name(r, ast.Load()), ast.Add(), ast.Name(bucle.iter.id, ast.Load())))
            cambiado = True
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def suma_de_tramo_por_indices(fn: ast.FunctionDef) -> bool:
    """`s = 0; for j in range([A,] B): s = s + L[j]` (o `s += L[j]`) suma un tramo en Python → `s = sum(L[A:B])`
    cuando el tramo cabe (0 <= A <= B <= len(L)); si no, se ejecuta el bucle original (mismo resultado o misma
    excepción). Solo `list[int]`: con floats `sum` compensa el redondeo y daría otro resultado."""
    listas = set(_elementos_de(fn, {"int"}))
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):  # lista fija: las copias del bucle en el `else` no se vuelven a tocar
        k = -1
        while k + 2 < len(cuerpo):
            k += 1
            ini = cuerpo[k]
            # Entre `s = 0` y el bucle puede haber otras inicializaciones a constantes (`izq = 0; der = 0; for...`).
            m = k + 1
            while (m + 1 < len(cuerpo) and isinstance(cuerpo[m], ast.Assign) and len(cuerpo[m].targets) == 1
                   and isinstance(cuerpo[m].targets[0], ast.Name) and isinstance(cuerpo[m].value, ast.Constant)
                   and isinstance(ini, ast.Assign) and len(ini.targets) == 1
                   and cuerpo[m].targets[0].id != getattr(ini.targets[0], "id", None)):
                m += 1
            bucle = cuerpo[m]
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and type(ini.value.value) is int and ini.value.value == 0
                    and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                    and len(bucle.body) == 1 and isinstance(bucle.iter, ast.Call)
                    and isinstance(bucle.iter.func, ast.Name) and bucle.iter.func.id == "range"
                    and 1 <= len(bucle.iter.args) <= 2 and not bucle.iter.keywords):
                continue
            s_, j, st, args = ini.targets[0].id, bucle.target.id, bucle.body[0], bucle.iter.args
            if (isinstance(st, ast.AugAssign) and isinstance(st.op, ast.Add) and isinstance(st.target, ast.Name)
                    and st.target.id == s_):
                termino = st.value
            elif (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                  and st.targets[0].id == s_ and isinstance(st.value, ast.BinOp) and isinstance(st.value.op, ast.Add)
                  and isinstance(st.value.left, ast.Name) and st.value.left.id == s_):
                termino = st.value.right
            else:
                continue
            if not (isinstance(termino, ast.Subscript) and isinstance(termino.value, ast.Name)
                    and termino.value.id in listas and termino.value.id != s_) or _fuera_de(fn, bucle, {j}):
                continue
            # Índice j, o j desplazado: I + j / j + I (I puro, sin j ni s).
            idx, I = termino.slice, None
            if not (isinstance(idx, ast.Name) and idx.id == j):
                if not (isinstance(idx, ast.BinOp) and isinstance(idx.op, ast.Add)):
                    continue
                if isinstance(idx.right, ast.Name) and idx.right.id == j:
                    I = idx.left
                elif isinstance(idx.left, ast.Name) and idx.left.id == j:
                    I = idx.right
                else:
                    continue
            if any(_usa(a, s_) or _usa(a, j) or not _expresion_pura(a) for a in [*args, *([I] if I else [])]):
                continue
            # Tramo de largo fijo y corto (ventana de 3): la guarda cuesta más que el bucle (medido: -19 %).
            constantes = [a.value for a in args if isinstance(a, ast.Constant) and type(a.value) is int]
            if len(constantes) == len(args) and constantes[-1] - (constantes[0] if len(args) == 2 else 0) <= 8:
                continue
            L, A, B = termino.value.id, (ast.unparse(args[0]) if len(args) == 2 else "0"), ast.unparse(args[-1])
            if I is None:
                lo, hi, cabe = A, B, f"0 <= {A} <= {B} <= len({L})"
            else:
                d = ast.unparse(ast.BinOp(I, ast.Add(), ast.Constant(0)))[:-4]  # con paréntesis si hacen falta
                lo = d if A == "0" else f"{d} + ({A})"
                hi = f"{d} + ({B})" if not B.isdigit() else f"{d} + {B}"
                # Con A = 0 y B un número, `A <= B` es seguro: no hace falta comprobarlo.
                cabe = " and ".join(([] if A == "0" and B.isdigit() else [f"{A} <= {B}"])
                                    + [f"0 <= {lo}", f"{hi} <= len({L})"])
            nuevo = ast.parse(f"if {cabe}:\n    {s_} = sum({L}[{lo}:{hi}])\n").body[0]
            intermedias = cuerpo[k + 1:m]
            if any(_usa(bucle, x.targets[0].id) for x in intermedias):
                continue
            nuevo.orelse = [copy.deepcopy(ini), copy.deepcopy(bucle)]
            # El tramo va antes de las otras inicializaciones (no las usa): así cada `x = 0` queda junto a su bucle.
            cuerpo[k:m + 1] = [nuevo, *intermedias]
            cambiado = True
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def extremo_de_sufijo(fn: ast.FunctionDef) -> bool:
    """Dentro de `for i in range(len(L))`: `for j in range(i [+ c], len(L)): M = max(M, L[j] - X)` recorre el sufijo
    entero en cada vuelta: O(n²). Como `L[j] ± X` crece (o `X - L[j]` decrece) con L[j], basta el máximo (o mínimo)
    del sufijo, precalculado una vez de derecha a izquierda: O(n). También con `min`. Solo `list[int]` y X entero
    (un elemento de L, una constante o un parámetro int): con enteros, el extremo de los extremos es exacto."""
    listas = set(_elementos_de(fn, {"int"}))
    enteros = {a.arg for a in fn.args.args + fn.args.kwonlyargs
               if _anotacion_base(a.annotation) == "int" and _no_cambia(fn, a.arg)}
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        r = exterior.iter
        if not (isinstance(exterior.target, ast.Name) and not exterior.orelse and isinstance(r, ast.Call)
                and isinstance(r.func, ast.Name) and r.func.id == "range" and len(r.args) == 1 and not r.keywords):
            continue
        i = exterior.target.id
        for interior in [n for n in ast.walk(exterior) if isinstance(n, ast.For) and n is not exterior]:
            rj = interior.iter
            if not (isinstance(interior.target, ast.Name) and not interior.orelse and len(interior.body) == 1
                    and isinstance(rj, ast.Call) and isinstance(rj.func, ast.Name) and rj.func.id == "range"
                    and len(rj.args) == 2 and not rj.keywords):
                continue
            j, st = interior.target.id, interior.body[0]
            L = next((x for x in listas if _es_largo_de(fn, rj.args[1], x) and _es_largo_de(fn, r.args[0], x)), None)
            if L is None:
                continue
            ini_j = rj.args[0]
            if isinstance(ini_j, ast.Name) and ini_j.id == i:
                c = 0
            elif (isinstance(ini_j, ast.BinOp) and isinstance(ini_j.op, ast.Add) and isinstance(ini_j.left, ast.Name)
                  and ini_j.left.id == i and isinstance(ini_j.right, ast.Constant) and type(ini_j.right.value) is int
                  and ini_j.right.value >= 0):
                c = ini_j.right.value
            else:
                continue
            if not (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                    and isinstance(st.value, ast.Call) and isinstance(st.value.func, ast.Name)
                    and st.value.func.id in ("max", "min") and len(st.value.args) == 2 and not st.value.keywords
                    and isinstance(st.value.args[0], ast.Name) and st.value.args[0].id == st.targets[0].id):
                continue
            M, f, T = st.targets[0].id, st.value.func.id, st.value.args[1]

            def es_lj(e):
                return (isinstance(e, ast.Subscript) and isinstance(e.value, ast.Name) and e.value.id == L
                        and isinstance(e.slice, ast.Name) and e.slice.id == j)

            def entero(e):
                return ((isinstance(e, ast.Constant) and type(e.value) is int)
                        or (isinstance(e, ast.Name) and e.id in enteros)
                        or (isinstance(e, ast.Subscript) and isinstance(e.value, ast.Name) and e.value.id in listas
                            and isinstance(e.slice, ast.Name)))

            if not isinstance(T, ast.BinOp) or not isinstance(T.op, (ast.Add, ast.Sub)):
                continue
            if es_lj(T.left) and entero(T.right):
                X, crece = T.right, True
            elif isinstance(T.op, ast.Add) and es_lj(T.right) and entero(T.left):
                X, crece = T.left, True
            elif isinstance(T.op, ast.Sub) and es_lj(T.right) and entero(T.left):
                X, crece = T.left, False
            else:
                continue
            if (_usa(X, j) or _usa(X, M) or M in (i, j, L) or _toca_nombres(exterior, {L, i})
                    or _fuera_de(fn, interior, {j})):
                continue
            # max con término creciente (o min con decreciente) → máximo del sufijo; si no, mínimo.
            usa_max = (f == "max") == crece
            tabla = f"_{L}_suf{'max' if usa_max else 'min'}"
            padre = _cuerpo_que_contiene(fn, exterior)
            dentro = _cuerpo_que_contiene(fn, interior)
            if padre is None or dentro is None or any(isinstance(n, ast.Name) and n.id in (tabla, "_k")
                                                     for n in ast.walk(fn)):
                continue
            pos = f"{i} + {c}" if c else i
            nuevo_t = copy.deepcopy(T)
            hueco = ast.parse(f"{tabla}[{pos}]", mode="eval").body
            if es_lj(nuevo_t.left):
                nuevo_t.left = hueco
            else:
                nuevo_t.right = hueco
            reemplazo = ast.If(ast.parse(f"{pos} < len({L})", mode="eval").body, [ast.Assign(
                [ast.Name(M, ast.Store())], ast.Call(ast.Name(f, ast.Load()), [ast.Name(M, ast.Load()), nuevo_t],
                                                     []))], [])
            k = next(n for n, x in enumerate(dentro) if x is interior)
            dentro[k] = reemplazo
            comp = ">" if usa_max else "<"
            k = next(n for n, x in enumerate(padre) if x is exterior)
            padre[k:k] = ast.parse(
                f"{tabla} = {L}[:]\n"
                f"for _k in range(len({L}) - 2, -1, -1):\n"
                f"    if {tabla}[_k + 1] {comp} {tabla}[_k]:\n"
                f"        {tabla}[_k] = {tabla}[_k + 1]\n").body
            ast.fix_missing_locations(fn)
            return True
    return False


def busqueda_en_tramo(fn: ast.FunctionDef) -> bool:
    """`for k in range(A, len(L)): if S + L[k] == T: return X` busca en Python un valor fijo: `L[k] == T - S` →
    `if T - S in L[A:]: return X` (en C). S y T, sumas de enteros sin k (elementos de listas de int, constantes,
    parámetros int): así despejar es exacto. Si el tramo está vacío o A < 0, el bucle original (S y T se
    evalúan solo cuando el original también los evalúa)."""
    listas = set(_elementos_de(fn, {"int"}))
    enteros = {a.arg for a in fn.args.args + fn.args.kwonlyargs
               if _anotacion_base(a.annotation) == "int" and _no_cambia(fn, a.arg)}

    def sumandos(e):
        if isinstance(e, ast.BinOp) and isinstance(e.op, ast.Add):
            return sumandos(e.left) + sumandos(e.right)
        return [e]

    def entero(e):
        return ((isinstance(e, ast.Constant) and type(e.value) is int) or (isinstance(e, ast.Name) and e.id in enteros)
                or (isinstance(e, ast.Subscript) and isinstance(e.value, ast.Name) and e.value.id in listas
                    and (isinstance(e.slice, ast.Name) or (isinstance(e.slice, ast.Constant)
                                                           and type(e.slice.value) is int))))

    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        k = -1
        while k + 1 < len(cuerpo):
            k += 1
            bucle = cuerpo[k]
            r = bucle.iter if isinstance(bucle, ast.For) else None
            if not (isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                    and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse
                    and len(bucle.body[0].body) == 1 and isinstance(bucle.body[0].body[0], ast.Return)
                    and bucle.body[0].body[0].value is not None
                    and isinstance(r, ast.Call) and isinstance(r.func, ast.Name) and r.func.id == "range"
                    and len(r.args) == 2 and not r.keywords):
                continue
            j, si = bucle.target.id, bucle.body[0]
            L = next((x for x in listas if _es_largo_de(fn, r.args[1], x)), None)
            t = si.test
            if (L is None or not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq))
                    or _usa(si.body[0].value, j) or not _expresion_pura(si.body[0].value)
                    or _usa(r.args[0], j) or not _expresion_pura(r.args[0]) or _fuera_de(fn, bucle, {j})):
                continue
            izq, der = sumandos(t.left), sumandos(t.comparators[0])
            if not any(_usa(x, j) for x in izq):
                izq, der = der, izq

            def es_lj(e):
                return (isinstance(e, ast.Subscript) and isinstance(e.value, ast.Name) and e.value.id == L
                        and isinstance(e.slice, ast.Name) and e.slice.id == j)

            con_j = [x for x in izq if _usa(x, j)]
            resto = [x for x in izq if not _usa(x, j)]
            if (len(con_j) != 1 or not es_lj(con_j[0]) or any(_usa(x, j) for x in der)
                    or not all(entero(x) for x in resto + der)):
                continue
            objetivo = " + ".join(ast.unparse(x) for x in der)
            if resto:
                objetivo = f"{objetivo} - ({' + '.join(ast.unparse(x) for x in resto)})"
            A = ast.unparse(r.args[0])
            nuevo = ast.parse(f"if 0 <= {A} < len({L}):\n    if {objetivo} in {L}[{A}:]:\n        pass\n").body[0]
            nuevo.body[0].body = [copy.deepcopy(si.body[0])]
            nuevo.orelse = [copy.deepcopy(bucle)]
            cuerpo[k] = nuevo
            cambiado = True
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


def suma_de_tramo_creciente(fn: ast.FunctionDef) -> bool:
    """`for j in range(i, len(L)): ... sum(L[i:j + 1]) ...` vuelve a sumar el tramo entero en cada vuelta: O(n) por
    vuelta. El tramo solo crece en L[j], así que una suma que se acumula al empezar cada vuelta da lo mismo en O(1).
    i debe ser seguro >= 0 (variable de un `for i in range(X)` que la contiene, o constante >= 0) y no cambiar.
    Solo `list[int]` (con float el redondeo cambiaría)."""
    listas = set(_elementos_de(fn, {"int"}))
    for bucle in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        r = bucle.iter
        if not (isinstance(bucle.target, ast.Name) and not bucle.orelse and isinstance(r, ast.Call)
                and isinstance(r.func, ast.Name) and r.func.id == "range" and len(r.args) == 2 and not r.keywords):
            continue
        j, A = bucle.target.id, r.args[0]
        L = next((x for x in listas if _es_largo_de(fn, r.args[1], x)), None)
        if L is None:
            continue
        # A >= 0 seguro: constante, o variable de un bucle `for A in range(X)` que contiene a este.
        if isinstance(A, ast.Constant):
            if not (type(A.value) is int and A.value >= 0):
                continue
        elif isinstance(A, ast.Name):
            if not any(isinstance(o, ast.For) and isinstance(o.target, ast.Name) and o.target.id == A.id
                       and isinstance(o.iter, ast.Call) and isinstance(o.iter.func, ast.Name)
                       and o.iter.func.id == "range" and len(o.iter.args) == 1 and not o.iter.keywords
                       and any(x is bucle for x in ast.walk(o)) for o in ast.walk(fn)):
                continue
        else:
            continue
        if _toca_nombres(bucle, {L, j} | ({A.id} if isinstance(A, ast.Name) else set())):
            continue

        def es_tramo(x):  # sum(L[A:j + 1])
            return (isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id == "sum"
                    and len(x.args) == 1 and not x.keywords and isinstance(x.args[0], ast.Subscript)
                    and isinstance(x.args[0].value, ast.Name) and x.args[0].value.id == L
                    and isinstance(x.args[0].slice, ast.Slice) and x.args[0].slice.step is None
                    and x.args[0].slice.lower is not None
                    and ast.dump(x.args[0].slice.lower) == ast.dump(A)
                    and x.args[0].slice.upper is not None and _es_i_mas_1(x.args[0].slice.upper, j))

        usos = [n for n in ast.walk(bucle) if es_tramo(n)]
        acum = f"_{L}_tramo"
        padre = _cuerpo_que_contiene(fn, bucle)
        if (not usos or padre is None or any(isinstance(n, (ast.FunctionDef, ast.Lambda)) for n in ast.walk(bucle))
                or any(isinstance(n, ast.Name) and n.id == acum for n in ast.walk(fn))):
            continue
        for padre_n in ast.walk(bucle):
            for campo, valor in ast.iter_fields(padre_n):
                if isinstance(valor, list):
                    for idx, x in enumerate(valor):
                        if es_tramo(x):
                            valor[idx] = ast.Name(acum, ast.Load())
                elif es_tramo(valor):
                    setattr(padre_n, campo, ast.Name(acum, ast.Load()))
        bucle.body.insert(0, ast.parse(f"{acum} += {L}[{j}]").body[0])
        k = next(n for n, x in enumerate(padre) if x is bucle)
        padre.insert(k, ast.parse(f"{acum} = 0").body[0])
        ast.fix_missing_locations(fn)
        return True
    return False


def conteo_ponderado(fn: ast.FunctionDef) -> bool:
    """`for c in S: if c == x: total += E` suma E por cada aparición de x en el texto S, en Python →
    `_n = S.count(x)` (en C) y `total += _n * E` si hay alguna (así E se evalúa solo cuando el original lo evalúa).
    S texto seguro, x seguro un carácter (si no, `count` contaría subcadenas) y E un entero puro sin c: sumar E n
    veces es n * E."""
    textos = _textos_seguros(fn)
    caracteres = _caracteres_seguros(fn, textos)

    def un_caracter(x):
        return ((isinstance(x, ast.Name) and x.id in caracteres)
                or (isinstance(x, ast.Constant) and isinstance(x.value, str) and len(x.value) == 1)
                or (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id in textos
                    and isinstance(x.slice, (ast.Name, ast.Constant))))

    def entero(e):
        if isinstance(e, ast.Constant):
            return type(e.value) is int
        if isinstance(e, ast.Call):
            return (isinstance(e.func, ast.Name) and e.func.id in ("int", "len", "ord") and len(e.args) == 1
                    and not e.keywords and _expresion_pura(e.args[0]))
        if isinstance(e, ast.BinOp) and isinstance(e.op, (ast.Add, ast.Sub, ast.Mult)):
            return entero(e.left) and entero(e.right)
        return False

    for cuerpo in list(_cuerpos(fn)):
        for k, bucle in enumerate(cuerpo):
            if not (isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                    and isinstance(bucle.iter, ast.Name) and bucle.iter.id in textos and len(bucle.body) == 1
                    and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse
                    and len(bucle.body[0].body) == 1 and isinstance(bucle.body[0].body[0], ast.AugAssign)
                    and isinstance(bucle.body[0].body[0].op, ast.Add)
                    and isinstance(bucle.body[0].body[0].target, ast.Name)):
                continue
            c, si, suma = bucle.target.id, bucle.body[0], bucle.body[0].body[0]
            t, E, total = si.test, suma.value, suma.target.id
            if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)):
                continue
            a, b = t.left, t.comparators[0]
            x = b if isinstance(a, ast.Name) and a.id == c else a if isinstance(b, ast.Name) and b.id == c else None
            if (x is None or not un_caracter(x) or _usa(x, c) or _usa(x, total) or not entero(E) or _usa(E, c)
                    or _usa(E, total) or total in (c, bucle.iter.id) or _fuera_de(fn, bucle, {c})):
                continue
            # total, seguro int: solo se le asignan constantes enteras o se le suman enteros (con un float, n * E
            # no redondearía igual que sumar E n veces).
            asignaciones = [z for z in ast.walk(fn) if isinstance(z, (ast.Assign, ast.AugAssign, ast.AnnAssign))
                            and any(isinstance(o, ast.Name) and o.id == total
                                    for o in (z.targets if isinstance(z, ast.Assign) else [z.target]))]
            if total in {a.arg for a in fn.args.args + fn.args.kwonlyargs + fn.args.posonlyargs} or not all(
                    (isinstance(z, ast.Assign) and isinstance(z.value, ast.Constant) and type(z.value.value) is int)
                    or (isinstance(z, ast.AugAssign) and isinstance(z.op, ast.Add) and entero(z.value))
                    for z in asignaciones):
                continue
            n = f"_{bucle.iter.id}_n"
            if any(isinstance(z, ast.Name) and z.id == n for z in ast.walk(fn)):
                continue
            nuevo = ast.parse(f"{n} = {bucle.iter.id}.count({ast.unparse(x)})\nif {n}:\n    "
                              f"{total} += {n} * ({ast.unparse(E)})\n").body
            cuerpo[k:k + 1] = nuevo
            ast.fix_missing_locations(fn)
            return True
    return False


def indice_en_lista_creciente(fn: ast.FunctionDef) -> bool:
    """`e = INI; for k in range(len(K)): if K[k] == x: e = k [break]` busca en Python la posición de x en una lista
    de textos que solo crece con `K.append(...)` → `e = _K_pos.get(x, INI)`, con un diccionario {valor: posición}
    que se actualiza en cada `append` (la primera aparición con `break`, la última sin él). K local creada con `[]`
    y usada solo para leer, `len`, `append` y devolverla; lo que se añade y x, seguro textos (así `==` y el
    diccionario coinciden); x un nombre o constante (se evalúa una vez aunque K esté vacía)."""
    textos = _textos_seguros(fn)

    def es_texto(e):
        return ((isinstance(e, ast.Name) and e.id in textos) or (isinstance(e, ast.Constant) and isinstance(e.value, str)))

    inicios = [st for st in fn.body if isinstance(st, ast.Assign) and len(st.targets) == 1
               and isinstance(st.targets[0], ast.Name) and isinstance(st.value, ast.List) and not st.value.elts]
    padres = {id(h): p for p in ast.walk(fn) for h in ast.iter_child_nodes(p)}
    for ini in inicios:
        K = ini.targets[0].id
        if K in {a.arg for a in fn.args.args + fn.args.kwonlyargs + fn.args.posonlyargs}:
            continue
        anadidos, valido = [], True
        for n in ast.walk(fn):
            if not (isinstance(n, ast.Name) and n.id == K) or n is ini.targets[0]:
                continue
            p = padres.get(id(n))
            if isinstance(p, ast.Subscript) and p.value is n and isinstance(p.ctx, ast.Load):
                continue
            if isinstance(p, ast.Call) and isinstance(p.func, ast.Name) and p.func.id == "len" and p.args == [n]:
                continue
            if isinstance(p, ast.Return) or (isinstance(p, ast.For) and p.iter is n):
                continue
            if (isinstance(p, ast.Attribute) and p.attr == "append" and isinstance(padres.get(id(p)), ast.Call)
                    and isinstance(padres.get(id(padres[id(p)])), ast.Expr) and len(padres[id(p)].args) == 1
                    and es_texto(padres[id(p)].args[0])):
                anadidos.append(padres[id(padres[id(p)])])
                continue
            valido = False
            break
        if not valido or not anadidos:
            continue
        # Búsquedas.
        busquedas = []
        for cuerpo in _cuerpos(fn):
            for k in range(1, len(cuerpo)):
                pre, bucle = cuerpo[k - 1], cuerpo[k]
                r = bucle.iter if isinstance(bucle, ast.For) else None
                if not (isinstance(pre, ast.Assign) and len(pre.targets) == 1 and isinstance(pre.targets[0], ast.Name)
                        and _expresion_pura(pre.value) and isinstance(bucle, ast.For)
                        and isinstance(bucle.target, ast.Name) and not bucle.orelse and len(bucle.body) == 1
                        and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse
                        and isinstance(r, ast.Call) and isinstance(r.func, ast.Name) and r.func.id == "range"
                        and len(r.args) == 1 and not r.keywords and isinstance(r.args[0], ast.Call)
                        and isinstance(r.args[0].func, ast.Name) and r.args[0].func.id == "len"
                        and len(r.args[0].args) == 1 and isinstance(r.args[0].args[0], ast.Name)
                        and r.args[0].args[0].id == K):
                    continue
                e, j, si = pre.targets[0].id, bucle.target.id, bucle.body[0]
                resto = [x for x in si.body if not isinstance(x, ast.Break)]
                corta = len(si.body) == 2 and isinstance(si.body[-1], ast.Break)
                if not ((len(si.body) == 1 or corta) and len(resto) == 1 and isinstance(resto[0], ast.Assign)
                        and len(resto[0].targets) == 1 and isinstance(resto[0].targets[0], ast.Name)
                        and resto[0].targets[0].id == e and isinstance(resto[0].value, ast.Name)
                        and resto[0].value.id == j):
                    continue
                t = si.test
                if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)):
                    continue
                a, b = t.left, t.comparators[0]

                def es_kj(z):
                    return (isinstance(z, ast.Subscript) and isinstance(z.value, ast.Name) and z.value.id == K
                            and isinstance(z.slice, ast.Name) and z.slice.id == j)

                x = b if es_kj(a) else a if es_kj(b) else None
                if (x is None or not es_texto(x) or (isinstance(x, ast.Name) and x.id in (j, e))
                        or _usa(pre.value, e) or _fuera_de(fn, bucle, {j})):
                    continue
                busquedas.append((cuerpo, pre, bucle, e, x, corta))
        if not busquedas or len({b[5] for b in busquedas}) != 1:
            continue
        primera = busquedas[0][5]
        pos = f"_{K}_pos"
        if any(isinstance(n, ast.Name) and n.id == pos for n in ast.walk(fn)):
            continue
        for cuerpo, pre, bucle, e, x, _ in busquedas:
            k = next(n for n, z in enumerate(cuerpo) if z is pre)
            cuerpo[k:k + 2] = [ast.Assign([ast.Name(e, ast.Store())], ast.Call(ast.Attribute(
                ast.Name(pos, ast.Load()), "get", ast.Load()), [copy.deepcopy(x), pre.value], []))]
        actualiza = (f"{pos}.setdefault({K}[-1], len({K}) - 1)" if primera else f"{pos}[{K}[-1]] = len({K}) - 1")
        for st in anadidos:
            cuerpo = _cuerpo_que_contiene(fn, st)
            k = next(n for n, z in enumerate(cuerpo) if z is st)
            cuerpo.insert(k + 1, ast.parse(actualiza).body[0])
        k = next(n for n, z in enumerate(fn.body) if z is ini)
        fn.body.insert(k + 1, ast.parse(f"{pos} = {{}}").body[0])
        ast.fix_missing_locations(fn)
        return True
    return False


def conteo_en_sufijo(fn: ast.FunctionDef) -> bool:
    """Dentro de `for i in range(len(L))`: `c = 0; for j in range(i + 1, len(L)): if L[j] < L[i]: c += 1` cuenta en
    Python, para cada i, los del sufijo menores que L[i]: O(n²). Recorriendo L de derecha a izquierda con una lista
    ordenada (`bisect`), cada cuenta cuesta un `bisect` y un `insort`: las cuentas se precalculan una vez. También
    con <=, >, >= y con el prefijo (`range(i)`). Solo `list[int]`/`list[str]`: orden total, comparar es exacto."""
    listas = set(_elementos_de(fn, {"int", "str"}))
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        par = _bucle_de_indices(exterior)
        if not par or par[1] not in listas or _toca_nombres(exterior, {par[0], par[1]}):
            continue
        i, L = par
        for cuerpo in [c for n in ast.walk(exterior) for c in (getattr(n, "body", None), getattr(n, "orelse", None))
                       if isinstance(c, list) and c and isinstance(c[0], ast.stmt)]:
            for k in range(len(cuerpo)):
                ini, bucle = (cuerpo[k - 1] if k else None), cuerpo[k]
                r = bucle.iter if isinstance(bucle, ast.For) else None
                # Con `c = 0` justo antes, c es la cuenta de esta i; sin él, `c += 1` acumula entre vueltas (si c es
                # seguro un entero: solo se le asignan constantes enteras o se le suma 1).
                reinicia = (isinstance(ini, ast.Assign) and len(ini.targets) == 1
                            and isinstance(ini.targets[0], ast.Name) and isinstance(ini.value, ast.Constant)
                            and type(ini.value.value) is int and ini.value.value == 0)
                if not (isinstance(bucle, ast.For)
                        and isinstance(bucle.target, ast.Name) and not bucle.orelse and len(bucle.body) == 1
                        and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse
                        and len(bucle.body[0].body) == 1 and isinstance(r, ast.Call) and isinstance(r.func, ast.Name)
                        and r.func.id == "range" and not r.keywords):
                    continue
                j, si = bucle.target.id, bucle.body[0]
                suma = si.body[0]
                c = getattr(getattr(suma, "target", None), "id", None)
                if reinicia and ini.targets[0].id != c:
                    reinicia = False
                if not reinicia:
                    asig = [z for z in ast.walk(fn) if isinstance(z, (ast.Assign, ast.AugAssign, ast.AnnAssign))
                            and any(isinstance(t, ast.Name) and t.id == c
                                    for t in (z.targets if isinstance(z, ast.Assign) else [z.target]))]
                    if c is None or c in {a.arg for a in fn.args.args + fn.args.kwonlyargs + fn.args.posonlyargs} \
                            or not all((isinstance(z, ast.Assign) and isinstance(z.value, ast.Constant)
                                        and type(z.value.value) is int)
                                       or (isinstance(z, ast.AugAssign) and isinstance(z.op, ast.Add)
                                           and isinstance(z.value, ast.Constant) and type(z.value.value) is int)
                                       for z in asig):
                        continue
                if not (isinstance(suma, ast.AugAssign) and isinstance(suma.op, ast.Add)
                        and isinstance(suma.target, ast.Name) and suma.target.id == c
                        and isinstance(suma.value, ast.Constant) and type(suma.value.value) is int
                        and suma.value.value == 1):
                    continue
                # Sufijo: range(i + 1, len(L)); prefijo: range(i).
                if (len(r.args) == 2 and ast.dump(r.args[0]) == ast.dump(ast.parse(f"{i} + 1", mode="eval").body)
                        and _es_largo_de(fn, r.args[1], L)):
                    sufijo = True
                elif len(r.args) == 1 and isinstance(r.args[0], ast.Name) and r.args[0].id == i:
                    sufijo = False
                else:
                    continue
                t = si.test
                if not (isinstance(t, ast.Compare) and len(t.ops) == 1
                        and isinstance(t.ops[0], (ast.Lt, ast.LtE, ast.Gt, ast.GtE))):
                    continue

                def es(e, v):
                    return (isinstance(e, ast.Subscript) and isinstance(e.value, ast.Name) and e.value.id == L
                            and isinstance(e.slice, ast.Name) and e.slice.id == v)

                op = type(t.ops[0])
                if es(t.left, j) and es(t.comparators[0], i):
                    pass
                elif es(t.left, i) and es(t.comparators[0], j):  # L[i] > L[j]  ≡  L[j] < L[i]
                    op = {ast.Lt: ast.Gt, ast.LtE: ast.GtE, ast.Gt: ast.Lt, ast.GtE: ast.LtE}[op]
                else:
                    continue
                if c in (i, j, L) or _fuera_de(fn, bucle, {j}):
                    continue
                tabla, orden = f"_{L}_cuenta", f"_{L}_orden"
                padre = _cuerpo_que_contiene(fn, exterior)
                if padre is None or any(isinstance(n, ast.Name) and n.id in (tabla, orden, "_bisect", "_k")
                                        for n in ast.walk(fn)):
                    continue
                cuenta = {ast.Lt: f"_bisect.bisect_left({orden}, {L}[_k])",
                          ast.LtE: f"_bisect.bisect_right({orden}, {L}[_k])",
                          ast.Gt: f"len({orden}) - _bisect.bisect_right({orden}, {L}[_k])",
                          ast.GtE: f"len({orden}) - _bisect.bisect_left({orden}, {L}[_k])"}[op]
                recorrido = f"range(len({L}) - 1, -1, -1)" if sufijo else f"range(len({L}))"
                previo = ast.parse(
                    f"import bisect as _bisect\n{tabla} = [0] * len({L})\n{orden} = []\n"
                    f"for _k in {recorrido}:\n    {tabla}[_k] = {cuenta}\n    _bisect.insort({orden}, {L}[_k])\n").body
                valor = ast.Subscript(ast.Name(tabla, ast.Load()), ast.Name(i, ast.Load()), ast.Load())
                if reinicia:
                    cuerpo[k - 1:k + 1] = [ast.Assign([ast.Name(c, ast.Store())], valor)]
                else:
                    cuerpo[k:k + 1] = [ast.AugAssign(ast.Name(c, ast.Store()), ast.Add(), valor)]
                pos = next(n for n, x in enumerate(padre) if x is exterior)
                padre[pos:pos] = previo
                ast.fix_missing_locations(fn)
                return True
    return False


def _caracteres_seguros(fn: ast.FunctionDef, textos: Set[str]) -> Set[str]:
    """Variables que valen seguro UN carácter: las de bucles que solo recorren textos seguros o constantes de texto,
    sin otra asignación."""
    def recorre_texto(o):
        return ((isinstance(o.iter, ast.Name) and o.iter.id in textos)
                or (isinstance(o.iter, ast.Constant) and isinstance(o.iter.value, str)))

    bucles = [n for n in ast.walk(fn) if isinstance(n, (ast.For, ast.comprehension)) and isinstance(n.target, ast.Name)]
    asignados = {t.id for a in ast.walk(fn) if isinstance(a, (ast.Assign, ast.AugAssign, ast.AnnAssign))
                 for t in (a.targets if isinstance(a, ast.Assign) else [a.target]) if isinstance(t, ast.Name)}
    return {b.target.id for b in bucles if b.target.id not in asignados
            and all(recorre_texto(o) for o in bucles if o.target.id == b.target.id)}


def indice_en_texto(fn: ast.FunctionDef) -> bool:
    """`e = -1; for i in range(len(S)): if S[i] == x: e = i [break]` busca en Python la posición de x en el texto S
    → `e = S.find(x)` (primera, con `break`) o `S.rfind(x)` (última), en C. Solo si x es seguro UN carácter (si no,
    `find` buscaría subcadenas) y se evalúa sin efectos."""
    textos = _textos_seguros(fn)
    caracteres = _caracteres_seguros(fn, textos)

    def un_caracter(x):
        return ((isinstance(x, ast.Name) and x.id in caracteres)
                or (isinstance(x, ast.Constant) and isinstance(x.value, str) and len(x.value) == 1)
                or (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id in textos
                    and isinstance(x.slice, (ast.Name, ast.Constant)) and not isinstance(x.slice, ast.Slice)))

    for cuerpo in list(_cuerpos(fn)):
        for k in range(1, len(cuerpo)):
            ini, bucle = cuerpo[k - 1], cuerpo[k]
            par = _bucle_de_indices(bucle)
            if not (par and par[1] in textos and isinstance(ini, ast.Assign) and len(ini.targets) == 1
                    and isinstance(ini.targets[0], ast.Name) and isinstance(ini.value, ast.UnaryOp)
                    and isinstance(ini.value.op, ast.USub) and isinstance(ini.value.operand, ast.Constant)
                    and ini.value.operand.value == 1 and type(ini.value.operand.value) is int
                    and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse):
                continue
            i, S = par
            e, si = ini.targets[0].id, bucle.body[0]
            resto = [x for x in si.body if not isinstance(x, ast.Break)]
            corta = len(si.body) == 2 and isinstance(si.body[-1], ast.Break)
            if not ((len(si.body) == 1 or corta) and len(resto) == 1 and isinstance(resto[0], ast.Assign)
                    and len(resto[0].targets) == 1 and isinstance(resto[0].targets[0], ast.Name)
                    and resto[0].targets[0].id == e and isinstance(resto[0].value, ast.Name)
                    and resto[0].value.id == i):
                continue
            t = si.test
            if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)):
                continue
            a, b = t.left, t.comparators[0]

            def es_si(z):
                return (isinstance(z, ast.Subscript) and isinstance(z.value, ast.Name) and z.value.id == S
                        and isinstance(z.slice, ast.Name) and z.slice.id == i)

            x = b if es_si(a) else a if es_si(b) else None
            if (x is None or not un_caracter(x) or _usa(x, i) or _usa(x, e) or not _expresion_pura(x)
                    or _fuera_de(fn, bucle, {i})):
                continue
            # x se evalúa una vez aunque S esté vacío: si es un índice (T[k]) podría lanzar donde el original no.
            if isinstance(x, ast.Subscript):
                continue
            cuerpo[k - 1:k + 1] = [ast.Assign([ast.Name(e, ast.Store())], ast.Call(ast.Attribute(
                ast.Name(S, ast.Load()), "find" if corta else "rfind", ast.Load()), [copy.deepcopy(x)], []))]
            ast.fix_missing_locations(fn)
            return True
    return False


def conjunto_espejo(fn: ast.FunctionDef) -> bool:
    """`x in K` sobre una colección que solo crece (`K = []` + `K.append(v)`, o `K = ''` + `K = K + c` con c de un
    carácter) recorre K entera en cada pregunta: O(n). Un conjunto espejo que se pone al día en cada cambio (y se
    vacía cuando K se vacía) responde igual en O(1). Lo que entra y lo que se pregunta, seguro textos o enteros
    (hashables y con `==` coherente con el hash); con un texto, caracteres sueltos (si no, `in` buscaría
    subcadenas). K solo se lee, se mide, se recorre o se devuelve."""
    textos = _textos_seguros(fn)
    caracteres = _caracteres_seguros(fn, textos)
    enteros = {a.arg for a in fn.args.args + fn.args.kwonlyargs
               if _anotacion_base(a.annotation) == "int" and _no_cambia(fn, a.arg)}
    listas = set(_elementos_de(fn, {"int", "str"}))
    parametros = {a.arg for a in fn.args.args + fn.args.kwonlyargs + fn.args.posonlyargs}

    def un_caracter(x):
        return ((isinstance(x, ast.Name) and x.id in caracteres)
                or (isinstance(x, ast.Constant) and isinstance(x.value, str) and len(x.value) == 1)
                or (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id in textos
                    and isinstance(x.slice, (ast.Name, ast.Constant))))

    def hashable_seguro(x):
        return ((isinstance(x, ast.Name) and (x.id in textos or x.id in enteros))
                or (isinstance(x, ast.Constant) and type(x.value) in (int, str))
                or (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name)
                    and (x.value.id in listas or x.value.id in textos)
                    and isinstance(x.slice, (ast.Name, ast.Constant))))

    padres = {id(h): p for p in ast.walk(fn) for h in ast.iter_child_nodes(p)}
    nombres = {t.id for n in ast.walk(fn) if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
    for K in sorted(nombres - parametros):
        espejo = f"_{K}_conj"
        if any(isinstance(n, ast.Name) and n.id == espejo for n in ast.walk(fn)):
            continue
        vacios, crecen, preguntas, tipo, valido = [], [], [], None, True
        for n in ast.walk(fn):
            if not (isinstance(n, ast.Name) and n.id == K):
                continue
            p = padres.get(id(n))
            if isinstance(p, ast.Assign) and p.targets == [n]:
                v = p.value
                if isinstance(v, ast.List) and not v.elts:
                    tipo_v = "lista"
                    vacios.append(p)
                elif isinstance(v, ast.Constant) and v.value == "":
                    tipo_v = "texto"
                    vacios.append(p)
                elif (isinstance(v, ast.BinOp) and isinstance(v.op, ast.Add) and isinstance(v.left, ast.Name)
                      and v.left.id == K and un_caracter(v.right)):
                    tipo_v = "texto"
                    crecen.append((p, v.right))
                else:
                    valido = False
                    break
                if tipo not in (None, tipo_v):
                    valido = False
                    break
                tipo = tipo_v
                continue
            if isinstance(p, ast.AugAssign) and p.target is n:
                if isinstance(p.op, ast.Add) and un_caracter(p.value) and tipo in (None, "texto"):
                    tipo = "texto"
                    crecen.append((p, p.value))
                    continue
                valido = False
                break
            if isinstance(p, ast.Name) or (isinstance(p, ast.Assign) and n in p.targets):
                valido = False
                break
            # El lado derecho de `x + K` dentro de su propia suma ya se trató arriba.
            if (isinstance(p, ast.BinOp) and p.left is n and isinstance(padres.get(id(p)), ast.Assign)
                    and padres[id(p)].value is p and any(c[0] is padres[id(p)] for c in crecen)):
                continue
            if isinstance(p, ast.Subscript) and p.value is n and isinstance(p.ctx, ast.Load):
                continue
            if isinstance(p, ast.Call) and isinstance(p.func, ast.Name) and p.func.id == "len" and p.args == [n]:
                continue
            if isinstance(p, ast.Return) or (isinstance(p, ast.For) and p.iter is n):
                continue
            if (isinstance(p, ast.Compare) and len(p.ops) == 1 and isinstance(p.ops[0], (ast.In, ast.NotIn))
                    and p.comparators[0] is n):
                preguntas.append(p)
                continue
            if (isinstance(p, ast.Attribute) and p.attr == "append" and tipo in (None, "lista")
                    and isinstance(padres.get(id(p)), ast.Call) and len(padres[id(p)].args) == 1
                    and isinstance(padres.get(id(padres[id(p)])), ast.Expr)
                    and hashable_seguro(padres[id(p)].args[0])):
                tipo = "lista"
                crecen.append((padres[id(padres[id(p)])], padres[id(p)].args[0]))
                continue
            valido = False
            break
        if not valido or not preguntas or not crecen or not vacios or tipo is None:
            continue
        if tipo == "texto" and not all(un_caracter(q.left) for q in preguntas):
            continue
        if not all(hashable_seguro(q.left) or un_caracter(q.left) for q in preguntas):
            continue
        # Las preguntas tienen que estar en un bucle (si no, no compensa).
        en_bucle = _en_bucle_o_comprension(fn)
        if not any(id(q) in en_bucle for q in preguntas):
            continue
        # Todo validado antes de tocar nada: cada cambio de K tiene que ser una sentencia de un cuerpo.
        cambios = [(st, f"{espejo} = set()") for st in vacios] + [(st, f"{espejo}.add({K}[-1])") for st, _ in crecen]
        cuerpos = [_cuerpo_que_contiene(fn, st) for st, _ in cambios]
        if any(c is None for c in cuerpos):
            continue
        for q in preguntas:
            q.comparators[0] = ast.Name(espejo, ast.Load())
        for (st, codigo), cuerpo in zip(cambios, cuerpos):
            k = next(n for n, z in enumerate(cuerpo) if z is st)
            # Lo añadido se lee de K (así no se evalúa dos veces).
            cuerpo.insert(k + 1, ast.parse(codigo).body[0])
        ast.fix_missing_locations(fn)
        return True
    return False


def insercion_ordenada(fn: ast.FunctionDef) -> bool:
    """`p = 0; while p < len(R) and R[p] <= x: p += 1; R.insert(p, x)` busca en Python, uno a uno, dónde insertar
    en una lista ordenada → `bisect.insort_right(R, x)` (con `<`, `insort_left`): búsqueda binaria en C. R local,
    creada con `[]` y cambiada solo por esa inserción (así siempre está ordenada); x seguro un entero (orden total)
    y p no se usa después."""
    listas_int = set(_elementos_de(fn, {"int"}))
    enteros = {a.arg for a in fn.args.args + fn.args.kwonlyargs
               if _anotacion_base(a.annotation) == "int" and _no_cambia(fn, a.arg)}
    asignados = {}
    for a in ast.walk(fn):
        if isinstance(a, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            for t in (a.targets if isinstance(a, ast.Assign) else [a.target]):
                if isinstance(t, ast.Name):
                    asignados.setdefault(t.id, []).append(a)
    # Variables de bucle que recorren listas de int (y nada más las asigna).
    for b in ast.walk(fn):
        if (isinstance(b, ast.For) and isinstance(b.target, ast.Name) and isinstance(b.iter, ast.Name)
                and b.iter.id in listas_int and b.target.id not in asignados
                and all(not (isinstance(o, ast.For) and isinstance(o.target, ast.Name) and o.target.id == b.target.id)
                        or (isinstance(o.iter, ast.Name) and o.iter.id in listas_int) for o in ast.walk(fn))):
            enteros.add(b.target.id)

    def entero(e, prof=0):
        if prof > 20:
            return False
        if isinstance(e, ast.Constant):
            return type(e.value) is int
        if isinstance(e, ast.Name):
            if e.id in enteros:
                return True
            defs = asignados.get(e.id, [])  # local asignada una vez a un entero
            return (len(defs) == 1 and isinstance(defs[0], ast.Assign) and entero(defs[0].value, prof + 1)
                    and not any(isinstance(o, (ast.For, ast.comprehension)) and isinstance(o.target, ast.Name)
                                and o.target.id == e.id for o in ast.walk(fn)))
        if isinstance(e, ast.BinOp) and isinstance(e.op, (ast.Add, ast.Sub, ast.Mult, ast.FloorDiv, ast.Mod)):
            return entero(e.left, prof + 1) and entero(e.right, prof + 1)
        if isinstance(e, ast.UnaryOp) and isinstance(e.op, (ast.USub, ast.UAdd)):
            return entero(e.operand, prof + 1)
        if isinstance(e, ast.Call) and isinstance(e.func, ast.Name) and len(e.args) == 1 and not e.keywords:
            return e.func.id in ("len", "ord") or (e.func.id == "abs" and entero(e.args[0], prof + 1))
        return isinstance(e, ast.Subscript) and isinstance(e.value, ast.Name) and e.value.id in listas_int

    for cuerpo in list(_cuerpos(fn)):
        for k in range(len(cuerpo) - 2):
            ini, bucle, ins = cuerpo[k], cuerpo[k + 1], cuerpo[k + 2]
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and type(ini.value.value) is int
                    and ini.value.value == 0 and isinstance(bucle, ast.While) and not bucle.orelse
                    and len(bucle.body) == 1 and isinstance(ins, ast.Expr) and isinstance(ins.value, ast.Call)
                    and isinstance(ins.value.func, ast.Attribute) and ins.value.func.attr == "insert"
                    and isinstance(ins.value.func.value, ast.Name) and len(ins.value.args) == 2
                    and not ins.value.keywords):
                continue
            p_, R, (pos, x) = ini.targets[0].id, ins.value.func.value.id, ins.value.args
            paso = bucle.body[0]
            if not (isinstance(pos, ast.Name) and pos.id == p_ and isinstance(paso, ast.AugAssign)
                    and isinstance(paso.op, ast.Add) and isinstance(paso.target, ast.Name) and paso.target.id == p_
                    and isinstance(paso.value, ast.Constant) and paso.value.value == 1):
                continue
            t = bucle.test
            if not (isinstance(t, ast.BoolOp) and isinstance(t.op, ast.And) and len(t.values) == 2):
                continue
            limite, comp = t.values
            if ast.dump(limite) != ast.dump(ast.parse(f"{p_} < len({R})", mode="eval").body):
                continue
            if not (isinstance(comp, ast.Compare) and len(comp.ops) == 1
                    and isinstance(comp.ops[0], (ast.LtE, ast.Lt))
                    and ast.dump(comp.left) == ast.dump(ast.parse(f"{R}[{p_}]", mode="eval").body)
                    and ast.dump(comp.comparators[0]) == ast.dump(x)):
                continue
            # x: un nombre entero (se evalúa una vez; el original lo evalúa en cada vuelta).
            # p solo se usa en estas tres sentencias.
            usos_p = sum(isinstance(n, ast.Name) and n.id == p_ for n in ast.walk(fn))
            if not (isinstance(x, ast.Name) and entero(x)) or usos_p != sum(
                    isinstance(n, ast.Name) and n.id == p_ for st in (ini, bucle, ins) for n in ast.walk(st)):
                continue
            # R: local creada con [] y cambiada solo por esta inserción.
            defs = asignados.get(R, [])
            usos_mutables = [n for n in ast.walk(fn) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
                             and n.value.id == R and n.attr not in ("count", "index")]
            if not (len(defs) == 1 and isinstance(defs[0], ast.Assign) and isinstance(defs[0].value, ast.List)
                    and not defs[0].value.elts and usos_mutables == [ins.value.func]
                    and not any(isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name) and n.value.id == R
                                and not isinstance(n.ctx, ast.Load) for n in ast.walk(fn))):
                continue
            # R no se pasa a ninguna función (salvo len) ni se copia a otro nombre.
            padres = {id(h): q for q in ast.walk(fn) for h in ast.iter_child_nodes(q)}
            if any(isinstance(n, ast.Name) and n.id == R and (
                    (isinstance(padres.get(id(n)), ast.Call) and n in padres[id(n)].args
                     and not (isinstance(padres[id(n)].func, ast.Name) and padres[id(n)].func.id == "len"))
                    or (isinstance(padres.get(id(n)), ast.Assign) and padres[id(n)].value is n))
                   for n in ast.walk(fn)):
                continue
            funcion = "insort_right" if isinstance(comp.ops[0], ast.LtE) else "insort_left"
            cuerpo[k:k + 3] = ast.parse(f"import bisect as _bisect\n_bisect.{funcion}({R}, {x.id})\n").body
            ast.fix_missing_locations(fn)
            return True
    return False


def eliminar_ordenacion_muerta(fn: ast.FunctionDef) -> bool:
    """Omite la ordenación final de una lista local que no escapa ni se devuelve.

    Solo intercambios de pares bien acotados. La rama rápida exige elementos int exactos para no saltarse
    comparaciones de objetos de usuario; el resto se ejecuta como antes.
    """
    if (len(fn.body) < 3 or not isinstance(fn.body[-1], ast.Return)
            or not isinstance(fn.body[-1].value, ast.Constant) or not isinstance(fn.body[-2], ast.For)
            or any(isinstance(n, (ast.Global, ast.Nonlocal, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef,
                                  ast.Lambda, ast.GeneratorExp)) and n is not fn for n in ast.walk(fn))):
        return False
    bucle = fn.body[-2]
    ocupados = {a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs}
    ocupados.update(a.arg for a in (fn.args.vararg, fn.args.kwarg) if a is not None)
    ocupados.update(n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store))
    if ocupados & {"all", "type", "int", "range", "len"}:
        return False
    if not isinstance(bucle.target, ast.Name) or len(bucle.body) != 1 or not isinstance(bucle.body[0], ast.For):
        return False
    interior = bucle.body[0]
    if not isinstance(interior.target, ast.Name) or len(interior.body) != 1 or not isinstance(interior.body[0], ast.If):
        return False
    i, j = bucle.target.id, interior.target.id
    si = interior.body[0]
    for lista in _listas_locales(fn):
        inicializaciones = [n for n in fn.body[:-2] if isinstance(n, ast.Assign) and len(n.targets) == 1
                             and isinstance(n.targets[0], ast.Name) and n.targets[0].id == lista
                             and isinstance(n.value, ast.List) and not n.value.elts]
        if len(inicializaciones) != 1:
            continue
        padres = {id(h): p for st in fn.body[:-2] for p in ast.walk(st) for h in ast.iter_child_nodes(p)}
        usos = [n for st in fn.body[:-2] for n in ast.walk(st) if isinstance(n, ast.Name) and n.id == lista]
        # Únicamente construcción local, append y pertenencia antes de ordenar; nunca se presta la lista.
        if any(not (padres[id(n)] is inicializaciones[0] or
                    isinstance(padres[id(n)], ast.Compare) and n in padres[id(n)].comparators and
                    all(isinstance(op, (ast.In, ast.NotIn)) for op in padres[id(n)].ops) or
                    isinstance(padres[id(n)], ast.Attribute) and padres[id(n)].attr == "append" and
                    isinstance(padres.get(id(padres[id(n)])), ast.Call) and
                    padres[id(padres[id(n)])].func is padres[id(n)]) for n in usos):
            continue
        if len({i, j, lista}) != 3:
            continue
        for izq, der in ((i, j), (j, i)):
            for op in ("<", ">", "<=", ">="):
                base = f"for {i} in range(len({lista})):\n    for {j} in range({i} + 1, len({lista})):\n        if {lista}[{izq}] {op} {lista}[{der}]:\n"
                intercambios = [f"            {lista}[{i}], {lista}[{j}] = {lista}[{j}], {lista}[{i}]\n"]
                if len(si.body) == 3 and isinstance(si.body[0], ast.Assign) and isinstance(si.body[0].targets[0], ast.Name):
                    t = si.body[0].targets[0].id
                    if t not in {i, j, lista}:
                        intercambios.extend(f"            {t} = {lista}[{a}]\n            {lista}[{a}] = {lista}[{b}]\n            {lista}[{b}] = {t}\n"
                                             for a, b in ((i, j), (j, i)))
                if any(ast.dump(ast.parse(base + intercambio).body[0]) == ast.dump(bucle) for intercambio in intercambios):
                    variable = "_mm_elemento"
                    while variable in ocupados:
                        variable = "_" + variable
                    guarda = ast.parse(f"not all(type({variable}) is int for {variable} in {lista})", mode="eval").body
                    fn.body[-2] = ast.If(guarda, [bucle], [])
                    ast.fix_missing_locations(fn)
                    return True
    return False


REGLAS: Dict[str, Callable[[ast.FunctionDef], bool]] = {
    "unicos_con_fromkeys": unicos_con_fromkeys,  # antes que set_espejo, que la taparía al combinar
    "kadane": kadane,
    "extremo_por_dominancia": extremo_por_dominancia,
    "bandera_de_dominancia": bandera_de_dominancia,
    "ultima_posicion_con_dict": ultima_posicion_con_dict,
    "comparar_tramo": comparar_tramo,
    "texto_por_tramos": texto_por_tramos,
    "copiar_texto_a_mano": copiar_texto_a_mano,
    "palindromo_a_mano": palindromo_a_mano,
    "seleccion_a_sort": seleccion_a_sort,
    "racha_desde_cada_inicio": racha_desde_cada_inicio,
    "siguiente_con_pila": siguiente_con_pila,
    "producto_maximo_ordenando": producto_maximo_ordenando,
    "lis_con_bisect": lis_con_bisect,
    "subcadena_a_in": subcadena_a_in,
    "conteo_de_subcadena": conteo_de_subcadena,
    "racha_sin_repetidos": racha_sin_repetidos,
    "separador_a_mano": separador_a_mano,
    "distancia_minima_con_bisect": distancia_minima_con_bisect,
    "dominancia_en_tramo": dominancia_en_tramo,
    "inversiones": inversiones,
    "tramo_con_suma": tramo_con_suma,
    "pertenencia_en_prefijo": pertenencia_en_prefijo,
    "pares_con_diccionario": pares_con_diccionario,  # antes que calculo_invariante, que la taparía al combinar
    "bandera_de_busqueda": bandera_de_busqueda,
    "conteo_interior": conteo_interior,
    "set_espejo": set_espejo,
    "append_en_vez_de_mas": append_en_vez_de_mas,
    "texto_en_lista": texto_en_lista,
    "indice_negativo": indice_negativo,
    "counter_para_count": counter_para_count,
    "pertenencia_invariante": pertenencia_invariante,
    "quitar_todas": quitar_todas,
    "ultimo_que_cumple": ultimo_que_cumple,
    "calculo_invariante": calculo_invariante,
    "prefijo_corriente": prefijo_corriente,
    "rebanadas_a_indices": rebanadas_a_indices,
    "burbuja_a_sort": burbuja_a_sort,
    "separar_a_mano": separar_a_mano,
    "conteo_a_count": conteo_a_count,
    "largo_a_mano": largo_a_mano,
    "suma_de_prefijo_en_bucle": suma_de_prefijo_en_bucle,
    "pliegue_de_prefijo": pliegue_de_prefijo,
    "racha_que_acaba_en_i": racha_que_acaba_en_i,
    "suma_de_los_demas": suma_de_los_demas,
    "conteo_por_clave": conteo_por_clave,
    "contar_con_predicado": contar_con_predicado,
    "unicos_de_texto": unicos_de_texto,
    "busqueda_lineal": busqueda_lineal,
    "conteo_con_count_en_dict": conteo_con_count_en_dict,
    "extremo_de_prefijo_en_bucle": extremo_de_prefijo_en_bucle,
    "invertir_a_mano": invertir_a_mano,
    "suma_de_rebanadas": suma_de_rebanadas,
    "suma_a_mano": suma_a_mano,
    "suma_de_tramo_por_indices": suma_de_tramo_por_indices,
    "extremo_de_sufijo": extremo_de_sufijo,
    "busqueda_en_tramo": busqueda_en_tramo,
    "suma_de_tramo_creciente": suma_de_tramo_creciente,
    "conteo_ponderado": conteo_ponderado,
    "indice_en_lista_creciente": indice_en_lista_creciente,
    "conteo_en_sufijo": conteo_en_sufijo,
    "indice_en_texto": indice_en_texto,
    "conjunto_espejo": conjunto_espejo,
    "insercion_ordenada": insercion_ordenada,
    "conteo_en_rebanada_con_tabla": conteo_en_rebanada_con_tabla,
    "extremo_de_rebanada_con_tabla": extremo_de_rebanada_con_tabla,
    "suma_de_rebanada_con_tabla": suma_de_rebanada_con_tabla,  # tras las de sumas sin tabla, que son más baratas
    "devolver_condicion": devolver_condicion,
    "incrustar_lambda_por_defecto": incrustar_lambda_por_defecto,
    "eliminar_ordenacion_muerta": eliminar_ordenacion_muerta,
    "bucle_a_comprension": bucle_a_comprension,  # la última: las demás reconocen mejor los bucles
}


# ------------------------------------------------------------------ normalización previa
# Formas humanas equivalentes que las reglas no reconocen (`n = n + 1`, `for i in range(len(L))` con `L[i]`). Se
# aplican antes de las reglas porque estas solo se combinan si cada una vale sola sobre el original.

_SECUENCIAS = {"list", "List", "str", "tuple", "Tuple", "Sequence", "MutableSequence"}


def _incrementos_aumentados(fn: ast.FunctionDef) -> bool:
    """`x = x + k` → `x += k` con k entero, si x es un entero local (`x = 0` en la función): sin efecto alguno."""
    enteros = {n.targets[0].id for n in ast.walk(fn) if isinstance(n, ast.Assign) and len(n.targets) == 1
               and isinstance(n.targets[0], ast.Name) and isinstance(n.value, ast.Constant)
               and type(n.value.value) is int}
    params = {a.arg for a in fn.args.args + fn.args.kwonlyargs + fn.args.posonlyargs}
    cambiado = False
    for n in ast.walk(fn):
        for campo in ("body", "orelse", "finalbody"):
            cuerpo = getattr(n, campo, None)
            if not isinstance(cuerpo, list):
                continue
            for k, st in enumerate(cuerpo):
                if (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                        and st.targets[0].id in enteros - params and isinstance(st.value, ast.BinOp)
                        and isinstance(st.value.op, (ast.Add, ast.Sub)) and isinstance(st.value.left, ast.Name)
                        and st.value.left.id == st.targets[0].id and isinstance(st.value.right, ast.Constant)
                        and type(st.value.right.value) is int):
                    cuerpo[k] = ast.copy_location(ast.AugAssign(ast.Name(st.targets[0].id, ast.Store()),
                                                                st.value.op, st.value.right), st)
                    cambiado = True
    return cambiado


def _nombres_escritos(objetivo: ast.AST) -> Set[str]:
    """Nombres que cambia una asignación a `objetivo`: el propio nombre, o el objeto base de `a[...]`/`a.x` (no los
    nombres que solo se leen en el índice)."""
    if isinstance(objetivo, ast.Name):
        return {objetivo.id}
    if isinstance(objetivo, (ast.Subscript, ast.Attribute)):
        return _nombres_escritos(objetivo.value)
    if isinstance(objetivo, (ast.Tuple, ast.List)):
        return {x for e in objetivo.elts for x in _nombres_escritos(e)}
    if isinstance(objetivo, ast.Starred):
        return _nombres_escritos(objetivo.value)
    return set()


# Métodos que solo leen (listas y textos): llamarlos no cambia la secuencia.
_METODOS_DE_LECTURA = {"count", "index", "copy", "find", "rfind", "startswith", "endswith", "isdigit", "isalpha",
                       "isalnum", "isspace", "isupper", "islower", "split", "lower", "upper", "strip", "lstrip",
                       "rstrip", "casefold", "replace", "join"}


def _indices_a_elementos(fn: ast.FunctionDef) -> bool:
    """`for i in range(len(L))` donde i solo aparece como `L[i]` (y no después) → `for _L_i in L`, si L es una lista o
    cadena (anotada o creada en la función) que el bucle no modifica."""
    secuencias = {a.arg for a in fn.args.args + fn.args.kwonlyargs + fn.args.posonlyargs
                  if _anotacion_base(a.annotation) in _SECUENCIAS} | _listas_locales(fn) | _textos_seguros(fn)
    cambiado = False
    for bucle in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        par, al_reves = _bucle_de_indices(bucle), False
        if not par:
            par, al_reves = _bucle_de_indices_al_reves(bucle), True
        if not par or par[1] not in secuencias:
            continue
        i, lista = par
        existentes = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)} | {a.arg for a in ast.walk(fn)
                                                                                if isinstance(a, ast.arg)}
        nuevo, k = f"_{lista}_{i}", 2
        while nuevo in existentes:
            nuevo, k = f"_{lista}_{i}{k}", k + 1
        usos_i = [n for n in ast.walk(bucle) if isinstance(n, ast.Name) and n.id == i and n is not bucle.target]
        llamadas = {id(n.func) for n in ast.walk(bucle) if isinstance(n, ast.Call)}
        lecturas = [n for n in ast.walk(bucle) if isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Load)
                    and isinstance(n.value, ast.Name) and n.value.id == lista and isinstance(n.slice, ast.Name)
                    and n.slice.id == i]
        # i no se usa fuera (salvo en otros bucles que la redefinen o tras redefinirla en el cuerpo principal).
        sueltos = _fuera_de(fn, bucle, {i})
        modifica = any(
            (isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Delete, ast.For, ast.NamedExpr))
             and any(t in (lista, i)
                     for objetivo in (n.targets if isinstance(n, (ast.Assign, ast.Delete)) else [n.target])
                     for t in _nombres_escritos(objetivo)))
            or (isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == lista
                and not (n.attr in _METODOS_DE_LECTURA and id(n) in llamadas))
            for n in ast.walk(bucle) if n is not bucle)
        if not lecturas or len(usos_i) != len(lecturas) or sueltos or modifica:
            continue

        class Cambiar(ast.NodeTransformer):
            def visit_Subscript(self, nodo):
                if any(nodo is x for x in lecturas):
                    return ast.copy_location(ast.Name(nuevo, ast.Load()), nodo)
                return self.generic_visit(nodo)

        bucle.body = [Cambiar().visit(x) for x in bucle.body]
        bucle.target = ast.Name(nuevo, ast.Store())
        bucle.iter = (ast.Call(ast.Name("reversed", ast.Load()), [ast.Name(lista, ast.Load())], []) if al_reves
                      else ast.Name(lista, ast.Load()))
        cambiado = True
    return cambiado


def _bucle_de_indices_al_reves(bucle: ast.For) -> Optional[Tuple[str, str]]:
    """(i, L) si el bucle es `for i in range(len(L) - 1, -1, -1)`."""
    r = bucle.iter

    def menos_uno(x):
        return ((isinstance(x, ast.UnaryOp) and isinstance(x.op, ast.USub) and isinstance(x.operand, ast.Constant)
                 and x.operand.value == 1 and type(x.operand.value) is int)
                or (isinstance(x, ast.Constant) and x.value == -1 and type(x.value) is int))

    if not (isinstance(bucle.target, ast.Name) and isinstance(r, ast.Call) and isinstance(r.func, ast.Name)
            and r.func.id == "range" and len(r.args) == 3 and not r.keywords and menos_uno(r.args[1])
            and menos_uno(r.args[2])):
        return None
    a = r.args[0]
    if not (isinstance(a, ast.BinOp) and isinstance(a.op, ast.Sub) and isinstance(a.right, ast.Constant)
            and a.right.value == 1 and type(a.right.value) is int and isinstance(a.left, ast.Call)
            and isinstance(a.left.func, ast.Name) and a.left.func.id == "len" and len(a.left.args) == 1
            and isinstance(a.left.args[0], ast.Name)):
        return None
    return bucle.target.id, a.left.args[0].id


def _rebanada_inicial(nodo: ast.AST) -> bool:
    """`S[:K]` con S un nombre y K sin llamadas (no hay efectos que perder al no evaluarlo)."""
    return (isinstance(nodo, ast.Subscript) and isinstance(nodo.value, ast.Name) and isinstance(nodo.slice, ast.Slice)
            and nodo.slice.lower is None and nodo.slice.step is None and nodo.slice.upper is not None
            and not any(isinstance(n, (ast.Call, ast.NamedExpr, ast.Await, ast.Yield)) for n in ast.walk(nodo.slice.upper)))


def _rebanadas_de_prefijo(fn: ast.FunctionDef) -> bool:
    """`for j in range(len(S[:K])): ... S[:K][j]` → `S[j]` (0 <= j < len(S[:K]) <= len(S): mismo elemento), y
    `len(S[:i + 1])` → `i + 1` dentro de `for i in range(len(S))`. Exacto si S, K e i no cambian en el bucle."""
    cambiado = False
    # Dos pasadas: primero los elementos (necesitan ver `range(len(S[:K]))` antes de que la segunda lo simplifique).
    for pasada in (1, 2):
        for bucle in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
            r = bucle.iter
            if not (isinstance(bucle.target, ast.Name) and isinstance(r, ast.Call) and isinstance(r.func, ast.Name)
                    and r.func.id == "range" and len(r.args) == 1 and not r.keywords
                    and isinstance(r.args[0], ast.Call) and isinstance(r.args[0].func, ast.Name)
                    and r.args[0].func.id == "len" and len(r.args[0].args) == 1):
                continue
            j, x = bucle.target.id, r.args[0].args[0]
            if pasada == 1 and _rebanada_inicial(x):
                nombres = {x.value.id, j} | {n.id for n in ast.walk(x.slice.upper) if isinstance(n, ast.Name)}
                if _toca_nombres(bucle, nombres):
                    continue
                huella = ast.dump(x)
                for n in ast.walk(bucle):
                    if (isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Name) and n.slice.id == j
                            and ast.dump(n.value) == huella and isinstance(n.ctx, ast.Load)):
                        n.value = ast.Name(x.value.id, ast.Load())
                        cambiado = True
            elif pasada == 2 and isinstance(x, ast.Name):
                # Dentro de `for i in range(len(S))`, i + 1 <= len(S): len(S[:i + 1]) es i + 1.
                if _toca_nombres(bucle, {x.id, j}):
                    continue
                for n in ast.walk(bucle):
                    for campo, valor in ast.iter_fields(n):
                        hijos = valor if isinstance(valor, list) else [valor]
                        for k, h in enumerate(hijos):
                            if (isinstance(h, ast.Call) and isinstance(h.func, ast.Name) and h.func.id == "len"
                                    and len(h.args) == 1 and _rebanada_inicial(h.args[0]) and h.args[0].value.id == x.id
                                    and _es_i_mas_1(h.args[0].slice.upper, j)):
                                nuevo = copy.deepcopy(h.args[0].slice.upper)
                                if isinstance(valor, list):
                                    valor[k] = nuevo
                                else:
                                    setattr(n, campo, nuevo)
                                cambiado = True
    return cambiado


def _toca_nombres(bucle: ast.AST, nombres: Set[str]) -> bool:
    """¿Se reasigna o modifica alguno de `nombres` dentro de `bucle` (sin contar su propia variable)?"""
    for n in ast.walk(bucle):
        if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Delete)):
            objetivos = n.targets if isinstance(n, (ast.Assign, ast.Delete)) else [n.target]
            if any(isinstance(t, ast.Name) and t.id in nombres for o in objetivos for t in ast.walk(o)):
                return True
        if isinstance(n, (ast.For, ast.comprehension)) and n is not bucle and any(
                isinstance(t, ast.Name) and t.id in nombres for t in ast.walk(n.target)):
            return True
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
                and n.func.value.id in nombres):
            return True
    return False


def _rango_desde_cero(fn: ast.FunctionDef) -> bool:
    """`range(0, X)` → `range(X)` (idénticos): las reglas buscan la forma corta."""
    cambiado = False
    for n in ast.walk(fn):
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "range" and len(n.args) == 2
                and not n.keywords and isinstance(n.args[0], ast.Constant) and type(n.args[0].value) is int
                and n.args[0].value == 0):
            n.args = n.args[1:]
            cambiado = True
    return cambiado


def _listas_de_iguales_seguros(fn: ast.FunctionDef) -> Set[str]:
    """Listas cuyos elementos son seguro int o str (== reflexivo, así que `x in L` es lo mismo que comparar con ==)."""
    return set(_elementos_de(fn, {"int", "str"})) | set(_listas_locales_tipadas(fn, {"int", "str"}))


def _dicts_de_claves_enteras(fn: ast.FunctionDef) -> Set[str]:
    """Diccionarios locales (`D = {}` una sola vez) cuyas claves son seguro int: solo se escriben con `D[k] = v`,
    k entera y pura (len, ord, constantes, aritmética), y fuera de eso solo se leen."""
    params = {a.arg for a in fn.args.args + fn.args.kwonlyargs + fn.args.posonlyargs}
    salida = set()
    for st in ast.walk(fn):
        if not (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                and isinstance(st.value, ast.Dict) and not st.value.keys):
            continue
        D = st.targets[0].id
        if D in params:
            continue
        nombres = [n for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == D]
        ok = True
        for n in ast.walk(fn):
            if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Delete)):
                for o in (n.targets if isinstance(n, (ast.Assign, ast.Delete)) else [n.target]):
                    for t in ast.walk(o):
                        if isinstance(t, ast.Name) and t.id == D and isinstance(t.ctx, (ast.Store, ast.Del)) \
                                and n is not st:
                            ok = False
                        if isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name) and t.value.id == D \
                                and not (isinstance(n, (ast.Assign, ast.AugAssign)) and _entera_pura(t.slice, "")):
                            ok = False
            if isinstance(n, (ast.For, ast.comprehension, ast.NamedExpr)) and any(
                    isinstance(t, ast.Name) and t.id == D for t in ast.walk(n.target)):
                ok = False
            if (isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == D
                    and n.attr not in ("get", "keys", "values", "items")):
                ok = False
            if isinstance(n, ast.Call) and any(isinstance(a, ast.Name) and a.id == D for a in n.args) \
                    and not (isinstance(n.func, ast.Name) and n.func.id in ("len", "sorted", "list", "sum", "max",
                                                                             "min", "dict", "set", "tuple")):
                ok = False  # pasarlo a otra función podría modificarlo
        if ok and nombres:
            salida.add(D)
    return salida


def _bandera_a_in(fn: ast.FunctionDef) -> bool:
    """`f = False; for y in L: if y == x: f = True [; break]` → `f = x in L` (y `f = True ... f = False` → `not in`).
    Solo con L lista de int/str y x una expresión pura que no usa y: `in` compara por identidad o ==, y en esos tipos
    == es reflexivo. (Con L texto no: `in` buscaría subcadenas.)"""
    listas = _listas_de_iguales_seguros(fn)
    textos = _textos_seguros(fn)
    dicts = _dicts_de_claves_enteras(fn)
    # Caracteres seguros: variables que recorren un texto seguro (un carácter cada vez).
    caracteres = {n.target.id for n in ast.walk(fn) if isinstance(n, ast.For) and isinstance(n.target, ast.Name)
                  and isinstance(n.iter, ast.Name) and n.iter.id in textos and n.target.id in textos}

    def un_caracter(x):
        return ((isinstance(x, ast.Name) and x.id in caracteres)
                or (isinstance(x, ast.Subscript) and isinstance(x.value, ast.Name) and x.value.id in textos
                    and isinstance(x.slice, (ast.Name, ast.Constant)) and not isinstance(x.slice, ast.Slice)))
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        for k in range(len(cuerpo) - 1):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Constant) and isinstance(ini.value.value, bool)
                    and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name)
                    and isinstance(bucle.iter, ast.Name)
                    and (bucle.iter.id in listas or bucle.iter.id in textos or bucle.iter.id in dicts)
                    and not bucle.orelse
                    and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If) and not bucle.body[0].orelse):
                continue
            f, y, si = ini.targets[0].id, bucle.target.id, bucle.body[0]
            resto = [st for st in si.body if not isinstance(st, ast.Break)]
            if not (len(resto) == 1 and (len(si.body) == 1 or isinstance(si.body[-1], ast.Break))
                    and isinstance(resto[0], ast.Assign) and len(resto[0].targets) == 1
                    and isinstance(resto[0].targets[0], ast.Name) and resto[0].targets[0].id == f
                    and isinstance(resto[0].value, ast.Constant) and resto[0].value.value is (not ini.value.value)):
                continue
            t = si.test
            if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)):
                continue
            a, b = t.left, t.comparators[0]
            x = b if isinstance(a, ast.Name) and a.id == y else a if isinstance(b, ast.Name) and b.id == y else None
            if x is None or _usa(x, y) or _usa(x, f) or not _expresion_pura(x) or _fuera_de(fn, bucle, {y}):
                continue
            # En un texto, `in` busca subcadenas: solo vale si x es seguro un carácter. En un dict (recorre sus
            # claves, todas int), `in` usa el hash: x también debe ser un int (con una lista, TypeError).
            if bucle.iter.id in dicts:
                if not _entera_pura(x, y):
                    continue
            elif bucle.iter.id not in listas and not un_caracter(x):
                continue
            cuerpo[k:k + 2] = [ast.Assign([ast.Name(f, ast.Store())], ast.Compare(
                x, [ast.In() if ini.value.value is False else ast.NotIn()], [ast.Name(bucle.iter.id, ast.Load())]))]
            cambiado = True
            break
    return cambiado


def _bandera_en_prefijo(fn: ast.FunctionDef) -> bool:
    """Dentro de `for i in range(len(L))`: `f = False; for j in range(i): if L[j] == X: f = True [break]` →
    `f = X in L[:i]` (0 <= i <= len(L), así la rebanada es exactamente lo recorrido). L lista de int/str, o texto
    seguro con X de un carácter (en un texto `in` busca subcadenas)."""
    listas = _listas_de_iguales_seguros(fn)
    textos = _textos_seguros(fn)
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        par = _bucle_de_indices(exterior)
        if not par or (par[1] not in listas and par[1] not in textos) or _toca_nombres(exterior, {par[0], par[1]}):
            continue
        i, L = par
        for cuerpo in [c for n in ast.walk(exterior) for c in (getattr(n, "body", None), getattr(n, "orelse", None))
                       if isinstance(c, list) and c and isinstance(c[0], ast.stmt) and c is not exterior.orelse]:
            for k in range(len(cuerpo) - 1):
                ini, bucle = cuerpo[k], cuerpo[k + 1]
                r = bucle.iter if isinstance(bucle, ast.For) else None
                if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                        and isinstance(ini.value, ast.Constant) and isinstance(ini.value.value, bool)
                        and isinstance(bucle, ast.For) and isinstance(bucle.target, ast.Name) and not bucle.orelse
                        and isinstance(r, ast.Call) and isinstance(r.func, ast.Name) and r.func.id == "range"
                        and len(r.args) == 1 and not r.keywords and isinstance(r.args[0], ast.Name)
                        and r.args[0].id == i and len(bucle.body) == 1 and isinstance(bucle.body[0], ast.If)
                        and not bucle.body[0].orelse):
                    continue
                f, j, si = ini.targets[0].id, bucle.target.id, bucle.body[0]
                resto = [st for st in si.body if not isinstance(st, ast.Break)]
                if not (len(resto) == 1 and (len(si.body) == 1 or isinstance(si.body[-1], ast.Break))
                        and isinstance(resto[0], ast.Assign) and len(resto[0].targets) == 1
                        and isinstance(resto[0].targets[0], ast.Name) and resto[0].targets[0].id == f
                        and isinstance(resto[0].value, ast.Constant)
                        and resto[0].value.value is (not ini.value.value)):
                    continue
                t = si.test
                if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)):
                    continue

                def elem(e):
                    return (isinstance(e, ast.Subscript) and isinstance(e.value, ast.Name) and e.value.id == L
                            and isinstance(e.slice, ast.Name) and e.slice.id == j)

                a, b = t.left, t.comparators[0]
                X = b if elem(a) else a if elem(b) else None
                if X is None or _usa(X, j) or _usa(X, f) or not _expresion_pura(X) or _fuera_de(fn, bucle, {j}):
                    continue
                if L not in listas and not (isinstance(X, ast.Subscript) and isinstance(X.value, ast.Name)
                                            and X.value.id in textos and isinstance(X.slice, ast.Name)):
                    continue
                cuerpo[k:k + 2] = [ast.Assign([ast.Name(f, ast.Store())], ast.Compare(
                    X, [ast.In() if ini.value.value is False else ast.NotIn()], [ast.Subscript(
                        ast.Name(L, ast.Load()), ast.Slice(None, ast.Name(i, ast.Load()), None), ast.Load())]))]
                return True
    return False


def _bandera_en_if(fn: ast.FunctionDef) -> bool:
    """`f = <comparación>` seguido de `if f:`/`if not f:` y f no se usa en ningún otro sitio → la comparación va en el
    `if` (`not (x in L)` → `x not in L`): así la ven las reglas que buscan `if x not in r: r.append(x)`."""
    cambiado = False
    for cuerpo in list(_cuerpos(fn)):
        for k in range(len(cuerpo) - 1):
            ini, si = cuerpo[k], cuerpo[k + 1]
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(ini.value, ast.Compare) and len(ini.value.ops) == 1
                    and isinstance(ini.value.ops[0], (ast.In, ast.NotIn)) and isinstance(si, ast.If)):
                continue
            f = ini.targets[0].id
            usos = [n for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == f]
            if len(usos) != 2:
                continue
            comp = ini.value
            if isinstance(si.test, ast.Name) and si.test.id == f:
                si.test = comp
            elif (isinstance(si.test, ast.UnaryOp) and isinstance(si.test.op, ast.Not)
                  and isinstance(si.test.operand, ast.Name) and si.test.operand.id == f):
                si.test = ast.Compare(comp.left, [ast.NotIn() if isinstance(comp.ops[0], ast.In) else ast.In()],
                                      comp.comparators)
            else:
                continue
            del cuerpo[k]
            cambiado = True
            break
    return cambiado


def _seguro_entero(fn: ast.FunctionDef, x: ast.AST) -> bool:
    """¿`x` es seguro un int sin efectos? Constantes enteras, len(...) de un nombre, parámetros anotados `int` sin
    reasignar, y + - * entre ellos."""
    if isinstance(x, ast.Constant):
        return type(x.value) is int
    if isinstance(x, ast.Name):
        return any(a.arg == x.id and _anotacion_base(a.annotation) == "int" for a in fn.args.args + fn.args.kwonlyargs) \
            and _no_cambia(fn, x.id)
    if isinstance(x, ast.Call):
        return (isinstance(x.func, ast.Name) and x.func.id == "len" and len(x.args) == 1 and not x.keywords
                and isinstance(x.args[0], ast.Name))
    if isinstance(x, ast.BinOp) and isinstance(x.op, (ast.Add, ast.Sub, ast.Mult)):
        return _seguro_entero(fn, x.left) and _seguro_entero(fn, x.right)
    if isinstance(x, ast.UnaryOp) and isinstance(x.op, ast.USub):
        return _seguro_entero(fn, x.operand)
    return False


def _paso_de(st: ast.stmt, i: str) -> Optional[int]:
    """+1 / -1 si `st` es `i += 1`, `i = i + 1`, `i -= 1` o `i = i - 1`; si no, None."""
    if (isinstance(st, ast.AugAssign) and isinstance(st.target, ast.Name) and st.target.id == i
            and isinstance(st.op, (ast.Add, ast.Sub)) and isinstance(st.value, ast.Constant)
            and type(st.value.value) is int and st.value.value == 1):
        return 1 if isinstance(st.op, ast.Add) else -1
    if (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
            and st.targets[0].id == i and isinstance(st.value, ast.BinOp) and isinstance(st.value.op, (ast.Add, ast.Sub))
            and isinstance(st.value.left, ast.Name) and st.value.left.id == i and isinstance(st.value.right, ast.Constant)
            and type(st.value.right.value) is int and st.value.right.value == 1):
        return 1 if isinstance(st.value.op, ast.Add) else -1
    return None


def _while_a_for(fn: ast.FunctionDef) -> bool:
    """`i = A; while i < B: ...; i += 1` → `for i in range(A, B): ...` (y `<=`, y hacia atrás con `>=`/`>` e
    `i -= 1`). Solo si A y B son enteros seguros, B no cambia en el bucle, i solo cambia en el último paso, no hay
    `continue` (saltaría el paso) y i no se usa después (el `for` lo deja en otro valor)."""
    for cuerpo in list(_cuerpos(fn)):
        for k in range(len(cuerpo) - 1):
            ini, bucle = cuerpo[k], cuerpo[k + 1]
            if not (isinstance(ini, ast.Assign) and len(ini.targets) == 1 and isinstance(ini.targets[0], ast.Name)
                    and isinstance(bucle, ast.While) and not bucle.orelse and len(bucle.body) >= 2
                    and isinstance(bucle.test, ast.Compare) and len(bucle.test.ops) == 1
                    and isinstance(bucle.test.left, ast.Name) and bucle.test.left.id == ini.targets[0].id):
                continue
            i, op, limite = ini.targets[0].id, bucle.test.ops[0], bucle.test.comparators[0]
            paso = _paso_de(bucle.body[-1], i)
            if paso is None or not (_seguro_entero(fn, ini.value) and _seguro_entero(fn, limite)) or _usa(ini.value, i):
                continue
            nombres = {n.id for n in ast.walk(limite) if isinstance(n, ast.Name)}
            resto = bucle.body[:-1]
            if i in nombres or any(_toca_nombres(st, nombres | {i}) for st in resto):
                continue
            # Un `continue` del propio bucle (no de uno anidado) saltaría el paso final.
            def tiene_continue(sts):
                for st in sts:
                    if isinstance(st, ast.Continue):
                        return True
                    if isinstance(st, (ast.For, ast.While, ast.AsyncFor, ast.FunctionDef, ast.ClassDef, ast.Lambda)):
                        continue
                    if any(tiene_continue(getattr(st, c, []) or []) for c in ("body", "orelse", "finalbody", "handlers")):
                        return True
                return False
            if tiene_continue(resto) or any(isinstance(n, (ast.Try, ast.With)) for st in resto for n in ast.walk(st)):
                continue
            dentro = {id(n) for n in ast.walk(bucle)} | {id(n) for n in ast.walk(ini)}
            cubiertos = {id(x) for otro in ast.walk(fn) if isinstance(otro, (ast.For, ast.comprehension))
                         and isinstance(otro.target, ast.Name) and otro.target.id == i for x in ast.walk(otro)}
            if any(isinstance(n, ast.Name) and n.id == i and id(n) not in dentro and id(n) not in cubiertos
                   for n in ast.walk(fn)):
                continue
            if paso == 1 and isinstance(op, (ast.Lt, ast.LtE)):
                fin = limite if isinstance(op, ast.Lt) else (
                    ast.Constant(limite.value + 1) if isinstance(limite, ast.Constant)
                    else ast.BinOp(limite, ast.Add(), ast.Constant(1)))
                args = [ini.value, fin]
            elif paso == -1 and isinstance(op, (ast.GtE, ast.Gt)):
                fin = limite if isinstance(op, ast.Gt) else (
                    ast.Constant(limite.value - 1) if isinstance(limite, ast.Constant)
                    else ast.BinOp(limite, ast.Sub(), ast.Constant(1)))
                args = [ini.value, fin, ast.UnaryOp(ast.USub(), ast.Constant(1))]
            else:
                continue
            cuerpo[k:k + 2] = [ast.For(ast.Name(i, ast.Store()), ast.Call(ast.Name("range", ast.Load()), args, []),
                                       resto, [])]
            return True
    return False


def _alias_de_bucle(fn: ast.FunctionDef) -> bool:
    """`for x in IT: c = x; ...` con x usado solo ahí y c asignado solo ahí → `for c in IT: ...` (mismo valor en cada
    vuelta y al salir)."""
    for bucle in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        if not (isinstance(bucle.target, ast.Name) and bucle.body and isinstance(bucle.body[0], ast.Assign)
                and len(bucle.body[0].targets) == 1 and isinstance(bucle.body[0].targets[0], ast.Name)
                and isinstance(bucle.body[0].value, ast.Name) and bucle.body[0].value.id == bucle.target.id):
            continue
        x, c = bucle.target.id, bucle.body[0].targets[0].id
        if x == c:
            continue
        usos_x = [n for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == x]
        asign_c = [n for n in ast.walk(fn) if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.For,
                                                                ast.comprehension, ast.NamedExpr))
                   and any(isinstance(t, ast.Name) and t.id == c for o in (
                       n.targets if isinstance(n, ast.Assign) else [n.target]) for t in ast.walk(o))]
        if len(usos_x) != 2 or asign_c != [bucle.body[0]] or len(bucle.body) < 2:
            continue
        bucle.target = ast.Name(c, ast.Store())
        del bucle.body[0]
        return True
    return False


def _filtro_de_indice(fn: ast.FunctionDef) -> bool:
    """Dentro de `for i in range(len(L))`: `for j in range(len(L)): if j < i + 1: ...` (sin else) recorre toda L para
    usar un tramo → `for j in range(i + 1): ...` (y `j < i`, `j <= i`, `j > i`, `j >= i`). Como i < len(L), los
    límites son los mismos; L e i no cambian dentro."""
    for exterior in [n for n in ast.walk(fn) if isinstance(n, ast.For)]:
        par = _bucle_de_indices(exterior)
        if not par:
            continue
        i, L = par
        if _toca_nombres(exterior, {i, L}):
            continue
        for interior in [n for n in ast.walk(exterior) if isinstance(n, ast.For) and n is not exterior]:
            par2 = _bucle_de_indices(interior)
            if not par2 or par2[1] != L or len(interior.body) != 1 or not isinstance(interior.body[0], ast.If) \
                    or interior.body[0].orelse:
                continue
            j, t = par2[0], interior.body[0].test
            if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and j != i):
                continue
            izq, op, der = t.left, t.ops[0], t.comparators[0]
            if isinstance(der, ast.Name) and der.id == j:  # i > j  →  j < i
                izq, der = der, izq
                op = {ast.Lt: ast.Gt(), ast.Gt: ast.Lt(), ast.LtE: ast.GtE(), ast.GtE: ast.LtE()}.get(type(op), op)
            if not (isinstance(izq, ast.Name) and izq.id == j):
                continue
            largo = ast.Call(ast.Name("len", ast.Load()), [ast.Name(L, ast.Load())], [])
            i_mas_1 = ast.BinOp(ast.Name(i, ast.Load()), ast.Add(), ast.Constant(1))
            es_i = isinstance(der, ast.Name) and der.id == i
            if isinstance(op, ast.Lt) and es_i:
                args = [ast.Name(i, ast.Load())]
            elif (isinstance(op, ast.Lt) and _es_i_mas_1(der, i)) or (isinstance(op, ast.LtE) and es_i):
                args = [i_mas_1]
            elif isinstance(op, ast.Gt) and es_i:
                args = [i_mas_1, largo]
            elif isinstance(op, ast.GtE) and es_i:
                args = [ast.Name(i, ast.Load()), largo]
            elif isinstance(op, ast.Eq) and es_i and not _fuera_de(fn, interior, {j}) \
                    and not _toca_nombres(interior, {j}):
                # Una sola vuelta, con j = i.
                padre = _cuerpo_que_contiene(fn, interior)
                if padre is None:
                    continue
                pos = next(n for n, x in enumerate(padre) if x is interior)
                padre[pos:pos + 1] = [ast.Assign([ast.Name(j, ast.Store())], ast.Name(i, ast.Load())),
                                      *interior.body[0].body]
                return True
            else:
                continue
            interior.iter = ast.Call(ast.Name("range", ast.Load()), args, [])
            interior.body = interior.body[0].body
            return True
    return False


def _rebanada_de_cola(fn: ast.FunctionDef, solo: Optional[ast.For] = None) -> bool:
    """`for j in range(A, len(L))` con j usado solo como `L[j]` → `for x in L[A:]`, si A ≥ 0 seguro (una constante o
    la variable de un `for A in range(n)` que no se reasigna) y L, una secuencia que el bucle no cambia. No va en la
    normalización (taparía las reglas que buscan los índices): la usan las reglas que la necesitan, con `solo`."""
    secuencias = {a.arg for a in fn.args.args + fn.args.kwonlyargs
                  if _anotacion_base(a.annotation) in _SECUENCIAS} | _listas_locales(fn) | _textos_seguros(fn)
    no_negativos = [n for n in ast.walk(fn) if isinstance(n, ast.For) and isinstance(n.target, ast.Name)
                    and isinstance(n.iter, ast.Call) and isinstance(n.iter.func, ast.Name)
                    and n.iter.func.id == "range" and len(n.iter.args) == 1]
    for bucle in [n for n in ast.walk(fn) if isinstance(n, ast.For) and (solo is None or n is solo)]:
        it = bucle.iter
        if not (isinstance(bucle.target, ast.Name) and not bucle.orelse and isinstance(it, ast.Call)
                and isinstance(it.func, ast.Name) and it.func.id == "range" and len(it.args) == 2 and not it.keywords
                and isinstance(it.args[1], ast.Call) and isinstance(it.args[1].func, ast.Name)
                and it.args[1].func.id == "len" and len(it.args[1].args) == 1
                and isinstance(it.args[1].args[0], ast.Name) and it.args[1].args[0].id in secuencias):
            continue
        j, L, A = bucle.target.id, it.args[1].args[0].id, it.args[0]
        if isinstance(A, ast.Constant):
            if not (type(A.value) is int and A.value >= 0):
                continue
        elif isinstance(A, ast.Name):
            # El `for A in ...` más interior que contiene este bucle debe ser `for A in range(n)` (A ≥ 0).
            duenos = [n for n in ast.walk(fn) if isinstance(n, ast.For) and isinstance(n.target, ast.Name)
                      and n.target.id == A.id and n is not bucle and any(x is bucle for x in ast.walk(n))]
            dueno = min(duenos, key=lambda n: sum(1 for _ in ast.walk(n))) if duenos else None
            if dueno is None or not any(dueno is n for n in no_negativos) or _toca_nombres(dueno, {A.id}):
                continue
        else:
            continue
        usos = [n for n in ast.walk(bucle) if isinstance(n, ast.Name) and n.id == j and n is not bucle.target]
        lecturas = [n for n in ast.walk(bucle) if isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Load)
                    and isinstance(n.value, ast.Name) and n.value.id == L and isinstance(n.slice, ast.Name)
                    and n.slice.id == j]
        if not lecturas or len(usos) != len(lecturas) or _fuera_de(fn, bucle, {j}) or _toca_nombres(bucle, {L}):
            continue
        existentes = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)}
        nuevo = f"_{L}_{j}"
        while nuevo in existentes:
            nuevo += "_"

        class Cambiar(ast.NodeTransformer):
            def visit_Subscript(self, nodo):
                if any(nodo is x for x in lecturas):
                    return ast.copy_location(ast.Name(nuevo, ast.Load()), nodo)
                return self.generic_visit(nodo)

        bucle.body = [Cambiar().visit(x) for x in bucle.body]
        bucle.target = ast.Name(nuevo, ast.Store())
        bucle.iter = ast.Subscript(ast.Name(L, ast.Load()), ast.Slice(A, None, None), ast.Load())
        return True
    return False


def normalizar(fn: ast.FunctionDef) -> bool:
    cambiado = False
    while _while_a_for(fn):
        cambiado = True
    cambiado = _rango_desde_cero(fn) or cambiado
    cambiado = _rebanadas_de_prefijo(fn) or cambiado
    cambiado = _incrementos_aumentados(fn) or cambiado
    # Hasta que no cambie: la variable nueva (o su alias) puede ser un texto con sus propios índices.
    while _filtro_de_indice(fn):
        cambiado = True
    while _indices_a_elementos(fn) or _alias_de_bucle(fn):
        cambiado = True
    while _bandera_a_in(fn) or _bandera_en_prefijo(fn):
        cambiado = True
    while _bandera_en_if(fn):
        cambiado = True
    if cambiado:
        ast.fix_missing_locations(fn)
    return cambiado


# ------------------------------------------------------------------ candidatos

def _con_respaldo(original: ast.FunctionDef, rapida: ast.FunctionDef) -> Optional[ast.FunctionDef]:
    """def f(args): try: return _rapida(args) / except TypeError: <cuerpo original>. Solo sin *args/**kwargs."""
    a = original.args
    if a.vararg or a.kwarg or a.kwonlyargs or a.posonlyargs:
        return None
    interna = copy.deepcopy(rapida)
    interna.name = "_rapida"
    interna.decorator_list = []
    nombres = [x.arg for x in a.args]
    llamada = ast.Return(ast.Call(ast.Name("_rapida", ast.Load()), [ast.Name(n, ast.Load()) for n in nombres], []))
    cuerpo_original = [s for s in copy.deepcopy(original.body)
                       if not (isinstance(s, ast.Expr) and isinstance(getattr(s, "value", None), ast.Constant)
                               and isinstance(s.value.value, str))]
    nueva = copy.deepcopy(original)
    nueva.body = [interna, ast.Try(body=[llamada], handlers=[ast.ExceptHandler(ast.Name("TypeError", ast.Load()),
                                                                                None, [ast.Pass()])],
                                   orelse=[], finalbody=[])] + cuerpo_original
    return nueva


_DUDOSAS = {"texto_en_lista", "bucle_a_comprension"}


def _aprendidas() -> Dict[str, Callable[[ast.FunctionDef], bool]]:
    """Reglas que el sistema escribió solo: las neuronas aprendidas (`nacer.py`) y las generales que nacieron de fundir
    dos de ellas (`generalizar.py`). Sin módulo generado (o roto) no hay ninguna de ese tipo."""
    salida: Dict[str, Callable[[ast.FunctionDef], bool]] = {}
    try:
        from mundo_mental.reglas_aprendidas import APRENDIDAS
        salida.update(APRENDIDAS)
    except Exception:  # noqa: BLE001
        pass
    try:
        from mundo_mental.reglas_generales import GENERALES
        salida.update(GENERALES)
    except Exception:  # noqa: BLE001
        pass
    return salida


def _neuronas_compatibles(fn: ast.FunctionDef, reglas: Dict[str, Callable[[ast.FunctionDef], bool]]):
    """Índice estructural de las moléculas, igual al que usa el entrenamiento de condiciones."""
    from mundo_mental.moleculas import Molecula, formas_de

    formas = (formas_de(fn), formas_de(fn, True))
    for nombre, regla in reglas.items():
        molecula = getattr(regla, "__globals__", {}).get(f"_M_{nombre}")
        if isinstance(molecula, Molecula) and molecula.primera not in formas[int(molecula.huecos)]:
            continue
        yield nombre, regla


def saturar_neuronas(original: ast.FunctionDef, reglas: Dict[str, Callable[[ast.FunctionDef], bool]],
                     semillas: List[Tuple[str, str]], profundidad: int = 3, maximo: int = 16) -> List[Tuple[str, str]]:
    """Explora combinaciones de neuronas hasta profundidad tres con deduplicación estructural.

    Las semillas ya se obtuvieron aplicando cada neurona por separado. La extracción de la mejor variante
    corresponde al juez: aquí no se confunde una estimación sintáctica con una mejora verificada.
    """
    if profundidad < 2 or maximo <= 0:
        return []
    vistos = {ast.dump(original, include_attributes=False)}
    frontera = []
    for nombre, codigo in semillas:
        fn = _funcion(ast.parse(codigo))
        if fn is None:
            continue
        huella = ast.dump(fn, include_attributes=False)
        if huella not in vistos:
            vistos.add(huella)
            frontera.append((nombre, fn))
    salida = []
    for _ in range(2, profundidad + 1):
        siguiente = []
        for camino, fn in frontera[:maximo]:
            for nombre, regla in _neuronas_compatibles(fn, reglas):
                variante = copy.deepcopy(fn)
                try:
                    if not regla(variante):
                        continue
                    huella = ast.dump(variante, include_attributes=False)
                    if huella in vistos:
                        continue
                    codigo = ast.unparse(ast.fix_missing_locations(variante))
                    compile(codigo, "<saturacion>", "exec")
                except Exception:
                    continue
                vistos.add(huella)
                pasos = camino + "+" + nombre
                siguiente.append((pasos, variante))
                salida.append((pasos, codigo))
                if len(salida) >= maximo:
                    return salida
        frontera = siguiente
        if not frontera:
            break
    return salida


def candidatos(funcion: str) -> List[Tuple[str, str]]:
    """(nombre, código) de cada transformación aplicable: cada regla sola, todas juntas y sus versiones con respaldo.

    De la más ambiciosa (todas) a la más simple. Nada de esto está verificado: lo verifica el taller.
    """
    try:
        arbol = ast.parse(funcion)
    except SyntaxError:
        return []
    original = _funcion(arbol)
    if original is None:
        return []
    crudo = copy.deepcopy(original)
    try:
        normalizar(original)
    except Exception:  # noqa: BLE001 - si la normalización no sabe, se sigue con el código tal cual
        original = crudo
    salida: List[Tuple[str, str]] = []
    aplicadas: List[str] = []
    todas = copy.deepcopy(original)
    for nombre, regla in REGLAS.items():
        sola = copy.deepcopy(original)
        try:
            if regla(sola):
                ast.fix_missing_locations(sola)
                salida.append((nombre, ast.unparse(sola)))
                if regla(todas):
                    aplicadas.append(nombre)
        except Exception:  # noqa: BLE001 - una regla que no sabe tratar un caso simplemente no se aplica
            continue
    if aplicadas:
        # Segunda pasada: una regla puede valer solo tras otra (el conteo de palabras tras `split`).
        for nombre, regla in REGLAS.items():
            if nombre in aplicadas:
                continue
            prueba = copy.deepcopy(todas)
            try:
                if regla(prueba):
                    todas = prueba
                    aplicadas.append(nombre)
            except Exception:  # noqa: BLE001
                continue
    if len(aplicadas) > 1:
        ast.fix_missing_locations(todas)
        salida.insert(0, ("+".join(aplicadas), ast.unparse(todas)))
        # Las reglas «dudosas» a veces empeoran (con textos cortos CPython ya optimiza `s += t`): si la combinación
        # lleva alguna y al menos dos reglas más, se ofrece también la combinación sin ellas.
        firmes = [n for n in aplicadas if n not in _DUDOSAS]
        if len(firmes) > 1 and len(firmes) < len(aplicadas):
            sin_dudosas = copy.deepcopy(original)
            hechas = []
            for _pasada in range(2):
                for nombre in firmes:
                    if nombre in hechas:
                        continue
                    prueba = copy.deepcopy(sin_dudosas)
                    try:
                        if REGLAS[nombre](prueba):
                            sin_dudosas = prueba
                            hechas.append(nombre)
                    except Exception:  # noqa: BLE001
                        continue
            if len(hechas) > 1:
                ast.fix_missing_locations(sin_dudosas)
                salida.insert(1, ("+".join(hechas), ast.unparse(sin_dudosas)))
    # Reglas que el propio sistema aprendió (`entrenamiento/nacer.py`): sobre el código tal cual, que es como lo vieron.
    propias = _aprendidas()
    semillas = []
    for nombre, regla in _neuronas_compatibles(crudo, propias):
        prueba = copy.deepcopy(crudo)
        try:
            if regla(prueba):
                ast.fix_missing_locations(prueba)
                semillas.append((nombre, ast.unparse(prueba)))
        except Exception:  # noqa: BLE001
            continue
    salida.extend(semillas)
    salida.extend(saturar_neuronas(crudo, propias, semillas))
    # La normalización sola también puede ganar (un bucle completo con `if j == i` es una sola vuelta): va la última.
    # Si solo cambió lo cosmético (`x = x + 1` → `x += 1`, `range(0, n)` → `range(n)`) no es un candidato: mide
    # ruido (llegó a salir «-114 %» con el mismo código).
    normalizada = ast.unparse(original)
    cosmetico = copy.deepcopy(crudo)
    _rango_desde_cero(cosmetico)
    _incrementos_aumentados(cosmetico)
    if normalizada != ast.unparse(cosmetico):
        salida.append(("normalizar", normalizada))
    con_respaldo = []
    for nombre, codigo in salida:
        rapida = _funcion(ast.parse(codigo))
        envuelta = _con_respaldo(crudo, rapida) if rapida is not None else None
        if envuelta is not None:
            ast.fix_missing_locations(envuelta)
            con_respaldo.append((nombre + "+respaldo", ast.unparse(envuelta)))
    vistos, unicos = set(), []
    for nombre, codigo in salida + con_respaldo:
        if codigo not in vistos:
            vistos.add(codigo)
            unicos.append((nombre, codigo))
    return unicos
